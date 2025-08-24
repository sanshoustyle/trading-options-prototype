
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Dict
import math
from trader.bs import BSParams, put_price, put_delta

@dataclass
class OptionQuote:
    strike: float
    bid: float
    ask: float
    mid: float
    last: float | None
    implied_vol: float | None
    delta: float | None

@dataclass
class ChainSlice:
    symbol: str
    expiry: str  # YYYY-MM-DD
    days_to_expiry: int
    puts: List[OptionQuote]

@dataclass
class OrderProposal:
    symbol: str
    expiry: str
    strike: float
    quantity: int
    limit_credit: float
    delta: float | None
    reason: str

def select_short_put(chain: ChainSlice, target_delta: float, price_mode: str = "mid_minus_bp", mid_minus_bp: int = 2) -> Optional[OrderProposal]:
    # Find put closest to target delta (e.g., -0.20). If delta missing, approximate by strike distance.
    candidates = [q for q in chain.puts if q.bid is not None and q.ask is not None and q.ask > 0]
    if not candidates:
        return None
    # score by delta distance
    def score(q: OptionQuote) -> float:
        if q.delta is None:
            return abs(target_delta) + abs(q.strike)  # crude fallback
        return abs(q.delta - target_delta)
    candidates.sort(key=score)
    q = candidates[0]
    # price selection
    mid = q.mid if q.mid is not None else (q.bid + q.ask)/2
    if price_mode == "mid":
        px = mid
    elif price_mode == "bid":
        px = q.bid
    else:
        # mid minus basis points (of premium), e.g. shade to improve fill odds
        px = mid * (1 - (mid_minus_bp / 10000))
    return OrderProposal(
        symbol=chain.symbol,
        expiry=chain.expiry,
        strike=q.strike,
        quantity=1,
        limit_credit=round(px, 2),
        delta=q.delta,
        reason=f"Closest to target delta {target_delta}"
    )
