"""Self-healing locator: when a selector breaks after a UI change, suggest the best matching element and log it.

    heal = SelfHealingLocator(page)
    heal.locate('[data-testid="login-button"]', "log in button").click()

1. Try the selector. If it matches, use it (nothing else happens).
2. If it matches nothing, collect the visible elements on the page (tag, test id, id, name, aria-label,
   placeholder, text) and score each one against the broken selector and the human hint.
3. Use the best match if its score is above the threshold, and write the suggestion to a JSONL log so a
   person can fix the test. Below the threshold, fail with the top 3 candidates in the error message.

The healing is a safety net for the test run, not a silent fix: every healed selector is logged and
reported as a warning, so the page object can be updated.
"""

from __future__ import annotations

import json
import re
import warnings
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeout

COLLECT_JS = """() => {
  const out = [];
  const els = document.querySelectorAll('a,button,input,select,textarea,[data-testid],[role],[aria-label],[id],[name]');
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    out.push({tag: el.tagName.toLowerCase(), testid: el.getAttribute('data-testid') || '', id: el.id || '',
              name: el.getAttribute('name') || '', aria: el.getAttribute('aria-label') || '',
              placeholder: el.getAttribute('placeholder') || '',
              text: (el.innerText || el.value || '').trim().replace(/\\s+/g, ' ').slice(0, 80)});
  }
  return out;
}"""

ATTRS = ("testid", "id", "name", "aria", "placeholder", "text")


class HealingFailed(AssertionError):
    """No element was similar enough to the broken selector."""


@dataclass
class Candidate:
    selector: str
    score: float
    tag: str
    description: str


def tokens(text: str) -> set[str]:
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return {t for t in re.split(r"[^a-z0-9]+", text.lower()) if t and t not in {"data", "testid", "the", "a"}}


def selector_values(selector: str) -> str:
    """The meaningful part of a selector: '[data-testid="add-p1"]' -> 'add-p1', '#login' -> 'login'."""
    quoted = re.findall(r"""["']([^"']+)["']""", selector)
    hashes = re.findall(r"#([\w-]+)", selector)
    return " ".join(quoted + hashes) or selector


def build_selector(el: dict) -> str:
    if el["testid"]:
        return f'[data-testid="{el["testid"]}"]'
    if el["id"]:
        return f'[id="{el["id"]}"]'
    if el["name"]:
        return f'{el["tag"]}[name="{el["name"]}"]'
    if el["aria"]:
        return f'{el["tag"]}[aria-label="{el["aria"]}"]'
    return f'{el["tag"]}:has-text("{el["text"][:40]}")'


def score_candidate(broken: str, hint: str, el: dict) -> float:
    target = selector_values(broken)
    values = [el[a] for a in ATTRS if el[a]]
    if not values:
        return 0.0
    similarity = max(SequenceMatcher(None, target.lower(), v.lower()).ratio() for v in values)
    wanted = tokens(target) | tokens(hint)
    have = set().union(*(tokens(v) for v in values)) | {el["tag"]}
    overlap = len(wanted & have) / len(wanted) if wanted else 0.0
    bonus = 0.05 if ("button" in hint.lower() and el["tag"] == "button") or (
        any(w in hint.lower() for w in ("field", "box", "input")) and el["tag"] in ("input", "textarea")) else 0.0
    return round(0.55 * similarity + 0.45 * overlap + bonus, 3)


class SelfHealingLocator:
    def __init__(self, page: Page, log_path: str | Path = "healing_log.jsonl", threshold: float = 0.45,
                 wait_ms: int = 2500):
        self.page = page
        self.wait_ms = wait_ms  # give the page time to load before deciding a selector is broken
        self.log_path = Path(log_path)
        self.threshold = threshold
        self.healed: dict[str, Candidate] = {}

    def candidates(self, selector: str, hint: str = "") -> list[Candidate]:
        found = []
        self.page.wait_for_load_state()
        for el in self.page.evaluate(COLLECT_JS):
            css = build_selector(el)
            desc = f'<{el["tag"]}> ' + ", ".join(f'{a}="{el[a]}"' for a in ATTRS if el[a])[:120]
            found.append(Candidate(css, score_candidate(selector, hint, el), el["tag"], desc))
        unique = {c.selector: c for c in sorted(found, key=lambda c: c.score)}  # keep best per selector
        return sorted(unique.values(), key=lambda c: -c.score)

    def locate(self, selector: str, hint: str = "") -> Locator:
        locator = self.page.locator(selector)
        try:
            locator.first.wait_for(state="attached", timeout=self.wait_ms)
            return locator
        except PlaywrightTimeout:
            pass
        if selector in self.healed:
            return self.page.locator(self.healed[selector].selector)
        ranked = self.candidates(selector, hint)
        best = ranked[0] if ranked else None
        if best is None or best.score < self.threshold:
            top = "; ".join(f"{c.selector} ({c.score})" for c in ranked[:3]) or "no elements found"
            raise HealingFailed(f"Selector {selector!r} ({hint}) matches nothing and no good replacement was "
                                f"found. Closest: {top}")
        self.healed[selector] = best
        self._log(selector, hint, best, ranked[1:3])
        warnings.warn(f"Self-healing: {selector!r} -> {best.selector!r} (score {best.score}). Update the page object.",
                      stacklevel=2)
        return self.page.locator(best.selector)

    def _log(self, selector: str, hint: str, best: Candidate, runners_up: list[Candidate]) -> None:
        entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "url": self.page.url,
                 "broken_selector": selector, "hint": hint, "suggested_selector": best.selector,
                 "score": best.score, "element": best.description,
                 "alternatives": [asdict(c) for c in runners_up]}
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
