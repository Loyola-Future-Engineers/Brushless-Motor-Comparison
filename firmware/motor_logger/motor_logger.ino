// motor_logger.ino - guarded bench test controller and CSV data logger for the custom BLDC motors.
//
// Arduino Uno + commercial sensorless brushless ESC (standard 50 Hz servo signal, 1000-2000 us).
// Measures: speed (A3144 Hall sensor + one small magnet on the rotor), bus voltage and current (INA219),
// winding and ambient temperature (two DS18B20), shaft torque (prony brake on a load cell + HX711).
// Prints one CSV line every 100 ms:  t_ms,throttle_us,rpm,V,I_A,P_in_W,torque_mNm,P_out_W,eff,T_wind_C,T_amb_C,flags
//
// SAFETY: the throttle is forced to 1000 us (motor off) and a FAULT is latched when
//   - the guard lid switch opens, or the E-stop is pressed (both interrupt-driven), or
//   - speed > rpm limit, current > current limit, or winding temperature > temperature limit, or
//   - a test step runs longer than MAX_RUN_MS without a new command.
// Clear a fault with 'reset' (only possible with the lid closed and the E-stop released).
//
// Serial commands (115200 baud, newline terminated):
//   arm                       send 1000 us for 3 s so the ESC arms (do this first, lid closed)
//   t <us>                    set throttle target (1000-2000), ramped at RAMP_US_PER_S
//   step <us> <ms>            hold a throttle for a time, then return to 1000
//   sweep <from> <to> <inc> <dwell_ms>   throttle staircase, logging throughout
//   stop                      throttle 1000 immediately
//   limits <rpm> <amps> <degC>          set the protection limits (defaults below = the motor README values)
//   ppr <n>                   Hall pulses per revolution (default 1)
//   arm_mm <mm>               torque-arm length from the shaft centre to the load cell point
//   tare                      zero the load cell (motor stopped)
//   cal <grams>               calibrate: hang a known mass at the arm point, then send cal
//   ?                         status
#include <Wire.h>
#include <Servo.h>
#include <Adafruit_INA219.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <HX711.h>
#include "config.h"

Servo esc;
Adafruit_INA219 ina;
OneWire ow(PIN_ONEWIRE);
DallasTemperature temps(&ow);
HX711 cell;

volatile unsigned long lastPulseUs = 0, periodUs = 0;
volatile bool guardOpen = false, estop = false;
bool fault = false;
char faultWhy[24] = "";
int throttle = 1000, target = 1000;
unsigned long lastLog = 0, lastTemp = 0, lastCmd = 0, stepEnd = 0;
float rpmLimit = DEFAULT_RPM_LIMIT, ampLimit = DEFAULT_AMP_LIMIT, tempLimit = DEFAULT_TEMP_LIMIT;
float armMm = DEFAULT_ARM_MM;
uint8_t ppr = 1;
float tWind = NAN, tAmb = NAN;
// sweep state
bool sweeping = false;
int sweepTo = 1000, sweepInc = 0;
unsigned long sweepDwell = 0, sweepNext = 0;

void hallIsr() {
  unsigned long now = micros();
  periodUs = now - lastPulseUs;
  lastPulseUs = now;
}
void guardIsr() { guardOpen = digitalRead(PIN_GUARD) == HIGH; }
void estopIsr() { estop = digitalRead(PIN_ESTOP) == HIGH; }

void trip(const char *why) {
  throttle = target = 1000;
  esc.writeMicroseconds(1000);
  sweeping = false;
  if (!fault) {
    fault = true;
    strncpy(faultWhy, why, sizeof(faultWhy) - 1);
    Serial.print(F("# FAULT: ")); Serial.println(why);
  }
  digitalWrite(PIN_LED, HIGH);
}

float readRpm() {
  noInterrupts();
  unsigned long p = periodUs, last = lastPulseUs;
  interrupts();
  if (p == 0 || micros() - last > 500000UL) return 0.0f;
  return 60.0e6f / (float)p / ppr;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_HALL, INPUT_PULLUP);
  pinMode(PIN_GUARD, INPUT_PULLUP);
  pinMode(PIN_ESTOP, INPUT_PULLUP);
  esc.attach(PIN_ESC, 1000, 2000);
  esc.writeMicroseconds(1000);
  attachInterrupt(digitalPinToInterrupt(PIN_HALL), hallIsr, FALLING);
  attachInterrupt(digitalPinToInterrupt(PIN_ESTOP), estopIsr, CHANGE);
  // the guard switch is on D7 (no hardware interrupt on the Uno): it is polled every loop (< 1 ms)
  if (!ina.begin()) Serial.println(F("# INA219 not found - check wiring"));
  ina.setCalibration_32V_2A();   // 0.1 ohm shunt: up to ~3.2 A with reduced resolution
  temps.begin();
  temps.setWaitForConversion(false);
  temps.requestTemperatures();
  cell.begin(PIN_HX_DOUT, PIN_HX_SCK);
  cell.set_scale(HX_SCALE_DEFAULT);
  Serial.println(F("# motor_logger ready. Commands: arm, t, step, sweep, stop, limits, ppr, arm_mm, tare, cal, reset, ?"));
  Serial.println(F("t_ms,throttle_us,rpm,V,I_A,P_in_W,torque_mNm,P_out_W,eff,T_wind_C,T_amb_C,flags"));
  guardIsr(); estopIsr();
}

void handleLine(char *line) {
  lastCmd = millis();
  char *cmd = strtok(line, " ");
  if (!cmd) return;
  if (!strcmp(cmd, "stop")) { target = throttle = 1000; sweeping = false; esc.writeMicroseconds(1000); return; }
  if (!strcmp(cmd, "reset")) {
    if (!guardOpen && !estop) { fault = false; faultWhy[0] = 0; digitalWrite(PIN_LED, LOW); Serial.println(F("# fault cleared")); }
    else Serial.println(F("# cannot reset: lid open or E-stop pressed"));
    return;
  }
  if (!strcmp(cmd, "?")) {
    Serial.print(F("# fault=")); Serial.print(fault); Serial.print(' '); Serial.print(faultWhy);
    Serial.print(F(" guardOpen=")); Serial.print(guardOpen); Serial.print(F(" estop=")); Serial.print(estop);
    Serial.print(F(" limits rpm/A/C=")); Serial.print(rpmLimit); Serial.print('/'); Serial.print(ampLimit); Serial.print('/');
    Serial.print(tempLimit); Serial.print(F(" ppr=")); Serial.print(ppr); Serial.print(F(" arm_mm=")); Serial.println(armMm);
    return;
  }
  if (!strcmp(cmd, "limits")) {
    char *a = strtok(NULL, " "), *b = strtok(NULL, " "), *c = strtok(NULL, " ");
    if (a && b && c) { rpmLimit = atof(a); ampLimit = atof(b); tempLimit = min(atof(c), (double)ABS_TEMP_LIMIT); }
    return;
  }
  if (!strcmp(cmd, "ppr")) { char *a = strtok(NULL, " "); if (a) ppr = max(1, atoi(a)); return; }
  if (!strcmp(cmd, "arm_mm")) { char *a = strtok(NULL, " "); if (a) armMm = atof(a); return; }
  if (!strcmp(cmd, "tare")) { if (readRpm() < 1) { cell.tare(20); Serial.println(F("# tared")); } return; }
  if (!strcmp(cmd, "cal")) {
    char *a = strtok(NULL, " ");
    if (a) {
      float grams = atof(a);
      float raw = cell.get_value(20);
      if (raw != 0 && grams > 0) { cell.set_scale(raw / grams); Serial.print(F("# scale ")); Serial.println(raw / grams); }
    }
    return;
  }
  if (fault) { Serial.println(F("# in FAULT: send reset first")); return; }
  if (guardOpen) { Serial.println(F("# guard open: close the lid")); return; }
  if (!strcmp(cmd, "arm")) {
    esc.writeMicroseconds(1000);
    unsigned long t0 = millis();
    while (millis() - t0 < 3000) { if (guardOpen || estop) break; }
    Serial.println(F("# armed (1000 us sent for 3 s)"));
    return;
  }
  if (!strcmp(cmd, "t")) { char *a = strtok(NULL, " "); if (a) target = constrain(atoi(a), 1000, MAX_THROTTLE_US); stepEnd = 0; return; }
  if (!strcmp(cmd, "step")) {
    char *a = strtok(NULL, " "), *b = strtok(NULL, " ");
    if (a && b) { target = constrain(atoi(a), 1000, MAX_THROTTLE_US); stepEnd = millis() + (unsigned long)atol(b); }
    return;
  }
  if (!strcmp(cmd, "sweep")) {
    char *a = strtok(NULL, " "), *b = strtok(NULL, " "), *c = strtok(NULL, " "), *e = strtok(NULL, " ");
    if (a && b && c && e) {
      target = constrain(atoi(a), 1000, MAX_THROTTLE_US);
      sweepTo = constrain(atoi(b), 1000, MAX_THROTTLE_US);
      sweepInc = max(1, atoi(c));
      sweepDwell = (unsigned long)atol(e);
      sweepNext = millis() + sweepDwell;
      sweeping = true;
    }
    return;
  }
  Serial.println(F("# unknown command"));
}

void loop() {
  static char buf[64];
  static uint8_t n = 0;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { if (n) { buf[n] = 0; handleLine(buf); n = 0; } }
    else if (n < sizeof(buf) - 1) buf[n++] = ch;
  }
  guardOpen = digitalRead(PIN_GUARD) == HIGH;
  unsigned long now = millis();
  if (guardOpen) trip("guard open");
  if (estop) trip("E-stop");
  // throttle ramp (limits current spikes and lets the sensorless ESC keep sync)
  static unsigned long lastRamp = 0;
  if (now - lastRamp >= 20) {
    int stepUs = (int)(RAMP_US_PER_S * (now - lastRamp) / 1000.0f);
    lastRamp = now;
    if (throttle < target) throttle = min(target, throttle + max(1, stepUs));
    else if (throttle > target) throttle = target;           // decreases are immediate
    if (!fault) esc.writeMicroseconds(throttle);
  }
  if (stepEnd && now > stepEnd) { target = 1000; stepEnd = 0; }
  if (sweeping && now > sweepNext) {
    if (target + sweepInc > sweepTo) { sweeping = false; target = 1000; }
    else { target += sweepInc; sweepNext = now + sweepDwell; }
  }
  if (target > 1000 && !sweeping && !stepEnd && now - lastCmd > MAX_RUN_MS) trip("run timeout");
  // temperatures (non-blocking, 1 Hz)
  if (now - lastTemp >= 1000) {
    lastTemp = now;
    tWind = temps.getTempCByIndex(0);
    tAmb = temps.getTempCByIndex(1);
    temps.requestTemperatures();
  }
  if (now - lastLog >= LOG_PERIOD_MS) {
    lastLog = now;
    float rpm = readRpm();
    float V = ina.getBusVoltage_V() + ina.getShuntVoltage_mV() / 1000.0f;
    float I = ina.getCurrent_mA() / 1000.0f;
    float Pin = V * I;
    float grams = cell.is_ready() ? cell.get_units(1) : NAN;
    float torque = isnan(grams) ? NAN : grams * 9.81e-3f * armMm;          // mN m  (g * 9.81e-3 N/g * mm)
    float Pout = isnan(torque) ? NAN : torque * 1e-3f * rpm * 2 * PI / 60.0f;
    float eff = (Pin > 0.05f && !isnan(Pout)) ? Pout / Pin : NAN;
    uint8_t flags = (fault << 0) | (guardOpen << 1) | (estop << 2) | (sweeping << 3);
    if (rpm > rpmLimit) trip("overspeed");
    if (I > ampLimit) trip("overcurrent");
    if (!isnan(tWind) && tWind > -100 && tWind > tempLimit) trip("winding hot");
    Serial.print(now); Serial.print(','); Serial.print(throttle); Serial.print(','); Serial.print(rpm, 0); Serial.print(',');
    Serial.print(V, 2); Serial.print(','); Serial.print(I, 3); Serial.print(','); Serial.print(Pin, 2); Serial.print(',');
    Serial.print(torque, 2); Serial.print(','); Serial.print(Pout, 3); Serial.print(','); Serial.print(eff, 3); Serial.print(',');
    Serial.print(tWind, 1); Serial.print(','); Serial.print(tAmb, 1); Serial.print(','); Serial.println(flags);
  }
}
