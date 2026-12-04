"""AI test generator: validation of LLM steps, rendering, and the committed generated tests."""

import pytest

from qa_automation.config import REPO_ROOT
from qa_automation.demo import DemoLLM
from qa_automation.testgen import InvalidPlan, generate, read_stories, render, validate

STORIES = read_stories(REPO_ROOT / "demo_data" / "user_stories.md")


def test_story_file_has_four_stories():
    assert len(STORIES) == 4 and STORIES[0].startswith("As a customer, I want to buy")


@pytest.mark.parametrize("story", STORIES)
def test_committed_generated_tests_are_up_to_date(story):
    plan = generate(DemoLLM(), story)
    path = REPO_ROOT / "tests" / "generated" / f"test_{plan.name}.py"
    assert path.read_text(encoding="utf-8") == render(plan), f"re-run qa-generate for {path.name}"


def test_rendered_test_is_valid_python():
    source = render(generate(DemoLLM(), STORIES[0]))
    compile(source, "generated.py", "exec")
    assert "def test_buy_a_bag_of_colombia_huila(page, base_url, healing_log):" in source


@pytest.mark.parametrize("raw, error", [
    ({"steps": []}, "list of steps"),
    ({"steps": [{"action": "hack"}]}, "unknown action"),
    ({"steps": [{"action": "goto", "page": "admin"}]}, "unknown page"),
    ({"steps": [{"action": "click", "target": "#x"}]}, "first step must be 'goto'"),
    ({"steps": [{"action": "goto", "page": "login"}, {"action": "click", "target": "#x"}]}, "no expect"),
    ({"steps": [{"action": "goto", "page": "login"}, {"action": "fill", "target": "#x"}]}, "needs a value"),
])
def test_invalid_llm_plans_are_rejected(raw, error):
    with pytest.raises(InvalidPlan, match=error):
        validate(raw, "story")


def test_unknown_selector_is_kept_but_flagged():
    plan = validate({"name": "x", "steps": [{"action": "goto", "page": "shop"},
                                            {"action": "expect_visible", "target": "#banner"}]}, "story")
    assert "not in the app map" in plan.warnings[0]
    assert "# NOT IN APP MAP" in render(plan)


def test_code_injection_in_values_stays_a_string():
    plan = validate({"name": "x", "steps": [
        {"action": "goto", "page": "login"},
        {"action": "fill", "target": '[data-testid="username"]', "value": "'); import os; os.system('x') #"},
        {"action": "expect_url", "value": "index.html"}]}, "story")
    source = render(plan)
    compile(source, "generated.py", "exec")
    assert "\nimport os" not in source and "    import os" not in source
