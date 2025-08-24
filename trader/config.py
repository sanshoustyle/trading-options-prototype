
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional

class AccountCfg(BaseModel):
    base_currency: str = "USD"
    min_cash_buffer_pct: float = 0.2
    max_daily_new_positions: int = 5
    trading_hours_only: bool = True

class RiskCfg(BaseModel):
    per_ticker_max_short_puts: int = 3
    portfolio_max_collateral: float = 200000
    per_order_max_notional: float = 50000
    max_spread_slippage_pct: float = 0.25
    max_mid_deviation_pct: float = 3.0

class StrategyCfg(BaseModel):
    target_delta: float = -0.20
    min_days_to_expiry: int = 7
    max_days_to_expiry: int = 60
    min_iv_rank: float = 0.0
    prefer_weeklies: bool = True

class ExecCfg(BaseModel):
    dry_run_default: bool = True
    time_in_force: str = "GTC"
    price_mode: str = "mid_minus_bp"  # mid | bid | mid_minus_bp
    mid_minus_bp: int = 2
    preview_required: bool = True
    submit_enabled: bool = False

class PathsCfg(BaseModel):
    storage_state: str = "schwab.storage.json"
    logs_dir: str = "logs"
    snapshots_dir: str = "snapshots"

class AppCfg(BaseModel):
    account: AccountCfg = Field(default_factory=AccountCfg)
    risk: RiskCfg = Field(default_factory=RiskCfg)
    strategy: StrategyCfg = Field(default_factory=StrategyCfg)
    execution: ExecCfg = Field(default_factory=ExecCfg)
    paths: PathsCfg = Field(default_factory=PathsCfg)
