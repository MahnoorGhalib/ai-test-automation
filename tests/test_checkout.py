"""Checkout: the full order flow and the form validation."""

import re

import pytest
from playwright.sync_api import expect

from qa_automation.pages import CartPage, CheckoutPage, ConfirmationPage, LoginPage, ShopPage

VALID = {"name": "Alex Demo", "email": "alex.demo@example.com", "address": "Demo Street 1", "zip_code": "91052"}


@pytest.fixture
def checkout(page, base_url):
    LoginPage(page, base_url).open().login("demo", "demo123")
    shop = ShopPage(page, base_url)
    shop.add_to_cart("p2")  # 12.00
    shop.add_to_cart("p5")  # 12.75
    shop.open_cart()
    CartPage(page, base_url).checkout()
    return CheckoutPage(page, base_url)


def test_full_order_flow(checkout, page, base_url):
    expect(page.locator(CheckoutPage.TOTAL)).to_have_text("24.75 EUR")
    checkout.fill(**VALID)
    checkout.place_order()
    expect(page).to_have_url(re.compile(r"confirmation\.html"))
    done = ConfirmationPage(page, base_url)
    assert re.fullmatch(r"LC-\d{5}", done.order_number())
    expect(page.locator(ConfirmationPage.ORDER_TOTAL)).to_have_text("24.75 EUR")
    expect(page.locator(ShopPage.CART_COUNT)).to_have_text("0")  # the cart is emptied


@pytest.mark.parametrize("field, value, message", [
    ("name", "", "Please enter your name."),
    ("email", "not-an-email", "Please enter a valid email address."),
    ("address", "x", "Please enter your street and house number."),
    ("zip_code", "123", "The postal code must have 5 digits."),
])
def test_invalid_field_blocks_the_order(checkout, page, field, value, message):
    checkout.fill(**{**VALID, field: value})
    checkout.place_order()
    error_field = "zip" if field == "zip_code" else field
    assert checkout.error(error_field) == message
    expect(page).to_have_url(re.compile(r"checkout\.html"))
