"""Shared base for all page objects: building URLs and finding elements (optionally self-healing)."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from ..healing import SelfHealingLocator


class BasePage:
    path = "index.html"

    def __init__(self, page: Page, base_url: str, healer: SelfHealingLocator | None = None, v2: bool = False):
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.healer = healer
        self.v2 = v2  # the "redesigned" app version with renamed test ids

    def url(self, path: str | None = None) -> str:
        return f"{self.base_url}/{path or self.path}" + ("?v=2" if self.v2 else "")

    def open(self):
        self.page.goto(self.url())
        return self

    def el(self, selector: str, hint: str = "") -> Locator:
        """Find an element. With a healer, a broken selector is repaired (and logged) instead of failing."""
        if self.healer:
            return self.healer.locate(selector, hint)
        return self.page.locator(selector)

    @staticmethod
    def tid(test_id: str) -> str:
        return f'[data-testid="{test_id}"]'
