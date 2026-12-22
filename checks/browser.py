"""Run with Playwright installed. Set CHROME_PATH to use an existing Chromium."""

import csv
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def offline(browser):
    page = browser.new_page(viewport={"width": 1360, "height": 960})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto((ROOT / "frontend/dashboard.html").as_uri())
    expect(page.locator("#status")).to_have_text("Demo")
    page.locator("#pause").click()
    expect(page.locator("#cards article")).to_have_count(5)
    expect(page.locator("#chart polyline")).to_have_count(5)
    page.locator("#legend button").first.click()
    expect(page.locator("#chart polyline")).to_have_count(4)
    page.locator("#baseline").click()
    expect(page.locator("#cards small").first).to_have_text("0 vs baseline")
    with page.expect_download() as download:
        page.locator("#export").click()
    with download.value.path().open(encoding="utf-8") as file:
        samples = list(csv.DictReader(file))
    assert len(samples) >= 100 and samples[0]["source"] == "demo"
    for width in (320, 390, 768, 1280):
        page.set_viewport_size({"width": width, "height": 880})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROME_PATH"))
        offline(browser)
        browser.close()
        print("Browser checks passed")
