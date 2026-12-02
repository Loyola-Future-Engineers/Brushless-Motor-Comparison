"""Every motor folder has its deliverables, no interference, watertight meshes, printable parts <= 245 mm."""
import csv
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from motorlib.catalog import SPECS

ROOT = Path(__file__).resolve().parents[1]
SLUGS = [s["slug"] for s in SPECS]


@pytest.mark.parametrize("slug", SLUGS)
def test_outputs(slug):
    b = ROOT / slug
    for f in ["README.md", "bom/bom.csv", "bom/bom.md", "cad/assemblies/assembled.stl", "cad/assemblies/stator_assembly.stl",
              "cad/assemblies/rotor_assembly.stl", "cad/exploded/exploded.stl", "cad/step/assembly_closed.step",
              "cad/viewer.html", "drawings/general_arrangement.png", "drawings/printed_parts.png", "renders/section.png",
              "animations/spin.gif", "charts/voltage_vs_rpm.png", "charts/torque_vs_rpm.png", "charts/current_vs_torque.png",
              "charts/efficiency_vs_load.png", "charts/temperature_vs_time.png", "charts/iron_loss_vs_speed.png"]:
        assert (b / f).exists(), f
    v = json.loads((b / "data" / "validation.json").read_text())
    assert all(len(x) == 0 for x in v["interference"].values())
    for m in v["meshes"]:
        assert m["watertight"], m
        if m["kind"] == "pla":
            assert m["fits_printer"], m
    with open(b / "bom" / "bom.csv") as f:
        header = next(csv.reader(f))
    for col in ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty", "Unit cost (CAD)",
                "Total cost (CAD)", "Supplier", "Product link", "Manufacturing / purchasing notes"]:
        assert col in header


def test_limits_respected_in_data():
    for slug in SLUGS:
        s = json.loads((ROOT / slug / "data" / "summary.json").read_text())
        assert s["rpm_limit"] <= 6000
        assert s["I_cont"] >= 0


CLI = shutil.which("arduino-cli") or str(Path.home() / ".local/bin/arduino-cli")


@pytest.mark.skipif(not Path(CLI).exists(), reason="arduino-cli not installed")
def test_firmware_compiles():
    r = subprocess.run([CLI, "compile", "-b", "arduino:avr:uno", "--warnings", "all", str(ROOT / "firmware" / "motor_logger")],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    own = [l for l in (r.stdout + r.stderr).splitlines() if "warning:" in l and "motor_logger" in l and "libraries" not in l]
    assert not own, own
