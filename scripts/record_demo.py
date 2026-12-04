"""Record assets/screenshot.png and assets/demo.gif by driving the REAL demo app with Playwright.

It starts the demo shop itself, runs the order flow with the page objects, then runs the "v2" redesign
with the self-healing locator and shows what was healed. Each frame gets a caption bar.

    pip install pillow
    python scripts/record_demo.py
"""

from __future__ import annotations

import io
import json
import tempfile
import warnings
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from qa_automation.healing import SelfHealingLocator
from qa_automation.pages import CartPage, CheckoutPage, LoginPage, ShopPage
from qa_automation.server import start_server

OUT = Path(__file__).resolve().parents[1] / "assets"


def font(size: int):
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def captioned(png: bytes, caption: str) -> Image.Image:
    shot = Image.open(io.BytesIO(png)).convert("RGB")
    bar = 54
    frame = Image.new("RGB", (shot.width, shot.height + bar), (31, 41, 55))
    frame.paste(shot, (0, 0))
    ImageDraw.Draw(frame).text((18, shot.height + 14), caption, fill=(255, 255, 255), font=font(22))
    return frame


def main() -> None:
    server, base = start_server()
    frames: list[tuple[Image.Image, int]] = []
    log_path = Path(tempfile.mkdtemp()) / "healing_log.jsonl"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1100, "height": 640})

        def snap(caption: str, ms: int = 1800) -> None:
            page.wait_for_timeout(300)
            frames.append((captioned(page.screenshot(), caption), ms))

        login = LoginPage(page, base).open()
        snap("1  Page object: LoginPage.open()")
        page.fill(LoginPage.USERNAME, "demo")
        page.fill(LoginPage.PASSWORD, "demo123")
        snap("2  LoginPage.login('demo', 'demo123')")
        page.click(LoginPage.SUBMIT)
        shop = ShopPage(page, base)
        shop.search("a")
        shop.search("")
        shop.add_to_cart("p1")
        shop.add_to_cart("p3")
        snap("3  ShopPage.add_to_cart('p1'), add_to_cart('p3')  ->  cart count 2", 2200)
        page.screenshot(path=str(OUT / "screenshot.png"))
        shop.open_cart()
        snap("4  CartPage: items and total checked (27.75 EUR)")
        CartPage(page, base).checkout()
        checkout = CheckoutPage(page, base)
        checkout.fill("Alex Demo", "not-an-email", "Demo Street 1", "123")
        checkout.place_order()
        snap("5  Validation: invalid email and postal code are rejected", 2200)
        checkout.fill("Alex Demo", "alex.demo@example.com", "Demo Street 1", "91052")
        checkout.place_order()
        snap("6  Order placed: confirmation page with order number", 2200)

        # the redesign: test ids renamed, the old selectors break, the healer repairs and logs them
        page.context.clear_cookies()
        page.evaluate("sessionStorage.clear()")
        healer = SelfHealingLocator(page, log_path, wait_ms=500)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            login = LoginPage(page, base, healer, v2=True).open()
            snap("7  App v2: the button is now 'Sign in' (data-testid changed)", 2200)
            login.login("demo", "demo123")
            ShopPage(page, base, healer, v2=True).add_to_cart("p3", "Sumatra Mandheling")
        healed = [json.loads(line) for line in log_path.read_text().splitlines()]
        short = [(e["broken_selector"].split('"')[1], e["suggested_selector"].split('"')[1]) for e in healed]
        summary = ", ".join(f"{old} -> {new}" for old, new in short)
        snap(f"8  Healed + logged: {summary}", 3500)
        browser.close()
    server.shutdown()

    small = [f.resize((900, int(f.height * 900 / f.width)), Image.LANCZOS) for f, _ in frames]
    palette = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in small]
    palette[0].save(OUT / "demo.gif", save_all=True, append_images=palette[1:],
                    duration=[ms for _, ms in frames], loop=0, optimize=True)
    print(f"Saved {len(frames)} frames to {OUT / 'demo.gif'} and {OUT / 'screenshot.png'}")
    print(json.dumps(healed, indent=1))


if __name__ == "__main__":
    main()
