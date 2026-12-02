"""A motor = its analytical design + its placed CAD parts + the rotor pose."""
from __future__ import annotations

import numpy as np

from .cad import build_parts
from .design import MotorDesign
from .geometry import T_rot, apply
from .parts import PLA_, PRICES


class MotorModel:
    def __init__(self, d: MotorDesign):
        self.d = d
        self.id = d.id
        self.slug = d.slug
        self.title = d.title
        self.parts = build_parts(d)
        self._assign_ids()
        self.groups = ["stator", "rotor"]

    def _assign_ids(self):
        prefix = {"pla": "P", "steel": "S", "copper": "W", "magnet": "M", "bearing": "B", "hardware": "H"}
        buckets = {}
        for p in self.parts:
            key = (p.kind, p.spec)
            buckets.setdefault(key, []).append(p)
        counters = {}
        order = sorted(buckets.items(), key=lambda kv: (list(prefix).index(kv[0][0]), kv[1][0].step, kv[1][0].desc))
        for (kind, _), plist in order:
            counters[kind] = counters.get(kind, 0) + 1
            for p in plist:
                p.pid = f"{prefix[kind]}{counters[kind]:02d}"

    def pose(self, group, s):
        """s in [0, 1] spins the rotor through two pole pitches (one electrical cycle x 2)."""
        if group == "rotor":
            return T_rot("z", 720.0 / self.d.poles * s)
        return np.eye(4)

    def parts_at(self, s):
        return [(p, self.pose(p.group, s)) for p in self.parts]

    def part_mass(self, p):
        from .parts import MAGNET, STEEL, WIRE
        V = abs(p.local_mesh.volume) / 1e9          # m^3
        if p.kind == "pla":
            m = p.local_mesh
            shell = min(abs(m.volume), m.area * 1.0)
            infill = p.print_settings.get("infill_pct", 25) / 100
            return (shell + infill * (abs(m.volume) - shell)) * PLA_.density / 1e6
        dens = {"steel": STEEL.density, "copper": WIRE.density_cu * 0.75, "magnet": MAGNET.density,
                "bearing": 7850 * 0.55, "hardware": 1800}[p.kind]
        return V * dens * 1000

    def mass_summary(self):
        out = {}
        for p in self.parts:
            out[p.kind] = out.get(p.kind, 0.0) + self.part_mass(p)
        out["total"] = sum(out.values())
        return out
