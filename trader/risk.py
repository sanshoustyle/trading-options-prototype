
from __future__ import annotations
from dataclasses import dataclass

@dataclass
class PositionContext:
    symbol: str
    quantity: int   # contracts to SELL (positive integer for short)
    strike: float
    cash_available: float
    per_ticker_open_short_puts: int
    portfolio_collateral_after: float

@dataclass
class RiskLimits:
    per_ticker_max_short_puts: int
    portfolio_max_collateral: float
    per_order_max_notional: float
    min_cash_buffer_pct: float

def required_collateral(strike: float, qty: int) -> float:
    return strike * 100 * qty

def check_risk(ctx: PositionContext, lim: RiskLimits) -> list[str]:
    errs = []
    notional = required_collateral(ctx.strike, ctx.quantity)
    if notional > lim.per_order_max_notional:
        errs.append(f"Per-order notional {notional:.2f} exceeds limit {lim.per_order_max_notional:.2f}")
    if ctx.per_ticker_open_short_puts + ctx.quantity > lim.per_ticker_max_short_puts:
        errs.append("Per-ticker short put limit would be exceeded")
    # cash buffer check
    # after collateral, we want >= min buffer of remaining cash
    remaining = ctx.cash_available - notional
    min_buffer = lim.min_cash_buffer_pct * ctx.cash_available
    if remaining < min_buffer:
        errs.append(f"Cash buffer too low after trade: remaining {remaining:.2f} < min buffer {min_buffer:.2f}")
    if ctx.portfolio_collateral_after + notional > lim.portfolio_max_collateral:
        errs.append("Portfolio collateral limit exceeded")
    return errs
