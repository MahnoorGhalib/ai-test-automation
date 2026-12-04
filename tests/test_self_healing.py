"""Self-healing locator: the 'v2' app renames test ids; healing finds the new element and logs it."""

import json

import pytest
from playwright.sync_api import expect

from qa_automation.healing import HealingFailed, SelfHealingLocator, score_candidate, selector_values
from qa_automation.pages import LoginPage, ShopPage


def test_old_selector_really_breaks_in_v2(page, base_url):
    page.goto(base_url + "/index.html?v=2")
    assert page.locator(LoginPage.SUBMIT).count() == 0  # 'login-button' is now 'sign-in-button'


def test_page_objects_survive_the_redesign_with_healing(page, base_url, healing_log):
    healer = SelfHealingLocator(page, healing_log, wait_ms=500)
    with pytest.warns(UserWarning, match="Self-healing"):
        LoginPage(page, base_url, healer, v2=True).open().login("demo", "demo123")
        shop = ShopPage(page, base_url, healer, v2=True)
        shop.add_to_cart("p3", "Sumatra Mandheling")
    expect(page.locator(ShopPage.CART_COUNT)).to_have_text("1")
    expect(page.locator(ShopPage.TOAST)).to_contain_text("Sumatra Mandheling")  # the RIGHT product

    log = [json.loads(line) for line in healing_log.read_text().splitlines()]
    healed = {e["broken_selector"]: e["suggested_selector"] for e in log}
    assert healed == {'[data-testid="login-button"]': '[data-testid="sign-in-button"]',
                      '[data-testid="add-p3"]': '[data-testid="add-to-cart-p3"]'}
    assert all(e["score"] >= 0.45 and e["url"].endswith("v=2") for e in log)


def test_working_selectors_are_not_healed_or_logged(page, base_url, healing_log):
    healer = SelfHealingLocator(page, healing_log)
    LoginPage(page, base_url, healer).open().login("demo", "demo123")
    assert not healing_log.exists() and healer.healed == {}


def test_nothing_similar_fails_with_closest_candidates(page, base_url, healing_log):
    page.goto(base_url + "/index.html")
    healer = SelfHealingLocator(page, healing_log, wait_ms=300)
    with pytest.raises(HealingFailed, match="Closest"):
        healer.locate('[data-testid="video-player"]', "video player")
    assert not healing_log.exists()


def test_scoring_prefers_the_matching_product():
    el = {"tag": "button", "testid": "", "id": "", "name": "", "aria": "", "placeholder": "", "text": ""}
    right = score_candidate('[data-testid="add-p3"]', "add to cart",
                            {**el, "testid": "add-to-cart-p3", "aria": "Add Sumatra Mandheling to cart"})
    wrong = score_candidate('[data-testid="add-p3"]', "add to cart",
                            {**el, "testid": "add-to-cart-p1", "aria": "Add Ethiopia Yirgacheffe to cart"})
    assert right > wrong
    assert selector_values('#login') == "login" and selector_values('[name="q"]') == "q"
