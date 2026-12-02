// config.h - pins, defaults and hard limits for motor_logger.
#pragma once

// ---------------------------------------------------------------- pins (Arduino Uno)
const uint8_t PIN_HALL = 2;      // A3144 Hall switch (open collector) -> D2, 10 k pull-up to 5 V (INPUT_PULLUP also on)
const uint8_t PIN_ESTOP = 3;     // E-stop NC contact to GND; HIGH = stopped (interrupt)
const uint8_t PIN_ONEWIRE = 4;   // DS18B20 x2 (winding = index 0, ambient = index 1), 4.7 k pull-up to 5 V
const uint8_t PIN_HX_DOUT = 5;   // HX711 load-cell amplifier
const uint8_t PIN_HX_SCK = 6;
const uint8_t PIN_GUARD = 7;     // guard-lid micro-switch NC to GND: HIGH = lid open (polled every loop)
const uint8_t PIN_ESC = 9;       // ESC signal (servo pulse). ESC BEC 5 V wire NOT connected (Uno is USB-powered)
const uint8_t PIN_LED = 13;      // fault indicator
// INA219 on I2C: SDA = A4, SCL = A5, address 0x40, in the + supply line to the ESC

// ---------------------------------------------------------------- defaults (override with 'limits')
const float DEFAULT_RPM_LIMIT = 3000.0f;   // conservative start; each motor README gives its own operating limit
const float DEFAULT_AMP_LIMIT = 2.0f;      // supply-side current
const float DEFAULT_TEMP_LIMIT = 45.0f;    // winding thermometer (PLA bobbins soften near 55 C)
const float ABS_TEMP_LIMIT = 50.0f;        // 'limits' can never set the temperature limit above this
const float DEFAULT_ARM_MM = 50.0f;        // prony-brake arm length
const float HX_SCALE_DEFAULT = 420.0f;     // raw counts per gram; calibrate with 'cal'

const int MAX_THROTTLE_US = 1800;          // never command full throttle on an untested motor
const float RAMP_US_PER_S = 100.0f;        // throttle ramp rate when increasing
const unsigned long LOG_PERIOD_MS = 100;   // 10 Hz CSV
const unsigned long MAX_RUN_MS = 120000UL; // a 't' command times out after 2 min without a new command
