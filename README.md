
# Schwab Headless Put Trader (Python Backend)

**Important disclaimers**
- This is a prototype scaffold for educational purposes. Using headless automation may violate broker Terms of Service.
- Do **not** attempt to bypass 2FA/CAPTCHA. Always log in manually first and reuse a persisted session.
- Trade at your own risk. Add your own limits, monitoring, and alerts.

## What this project gives you
- Python-only backend logic for:
  - Black–Scholes pricing, Greeks, and implied volatility.
  - Strategy selection for short (cash-secured) puts by target delta/IV/fair value.
  - Risk checks (cash collateral, per-ticker limits, portfolio caps).
  - A Playwright executor that **opens Schwab pages, fills tickets, previews, sanity-checks, and (optionally) submits**.
- A config-driven CLI (`python app.py ...`) with dry-run by default.
- Clear places to add your own selectors for the Schwab UI (these change! keep them robust).

## Quick start (development)
1. **Install dependencies (suggest a venv):**
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   playwright install
   ```

2. **Create persistent Schwab session:**
   - Run once in **headed** mode to login and save storage state:
     ```bash
     python tools/login_headed.py
     ```
   - Complete 2FA manually. The script will save `schwab.storage.json` in the project root.

3. **Configure risk & strategy:** Edit `config/config.yaml`.

4. **Dry run a candidate order (no submission):**
   ```bash
   python app.py --symbol AAPL --expiry 2025-09-19 --target_delta -0.20 --quantity 1 --dry-run
   ```

5. **Submit (not recommended until you've validated):**
   ```bash
   python app.py --symbol AAPL --expiry 2025-09-19 --target_delta -0.20 --quantity 1 --submit
   ```

## Notes
- All broker UI selectors in `trader/executor/schwab_playwright.py` are **placeholders**. Search the live DOM and replace with robust locators (labels/roles, not nth-child).
- Always keep `dry_run` true while you refine selectors and preview parsing.
- Consider migrating to a broker with a proper options API (Interactive Brokers or Tradier) for production autonomy.
