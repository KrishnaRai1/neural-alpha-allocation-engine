import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import torch
from research.engine import capped_weights,metrics,SequenceNet,make_sequences

def test_cap_and_budget():
    w=capped_weights([100,1,1,1,1,1,1,1]); assert np.isclose(w.sum(),1); assert max(w)<=.20000001; assert min(w)>=0

def test_drawdown_includes_starting_capital():
    assert np.isclose(metrics([-.1,.05])['max_drawdown'],-.1)

def test_transformer_uses_sequence():
    torch.manual_seed(1); m=SequenceNet(8,'Transformer').eval(); x=torch.randn(2,20,8)
    assert m(x).shape==(2,8)
    z=x.clone(); z[:,0]+=3
    assert not torch.allclose(m(x),m(z))

def test_training_precedes_test():
    d=pd.read_csv('results/lineage.csv'); assert (pd.to_datetime(d.train_end)<pd.to_datetime(d.test_start)).all()

def test_ledger_accounting():
    d=pd.read_csv('results/ledger.csv'); assert np.allclose(d.net,d.gross-d.cost); assert (d.turnover>=0).all(); assert d.net.notna().all(); assert d.cash.min()>-1e-8

def test_cash_and_holdings_reconcile():
    w=pd.read_csv('results/weights.csv'); d=pd.read_csv('results/ledger.csv'); d=d[d.strategy=='Uncertainty gate']
    assert np.allclose(w.drop(columns=['date','cash']).sum(axis=1)+w.cash+d.cost.to_numpy(),1)

def test_no_future_data_changes_past_features():
    a=np.random.default_rng(1).normal(size=(100,8)); b=a.copy(); b[70:]=10
    x,y=make_sequences(a); z,_=make_sequences(b)
    assert np.array_equal(x[:50],z[:50]); assert np.array_equal(x[49],a[49:69]); assert np.array_equal(y[49],a[70])


def test_annual_fit_respects_signal_cutoff():
    prices=pd.read_csv('results/prices.csv',index_col=0,parse_dates=True)
    dates=prices.index
    for row in pd.read_csv('results/lineage.csv').itertuples():
        target=dates.get_loc(pd.Timestamp(row.test_start))
        assert pd.Timestamp(row.train_end)<=dates[target-2]


def test_invalid_caps_rejected():
    import pytest
    with pytest.raises(ValueError): capped_weights([1,2],cap=.2)
    with pytest.raises(ValueError): capped_weights([1,float('nan')],cap=.5)
