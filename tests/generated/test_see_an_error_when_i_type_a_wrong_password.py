"""Generated from a user story. Review it before relying on it.

Story: As a customer, I want to see an error when I type a wrong password, so that I know why I
       can't log in.
"""

import re

from playwright.sync_api import expect

from qa_automation.healing import SelfHealingLocator


def test_see_an_error_when_i_type_a_wrong_password(page, base_url, healing_log):
    heal = SelfHealingLocator(page, healing_log)
    page.goto(base_url + '/index.html')
    heal.locate('[data-testid="username"]').fill('demo')
    heal.locate('[data-testid="password"]').fill('wrong-password')
    heal.locate('[data-testid="login-button"]').click()
    expect(heal.locate('[data-testid="login-error"]')).to_contain_text('Wrong username or password')
    expect(page).to_have_url(re.compile(re.escape('index.html')))
