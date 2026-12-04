"""AI test generator: plain-English user story -> structured test steps (LLM) -> pytest + Playwright file.

  qa-generate "As a customer I want to buy a bag of coffee so that I get it delivered" --provider demo
  qa-generate --story-file demo_data/user_stories.md --out tests/generated --provider demo

The LLM never writes Python directly. It returns JSON steps that are validated (allowed actions,
known pages, known selectors), and the Python file is rendered from those steps by code. A step with an
unknown selector is kept but flagged with a comment, and it is located through the self-healing locator.
"""

from __future__ import annotations

import argparse
import re
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

from . import app_map
from .config import Settings
from .llm import LLM, build_llm, parse_json

ACTIONS = {"goto", "fill", "click", "expect_text", "expect_visible", "expect_url"}

SYSTEM = """You are a QA engineer. Turn a user story into ONE end-to-end test for the web app described below.
Use ONLY the pages and selectors listed. Allowed actions:
- {"action": "goto", "page": "<page name>"}
- {"action": "fill", "target": "<selector>", "value": "<text>"}
- {"action": "click", "target": "<selector>"}
- {"action": "expect_text", "target": "<selector>", "value": "<text that must appear>"}
- {"action": "expect_visible", "target": "<selector>"}
- {"action": "expect_url", "value": "<page file, e.g. shop.html>"}
Every test starts with goto. Check the outcome the story asks for with at least one expect_* step.
Reply with JSON only: {"name": "<short_snake_case_name>", "steps": [ ... ]}"""

USER = """App:
{app}

User story:
{story}"""


class InvalidPlan(ValueError):
    pass


@dataclass
class TestPlan:
    __test__ = False  # not a pytest test class

    name: str
    story: str
    steps: list[dict]
    warnings: list[str] = field(default_factory=list)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return (slug or "user_story")[:60]


def validate(raw: dict, story: str) -> TestPlan:
    if not isinstance(raw, dict) or not isinstance(raw.get("steps"), list) or not raw["steps"]:
        raise InvalidPlan("The LLM did not return a list of steps.")
    steps, notes = [], []
    for i, step in enumerate(raw["steps"], start=1):
        action = step.get("action") if isinstance(step, dict) else None
        if action not in ACTIONS:
            raise InvalidPlan(f"Step {i}: unknown action {action!r}.")
        if action == "goto" and step.get("page") not in app_map.PAGES:
            raise InvalidPlan(f"Step {i}: unknown page {step.get('page')!r}.")
        if action in {"fill", "click", "expect_text", "expect_visible"}:
            if not step.get("target"):
                raise InvalidPlan(f"Step {i}: '{action}' needs a target selector.")
            if step["target"] not in app_map.KNOWN_SELECTORS:
                notes.append(f"Step {i}: selector {step['target']!r} is not in the app map; check it.")
        if action in {"fill", "expect_text", "expect_url"} and "value" not in step:
            raise InvalidPlan(f"Step {i}: '{action}' needs a value.")
        steps.append({k: str(v) for k, v in step.items() if k in {"action", "page", "target", "value"}})
    if steps[0]["action"] != "goto":
        raise InvalidPlan("The first step must be 'goto'.")
    if not any(s["action"].startswith("expect") for s in steps):
        raise InvalidPlan("The test has no expect_* step, so it would check nothing.")
    return TestPlan(slugify(str(raw.get("name") or story)), story, steps, notes)


def render(plan: TestPlan) -> str:
    """Turn validated steps into a readable pytest + Playwright test that uses the self-healing locator."""
    story = " ".join(plan.story.replace('"', "'").split())
    uses_re = any(s["action"] == "expect_url" for s in plan.steps)
    lines = [
        '"""Generated from a user story. Review it before relying on it.',
        "",
        textwrap.fill(story, width=100, initial_indent="Story: ", subsequent_indent="       "),
        '"""',
        "",
        *(["import re", ""] if uses_re else []),
        "from playwright.sync_api import expect",
        "",
        "from qa_automation.healing import SelfHealingLocator",
        "",
        "",
        f"def test_{plan.name}(page, base_url, healing_log):",
        "    heal = SelfHealingLocator(page, healing_log)",
    ]
    known = app_map.KNOWN_SELECTORS
    for step in plan.steps:
        action, target, value = step["action"], step.get("target", ""), step.get("value", "")
        if target and target not in known:
            lines.append("    # NOT IN APP MAP: check this selector")
        if action == "goto":
            lines.append(f"    page.goto(base_url + {'/' + app_map.PAGES[step['page']]!r})")
        elif action == "fill":
            lines.append(f"    heal.locate({target!r}).fill({value!r})")
        elif action == "click":
            lines.append(f"    heal.locate({target!r}).click()")
        elif action == "expect_text":
            lines.append(f"    expect(heal.locate({target!r})).to_contain_text({value!r})")
        elif action == "expect_visible":
            lines.append(f"    expect(heal.locate({target!r})).to_be_visible()")
        elif action == "expect_url":
            lines.append(f"    expect(page).to_have_url(re.compile(re.escape({value!r})))")
    return "\n".join(lines) + "\n"


def generate(llm: LLM, story: str) -> TestPlan:
    reply = llm.complete(SYSTEM, USER.format(app=app_map.describe(), story=story.strip()))
    return validate(parse_json(reply, {}), story)


def read_stories(path: Path) -> list[str]:
    """Stories in a Markdown file, separated by '---' lines; '#' heading lines are ignored."""
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"^\s*---\s*$", text, flags=re.MULTILINE)
    stories = ["\n".join(line for line in b.strip().splitlines() if not line.startswith("#")).strip() for b in blocks]
    return [s for s in stories if s]


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Generate a Playwright test from a plain-English user story")
    p.add_argument("story", nargs="?", help="The user story text")
    p.add_argument("--story-file", help="Markdown file with several stories separated by ---")
    p.add_argument("--out", default="tests/generated", help="Folder for the generated test files")
    p.add_argument("--provider", choices=["gemini", "ollama", "demo"], help="Overrides LLM_PROVIDER")
    args = p.parse_args(argv)
    if not args.story and not args.story_file:
        p.error("give a story or --story-file")

    settings = Settings()
    if args.provider:
        settings.provider = args.provider
    llm = build_llm(settings)
    stories = read_stories(Path(args.story_file)) if args.story_file else [args.story]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for story in stories:
        plan = generate(llm, story)
        path = out / f"test_{plan.name}.py"
        path.write_text(render(plan), encoding="utf-8")
        print(f"{path}  ({len(plan.steps)} steps)")
        for warning in plan.warnings:
            print(f"  warning: {warning}")


if __name__ == "__main__":
    main()
