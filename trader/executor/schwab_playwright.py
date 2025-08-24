
from __future__ import annotations
import os, re, time, json
from typing import Optional
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_fixed
from playwright.sync_api import sync_playwright

class SchwabExecutor:
    def __init__(self, storage_state_path: str, snapshots_dir: str = "snapshots"):
        self.storage_state_path = storage_state_path
        self.snapshots_dir = snapshots_dir
        os.makedirs(self.snapshots_dir, exist_ok=True)

    def _load_state(self):
        if not os.path.exists(self.storage_state_path):
            raise RuntimeError(f"Storage state not found at {self.storage_state_path}. Run tools/login_headed.py first.")
        return self.storage_state_path

    @retry(stop=stop_after_attempt(2), wait=wait_fixed(1))
    def _open_page(self):
        storage = self._load_state()
        p = sync_playwright().start()
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=storage)
        page = context.new_page()
        return p, browser, context, page

    def _save_snapshot(self, page, name: str):
        path = os.path.join(self.snapshots_dir, name)
        page.screenshot(path=path, full_page=True)
        logger.info(f"Saved snapshot: {path}")

    def _goto_options(self, page, symbol: str):
        # TODO: Replace with real URLs/selectors. Use roles/labels where possible.
        page.goto("https://client.schwab.com/app/options/chain")
        page.get_by_label("Symbol").fill(symbol)
        page.keyboard.press("Enter")
        page.wait_for_timeout(1000)

    def preview_and_submit_put(self, symbol: str, expiry: str, strike: float, qty: int, limit_credit: float, tif: str = "GTC", dry_run: bool = True):
        p, browser, context, page = self._open_page()
        try:
            self._goto_options(page, symbol)

            # Select expiry
            page.get_by_text(expiry).click()
            page.wait_for_timeout(500)

            # Select the PUT row by strike; open Sell to Open
            row = page.get_by_role("row", name=re.compile(rf"^{int(strike)}\b"))
            row.get_by_text("Put").click()
            page.get_by_text("Sell to Open").click()

            # Fill ticket
            page.get_by_label(re.compile("Quantity", re.I)).fill(str(qty))
            page.get_by_label(re.compile("Limit|Price", re.I)).fill(f"{limit_credit:.2f}")
            page.get_by_label(re.compile("Time in Force|TIF", re.I)).select_option(tif)

            # Preview
            page.get_by_role("button", name=re.compile("Preview", re.I)).click()
            page.wait_for_load_state("networkidle")
            self._save_snapshot(page, f"preview_{symbol}_{expiry}_{strike}.png")

            # Parse preview values (placeholders; replace)
            preview_text = page.content()
            # crude extraction placeholders:
            est_credit = None
            m = re.search(r"Estimated Credit[^\d]+([\d\.]+)", preview_text)
            if m:
                est_credit = float(m.group(1))
            buying_power = None
            m2 = re.search(r"(Buying Power Effect|Cash Required)[^\d]+([\d\.]+)", preview_text)
            if m2:
                buying_power = float(m2.group(2))

            logger.info(f"Preview est_credit={est_credit} buying_power={buying_power}")

            if dry_run:
                logger.info("Dry run enabled; not submitting.")
                return {"status": "DRY_RUN_OK", "est_credit": est_credit, "buying_power": buying_power}

            # Submit
            page.get_by_role("button", name=re.compile("^Place Order$", re.I)).click()
            page.wait_for_timeout(1500)
            conf = page.get_by_text(re.compile("Order (Placed|Received|Accepted)", re.I)).first.text_content()
            self._save_snapshot(page, f"submit_{symbol}_{expiry}_{strike}.png")
            return {"status": "SUBMITTED", "confirmation": conf.strip() if conf else None}
        finally:
            context.storage_state(path=self.storage_state_path)
            browser.close()
            p.stop()
