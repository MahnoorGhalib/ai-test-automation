from __future__ import annotations

from .base_page import BasePage


class CartPage(BasePage):
    path = "cart.html"
    ITEM = BasePage.tid("cart-item")
    TOTAL = BasePage.tid("cart-total")
    CHECKOUT = BasePage.tid("checkout")
    EMPTY = BasePage.tid("empty-cart")

    def items(self) -> dict[str, int]:
        rows = self.page.locator(self.ITEM)
        return {rows.nth(i).locator(BasePage.tid("item-name")).inner_text():
                int(rows.nth(i).locator(BasePage.tid("item-qty")).inner_text()) for i in range(rows.count())}

    def total(self) -> str:
        return self.el(self.TOTAL, "cart total").inner_text()

    def remove(self, product_id: str) -> None:
        self.el(BasePage.tid(f"remove-{product_id}"), f"remove {product_id}").click()

    def checkout(self) -> None:
        self.el(self.CHECKOUT, "checkout button").click()
