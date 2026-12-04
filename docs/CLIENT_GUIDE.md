# Client guide: AI Test Automation

## 30-second pitch

> "I automate the clicking you do before every release: login, search, cart, checkout, on web and Android. The tests run automatically on every code change and show a screenshot when something breaks. You can write a user story in plain English and get a test for it, and when a developer renames a button, the tests don't just fall over: they find the new button and tell you exactly what changed."

## Who it is for

- **Online shops and SaaS teams** who test the same flows by hand before every release
- **Agencies** that maintain client websites and want proof that nothing broke
- **Teams with user stories** in Jira or similar, who want tests that match them
- **App teams** that also need Android checks

## Questions clients ask

**"What do you need from us?"**
A test environment (staging) URL, a test account, and your most important user journeys. Stable test ids (`data-testid`) on buttons and fields help a lot; I can show your developers how to add them.

**"Will the tests break whenever the design changes?"**
Less often. The tests use stable ids, and the self-healing locator finds a renamed element and logs the change. Big redesigns still need test updates, and the log shows exactly which ones.

**"Can the AI write all our tests?"**
It writes a good first draft from a user story, using only elements it knows exist. A person should review each generated test. The value is speed, not skipping the review.

**"Does it work in our CI (GitHub, GitLab, Azure DevOps)?"**
Yes. It's plain Python + pytest, and it runs headless in any CI. Screenshots of failures are saved automatically.

**"And mobile?"**
The Appium part tests Android apps with the same structure. It needs an emulator or real devices (or a device cloud). I set that up separately.

**"Is our app or data sent to an AI company?"**
Only the user story and the list of page elements are sent, and only when generating tests, not when running them. With a local model (Ollama), nothing leaves your network.

## Demo script (2 minutes)

1. Run `qa-demo-app` and show the fictional shop: login, add coffee to the cart, checkout.
2. Run `HEADED=1 SLOWMO=300 pytest tests/test_checkout.py`: the browser fills the form by itself, including the validation errors.
3. Run `pytest -q`: 38 tests pass in about 10 seconds.
4. Show the "v2" redesign (`index.html?v=2`): the button is now "Sign in". Run `pytest tests/test_self_healing.py` and open the healing log: `login-button → sign-in-button`.
5. Generate a test live: `qa-generate "As a customer, I want to add Colombia Huila to my cart" --provider demo`, open the file, then run it.
