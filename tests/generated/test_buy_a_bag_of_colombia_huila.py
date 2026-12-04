"""Generated from a user story. Review it before relying on it.

Story: As a customer, I want to buy a bag of Colombia Huila, so that I get fresh coffee delivered.
       Acceptance: after checkout I see a thank-you page with the order total.
"""

import re

from playwright.sync_api import expect

from qa_automation.healing import SelfHealingLocator


def test_buy_a_bag_of_colombia_huila(page, base_url, healing_log):
    heal = SelfHealingLocator(page, healing_log)
    page.goto(base_url + '/index.html')
    heal.locate('[data-testid="username"]').fill('demo')
    heal.locate('[data-testid="password"]').fill('demo123')
    heal.locate('[data-testid="login-button"]').click()
    heal.locate('[data-testid="add-p2"]').click()
    heal.locate('[data-testid="cart-link"]').click()
    expect(heal.locate('[data-testid="cart-total"]')).to_contain_text('12.00 EUR')
    heal.locate('[data-testid="checkout"]').click()
    heal.locate('[data-testid="name"]').fill('Alex Demo')
    heal.locate('[data-testid="email"]').fill('alex.demo@example.com')
    heal.locate('[data-testid="address"]').fill('Demo Street 1')
    heal.locate('[data-testid="zip"]').fill('91052')
    heal.locate('[data-testid="place-order"]').click()
    expect(page).to_have_url(re.compile(re.escape('confirmation.html')))
    expect(heal.locate('[data-testid="thank-you"]')).to_contain_text('Thank you')
    expect(heal.locate('[data-testid="order-total"]')).to_contain_text('12.00 EUR')
