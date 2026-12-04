"""Shop and cart: search, add to cart, totals, remove."""

import pytest
from playwright.sync_api import expect

from qa_automation.pages import CartPage, LoginPage, ShopPage


@pytest.fixture
def shop(page, base_url):
    LoginPage(page, base_url).open().login("demo", "demo123")
    return ShopPage(page, base_url)


def test_shop_lists_all_five_coffees(shop):
    assert len(shop.product_names()) == 5


def test_search_filters_products(shop):
    shop.search("colombia")
    assert shop.product_names() == ["Colombia Huila"]
    shop.search("tea")
    expect(shop.page.locator(ShopPage.NO_RESULTS)).to_contain_text('No coffee found for "tea"')


def test_add_to_cart_updates_the_counter_and_message(shop):
    shop.add_to_cart("p1")
    shop.add_to_cart("p1")
    shop.add_to_cart("p3")
    assert shop.cart_count() == 3
    expect(shop.page.locator(ShopPage.TOAST)).to_have_text("Added Sumatra Mandheling to your cart.")


def test_cart_shows_items_and_correct_total(shop, page, base_url):
    shop.add_to_cart("p1")  # 14.50
    shop.add_to_cart("p1")  # 14.50
    shop.add_to_cart("p4")  # 11.00
    shop.open_cart()
    cart = CartPage(page, base_url)
    assert cart.items() == {"Ethiopia Yirgacheffe": 2, "House Espresso Blend": 1}
    assert cart.total() == "40.00 EUR"


def test_removing_the_last_item_empties_the_cart(shop, page, base_url):
    shop.add_to_cart("p2")
    shop.open_cart()
    cart = CartPage(page, base_url)
    cart.remove("p2")
    expect(page.locator(CartPage.EMPTY)).to_be_visible()
    expect(page.locator(CartPage.CHECKOUT)).to_be_disabled()
    assert cart.total() == "0.00 EUR"
