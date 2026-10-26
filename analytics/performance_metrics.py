"""Portfolio metrics with an explicit initial-capital observation."""
import numpy as np

def portfolio_metrics(returns):
    r=np.asarray(returns,dtype=float)
    if not len(r) or not np.isfinite(r).all() or (r<=-1).any():
        raise ValueError('Returns must be finite, nonempty and above -100%')
    nav=np.r_[1.,np.cumprod(1+r)];vol=r.std(ddof=1)*np.sqrt(252) if len(r)>1 else 0.
    return dict(cagr=float(nav[-1]**(252/len(r))-1),volatility=float(vol),sharpe=float(r.mean()*252/vol) if vol else 0.,max_drawdown=float((nav/np.maximum.accumulate(nav)-1).min()),total_return=float(nav[-1]-1))
def sharpe_ratio(returns):return portfolio_metrics(returns)['sharpe']
def volatility(returns):return portfolio_metrics(returns)['volatility']
def cumulative_returns(returns):return np.cumprod(1+np.asarray(returns))
