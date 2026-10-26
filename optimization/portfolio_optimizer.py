"""Validated long-only portfolio normalization for legacy callers."""
import numpy as np

def portfolio_weights(predictions):
    x=np.asarray(predictions,dtype=float)
    if x.ndim!=1 or not len(x) or not np.isfinite(x).all():
        raise ValueError('Expected a finite nonempty prediction vector')
    x=np.maximum(x,0)
    return x/x.sum() if x.sum()>0 else np.full(len(x),1/len(x))
