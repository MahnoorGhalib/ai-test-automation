# Interview guide: AI Test Automation

## 30-second summary

> "A Playwright Python suite for a demo shop with page objects and data-testid selectors: 38 tests covering login, cart, checkout validation, self-healing and the generator, running headless in CI with screenshots on failure. Two AI parts: a generator where the LLM returns JSON steps limited to an app map, which are validated and rendered to a pytest file by code, and a self-healing locator that scores visible elements against a broken selector, uses the best match above a threshold, and logs it. Plus Appium page objects and tests for Android ApiDemos, documented but not run in CI."

## Code walk-through

**`conftest.py`**: `base_url` starts a `ThreadingHTTPServer` on port 0 (a free port) for the session. `browser` is session-scoped (`HEADED`, `SLOWMO` env vars). `page` gets a new context per test, so each test is isolated (sessionStorage is per context). A `pytest_runtest_makereport` hookwrapper stores the result on the item, and the `page` fixture saves a screenshot when the call phase failed.

**`pages/`**: `BasePage` builds URLs (adds `?v=2` for the redesign), and `el(selector, hint)` returns `page.locator(selector)`, or `healer.locate(...)` if a healer is attached. Subclasses define selectors as class constants and expose actions (`login`, `add_to_cart`, `fill`, `place_order`) and reads (`items`, `total`, `error`).

**`healing.py`**
- `locate`: waits up to `wait_ms` for the original selector. If it never attaches, it uses the cache, or `candidates()`.
- `candidates`: one `page.evaluate` collects visible elements with tag, test id, id, name, aria-label, placeholder and text, and builds a stable selector for each (test id > id > name > aria > text).
- `score_candidate` = 0.55 × the best `SequenceMatcher` ratio between the old selector's value and any attribute, + 0.45 × token overlap (selector value + hint vs. element tokens), + a small tag bonus (a button hint → button).
- Above `threshold` (0.45): cache it, append to the JSONL log (with the top 2 alternatives), and `warnings.warn`. Below: raise `HealingFailed` with the closest 3.

**`testgen.py`**: the prompt has the allowed actions and `app_map.describe()`. `validate` checks the actions, pages, required fields, that the first step is `goto` and that there is at least one `expect_*`, and flags unknown selectors. `render` writes the code with `repr()` for every value, imports `re` only if needed, and wraps the story in the docstring. `read_stories` splits a Markdown file on `---`.

**`mobile/`**: the `driver` fixture uses `UiAutomator2Options` and skips without `APPIUM_SERVER` or the APK. Page objects use resource ids and `UiScrollable(...).scrollIntoView(UiSelector().text(...))`, with explicit waits via `WebDriverWait`.

## Likely questions

**Why page objects?**
Selectors change, test intent doesn't. One change in a page object fixes every test that uses it, and the tests stay readable.

**Isn't self-healing dangerous? It could click the wrong thing.**
That's why there's a threshold, a hint, and logging of every heal with alternatives. The test still asserts the outcome (for example the right product name in the toast), so a wrong heal fails the test. In a pipeline I'd make healed runs pass with a warning and open a ticket to update the selector.

**Why not let the LLM write the Python directly?**
It could invent selectors, imports or anything else. Structured steps can be validated, are deterministic to render, and are safe from injection. A test proves that a malicious value stays a string.

**How do you avoid flaky tests?**
Playwright auto-waits, web-first assertions (`expect(...).to_have_text`), stable test ids, an isolated context per test, no fixed sleeps, and a local server with deterministic data. In CI: retries only to *detect* flakiness, not to hide it.

**How would you scale this for a real client?**
Run in parallel with `pytest-xdist`, run across Chromium/Firefox/WebKit, use API calls for setup (log in via API, then UI only for what's being tested), keep test data per run, add visual regression for key pages, and use a device cloud for Appium.

**Playwright vs. Selenium?**
Playwright has auto-waiting, browser contexts for isolation, tracing and a fast headless mode, all with one install. Selenium has the broadest ecosystem, and Appium builds on the WebDriver protocol, which is why the mobile part uses Appium.
