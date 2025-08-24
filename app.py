
from __future__ import annotations
import argparse, os, yaml, math
from loguru import logger
from trader.config import AppCfg
from trader.risk import RiskLimits, PositionContext, required_collateral, check_risk
from trader.executor.schwab_playwright import SchwabExecutor
from strategies.short_put import ChainSlice, OptionQuote, select_short_put

def load_cfg(path: str) -> AppCfg:
    with open(path, "r") as f:
        data = yaml.safe_load(f)
    return AppCfg.model_validate(data)

def fake_chain(symbol: str, expiry: str):
    # Placeholder chain (replace with real data source)
    puts = [
        OptionQuote(strike=90, bid=1.00, ask=1.20, mid=1.10, last=None, implied_vol=0.25, delta=-0.30),
        OptionQuote(strike=95, bid=1.60, ask=1.90, mid=1.75, last=None, implied_vol=0.27, delta=-0.22),
        OptionQuote(strike=100, bid=2.40, ask=2.70, mid=2.55, last=None, implied_vol=0.29, delta=-0.16),
    ]
    return ChainSlice(symbol=symbol, expiry=expiry, days_to_expiry=30, puts=puts)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/config.yaml")
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--expiry", required=True)
    parser.add_argument("--quantity", type=int, default=1)
    parser.add_argument("--target_delta", type=float, default=None)
    parser.add_argument("--submit", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    cfg = load_cfg(args.config)
    executor = SchwabExecutor(storage_state_path=cfg.paths.storage_state, snapshots_dir=cfg.paths.snapshots_dir)

    # In real life: fetch live option chain & greeks here.
    chain = fake_chain(args.symbol, args.expiry)

    target_delta = args.target_delta if args.target_delta is not None else cfg.strategy.target_delta
    proposal = select_short_put(chain, target_delta, cfg.execution.price_mode, cfg.execution.mid_minus_bp)
    if not proposal:
        logger.error("No suitable put candidate found")
        return

    # Risk checks (placeholder portfolio context; wire up to your own portfolio data)
    cash_available = 100000.0
    per_ticker_open = 0
    portfolio_collateral_after = 20000.0
    limits = RiskLimits(
        per_ticker_max_short_puts=cfg.risk.per_ticker_max_short_puts,
        portfolio_max_collateral=cfg.risk.portfolio_max_collateral,
        per_order_max_notional=cfg.risk.per_order_max_notional,
        min_cash_buffer_pct=cfg.account.min_cash_buffer_pct,
    )
    ctx = PositionContext(
        symbol=args.symbol,
        quantity=args.quantity,
        strike=proposal.strike,
        cash_available=cash_available,
        per_ticker_open_short_puts=per_ticker_open,
        portfolio_collateral_after=portfolio_collateral_after
    )
    errs = check_risk(ctx, limits)
    if errs:
        for e in errs:
            logger.error(e)
        logger.error("Aborting due to risk checks.")
        return

    dry_run = True
    if args.submit:
        dry_run = False
    if args.dry_run:
        dry_run = True
    if dry_run:
        logger.info("Dry run enabled. Will preview but not submit.")
    else:
        logger.warning("SUBMISSION ENABLED. Proceeding to place order.")

    result = executor.preview_and_submit_put(
        symbol=proposal.symbol,
        expiry=proposal.expiry,
        strike=proposal.strike,
        qty=args.quantity,
        limit_credit=proposal.limit_credit,
        tif=cfg.execution.time_in_force,
        dry_run=dry_run
    )
    logger.info(result)

if __name__ == "__main__":
    main()
