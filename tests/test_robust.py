import numpy as np
import pandas as pd
import pytest
from optimization.robust_allocator import allocate,SECTORS
ASSETS=list(SECTORS)

def test_optimizer_satisfies_mandate_and_improves_feasible_anchor():
    n=len(ASSETS);cov=np.eye(n)*.08;old=np.ones(n)/n
    out=allocate(np.linspace(-.1,.2,n),cov,np.ones(n)*.15,old,ASSETS)
    w=out['weights']
    assert min(w)>=0 and max(w)<=.2+1e-7 and w.sum()<=.98+1e-7
    assert np.sqrt(w@cov@w)<=.12+1e-7
    assert max(out['sector_exposure'].values())<=.4+1e-7
    assert out['improvement']>=-1e-7

def test_stronger_uncertainty_reduces_deviation_in_controlled_case():
    n=len(ASSETS);args=(np.linspace(-.2,.2,n),np.eye(n)*.04,np.ones(n)*.3,np.zeros(n),ASSETS)
    lo=allocate(*args,confidence=0);hi=allocate(*args,confidence=2)
    assert abs(hi['weights']-hi['prior']).sum()<abs(lo['weights']-lo['prior']).sum()

def test_replayed_holdings_self_finance_and_constraints():
    w=pd.read_csv('results/robust_weights.csv');l=pd.read_csv('results/robust_ledger.csv');d=pd.read_csv('results/robust_decisions.csv')
    assert np.allclose(w[ASSETS].sum(axis=1)+l.cash+l.cost,1,atol=1e-7)
    assert np.allclose(l.net,l.gross-l.cost)
    assert (d.volatility<=.1200001).all()
    for name,g in w.groupby('strategy',sort=False):
        z=g.iloc[::21][ASSETS]
        assert z.max().max()<=.2000001
        for sector in set(SECTORS.values()):
            assert (z[[a for a in ASSETS if SECTORS[a]==sector]].sum(axis=1)<=.4000001).all()

def test_invalid_covariance_rejected():
    n=len(ASSETS)
    with pytest.raises(ValueError):allocate(np.zeros(n),-np.eye(n),np.ones(n),np.zeros(n),ASSETS)
