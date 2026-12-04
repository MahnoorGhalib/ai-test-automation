"""Shared fixtures: the demo app server, one browser per session, a fresh page per test.

Options (environment variables): HEADED=1 shows the browser, SLOWMO=300 slows every action down (ms).
A screenshot of every failed test is saved to test-results/.
"""

import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from qa_automation.server import start_server


@pytest.fixture(scope="session")
def base_url():
    server, url = start_server()
    yield url
    server.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=os.getenv("HEADED") != "1", slow_mo=int(os.getenv("SLOWMO", "0")))
        yield browser
        browser.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"report_{report.when}", report)


@pytest.fixture
def page(browser, request):
    context = browser.new_context(viewport={"width": 1280, "height": 800})
    page = context.new_page()
    page.set_default_timeout(5000)
    yield page
    report = getattr(request.node, "report_call", None)
    if report is not None and report.failed:
        Path("test-results").mkdir(exist_ok=True)
        page.screenshot(path=f"test-results/{request.node.name}.png", full_page=True)
    context.close()


@pytest.fixture
def healing_log(tmp_path):
    return tmp_path / "healing_log.jsonl"
