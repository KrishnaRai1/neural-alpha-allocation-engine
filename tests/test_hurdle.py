import numpy as np
from optimization.hurdle import hurdle, conviction, gate_forecast


def test_hurdle_adds_cost_and_uncertainty():
    q = np.array([.2, .4])
    assert np.allclose(hurdle(q, 0.5, 10), 12 * .001 + .5 * q)


def test_conviction_scales_with_active_forecast():
    q = np.full(3, .2)
    cr = conviction(np.array([.3, 0., -.3]), q)
    assert cr[0] > cr[1] and np.isclose(cr[0], cr[2])


def test_gate_removes_weak_tilts_only():
    q = np.full(3, .2)
    mu, keep = gate_forecast(np.array([.30, .01, -.28]), q)
    assert keep.tolist() == [True, False, True] and np.isclose(mu[1], np.mean([.30, .01, -.28]))
