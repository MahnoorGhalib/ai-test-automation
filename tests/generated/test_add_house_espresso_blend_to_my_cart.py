"""Generated from a user story. Review it before relying on it.

Story: As a customer, I want to add House Espresso Blend to my cart, so that I can order it later.
"""

from playwright.sync_api import expect

from qa_automation.healing import SelfHealingLocator


def test_add_house_espresso_blend_to_my_cart(page, base_url, healing_log):
    heal = SelfHealingLocator(page, healing_log)
    page.goto(base_url + '/index.html')
    heal.locate('[data-testid="username"]').fill('demo')
    heal.locate('[data-testid="password"]').fill('demo123')
    heal.locate('[data-testid="login-button"]').click()
    heal.locate('[data-testid="add-p4"]').click()
    expect(heal.locate('[data-testid="cart-count"]')).to_contain_text('1')
    expect(heal.locate('[data-testid="toast"]')).to_contain_text('Added House Espresso Blend')
