"""Page objects for the fictional demo shop: one class per page, tests talk to these, not to selectors."""

from .base_page import BasePage
from .cart_page import CartPage
from .checkout_page import CheckoutPage, ConfirmationPage
from .login_page import LoginPage
from .shop_page import ShopPage

__all__ = ["BasePage", "CartPage", "CheckoutPage", "ConfirmationPage", "LoginPage", "ShopPage"]
