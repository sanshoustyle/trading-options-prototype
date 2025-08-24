
# One-time headed login helper to save Schwab session storage.
from playwright.sync_api import sync_playwright
import time

STORAGE = "schwab.storage.json"

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=50)
        context = browser.new_context()
        page = context.new_page()
        page.goto("https://client.schwab.com")
        print("Please log in manually and complete 2FA. Close this window or press Enter here when done.")
        try:
            input()
        except EOFError:
            pass
        context.storage_state(path=STORAGE)
        print(f"Saved storage to {STORAGE}")
        browser.close()

if __name__ == "__main__":
    main()
