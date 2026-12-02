"""Cross-motor comparison: table, charts and the suitability ranking."""
from __future__ import annotations

import csv
import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from .analysis import V_SWEEP, T_REF, I_SUPPLY
from .catalog import designs
from .parts import PLA_
from .style import SERIES, TEXT, TEXT2, CRIT, AXIS, style

EDU = {1: (5, "the reference every experiment is measured against"), 2: (4, "Kv vs turns, with M03"),
       3: (4, "Kv vs turns, with M02"), 4: (4, "star vs delta on the same coils"), 5: (3, "pole count / frequency"),
       6: (3, "slot count / cogging"), 7: (3, "air gap vs saturation"), 8: (5, "eddy currents you can feel (it gets hot)"),
       9: (3, "inrunner retention + cooling"), 10: (4, "a different flux direction (axial)")}


def ease_score(s):
    """Lower = easier: total winding turns, core preparation, architecture-specific work."""
    turns = s["slots"] * s["turns"] / 100.0
    core = 0.0 if s["core_type"] == "bolt" else 2.0
    arch = {"outrunner": 0.0, "inrunner": 3.0, "axial": 3.0}[s["arch"]]
    return turns + core + arch + s["slots"] / 9.0


def _rank(v, higher):
    order = np.argsort(-np.asarray(v) if higher else np.asarray(v), kind="stable")
    r = np.empty(len(v), int)
    r[order] = np.arange(1, len(v) + 1)
    return r


def compare(summaries, root):
    S = sorted(summaries, key=lambda s: s["id"])
    D = {d.id: d for d in designs()}
    names = [f"{s['slug'][:3]} {s['title']}" for s in S]
    (root / "charts").mkdir(exist_ok=True)
    (root / "data").mkdir(exist_ok=True)
    rows = []
    for s in S:
        rows.append(dict(motor=s["slug"], changed=s["changed"], arch=s["arch"], slots_poles=f"{s['slots']}N{s['poles']}P",
                         turns=s["turns"], connection=s["connection"], core=s["core_type"], gap_mm=round(s["gap_mm"], 2),
                         Kv_rpm_per_V=round(s["Kv"], 1), Kt_mNm_per_A=round(s["Kt"] * 1e3, 2), R_line_ohm=round(s["R_line"], 3),
                         Km=round(s["Km"] * 1e3, 2), noload_rpm_11V=round(s["nl_rpm_111"]), I0_11V=round(s["I0_111"], 3),
                         loaded_rpm_11V_5mNm=round(s["ld_rpm_111"]), peak_eff_11V=round(s["eff_peak_111"], 3),
                         iron_loss_3000rpm_W=round(s["P_core_3000"], 2), I_cont_A=round(s["I_cont"], 2),
                         T_cont_500rpm_mNm=round(s["T_cont_500"] * 1e3, 1), rpm_limit=round(s["rpm_limit"]),
                         rpm_limit_reason=s["rpm_limit_reason"], cogging_periods=s["cogging_periods"],
                         winding_factor=round(s["winding_factor"], 3), wire_m=round(s["wire_m"], 1), mass_g=round(s["mass_g"]),
                         cost_cad=s["cost_cad"], ease_score=round(ease_score(s), 1), edu_score=EDU[s["id"]][0]))
    with open(root / "data" / "comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (root / "data" / "comparison.json").write_text(json.dumps(rows, indent=1))

    # ---------------- turns vs Kv (and resistance), two panels (no dual axis)
    fam = [s for s in S if s["id"] in (1, 2, 3)]
    fam.sort(key=lambda s: s["turns"])
    N = np.array([s["turns"] for s in fam]); kv = np.array([s["Kv"] for s in fam]); R = np.array([s["R_line"] for s in fam])
    Nn = np.linspace(10, 100, 100)
    base = [s for s in S if s["id"] == 1][0]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), dpi=140)
    axs[0].plot(Nn, base["Kv"] * base["turns"] / Nn, color=AXIS, lw=1.2, ls="--", label="Kv proportional to 1/N (through M01)")
    axs[0].plot(N, kv, "o", ms=9, color=SERIES[0], label="model (M02, M01, M03)")
    for s in fam:
        axs[0].annotate(s["slug"][:3], (s["turns"], s["Kv"]), xytext=(6, 4), textcoords="offset points", fontsize=8.5)
    axs[0].set_xlabel("turns per tooth"); axs[0].set_ylabel("Kv (rpm/V)")
    style(axs[0], "Winding turns vs velocity constant", "Same wire, same everything else (estimate)")
    axs[0].legend(frameon=False, fontsize=8)
    axs[1].plot(N, R, "o-", ms=8, color=SERIES[1], lw=1.5)
    for s in fam:
        axs[1].annotate(s["slug"][:3], (s["turns"], s["R_line"]), xytext=(6, -10), textcoords="offset points", fontsize=8.5)
    axs[1].set_xlabel("turns per tooth"); axs[1].set_ylabel("line resistance (ohm)")
    style(axs[1], "Turns vs line resistance", "Grows a bit faster than N: outer layers have longer turns")
    fig.tight_layout(); fig.savefig(root / "charts" / "turns_vs_kv.png", facecolor="white"); plt.close(fig)

    # ---------------- metric small multiples
    metrics = [("Kv (rpm/V)", [s["Kv"] for s in S]), ("Kt (mN m/A)", [s["Kt"] * 1e3 for s in S]),
               ("peak efficiency 11.1 V (%)", [s["eff_peak_111"] * 100 for s in S]),
               ("continuous torque at 500 rpm (mN m)", [s["T_cont_500"] * 1e3 for s in S]),
               ("iron loss at 3000 rpm (W)", [s["P_core_3000"] for s in S]), ("operating speed limit (rpm)", [s["rpm_limit"] for s in S]),
               ("mass (g)", [s["mass_g"] for s in S]), ("parts cost (CAD)", [s["cost_cad"] for s in S])]
    fig, axes = plt.subplots(2, 4, figsize=(18, 8.4), dpi=120, sharey=True)
    y = np.arange(len(S))[::-1]
    for ax, (lab, v) in zip(axes.ravel(), metrics):
        v = np.array(v)
        ax.barh(y, v, height=0.62, color=SERIES[0])
        for yi, vi in zip(y, v):
            ax.text(vi + v.max() * 0.015, yi, f"{vi:.0f}" if vi >= 20 else f"{vi:.2f}" if vi < 2 else f"{vi:.1f}", va="center", fontsize=7.4)
        ax.set_xlim(0, v.max() * 1.25)
        style(ax, lab)
        ax.grid(axis="y", visible=False)
    for ax in axes[:, 0]:
        ax.set_yticks(y); ax.set_yticklabels(names, fontsize=8)
    fig.suptitle("Ten motors under identical conditions (analytical estimates)", x=0.01, ha="left", fontsize=13, weight="bold", color=TEXT)
    fig.tight_layout(); fig.savefig(root / "charts" / "comparison_metrics.png", facecolor="white"); plt.close(fig)

    # ---------------- no-load / loaded rpm vs voltage, small multiples
    fig, axes = plt.subplots(2, 5, figsize=(18, 7.4), dpi=120, sharex=True)
    for ax, s in zip(axes.ravel(), S):
        d = D[s["id"]]
        for k, (T, lab) in enumerate(((0.0, "no load"), (T_REF, "5 mN m"))):
            rpm = np.array([d.operating_point(V, T)["rpm"] for V in V_SWEEP])
            ok = rpm <= s["rpm_limit"]
            ax.plot(V_SWEEP[ok], rpm[ok], color=SERIES[k], lw=2, label=lab)
            ax.plot(V_SWEEP[~ok], rpm[~ok], color=SERIES[k], lw=1, ls=":", alpha=0.6)
        ax.axhline(s["rpm_limit"], color=CRIT, lw=1, ls="--")
        style(ax, f"{s['slug'][:3]} ({s['Kv']:.0f} rpm/V)")
        ax.title.set_fontsize(9)
    for ax in axes[1]:
        ax.set_xlabel("supply (V)")
    for ax in axes[:, 0]:
        ax.set_ylabel("rpm")
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle("Applied voltage vs no-load and loaded speed (red dashed = operating limit; dotted = not allowed)", x=0.01,
                 ha="left", fontsize=12, weight="bold", color=TEXT)
    fig.tight_layout(); fig.savefig(root / "charts" / "voltage_vs_rpm_all.png", facecolor="white"); plt.close(fig)

    # ---------------- efficiency vs load, small multiples
    fig, axes = plt.subplots(2, 5, figsize=(18, 7.4), dpi=120, sharex=True, sharey=True)
    for ax, s in zip(axes.ravel(), S):
        d = D[s["id"]]
        T = np.linspace(0.5e-3, 0.1, 100)
        for k, V in enumerate((7.4, 11.1)):
            pts = [d.operating_point(V, t) for t in T]
            ok = np.array([(p["I"] <= I_SUPPLY) and p["rpm"] > 0 for p in pts])
            e = np.array([p["eff"] for p in pts]) * 100
            ax.plot(T[ok] * 1e3, e[ok], color=SERIES[k], lw=2, label=f"{V} V")
        style(ax, f"{s['slug'][:3]} peak {s['eff_peak_111'] * 100:.0f} %")
        ax.title.set_fontsize(9)
    for ax in axes[1]:
        ax.set_xlabel("load torque (mN m)")
    for ax in axes[:, 0]:
        ax.set_ylabel("efficiency (%)")
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle("Estimated efficiency vs operating load (to the 3 A supply limit)", x=0.01, ha="left", fontsize=12, weight="bold", color=TEXT)
    fig.tight_layout(); fig.savefig(root / "charts" / "efficiency_vs_load_all.png", facecolor="white"); plt.close(fig)

    # ---------------- solid vs laminated cores
    d1, d8 = D[1], D[8]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), dpi=140)
    rpm = np.linspace(0, 4000, 81)
    axs[0].plot(rpm, [d1.core_loss(r) for r in rpm], color=SERIES[0], lw=2, label="M01: 0.5 mm iron-wire cores")
    axs[0].plot(rpm, [d8.core_loss(r) for r in rpm], color=SERIES[1], lw=2, label="M08: solid M5 bolt cores")
    axs[0].plot(rpm, [d1.core_loss(r, "lamination") for r in rpm], color=SERIES[2], lw=1.2, label="0.35 mm Si-steel (reference)")
    axs[0].plot(rpm, (PLA_.t_limit_c - d1.T_amb) / np.array([d1.thermal_resistance(r) for r in rpm]), color=CRIT, ls="--", lw=1.2,
                label="heat the motor can shed at 50 C")
    axs[0].set_yscale("log"); axs[0].set_ylim(0.01, 100)
    axs[0].set_xlabel("speed (rpm)"); axs[0].set_ylabel("iron loss (W)")
    style(axs[0], "Iron loss: solid vs laminated cores", "Teeth + solid stator yoke (estimate)")
    axs[0].legend(frameon=False, fontsize=7.8, loc="lower right")
    t = np.linspace(0, 1200, 241)
    for k, (dd, lab) in enumerate(((d1, "M01 iron-wire"), (d8, "M08 solid bolts"))):
        axs[1].plot(t / 60, dd.temperature(t, 0.0, 1500.0), color=SERIES[k], lw=2, label=f"{lab}, no load current, 1500 rpm")
    axs[1].axhline(PLA_.t_limit_c, color=CRIT, ls="--", lw=1.2)
    axs[1].set_xlabel("time (min)"); axs[1].set_ylabel("winding temperature (C)")
    style(axs[1], "Spinning at 1500 rpm with no load", "Iron loss alone heats the solid-core motor past the PLA limit")
    axs[1].legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(root / "charts" / "solid_vs_laminated_cores.png", facecolor="white"); plt.close(fig)

    # ---------------- suitability ranking heat-map
    crit = [("Low-speed torque\n(cont. torque at 500 rpm)", [s["T_cont_500"] for s in S], True, lambda v: f"{v * 1e3:.0f} mN m"),
            ("High efficiency\n(peak at 11.1 V)", [s["eff_peak_111"] for s in S], True, lambda v: f"{v * 100:.0f} %"),
            ("Ease of manufacture\n(score, lower = easier)", [ease_score(s) for s in S], False, lambda v: f"{v:.1f}"),
            ("Educational value\n(1-5)", [EDU[s["id"]][0] + 0.01 * (10 - s["id"]) for s in S], True, lambda v: f"{int(v)}/5")]
    M = np.array([_rank(v, hb) for _, v, hb, _ in crit]).T
    cmap = LinearSegmentedColormap.from_list("blue", ["#0d3d7a", "#257de0", "#a9cbf2", "#eef4fc"])
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=140)
    ax.imshow(M, cmap=cmap, vmin=1, vmax=10, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = crit[j][1][i]
            ax.text(j, i, f"#{M[i, j]}\n{crit[j][3](v)}", ha="center", va="center", fontsize=8, color="white" if M[i, j] <= 4 else TEXT)
    ax.set_xticks(range(len(crit))); ax.set_xticklabels([c[0] for c in crit], fontsize=8.5); ax.xaxis.tick_top()
    ax.set_yticks(range(len(S))); ax.set_yticklabels(names, fontsize=8.5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-0.5, len(crit)), minor=True); ax.set_yticks(np.arange(-0.5, len(S)), minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0)
    fig.text(0.01, 0.985, "Which motor suits which purpose? (rank 1 = best; estimates)", fontsize=12, weight="bold", color=TEXT, va="top")
    fig.subplots_adjust(left=0.27, right=0.99, top=0.84, bottom=0.02)
    fig.savefig(root / "charts" / "suitability_ranking.png", facecolor="white"); plt.close(fig)
    best = {c[0].split("\n")[0]: names[int(np.argmin(M[:, j]))] for j, c in enumerate(crit)}
    (root / "data" / "suitability.json").write_text(json.dumps(best, indent=1))

    # ---------------- markdown table
    md = ["| Motor | Changed | Kv (rpm/V) | Kt (mN m/A) | R (ohm) | No-load rpm @11.1 V | Peak eff. | Cont. torque @500 rpm | Iron loss @3000 rpm | Speed limit | Cost |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in S:
        md.append(f"| [{s['slug'][:3]} {s['title']}]({s['slug']}/README.md) | {s['changed']} | {s['Kv']:.0f} | {s['Kt'] * 1e3:.1f} | "
                  f"{s['R_line']:.2f} | {s['nl_rpm_111']:.0f} | {s['eff_peak_111'] * 100:.0f} % | {s['T_cont_500'] * 1e3:.0f} mN m | "
                  f"{s['P_core_3000']:.1f} W | {s['rpm_limit']:.0f} rpm | ${s['cost_cad']:.2f} |")
    (root / "data" / "comparison.md").write_text("\n".join(md) + "\n")
    return rows, best
