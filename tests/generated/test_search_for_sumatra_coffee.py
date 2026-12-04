"""Generated from a user story. Review it before relying on it.

Story: As a customer, I want to search for Sumatra coffee, so that I find it quickly.
"""

from playwright.sync_api import expect

from qa_automation.healing import SelfHealingLocator


def test_search_for_sumatra_coffee(page, base_url, healing_log):
    heal = SelfHealingLocator(page, healing_log)
    page.goto(base_url + '/index.html')
    heal.locate('[data-testid="username"]').fill('demo')
    heal.locate('[data-testid="password"]').fill('demo123')
    heal.locate('[data-testid="login-button"]').click()
    heal.locate('[data-testid="search"]').fill('Sumatra')
    expect(heal.locate('#products')).to_contain_text('Sumatra Mandheling')
