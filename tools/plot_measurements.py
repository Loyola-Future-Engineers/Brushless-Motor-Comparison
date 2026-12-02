#!/usr/bin/env python3
"""Plot a logger CSV (motor_logger firmware) against a motor's predictions.

    python tools/plot_measurements.py M01-baseline-outrunner run.csv
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from motorlib.build import load  # noqa: E402
from motorlib.style import SERIES, style  # noqa: E402


def read(path):
    rows = [r for r in csv.reader(open(path)) if r and not r[0].startswith("#") and r[0] != "t_ms"]
    cols = ["t_ms", "throttle_us", "rpm", "V", "I_A", "P_in_W", "torque_mNm", "P_out_W", "eff", "T_wind_C", "T_amb_C", "flags"]
    data = {c: np.array([float(r[i]) if r[i] not in ("nan", "") else np.nan for r in rows]) for i, c in enumerate(cols)}
    return data


def main(slug, path):
    d = load(slug)
    m = read(path)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2), dpi=130)
    ok = np.isfinite(m["torque_mNm"]) & (m["rpm"] > 50)
    axs[0].plot(m["torque_mNm"][ok], m["rpm"][ok], ".", color=SERIES[1], label="measured")
    V = np.nanmedian(m["V"][ok]) if ok.any() else 11.1
    T = np.linspace(0, max(np.nanmax(m["torque_mNm"][ok]) if ok.any() else 40, 5) * 1e-3, 60)
    axs[0].plot(T * 1e3, [d.operating_point(V, t)["rpm"] for t in T], color=SERIES[0], label=f"model at {V:.1f} V")
    style(axs[0], "torque vs speed"); axs[0].set_xlabel("mN m"); axs[0].set_ylabel("rpm"); axs[0].legend(frameon=False)
    axs[1].plot(m["torque_mNm"][ok], m["I_A"][ok], ".", color=SERIES[1], label="measured")
    axs[1].plot(T * 1e3, [d.operating_point(V, t)["I"] for t in T], color=SERIES[0], label="model")
    style(axs[1], "current vs torque"); axs[1].set_xlabel("mN m"); axs[1].set_ylabel("A"); axs[1].legend(frameon=False)
    axs[2].plot(m["t_ms"] / 60000, m["T_wind_C"], color=SERIES[1], label="winding (measured)")
    style(axs[2], "winding temperature"); axs[2].set_xlabel("min"); axs[2].set_ylabel("C"); axs[2].axhline(50, color="#d03238", ls="--")
    fig.suptitle(f"{slug}: measured ({Path(path).name}) vs predicted", x=0.01, ha="left")
    fig.tight_layout()
    out = Path(path).with_suffix(".png")
    fig.savefig(out, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
