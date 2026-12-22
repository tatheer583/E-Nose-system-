"""Run with Playwright installed. Set CHROME_PATH to use an existing Chromium."""

import csv
import os
import sys
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def offline(browser):
    page = browser.new_page(viewport={"width": 1360, "height": 960})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto((ROOT / "frontend/dashboard.html").as_uri())
    expect(page.locator("#status")).to_have_text("Demo")
    if os.getenv("ENOSE_PREVIEW"):
        page.screenshot(path=str(ROOT / "docs" / "dashboard.png"))
    page.locator("#seek").fill("80")
    expect(page.locator("#status")).to_have_text("Paused")
    expect(page.locator("#position")).to_have_text("80 / 120")
    page.locator("#seek").fill("100")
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


def live(browser):
    sys.path.insert(0, str(ROOT / "backend"))
    from werkzeug.serving import make_server

    from app import create_app

    app = create_app(
        {"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "DATASET": None, "WRITE_KEY": None}
    )
    server = make_server("127.0.0.1", 0, app)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    page = browser.new_page()
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        page.goto(url)
        expect(page.locator("#status")).to_have_text("Waiting")
        response = page.request.post(
            url + "/sensor-data",
            data={"mq2": 30, "mq3": 10, "mq5": 20, "mq7": 10, "mq135": 50, "source": "serial"},
        )
        assert response.status == 201
        page.locator("#source").select_option("serial")
        expect(page.locator("#status")).to_have_text("Live")
        expect(page.locator("#cards strong").first).to_have_text("30")
        page.route("**/history?*", lambda route: route.abort())
        page.locator("#window").select_option("30")
        expect(page.locator("#status")).to_have_text("Offline")
        expect(page.locator("#export")).to_be_disabled()
    finally:
        page.close()
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROME_PATH"))
        offline(browser)
        live(browser)
        browser.close()
        print("Browser checks passed")
