from __future__ import annotations

from .base_page import BasePage


class ShopPage(BasePage):
    path = "shop.html"
    WELCOME = BasePage.tid("welcome")
    SEARCH = BasePage.tid("search")
    CART_COUNT = BasePage.tid("cart-count")
    CART_LINK = BasePage.tid("cart-link")
    TOAST = BasePage.tid("toast")
    PRODUCT_NAMES = BasePage.tid("product-name")
    NO_RESULTS = BasePage.tid("no-results")

    def add_to_cart(self, product_id: str, name: str = "") -> None:
        self.el(BasePage.tid(f"add-{product_id}"), f"add to cart button {name} {product_id}").click()

    def search(self, term: str) -> None:
        self.el(self.SEARCH, "search coffee box").fill(term)

    def product_names(self) -> list[str]:
        return self.page.locator(self.PRODUCT_NAMES).all_inner_texts()

    def cart_count(self) -> int:
        return int(self.el(self.CART_COUNT, "cart count").inner_text())

    def open_cart(self) -> None:
        self.el(self.CART_LINK, "cart link").click()
