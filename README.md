# 🧪 AI Test Automation: Playwright + Appium

**Service: Web and mobile app automation.** End-to-end tests for a web shop with **Playwright (Python)** and the **page-object pattern**, plus two AI features: a **test generator** that turns a plain-English user story into a runnable test, and a **self-healing locator** that repairs a broken selector after a UI change and logs the fix. An **Appium** example covers Android.

![Demo](assets/demo.gif)

*Recorded from the real demo app with `scripts/record_demo.py`: page objects drive the order flow, then the "v2" redesign breaks two selectors and the self-healing locator repairs and logs them.*

## The business problem

"Every release, someone clicks through login, cart and checkout by hand", "Our tests broke again because a developer renamed a button", "We have user stories, but nobody has time to turn them into tests." Manual regression testing is slow and gets skipped. Brittle selectors make automated tests fail for the wrong reasons. This project shows a test suite that is easy to maintain, starts from the user stories the team already writes, and survives small UI changes without hiding them.

## What it does

1. **A small fictional web shop** (`demo_app/`, "Lumen Coffee Roasters") is served locally: login, search, cart, checkout with form validation, and a confirmation page.
2. **Playwright end-to-end tests** use **page objects** (`LoginPage`, `ShopPage`, `CartPage`, `CheckoutPage`): tests describe behaviour, and the page objects hold the selectors.
3. **AI test generator:** user story → LLM returns **structured JSON steps** using only selectors from an app map → steps are **validated** → a pytest/Playwright file is **rendered by code**, never by the LLM.
4. **Self-healing locator:** if a selector matches nothing, it scores every visible element against the old selector and a hint, uses the best match above a threshold, and **logs the suggestion** to `healing_log.jsonl` with alternatives. Below the threshold it fails with the closest candidates.
5. **Mobile:** Appium (Python) page objects and tests for Android's ApiDemos sample app, with a setup guide (not run in CI, see below).
6. **CI** runs all web tests headless in Chromium, regenerates the tests from the stories, and uploads screenshots of failed tests.

## Architecture

```mermaid
flowchart LR
    US([User story<br/>plain English]) --> G[LLM: JSON test steps<br/>only app-map selectors]
    M[(App map<br/>pages + stable test ids)] --> G
    G --> V{Validate steps<br/>actions, pages, expects}
    V -->|invalid| X([Rejected with reason])
    V -->|ok| R[Render pytest file<br/>by code]
    R --> T[tests/generated/]
    H[tests/ hand-written<br/>page objects] --> P
    T --> P[pytest + Playwright<br/>headless Chromium]
    P --> A[(Demo shop<br/>local server)]
    P --> S{Selector found?}
    S -->|no| SH[Self-healing locator<br/>score elements → best match]
    SH --> L[(healing_log.jsonl)]
    MOB[Appium tests<br/>Android ApiDemos] -.->|manual, needs emulator| E([Android emulator])
```

![Screenshot](assets/screenshot.png)

| Part | File | What it does |
|---|---|---|
| Demo web app | `demo_app/` | Fictional coffee shop (HTML + JS). `?v=2` simulates a redesign with renamed test ids |
| Page objects | `src/qa_automation/pages/` | One class per page; `BasePage.el()` can use the self-healing locator |
| Self-healing | `src/qa_automation/healing.py` | Collect visible elements, score them, use the best match, log it to JSONL |
| Test generator | `src/qa_automation/testgen.py` | Story → validated JSON steps → rendered test file (`qa-generate`) |
| App map | `src/qa_automation/app_map.py` | Pages and stable selectors the generator may use |
| LLM + demo | `src/qa_automation/llm.py`, `demo.py` | Gemini / Ollama / offline rule-based generator |
| Server | `src/qa_automation/server.py` | Serves the demo app (`qa-demo-app`, and a free port in tests) |
| Web tests | `tests/` | Login, shop and cart, checkout, self-healing, generator, plus `tests/generated/` |
| Mobile | `mobile/` | Appium page objects, 3 tests, [setup guide](mobile/GUIDE.md) |

## Setup

Requires Python 3.10+.

```bash
git clone https://github.com/MahnoorGhalib/ai-test-automation.git
cd ai-test-automation
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m playwright install chromium
cp .env.example .env               # Windows: copy .env.example .env
```

The LLM is only needed for **generating** tests. Running the tests needs no LLM and no key. Pick **one** in `.env`:

| Option | Cost | Steps |
|---|---|---|
| **Gemini** (default) | Free tier | Get a key at [Google AI Studio](https://aistudio.google.com/apikey) and set `GOOGLE_API_KEY` |
| **Ollama** | Free, runs locally | Install [Ollama](https://ollama.com), run `ollama pull llama3.1:8b`, then set `LLM_PROVIDER=ollama` |
| **Demo** | Free, offline | Set `LLM_PROVIDER=demo` (rule-based: login, wrong password, search, add to cart, checkout) |

> Only the user story and the app map (page names and selectors) are sent to the LLM. Gemini's free tier is for demo stories only, because Google may use free-tier prompts to improve its products. For a client's internal app, use **Ollama**.

## Usage

```bash
qa-demo-app                                     # open http://127.0.0.1:8000/index.html (login: demo / demo123)
pytest -q                                       # all web tests, headless
HEADED=1 SLOWMO=300 pytest tests/test_checkout.py    # watch the browser (Windows: set HEADED=1 first)
qa-generate "As a customer, I want to add Colombia Huila to my cart" --provider demo
qa-generate --story-file demo_data/user_stories.md --out tests/generated --provider demo
python scripts/record_demo.py                   # re-record the GIF and screenshot
```

A generated test (from the first story in `demo_data/user_stories.md`):

```python
def test_buy_a_bag_of_colombia_huila(page, base_url, healing_log):
    heal = SelfHealingLocator(page, healing_log)
    page.goto(base_url + '/index.html')
    heal.locate('[data-testid="username"]').fill('demo')
    heal.locate('[data-testid="password"]').fill('demo123')
    heal.locate('[data-testid="login-button"]').click()
    heal.locate('[data-testid="add-p2"]').click()
    heal.locate('[data-testid="cart-link"]').click()
    expect(heal.locate('[data-testid="cart-total"]')).to_contain_text('12.00 EUR')
    ...
    expect(heal.locate('[data-testid="order-total"]')).to_contain_text('12.00 EUR')
```

A self-healing log entry from the v2 redesign (shortened):

```json
{"broken_selector": "[data-testid=\"add-p3\"]", "hint": "add to cart button Sumatra Mandheling p3",
 "suggested_selector": "[data-testid=\"add-to-cart-p3\"]", "score": 0.83,
 "element": "<button> testid=\"add-to-cart-p3\", aria=\"Add Sumatra Mandheling to cart\", text=\"Add to cart\"",
 "alternatives": [{"selector": "[data-testid=\"product-p3\"]", "score": 0.661}, {"selector": "[data-testid=\"add-to-cart-p1\"]", "score": 0.582}]}
```

## Tests

```bash
pytest -q          # 38 web tests, headless Chromium, no API key needed
ruff check .
```

- **Login:** valid login; wrong password, unknown user and empty fields show the right error; the shop redirects to login when logged out.
- **Shop and cart:** 5 products, search filter and "no results", cart counter and message, cart items and total (40.00 EUR), removing the last item disables checkout.
- **Checkout:** full order flow with order number and total; each of the 4 invalid fields blocks the order with its message.
- **Self-healing:** the old selector really breaks in v2; page objects with the healer still log in and add the **right** product; exactly the 2 broken selectors are logged with the right replacements; working selectors are never healed; unrelated selectors fail with the closest candidates; scoring prefers the matching product.
- **Generator:** the committed generated tests match a fresh generation; output is valid Python; 6 kinds of invalid LLM plans are rejected; unknown selectors are flagged; code injection in values stays a string.
- **Generated tests:** the 4 tests in `tests/generated/` run against the app like any other test.

**Not run in CI:** the Appium tests in `mobile/`. They need an Android emulator and an Appium server, and **have not been run against a device yet**. They are lint-checked only. Live Gemini/Ollama generation was not tested either.

## Design decisions

- **Page objects + test ids.** Tests read like user actions. Selectors live in one place and use `data-testid`, which is the most stable choice.
- **The LLM writes data, not code.** It returns JSON steps that are validated against allowed actions, known pages and the app map. The Python file is rendered by code, with values inserted via `repr()`, so a bad or malicious answer can't inject code.
- **Healing is visible, not silent.** Every healed selector raises a warning and a JSONL log entry with the score and alternatives, so the page object gets fixed. A threshold stops "healing" to a random element.
- **Wait before healing.** The locator first waits for the original selector (2.5 s by default), so a slow page load isn't mistaken for a broken selector.
- **Own fixtures, no plugins.** `conftest.py` starts the demo server on a free port and manages the browser, with screenshots on failure, using only `playwright` and `pytest`.

## Limitations

- Healing compares attributes and text. It can't understand a complete redesign, and a wrong match is possible, which is why it is logged and has a threshold.
- The generator only knows the elements in the app map. For a client's app, the map is built once (by hand or by crawling the pages).
- The demo LLM handles only a few story types. Real stories need Gemini or Ollama, and generated tests should always be reviewed.
- Mobile tests are written but not yet run on a device or emulator.

## License

MIT, © 2026 Mahnoor Ghalib

---

**Work with me:** I build AI agents, chatbots and automations like this one for businesses. See my profile: https://github.com/MahnoorGhalib
