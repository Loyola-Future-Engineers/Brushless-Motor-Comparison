"""Performance sweeps, operating limits and the per-motor charts.

Comparison conditions (identical for all ten motors)
  supply           7.4 V (2S) and 11.1 V (3S nominal); voltage sweeps 6.0-12.6 V (ESC range)
  reference load   5 mN m (a small fan / test brake setting) for "loaded" speed
  ambient          25 C; winding limit 50 C (PLA bobbins and hub)
  current limit    3.0 A supply / ESC setting for the bench rig
Operating limit on speed = min(rotor-retention limit with SF 3, bearing limit, 6000 rpm rig guard rating,
speed at which iron + friction loss alone use up the whole thermal budget).
"""
from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .design import MotorDesign
from .parts import PLA_
from .style import SERIES, TEXT, TEXT2, AXIS, CRIT, style

V_REF = (7.4, 11.1)
V_SWEEP = np.linspace(6.0, 12.6, 23)
T_REF = 5e-3
I_SUPPLY = 3.0
RPM_GUARD = 6000.0


def thermal_rpm_limit(d: MotorDesign):
    """Highest speed at which the no-current losses (iron + friction) stay inside the 50 C budget."""
    for rpm in np.linspace(100, 15000, 600):
        w = rpm * 2 * math.pi / 60
        P = d.core_loss(rpm) + d.friction_torque(rpm) * w
        if P > (PLA_.t_limit_c - d.T_amb) / d.thermal_resistance(rpm):
            return float(rpm)
    return 15000.0


def limits(d: MotorDesign):
    safe = d.max_safe_rpm()
    therm = thermal_rpm_limit(d)
    rpm_lim = min(safe, RPM_GUARD, therm)
    which = min([(safe, "rotor retention (SF 3)"), (RPM_GUARD, "test-rig guard rating"), (therm, "iron-loss heating")])[1]
    I_cont = d.continuous_current(min(rpm_lim, 1500.0))
    return dict(rpm_limit=rpm_lim, rpm_limit_reason=which, rpm_safe=safe, rpm_thermal=therm, I_cont=I_cont,
                I_limit=min(I_SUPPLY, max(I_cont, 0.0) * 1.0 if I_cont > 0 else 0.0))


def summary(d: MotorDesign):
    L = limits(d)
    ops = {V: d.operating_point(V, T_REF) for V in V_REF}
    nl = {V: d.operating_point(V, 0.0) for V in V_REF}
    # peak efficiency at 11.1 V over the allowed load range
    best = max((d.operating_point(11.1, T) for T in np.linspace(1e-3, 0.08, 80)
                if d.operating_point(11.1, T)["I"] <= I_SUPPLY), key=lambda o: o["eff"])
    T_cont_lo = d.Kt() * d.continuous_current(500.0) - d.friction_torque(500.0)
    return dict(Kv=d.Kv(), Kt=d.Kt(), R_line=d.R_line(), L_line=d.L_line(), Ke=d.Ke(),
                Km=d.Kt() / math.sqrt(d.R_line()), winding_factor=None,
                nl_rpm_74=nl[7.4]["rpm"], nl_rpm_111=nl[11.1]["rpm"], I0_111=nl[11.1]["I"],
                ld_rpm_74=ops[7.4]["rpm"], ld_rpm_111=ops[11.1]["rpm"], eff_ref_111=ops[11.1]["eff"],
                I_ref_111=ops[11.1]["I"], P_core_3000=d.core_loss(3000.0),
                eff_peak_111=best["eff"], eff_peak_T=best["T_load"], eff_peak_rpm=best["rpm"],
                T_cont_500=max(T_cont_lo, 0.0), stall_I_111=d.stall_current(11.1), **L)


# ------------------------------------------------------------------ charts
def _lim_note(ax, d, L):
    ax.text(0.99, 0.02, f"limit {L['rpm_limit']:.0f} rpm ({L['rpm_limit_reason']})", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7.5, color=TEXT2)


def chart_voltage(d, L, path):
    fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=140)
    for k, (T, lab) in enumerate(((0.0, "no load"), (T_REF, "loaded, 5 mN m"))):
        rpm = np.array([d.operating_point(V, T)["rpm"] for V in V_SWEEP])
        ok = rpm <= L["rpm_limit"]
        ax.plot(V_SWEEP[ok], rpm[ok], color=SERIES[k], lw=2, label=lab)
        if (~ok).any():
            ax.plot(V_SWEEP[~ok], rpm[~ok], color=SERIES[k], lw=1.2, ls=":", alpha=0.6)
    ax.axhspan(L["rpm_limit"], ax.get_ylim()[1] * 1.05 if ax.get_ylim()[1] > L["rpm_limit"] else L["rpm_limit"] * 1.1,
               color="#f6d4d4", alpha=0.5, lw=0)
    ax.axhline(L["rpm_limit"], color=CRIT, lw=1, ls="--")
    ax.set_xlabel("supply voltage (V)")
    ax.set_ylabel("speed (rpm)")
    style(ax, f"{d.slug[:3]}: supply voltage vs speed",
          f"Kv = {d.Kv():.0f} rpm/V. Dotted = beyond the operating limit (not to be run). Estimate.")
    _lim_note(ax, d, L)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_torque_speed(d, L, path):
    fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=140)
    for k, V in enumerate(V_REF):
        T = np.linspace(0, 0.12, 120)
        pts = [d.operating_point(V, t) for t in T]
        rpm = np.array([p["rpm"] for p in pts]); I = np.array([p["I"] for p in pts])
        ok = (I <= I_SUPPLY) & (rpm > 0)
        ax.plot(T[ok] * 1e3, rpm[ok], color=SERIES[k], lw=2, label=f"{V} V (to the {I_SUPPLY:.0f} A supply limit)")
    Tc = d.Kt() * L["I_cont"] * 1e3
    if Tc > 0:
        ax.axvline(Tc, color=SERIES[2], lw=1.2, ls="--")
        ax.text(Tc, ax.get_ylim()[1] * 0.92, f" continuous {Tc:.0f} mN m\n (50 C winding)", fontsize=7.5, color=TEXT2)
    ax.set_xlabel("load torque (mN m)")
    ax.set_ylabel("speed (rpm)")
    style(ax, f"{d.slug[:3]}: torque vs speed", "Steady state, includes copper, iron and bearing losses. Estimate.")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_current_torque(d, L, path):
    fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=140)
    T = np.linspace(0, 0.12, 120)
    for k, V in enumerate(V_REF):
        pts = [d.operating_point(V, t) for t in T]
        I = np.array([p["I"] for p in pts]); rpm = np.array([p["rpm"] for p in pts])
        ok = (I <= I_SUPPLY) & (rpm > 0)
        ax.plot(T[ok] * 1e3, I[ok], color=SERIES[k], lw=2, label=f"{V} V")
    ax.axhline(L["I_cont"], color=SERIES[2], lw=1.2, ls="--")
    ax.text(1, L["I_cont"], f" continuous current {L['I_cont']:.2f} A (50 C)", va="bottom", fontsize=7.5, color=TEXT2)
    ax.set_xlabel("load torque (mN m)")
    ax.set_ylabel("supply current (A)")
    style(ax, f"{d.slug[:3]}: current vs torque",
          f"Slope = 1/Kt = {1 / d.Kt():.0f} A per N m; intercept = no-load current (iron + bearing loss). Estimate.")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_efficiency(d, L, path):
    fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=140)
    T = np.linspace(0.5e-3, 0.12, 160)
    for k, V in enumerate(V_REF):
        pts = [d.operating_point(V, t) for t in T]
        e = np.array([p["eff"] for p in pts]); I = np.array([p["I"] for p in pts]); rpm = np.array([p["rpm"] for p in pts])
        ok = (I <= I_SUPPLY) & (rpm > 0)
        ax.plot(T[ok] * 1e3, e[ok] * 100, color=SERIES[k], lw=2, label=f"{V} V")
    ax.set_xlabel("load torque (mN m)")
    ax.set_ylabel("efficiency (%)")
    style(ax, f"{d.slug[:3]}: efficiency vs load", "Shaft power / electrical input at the motor (ESC losses excluded). Estimate.")
    ax.legend(frameon=False, fontsize=8.5)
    ax.set_ylim(0, max(ax.get_ylim()[1], 10))
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_temperature(d, L, path):
    fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=140)
    t = np.linspace(0, 1800, 361)
    rpm = min(1500.0, L["rpm_limit"])
    cases = [(L["I_cont"], "continuous rating"), (1.5 * L["I_cont"], "1.5 x rating"), (I_SUPPLY, f"{I_SUPPLY:.0f} A (supply limit)")]
    if L["I_cont"] <= 0.01:
        cases = [(0.0, "no current (iron loss only)"), (0.5, "0.5 A"), (1.0, "1.0 A")]
    for k, (I, lab) in enumerate(cases):
        T = d.temperature(t, I, rpm)
        ax.plot(t / 60, T, color=SERIES[k], lw=2, label=f"{lab}: {I:.2f} A")
    ax.axhline(PLA_.t_limit_c, color=CRIT, lw=1.2, ls="--")
    ax.text(0.2, PLA_.t_limit_c + 1, "50 C limit (PLA bobbins / hub)", fontsize=7.5, color=CRIT)
    ax.set_xlabel("running time (min)")
    ax.set_ylabel("winding temperature (C)")
    ax.set_ylim(20, min(max(ax.get_ylim()[1], 60), 160))
    style(ax, f"{d.slug[:3]}: temperature rise vs time at {rpm:.0f} rpm",
          "Lumped thermal model, 25 C ambient, rotor-assisted convection. Estimate; stop before the red line.")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_losses(d, L, path):
    fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=140)
    rpm = np.linspace(0, 6000, 61)
    for k, (ct, lab) in enumerate((("wire", "0.5 mm iron-wire bundle"), ("bolt", "solid M5 bolt"),
                                    ("lamination", "0.35 mm silicon-steel laminations (reference)"))):
        ax.plot(rpm, [d.core_loss(r, ct) for r in rpm], color=SERIES[k], lw=2.2 if ct == d.core_type else 1.2,
                label=lab + ("  <- this motor" if ct == d.core_type else ""))
    budget = (PLA_.t_limit_c - d.T_amb) / np.array([d.thermal_resistance(r) for r in rpm])
    ax.plot(rpm, budget, color=CRIT, lw=1.2, ls="--", label="thermal budget at 50 C (all losses)")
    ax.set_yscale("log")
    ax.set_ylim(0.01, 200)
    ax.set_xlabel("speed (rpm)")
    ax.set_ylabel("iron loss (W, log scale)")
    style(ax, f"{d.slug[:3]}: iron loss vs speed for three core types",
          "Eddy (skin-depth limited) + hysteresis in the teeth and stator yoke. Estimate.")
    ax.legend(frameon=False, fontsize=7.8, loc="lower right")
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_emf(d, path):
    fig, ax = plt.subplots(figsize=(7.0, 3.8), dpi=140)
    th = np.linspace(0, 2 * math.pi, 721)
    for k, ph in enumerate("ABC"):
        lam = d.phase_flux(th, ph)
        e = np.gradient(lam, th) * d.p * (1000 * 2 * math.pi / 60)      # volts at 1000 rpm
        ax.plot(np.degrees(th), e, color=SERIES[k], lw=1.8, label=f"phase {ph}")
    ax.set_xlabel("electrical angle (deg)")
    ax.set_ylabel("phase back-EMF at 1000 rpm (V)")
    style(ax, f"{d.slug[:3]}: back-EMF waveforms", "From the tooth-flux model (magnet arc seen through the bolt-head shoe).")
    ax.legend(frameon=False, fontsize=8.5, ncol=3)
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


def chart_winding(d, path):
    from .design import winding_layout
    lay, kw = winding_layout(d.slots, d.poles)
    fig, ax = plt.subplots(figsize=(5.2, 5.2), dpi=140)
    ax.set_aspect("equal"); ax.axis("off")
    col = {"A": SERIES[0], "B": SERIES[1], "C": SERIES[2]}
    for k, ph, sg, a in lay:
        ang = 2 * math.pi * k / d.slots
        x, y = math.cos(ang), math.sin(ang)
        ax.add_patch(plt.Circle((x, y), 0.17, color=col[ph]))
        ax.text(x, y, f"{ph}{'+' if sg > 0 else '-'}", ha="center", va="center", color="white", fontsize=10, weight="bold")
        ax.text(1.32 * x, 1.32 * y, f"T{k + 1}", ha="center", va="center", fontsize=8, color=TEXT2)
    ax.add_patch(plt.Circle((0, 0), 0.55, fill=False, ec=AXIS))
    ax.text(0, 0.05, f"{d.slots}N{d.poles}P", ha="center", fontsize=13, weight="bold", color=TEXT)
    ax.text(0, -0.18, f"k_w = {kw:.3f}\n{d.connection}", ha="center", fontsize=9, color=TEXT2)
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6)
    ax.set_title("Winding layout (+ = wind clockwise seen from the rotor, - = anticlockwise)", fontsize=8.5, color=TEXT)
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)
