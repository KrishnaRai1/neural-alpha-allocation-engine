"""Luck Detector: archive reproduction, causality and accounting checks."""
import numpy as np
import pandas as pd
import pytest
from research import luck_engine as L


@pytest.fixture(scope='module')
def archive():
    return L.Archive()


@pytest.mark.parametrize('name,options', [
    ('Robust allocation', {}), ('No uncertainty', {'confidence': 0}),
    ('Risk-only control', {'mode': 'control'}), ('Conviction-gated', {'mode': 'gated'})])
def test_start_one_reproduces_published_ledger(archive, name, options):
    ledger = pd.read_csv(L.RESULTS / 'robust_ledger.csv')
    published = ledger[ledger.strategy == name].net.to_numpy()
    net, _ = L.replay(archive, 0, **options)
    assert np.allclose(net, published, atol=1e-6)


def test_equal_split_reproduces_published_ledger(archive):
    ledger = pd.read_csv(L.RESULTS / 'ledger.csv')
    published = ledger[ledger.strategy == 'Equal weight'].net.to_numpy()
    assert np.allclose(L.replay(archive, 0, mode='equal')[0], published, atol=1e-6)


@pytest.mark.parametrize('horizon', [1, 21])
def test_decision_inputs_ignore_unknown_outcomes(archive, horizon):
    j = 900
    forecast = archive.forecast * horizon
    tampered = archive.actual.copy()
    tampered[j - 1:] += .5   # only sessions through j-2 are known
    cov = archive.covariance(j)
    for a in (archive.actual, tampered):
        out = L.trust_at(forecast, L.forward_sum(a, 21), j, horizon), L.uncertainty(a, forecast, j, horizon, cov)
        if a is archive.actual:
            first = out
    assert first[0] == out[0] and np.array_equal(first[1], out[1])


@pytest.mark.parametrize('horizon', [1, 21])
def test_training_labels_mature_before_first_test_decision(horizon):
    years = np.repeat(np.arange(2010, 2016), 252)
    train, test = L.training_rows(years, 2015, horizon)
    assert train[-1] + horizon - 1 == test[0] - 2


def test_trust_is_bounded_and_reads_known_cases():
    rng = np.random.default_rng(0)
    actual = rng.normal(0, .01, (800, 11))
    future = L.forward_sum(actual, 21)
    perfect = np.vstack([future, np.zeros((20, 11))])
    assert L.trust_at(perfect, future, 700, 21) == pytest.approx(1)
    assert L.trust_at(-perfect, future, 700, 21) == 0
    assert L.trust_at(perfect * .1, future, 700, 21) == 1   # never amplifies
    assert L.trust_at(perfect, future, 200, 21) == 0        # too little history


def test_blend_matches_average_wealth():
    net = np.random.default_rng(1).normal(0, .01, (21, 300))
    assert np.prod(1 + L.blend(net)) == pytest.approx(np.cumprod(1 + net, axis=1)[:, -1].mean())


def test_verdict_and_offset_bounds(archive):
    assert [L.verdict(*x) for x in [(.1, .2), (-.1, .1), (-.2, -.1)]] == ['Skill', 'Not proven', 'Harmful']
    with pytest.raises(ValueError):
        L.replay(archive, 21)


def test_growth_inputs_ignore_unknown_returns(archive):
    from types import SimpleNamespace
    from research import growth as G
    t = archive.position[900]
    future = archive.returns.copy()
    future[t - 1:] += .5
    other = SimpleNamespace(returns=future, position=archive.position)
    a, b = (G.signals(x, archive.forecast) for x in (archive, other))
    assert np.allclose(a['momentum'][t], b['momentum'][t])
    for k in a:
        first, second = (G.lesson(G.daily_slopes(s[k], x.returns), t) for s, x in ((a, archive), (b, other)))
        assert np.allclose(first, second)


def test_growth_allocator_limits_and_direction(archive):
    from optimization.growth_allocator import allocate_growth
    even = np.full(11, .998 / 11)
    assert np.allclose(allocate_growth(np.zeros(11), even, archive.assets), even, atol=1e-5)
    mu = np.zeros(11)
    mu[0], mu[5] = .5, -.5
    w = allocate_growth(mu, even, archive.assets)
    assert w.sum() == pytest.approx(.998) and w.max() <= .2 + 1e-9
    assert w[0] > even[0] and w[5] < even[5]


def test_guarded_views_ignore_unknown_returns(archive):
    from types import SimpleNamespace
    from research import growth as G
    changed = archive.actual.copy()
    changed[899:] += .5
    other = SimpleNamespace(actual=changed)
    forecast = archive.forecast * 21
    assert np.allclose(G.guarded_views(archive, forecast)[:901], G.guarded_views(other, forecast)[:901])
