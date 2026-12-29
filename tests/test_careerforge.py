"""Browser regression tests for application tracking.

From the repository root, run
    python -m pip install pytest playwright
    python -m playwright install chromium
    python -m pytest -q tests/test_careerforge.py
"""

import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    # Use an isolated origin and storage for each test. No development server required.
    app = Path(__file__).resolve().parents[1] / "index.html"
    page = browser.new_page(viewport={"width": 1150, "height": 850})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://app.test/", lambda route: route.fulfill(path=app))
    page.goto("https://app.test/")
    yield page
    page.close()
    assert not errors, errors


def add(p, a, b, c, status):
    for i, v in enumerate((a, b, c)):
        p.fill("#f" + str(i), v)
    p.select_option("#status", status)
    p.click("#form button")
    assert p.input_value("#f0") == ""


def read(p, sel):
    return p.locator(sel).all_text_contents()


def test_optional_notes_and_edit_boundaries(page):
    p = page
    add(p, "Team", "Developer", "", "Applied")
    assert read(p, ".item p") == ["Developer"]
    p.once("dialog", lambda d: d.accept("Interview Friday"))
    p.click("text=Add notes")
    p.reload()
    assert read(p, ".item p") == ["Developer · Interview Friday"]
    p.once("dialog", lambda d: d.dismiss())
    p.click("text=Edit notes")
    p.once("dialog", lambda d: d.accept("x" * 161))
    p.click("text=Edit notes")
    assert "160" in p.inner_text("#message")
    assert read(p, ".item p") == ["Developer · Interview Friday"]
    p.once("dialog", lambda d: d.accept(""))
    p.click("text=Edit notes")
    assert read(p, ".item p") == ["Developer"]


def test_search_and_status_survive_edited_notes(page):
    add(page, "First", "Engineer", "Initial", "Saved")
    add(page, "Second", "Analyst", "Other", "Applied")
    page.fill("#search", "First")
    page.once("dialog", lambda dialog: dialog.accept("Round 2"))
    page.click("text=Edit notes")
    page.select_option(".item select", "Interview")
    page.reload()
    page.fill("#search", "round 2")
    assert read(page, ".item strong") == ["First"]
    assert page.input_value(".item select") == "Interview"
    page.fill("#search", "initial")
    assert page.locator(".item").count() == 0


def test_duplicate_company_and_role_can_be_cancelled_or_confirmed(page):
    add(page, "Acme Labs", "Developer", "First", "Interview")
    page.fill("#f0", "acme   labs")
    page.fill("#f1", "DEVELOPER")
    page.fill("#f2", "New posting")
    page.once("dialog", lambda dialog: dialog.dismiss())
    page.click("#form button")
    assert page.input_value("#f2") == "New posting"
    assert page.locator(".item").count() == 1
    page.once("dialog", lambda dialog: dialog.accept())
    page.click("#form button")
    add(page, "Acme Labs", "Analyst", "", "Applied")
    page.reload()
    assert page.locator(".item").count() == 3


def test_stage_and_search_update_on_moves_without_truncating_backups(page):
    add(page, "One", "Developer", "Call", "Applied")
    add(page, "Two", "Developer", "Interview", "Interview")
    add(page, "Three", "Engineer", "Test", "Applied")
    page.select_option("#stage", "Applied")
    assert read(page, ".board h2") == ["Applied"]
    assert read(page, ".item strong") == ["One", "Three"]
    page.fill("#search", "  developer  ")
    assert read(page, ".item strong") == ["One"]
    page.select_option(".item select", "Offer")
    assert page.inner_text("#matches") == "Showing 0 of 3 applications"
    assert "No matching" in page.inner_text("#board")
    with page.expect_download() as export:
        page.click("#export")
    backup = json.loads(export.value.path().read_text(encoding="utf-8"))
    assert [row["status"] for row in backup] == ["Offer", "Interview", "Applied"]
    page.click("#resetFilters")
    assert page.is_disabled("#resetFilters")
    assert page.locator("#search:focus").count() == 1
    assert read(page, ".item strong") == ["Three", "Two", "One"]
    assert page.inner_text("#matches") == "Showing 3 of 3 applications"
