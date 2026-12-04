"""Offline demo LLM for the test generator: keyword rules that turn common shop stories into test steps.

It covers login (right and wrong password), search, add to cart, checkout and an invalid email at checkout.
Anything else gets a simple login test. Real stories need Gemini or Ollama.
"""

from __future__ import annotations

import json
import re

PRODUCTS = {"p1": ("Ethiopia Yirgacheffe", "14.50 EUR"), "p2": ("Colombia Huila", "12.00 EUR"),
            "p3": ("Sumatra Mandheling", "13.25 EUR"), "p4": ("House Espresso Blend", "11.00 EUR"),
            "p5": ("Decaf Brazil Cerrado", "12.75 EUR")}


def tid(name: str) -> str:
    return f'[data-testid="{name}"]'


def login_steps(password: str = "demo123") -> list[dict]:
    return [{"action": "goto", "page": "login"},
            {"action": "fill", "target": tid("username"), "value": "demo"},
            {"action": "fill", "target": tid("password"), "value": password},
            {"action": "click", "target": tid("login-button")}]


def pick_product(story: str) -> str:
    words = set(re.findall(r"[a-z]+", story.lower()))
    for pid, (name, _) in PRODUCTS.items():
        if words & {w for w in re.findall(r"[a-z]+", name.lower()) if len(w) > 3}:
            return pid
    return "p1"


def story_name(story: str) -> str:
    want = re.search(r"\bI want to (.+?)(?:,|\bso that\b|\.|$)", story, re.IGNORECASE)
    return (want.group(1) if want else story)[:50]


class DemoLLM:
    def complete(self, system: str, user: str) -> str:
        story = user.split("User story:", 1)[1].strip()
        s = story.lower()
        pid = pick_product(story)
        name, price = PRODUCTS[pid]

        if "password" in s and any(w in s for w in ("wrong", "invalid", "incorrect")):
            steps = login_steps("wrong-password") + [
                {"action": "expect_text", "target": tid("login-error"), "value": "Wrong username or password"},
                {"action": "expect_url", "value": "index.html"}]
        elif "cart" in s and "add" in s:
            steps = login_steps() + [
                {"action": "click", "target": tid(f"add-{pid}")},
                {"action": "expect_text", "target": tid("cart-count"), "value": "1"},
                {"action": "expect_text", "target": tid("toast"), "value": f"Added {name}"}]
        elif any(w in s for w in ("checkout", "buy", "order", "pay")):
            steps = login_steps() + [
                {"action": "click", "target": tid(f"add-{pid}")},
                {"action": "click", "target": tid("cart-link")},
                {"action": "expect_text", "target": tid("cart-total"), "value": price},
                {"action": "click", "target": tid("checkout")},
                {"action": "fill", "target": tid("name"), "value": "Alex Demo"},
                {"action": "fill", "target": tid("email"), "value": "not-an-email" if "invalid email" in s
                 else "alex.demo@example.com"},
                {"action": "fill", "target": tid("address"), "value": "Demo Street 1"},
                {"action": "fill", "target": tid("zip"), "value": "91052"},
                {"action": "click", "target": tid("place-order")}]
            if "invalid email" in s:
                steps += [{"action": "expect_text", "target": tid("error-email"), "value": "valid email"},
                          {"action": "expect_url", "value": "checkout.html"}]
            else:
                steps += [{"action": "expect_url", "value": "confirmation.html"},
                          {"action": "expect_text", "target": tid("thank-you"), "value": "Thank you"},
                          {"action": "expect_text", "target": tid("order-total"), "value": price}]
        elif any(w in s for w in ("search", "find", "look for")):
            term = name.split()[0]
            steps = login_steps() + [
                {"action": "fill", "target": tid("search"), "value": term},
                {"action": "expect_text", "target": "#products", "value": name}]
        else:
            steps = login_steps() + [{"action": "expect_url", "value": "shop.html"},
                                     {"action": "expect_text", "target": tid("welcome"), "value": "Welcome, demo"}]
        return json.dumps({"name": story_name(story), "steps": steps})
