from __future__ import annotations

from .base_page import BasePage


class CheckoutPage(BasePage):
    path = "checkout.html"
    PLACE_ORDER = BasePage.tid("place-order")
    TOTAL = BasePage.tid("checkout-total")

    def fill(self, name: str = "", email: str = "", address: str = "", zip_code: str = "") -> None:
        for field, value in (("name", name), ("email", email), ("address", address), ("zip", zip_code)):
            self.el(BasePage.tid(field), f"{field} field").fill(value)

    def place_order(self) -> None:
        self.el(self.PLACE_ORDER, "place order button").click()

    def error(self, field: str) -> str:
        return self.el(BasePage.tid(f"error-{field}"), f"{field} error").inner_text()


class ConfirmationPage(BasePage):
    path = "confirmation.html"
    THANK_YOU = BasePage.tid("thank-you")
    ORDER_NUMBER = BasePage.tid("order-number")
    ORDER_TOTAL = BasePage.tid("order-total")

    def order_number(self) -> str:
        return self.el(self.ORDER_NUMBER, "order number").inner_text()
