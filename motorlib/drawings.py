"""2-D technical drawings generated from the 3-D model:

* general arrangement (elevation closed + open overlay, plan, end section,
  dimensions, part callouts, title block)
* printed-part sheet (two orthographic silhouettes per PLA part + extents)
* 1:1 girder templates (tiled US-Letter PDF) to glue the trusses on
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from scipy.spatial import ConvexHull

from .geometry import apply
from .style import TEXT, TEXT2

DIM = "#333333"


def _proj(ax, design, s, axes, depth_axis, depth_sign=1, alpha=1.0, outline_only=False, ls="-", parts=None,
          lw=0.35, fixture=True):
    items = []
    for p, T in design.parts_at(s):
        if parts is not None and p not in parts:
            continue
        if p.kind == "fixture" and not fixture:
            continue
        m = p.mesh_at(T)
        items.append((depth_sign * m.center_mass[depth_axis], p, m))
    items.sort(key=lambda t: t[0])
    for _, p, m in items:
        V = m.vertices[:, axes]
        col = (0.88, 0.88, 0.86) if p.kind == "fixture" else p.rgb
        if not outline_only:
            tris = V[m.faces]
            for t in tris[:: max(1, len(tris) // 400)] if len(tris) > 2000 else tris:
                ax.fill(t[:, 0], t[:, 1], color=col, lw=0.15, ec=col, alpha=alpha)
        try:
            h = ConvexHull(V)
            hv = V[h.vertices]
            ax.plot(np.r_[hv[:, 0], hv[0, 0]], np.r_[hv[:, 1], hv[0, 1]], color="#2b2b2b" if not outline_only else "#888888",
                    lw=lw, ls=ls, alpha=0.9)
        except Exception:
            pass


def dim_h(ax, x0, x1, y, text, off=0, fs=7):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + off, text, ha="center", va="bottom", fontsize=fs, color=DIM,
            bbox=dict(fc="white", ec="none", pad=0.3))


def dim_v(ax, x, y0, y1, text, fs=7):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(x, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, color=DIM, rotation=90,
            bbox=dict(fc="white", ec="none", pad=0.3))


def general_arrangement(model, path):
    """Side elevation, view along the axis, axial half-section, key dimensions, parts key."""
    d = model.d
    fig = plt.figure(figsize=(16.5, 11.0), dpi=110)
    gs = fig.add_gridspec(2, 3, width_ratios=[1.5, 1.5, 1.2], height_ratios=[1, 1], wspace=0.08, hspace=0.14,
                          left=0.03, right=0.98, top=0.92, bottom=0.10)
    axE = fig.add_subplot(gs[0, 0]); axT = fig.add_subplot(gs[0, 1]); axS = fig.add_subplot(gs[1, :2]); axK = fig.add_subplot(gs[:, 2])
    _proj(axE, model, 0.0, [0, 2], 1, -1)
    axE.set_aspect("equal"); axE.axis("off"); axE.set_title("SIDE ELEVATION", loc="left", fontsize=9, color=TEXT)
    _proj(axT, model, 0.0, [0, 1], 2, 1)
    axT.set_aspect("equal"); axT.axis("off"); axT.set_title("VIEW ALONG THE AXIS (from above)", loc="left", fontsize=9, color=TEXT)
    V = np.vstack([p.mesh.vertices for p in model.parts])
    lo, hi = V.min(0), V.max(0)
    dim_h(axE, lo[0], hi[0], hi[2] + 6, f"overall {hi[0] - lo[0]:.0f}")
    dim_v(axE, hi[0] + 8, lo[2], hi[2], f"height {hi[2] - lo[2]:.0f}")
    # half section through the axis
    origin = np.array([0, 0, 0.0])
    for p in model.parts:
        m = p.mesh
        b = m.bounds
        if not (b[0][1] <= 0 <= b[1][1]):
            continue
        sec = m.section(plane_origin=origin, plane_normal=[0, 1, 0])
        if sec is None:
            continue
        for q in sec.discrete:
            axS.fill(q[:, 0], q[:, 2], color=p.rgb, lw=0.4, ec="#222222")
    axS.set_aspect("equal")
    axS.set_title("SECTION A-A THROUGH THE AXIS (y = 0)", loc="left", fontsize=9, color=TEXT)
    rf = d.r_face * 1e3
    if d.arch != "axial":
        dim_h(axS, 0, rf, lo[2] - 6, f"tooth face R{rf:.1f}")
        dim_h(axS, 0, d.r_mag * 1e3, lo[2] - 14, f"magnet face R{d.r_mag * 1e3:.1f}  (gap {d.gap * 1e3:.2f})")
    else:
        dim_h(axS, 0, rf, lo[2] - 6, f"core pitch circle R{rf:.1f}  (2 gaps of {d.gap * 1e3:.1f})")
    axS.axis("off")
    # key
    axK.axis("off")
    seen = {}
    for p in model.parts:
        seen.setdefault(p.pid, (p, 0))
        seen[p.pid] = (seen[p.pid][0], seen[p.pid][1] + 1)
    rows_p = [f"{pid}  x{n:<2d} {p.desc[:44]}" for pid, (p, n) in seen.items() if p.kind == "pla"]
    rows_m = [f"{pid}  x{n:<2d} {p.desc[:44]}" for pid, (p, n) in seen.items() if p.kind != "pla"]
    axK.text(0, 1.0, "PRINTED (PLA)", fontsize=8.5, weight="bold", color=TEXT, va="top")
    axK.text(0, 0.97, "\n".join(rows_p), fontsize=7, color=TEXT, va="top", family="monospace")
    y2 = 0.95 - 0.022 * (len(rows_p) + 2)
    axK.text(0, y2, "METAL / MAGNETS / BOUGHT (not printable)", fontsize=8.5, weight="bold", color=TEXT, va="top")
    axK.text(0, y2 - 0.03, "\n".join(rows_m), fontsize=7, color=TEXT, va="top", family="monospace")
    fig.text(0.03, 0.955, f"{d.slug.split('-')[0]}  {d.title.upper()}  -  GENERAL ARRANGEMENT", fontsize=14, weight="bold", color=TEXT)
    fig.text(0.03, 0.04, "Units: mm. Generated from cad/source/design.py. Colours: blue = PLA, grey = steel, copper = windings, "
             "red / blue blocks = magnet N / S faces, light grey = bearings.", fontsize=8, color=TEXT2)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def pla_sheet(design, path):
    uniq = []
    for p in design.parts:
        if p.kind == "pla" and p.pid not in [q.pid for q in uniq]:
            uniq.append(p)
    if not uniq:
        return False
    n = len(uniq)
    cols = 4
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols * 2, figsize=(16, 2.6 * rows + 0.8), dpi=110)
    axes = np.atleast_2d(axes)
    for k in range(rows * cols):
        a1, a2 = axes[k // cols, 2 * (k % cols)], axes[k // cols, 2 * (k % cols) + 1]
        a1.axis("off"); a2.axis("off")
        if k >= n:
            continue
        p = uniq[k]
        m = p.local_mesh
        for ax, ix, iy, lab in ((a1, 0, 2, "front (X-Z)"), (a2, 0, 1, "top (X-Y)")):
            V = m.vertices[:, [ix, iy]]
            for t in V[m.faces]:
                ax.fill(t[:, 0], t[:, 1], color=p.rgb, lw=0.1, ec=p.rgb)
            ax.set_aspect("equal")
            lo, hi = V.min(0), V.max(0)
            ax.set_xlim(lo[0] - 6, hi[0] + 6); ax.set_ylim(lo[1] - 9, hi[1] + 6)
            ax.text(lo[0], lo[1] - 7, f"{hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f}", fontsize=6.5, color=TEXT2)
            ax.set_title(f"{p.pid} {lab}" if ax is a1 else lab, fontsize=7.5, color=TEXT, loc="left")
        ext = np.sort(m.extents)[::-1]
        a1.text(0.0, -0.18, f"{p.desc}; bbox {ext[0]:.0f}x{ext[1]:.0f}x{ext[2]:.0f} mm", transform=a1.transAxes,
                fontsize=6.5, color=TEXT2)
    fig.suptitle(f"{design.slug[:3]} {design.title}: printed parts (PLA), dimensions in mm", x=0.01, ha="left",
                 fontsize=12, weight="bold", color=TEXT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return True


