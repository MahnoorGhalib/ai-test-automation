"""What the test generator knows about the demo app: its pages and the stable selectors of each element.

The LLM may only use these selectors, so generated tests use real, stable test ids instead of guessing.
"""

PAGES = {
    "login": "index.html",
    "shop": "shop.html",
    "cart": "cart.html",
    "checkout": "checkout.html",
    "confirmation": "confirmation.html",
}

ELEMENTS = {
    "login": {
        "username field": '[data-testid="username"]',
        "password field": '[data-testid="password"]',
        "log in button": '[data-testid="login-button"]',
        "login error message": '[data-testid="login-error"]',
    },
    "shop": {
        "welcome heading": '[data-testid="welcome"]',
        "search box": '[data-testid="search"]',
        "product list": "#products",
        "no results message": '[data-testid="no-results"]',
        "add Ethiopia Yirgacheffe (14.50 EUR) to cart": '[data-testid="add-p1"]',
        "add Colombia Huila (12.00 EUR) to cart": '[data-testid="add-p2"]',
        "add Sumatra Mandheling (13.25 EUR) to cart": '[data-testid="add-p3"]',
        "add House Espresso Blend (11.00 EUR) to cart": '[data-testid="add-p4"]',
        "add Decaf Brazil Cerrado (12.75 EUR) to cart": '[data-testid="add-p5"]',
        "added-to-cart message": '[data-testid="toast"]',
        "cart count in header": '[data-testid="cart-count"]',
        "cart link in header": '[data-testid="cart-link"]',
        "log out button": '[data-testid="logout"]',
    },
    "cart": {
        "cart rows": '[data-testid="cart-item"]',
        "cart total": '[data-testid="cart-total"]',
        "empty cart message": '[data-testid="empty-cart"]',
        "checkout button": '[data-testid="checkout"]',
    },
    "checkout": {
        "full name field": '[data-testid="name"]',
        "email field": '[data-testid="email"]',
        "street and house number field": '[data-testid="address"]',
        "postal code field (5 digits)": '[data-testid="zip"]',
        "place order button": '[data-testid="place-order"]',
        "name error": '[data-testid="error-name"]',
        "email error": '[data-testid="error-email"]',
        "address error": '[data-testid="error-address"]',
        "postal code error": '[data-testid="error-zip"]',
    },
    "confirmation": {
        "thank you heading": '[data-testid="thank-you"]',
        "order number": '[data-testid="order-number"]',
        "order total": '[data-testid="order-total"]',
    },
}

FACTS = "Demo login: username 'demo', password 'demo123'. Login success goes to shop.html."
KNOWN_SELECTORS = {sel for elements in ELEMENTS.values() for sel in elements.values()}


def describe() -> str:
    lines = [FACTS, ""]
    for page, elements in ELEMENTS.items():
        lines.append(f"Page '{page}' ({PAGES[page]}):")
        lines += [f"  - {desc}: {sel}" for desc, sel in elements.items()]
    return "\n".join(lines)
