"""Convex reference-relative allocation with explicit uncertainty and trading costs.

The uncertainty penalty is a box-set robust counterpart, not a calibrated
confidence guarantee. All inputs are annualized except proportional trade cost.
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import minimize

SECTORS = {'AAPL':'Technology','MSFT':'Technology','IBM':'Technology',
 'AMZN':'Consumer discretionary','GOOGL':'Communication','JPM':'Financials',
 'JNJ':'Healthcare','PG':'Consumer staples','WMT':'Consumer staples',
 'XOM':'Energy','CVX':'Energy'}

def allocate(mu, covariance, uncertainty, previous, assets, *, confidence=0.5,
             fee_bps=10, volatility=0.12, asset_cap=0.20, sector_cap=0.40,
             risk_aversion=3.0, tracking=0.5):
    mu, cov, q, old = map(np.asarray, (mu, covariance, uncertainty, previous))
    n=len(assets)
    if mu.shape!=(n,) or cov.shape!=(n,n) or q.shape!=(n,) or old.shape!=(n,):
        raise ValueError('Inconsistent portfolio dimensions')
    if not all(np.isfinite(a).all() for a in (mu,cov,q,old)):
        raise ValueError('Nonfinite portfolio input')
    if min(volatility,asset_cap,sector_cap,tracking)<=0 or confidence<0 or fee_bps<0:
        raise ValueError('Invalid mandate')
    if np.min(q)<0 or np.min(old)<0 or np.linalg.eigvalsh(cov).min() < -1e-9:
        raise ValueError('Invalid uncertainty, holdings or covariance')
    inverse=1/np.sqrt(np.maximum(np.diag(cov),1e-10))
    prior=.9*inverse/inverse.sum()
    sectors=sorted({SECTORS[a] for a in assets})
    groups=np.array([[float(SECTORS[a]==s) for a in assets] for s in sectors])
    cost=fee_bps/10000*12
    def components(w):
        return np.array([risk_aversion/2*w@cov@w,tracking/2*np.sum((w-prior)**2),
            -mu@(w-prior),confidence*q@np.abs(w-prior),cost*np.abs(w-old).sum()])
    def objective(x):
        w,u,v=np.split(x,3)
        return risk_aversion/2*w@cov@w+tracking/2*np.sum((w-prior)**2)-mu@(w-prior)+confidence*q@u+cost*v.sum()
    def gradient(x):
        w=x[:n]
        return np.r_[risk_aversion*cov@w+tracking*(w-prior)-mu,confidence*q,np.full(n,cost)]
    def constraints(x):
        w,u,v=np.split(x,3)
        return np.r_[.98-w.sum(),sector_cap-groups@w,volatility**2-w@cov@w,
                     u-w+prior,u+w-prior,v-w+old,v+w-old]
    def jacobian(x):
        w=x[:n]; z=np.zeros((1,n)); eye=np.eye(n)
        return np.vstack([np.c_[-np.ones((1,n)),z,z],np.c_[-groups,np.zeros((len(groups),2*n))],
            np.c_[-2*(cov@w)[None,:],z,z],np.c_[-eye,eye,np.zeros((n,n))],
            np.c_[eye,eye,np.zeros((n,n))],np.c_[-eye,np.zeros((n,n)),eye],np.c_[eye,np.zeros((n,n)),eye]])
    anchor=np.minimum(old,asset_cap)
    for g in groups:
        if g@anchor>sector_cap: anchor[g>0]*=sector_cap/(g@anchor)
    anchor*=min(1,.98/max(anchor.sum(),1e-10),volatility/max(np.sqrt(anchor@cov@anchor),1e-10))
    x0=np.r_[anchor,np.abs(anchor-prior),np.abs(anchor-old)]
    sol=minimize(objective,x0,jac=gradient,method='SLSQP',bounds=[(0,asset_cap)]*n+[(0,None)]*(2*n),
        constraints={'type':'ineq','fun':constraints,'jac':jacobian},options={'ftol':1e-10,'maxiter':250})
    if not sol.success or constraints(sol.x).min() < -1e-7:
        raise RuntimeError(f'Allocation failed: {sol.message}')
    w=np.maximum(sol.x[:n],0); terms=components(w)
    return dict(weights=w,prior=prior,objective=float(terms.sum()),objective_terms=terms,
        feasible_anchor=anchor,improvement=float(components(anchor).sum()-terms.sum()),
        volatility=float(np.sqrt(w@cov@w)),turnover=float(np.abs(w-old).sum()),
        cash=float(1-w.sum()),sector_exposure=dict(zip(sectors,(groups@w).tolist())),
        constraint_slack=float(constraints(sol.x).min()),iterations=int(sol.nit),
        uncertainty_penalty=float(terms[3]),expected_active_return=float(mu@(w-prior)))
