"""Physics checks on the analytical motor model."""
import math

import pytest

from motorlib.design import MotorDesign, winding_layout
from motorlib.catalog import designs, BASE


@pytest.mark.parametrize("Q,P,kw", [(9, 12, 0.866), (12, 14, 0.933), (12, 10, 0.933), (9, 8, 0.945), (12, 16, 0.866), (9, 6, 0.866)])
def test_winding_factors_match_textbook(Q, P, kw):
    lay, k = winding_layout(Q, P)
    assert k == pytest.approx(kw, abs=1e-3)
    assert sum(1 for t in lay if t[1] == "A") == Q // 3


def test_kv_inverse_with_turns():
    a = MotorDesign(**dict(BASE, turns=20))
    b = MotorDesign(**dict(BASE, turns=40))
    c = MotorDesign(**dict(BASE, turns=80))
    assert a.Kv() / b.Kv() == pytest.approx(2.0, rel=1e-9)
    assert b.Kv() / c.Kv() == pytest.approx(2.0, rel=1e-9)


def test_delta_is_root3_star():
    s = MotorDesign(**dict(BASE, connection="star"))
    d = MotorDesign(**dict(BASE, connection="delta"))
    assert d.Kv() / s.Kv() == pytest.approx(math.sqrt(3), rel=1e-9)
    assert (d.R_line() - 0.05) / (s.R_line() - 0.05) == pytest.approx(1 / 3, rel=1e-9)


def test_torque_constant_identity():
    d = MotorDesign(**BASE)
    assert d.Kt() == pytest.approx(60 / (2 * math.pi * d.Kv()), rel=1e-9)


def test_energy_balance():
    d = MotorDesign(**BASE)
    op = d.operating_point(11.1, 0.02)
    w = op["rpm"] * 2 * math.pi / 60
    losses = op["P_cu"] + op["P_core"] + d.friction_torque(op["rpm"]) * w + d.esc_drop * op["I"]
    assert op["P_in"] == pytest.approx(op["P_out"] + losses, rel=0.02)


def test_solid_core_loses_more_than_wire():
    d = MotorDesign(**BASE)
    assert d.core_loss(2000, "bolt") > 5 * d.core_loss(2000, "wire")


def test_saturation_knee_is_monotonic():
    g1 = MotorDesign(**dict(BASE, gap=1e-3)).tooth_flux_peak()[0]
    g2 = MotorDesign(**dict(BASE, gap=2e-3)).tooth_flux_peak()[0]
    assert g2 < g1


def test_all_designs_fit_and_are_balanced():
    for d in designs():
        winding_layout(d.slots, d.poles)
        assert d.coil_fits()[0] > 0, d.slug
