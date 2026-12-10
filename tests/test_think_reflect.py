import re
from pathlib import Path

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
THINK = ROOT / "skills/think"
REFLECT = ROOT / "skills/reflect"

THINK_METHODS = [
    "premortem", "inversion", "red-team", "second-order",
    "iceberg", "systems-thinking", "causal-loops", "archetypes", "double-loop",
    "bottleneck", "leverage-points", "triz", "pdsa",
    "cynefin", "ooda", "wardley",
    "outside-view", "bayesian-updating", "consider-the-opposite", "intellectual-humility",
    "steelman", "six-hats", "analogy", "socratic",
    "reversible-decisions", "opportunity-cost", "mental-models",
]
THINK_TRIGGERS = {
    "systems-thinking": "systems",
    "bayesian-updating": "bayesian",
    "consider-the-opposite": "opposite",
    "intellectual-humility": "humility",
    "reversible-decisions": "reversible",
}
REFLECT_ROUTINES = ["day", "prep", "week", "decision", "debrief", "patterns"]
REFLECT_METHODS = [
    "ladder-of-inference", "self-distancing", "circle-of-control", "regret-reframing",
    "bias-mirror", "belief-audit", "belief-update-log", "personal-antipatterns",
    "personal-experiments", "values-compass", "theory-in-use", "appreciative-inquiry",
    "personal-philosophy",
]
REFLECT_TRIGGERS = {
    "self-distancing": "distancing",
    "circle-of-control": "control",
    "regret-reframing": "regret",
    "bias-mirror": "bias",
    "belief-audit": "beliefs",
    "belief-update-log": "beliefs",
    "personal-antipatterns": "anti-patterns",
    "personal-experiments": "experiments",
    "values-compass": "values",
    "appreciative-inquiry": "appreciative",
    "personal-philosophy": "philosophy",
}


def frontmatter(path: Path) -> dict:
    match = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    assert match, f"no frontmatter in {path}"
    return yaml.safe_load(match.group(1))


def map_links(skill_md: Path) -> list[str]:
    return re.findall(r"\(references/([a-z0-9-]+)\.md\)", skill_md.read_text(encoding="utf-8"))


@pytest.mark.parametrize("skill,name", [(THINK, "think"), (REFLECT, "reflect")])
def test_frontmatter_budget_and_visibility(skill, name):
    fm = frontmatter(skill / "SKILL.md")
    assert fm["name"] == name
    assert len(fm["description"]) <= 500
    assert "disable-model-invocation" not in fm
    assert fm["argument-hint"].startswith("[")
    policy = yaml.safe_load((skill / "agents/openai.yaml").read_text(encoding="utf-8"))["policy"]
    assert policy["allow_implicit_invocation"] is True
    assert (skill / "LICENSE").is_file()


@pytest.mark.parametrize("skill", [THINK, REFLECT])
def test_skill_md_fits_and_opens_with_run_branch(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 110
    assert text.index("## Run branch") < text.index("## Rules" if skill == REFLECT else "## Map")


def test_think_description_names_every_method():
    desc = frontmatter(THINK / "SKILL.md")["description"].lower()
    for slug in THINK_METHODS:
        assert THINK_TRIGGERS.get(slug, slug).lower() in desc, slug


def test_reflect_description_names_every_routine_and_method():
    desc = frontmatter(REFLECT / "SKILL.md")["description"].lower()
    for slug in REFLECT_ROUTINES + REFLECT_METHODS:
        assert REFLECT_TRIGGERS.get(slug, slug) in desc, slug


def test_think_map_links_each_method_once():
    assert sorted(map_links(THINK / "SKILL.md")) == sorted(THINK_METHODS)


def test_reflect_map_links_each_entry_once():
    expected = REFLECT_ROUTINES + REFLECT_METHODS + ["notes-format"]
    assert sorted(map_links(REFLECT / "SKILL.md")) == sorted(expected)


@pytest.mark.parametrize("slug", THINK_METHODS)
def test_think_method_metadata(slug):
    text = (THINK / f"references/{slug}.md").read_text(encoding="utf-8")
    for marker in ("**Recognize.**", "**Return.**", "**Fits poorly when.**", "**Evidence.**", "**Diagram.**"):
        assert marker in text, marker


@pytest.mark.parametrize("slug", REFLECT_ROUTINES)
def test_reflect_routine_metadata(slug):
    text = (REFLECT / f"references/{slug}.md").read_text(encoding="utf-8")
    assert "**First question.**" in text and "**Save.**" in text


@pytest.mark.parametrize("slug", REFLECT_METHODS)
def test_reflect_method_metadata(slug):
    text = (REFLECT / f"references/{slug}.md").read_text(encoding="utf-8")
    for marker in ("**Purpose.**", "**First question.**", "**Guide.**"):
        assert marker in text, marker


def test_reflect_bridges_name_real_think_methods():
    text = (REFLECT / "SKILL.md").read_text(encoding="utf-8")
    bridges = re.findall(r"`think` → ([a-z0-9-]+)", text)
    assert bridges
    for slug in bridges:
        assert (THINK / f"references/{slug}.md").is_file(), slug


def test_notes_format_settings_example_parses():
    text = (REFLECT / "references/notes-format.md").read_text(encoding="utf-8")
    block = re.search(r"```yaml\n(.*?)```", text, re.S)
    assert block
    settings = yaml.safe_load(block.group(1))
    assert {"vault", "daily", "reflect"} <= set(settings)


def test_reference_links_stay_inside_the_skill():
    for skill in (THINK, REFLECT):
        for path in skill.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            assert "../" not in text, path
            for target in re.findall(r"\]\(([^)#:]+\.md)\)", text):
                assert (path.parent / target).is_file(), f"{path}: {target}"


def test_no_alias_commands_were_added():
    names = [p.stem for p in (ROOT / "commands").glob("*.md")]
    assert not [n for n in names if n.startswith(("think", "reflect", "ooda"))]


def local_denylist() -> list[str]:
    path = Path.home() / ".config/reflect/denylist.txt"
    if not path.is_file():
        return []
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_no_personal_data():
    terms = local_denylist() + [str(Path.home())]
    roots = [THINK, REFLECT, ROOT / "tests/think_reflect_scenarios"]
    for root in roots:
        for path in root.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".yaml", ".py", ".log"}:
                text = path.read_text(encoding="utf-8")
                for term in terms:
                    assert term not in text, f"{path}: {term}"
