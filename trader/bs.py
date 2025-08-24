
from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Optional
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

@dataclass
class BSParams:
    S: float   # spot
    K: float   # strike
    T: float   # time in years
    r: float   # risk-free rate
    q: float = 0.0  # dividend yield
    sigma: float = 0.2

def _d1(p: BSParams):
    return (math.log(p.S/p.K) + (p.r - p.q + 0.5*p.sigma**2)*p.T) / (p.sigma*math.sqrt(p.T))

def _d2(p: BSParams):
    return _d1(p) - p.sigma*math.sqrt(p.T)

def put_price(p: BSParams) -> float:
    d1 = _d1(p); d2 = _d2(p)
    return p.K*math.exp(-p.r*p.T)*norm.cdf(-d2) - p.S*math.exp(-p.q*p.T)*norm.cdf(-d1)

def put_delta(p: BSParams) -> float:
    d1 = _d1(p)
    return -math.exp(-p.q*p.T)*norm.cdf(-d1)

def vega(p: BSParams) -> float:
    d1 = _d1(p)
    return p.S*math.exp(-p.q*p.T)*norm.pdf(d1)*math.sqrt(p.T)

def implied_vol_put(target_price: float, p: BSParams, lo: float=1e-4, hi: float=5.0) -> Optional[float]:
    def f(sig):
        p2 = BSParams(**{**p.__dict__, "sigma": sig})
        return put_price(p2) - target_price
    try:
        return brentq(f, lo, hi, maxiter=200)
    except ValueError:
        return None
