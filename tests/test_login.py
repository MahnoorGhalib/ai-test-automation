"""Login page: happy path and error messages."""

import re

import pytest
from playwright.sync_api import expect

from qa_automation.pages import LoginPage, ShopPage


def test_valid_login_opens_the_shop(page, base_url):
    LoginPage(page, base_url).open().login("demo", "demo123")
    expect(page).to_have_url(re.compile(r"shop\.html"))
    expect(page.locator(ShopPage.WELCOME)).to_have_text("Welcome, demo!")


@pytest.mark.parametrize("user, password, message", [
    ("demo", "wrong", "Wrong username or password."),
    ("nobody", "demo123", "Wrong username or password."),
    ("", "", "Please enter username and password."),
])
def test_invalid_login_shows_an_error(page, base_url, user, password, message):
    login = LoginPage(page, base_url).open()
    login.login(user, password)
    expect(page.locator(LoginPage.ERROR)).to_have_text(message)
    expect(page).to_have_url(re.compile(r"index\.html"))


def test_shop_without_login_redirects_to_login(page, base_url):
    ShopPage(page, base_url).open()
    expect(page).to_have_url(re.compile(r"index\.html"))
