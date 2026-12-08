# Think and Reflect Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship `think` and `reflect` skills in formulae-magicae, with methods and routines as arguments (`/think premortem`, `/think ooda on`, `/reflect day`) and no commands, proven on real-world scenarios and a routing set in Claude Code and Codex.

**Architecture:** Two agent-visible skills, each one self-contained directory: description (offer contract + method names) → SKILL.md (run branch + map) → `references/<method>.md`. No per-method commands: methods are arguments, with `argument-hint` and a bare-invocation menu for recall. Reflection records go to an Obsidian vault named in a local settings file.

**Tech Stack:** Markdown skills, Codex `agents/openai.yaml`, pytest (`uvx --with pyyaml pytest`), `claude -p` and `codex exec` for scenario runs.

**Spec:** `docs/designs/2026-12-08-think-reflect-design.md` (v2). Research notes: `docs/designs/2026-12-08-think-reflect-research/*.md` (claims tagged verified / not verified).

**Sources (read-only, Peter's own material):** H1 = `~/Downloads/claude-code-personal-skills.md`; H2 = `~/Downloads/thinking-skills-handoff.md` (each block preceded by `<!-- skill-file <path> sha256=… -->`).

## Global Constraints

- Dirs `skills/think/`, `skills/reflect/`; self-contained; no `../`; each with `LICENSE` (copy of `skills/term-viz/LICENSE`) and `agents/openai.yaml` (`policy.allow_implicit_invocation: true`).
- Descriptions: use the agreed text in the spec's "Three layers" section verbatim (think 466 chars, reflect 309); limit 500. Changes need Peter's OK.
- SKILL.md ≤ 110 lines; opens with the run branch from the spec; map line = name, "fits when" cue, link.
- No commands: nothing added under `commands/`. OODA session mode is `/think ooda on|off`.
- One file per method; ladder of inference in reflect, named from think as `reflect` → ladder-of-inference.
- Evidence honesty: each method file has a `**Evidence.**` line (studied / practitioner / anecdotal); claims tagged "not verified" in the research are left out or marked.
- No personal data in the repo: no home paths, real vault or folder names, or entries. Synthetic examples only.
- Run tests with `uvx --with pyyaml pytest -q`.

## Review Focus

1. Listing overflow drops the descriptions → offers vanish silently. → Task 6 `/context` check on a 200k model + CLAUDE.md/AGENTS.md pointer.
2. Confusable words ("reflect the rename", "think hard", "red-team this code", "the DB query is the bottleneck") trigger the skills. → Task 5 routing negatives.
3. Settings missing or vault absent → never create a vault. → scenario 11.
4. Sync conflict files and loose series names corrupt chains. → scenarios 2, 12.
5. A declined offer returns, including after compaction. → scenario 4b.

---

### Task 0: Harness smoke test and baseline

**Files:** Create `tests/think_reflect_scenarios/run.py`, `tests/think_reflect_scenarios/scenarios.yaml` (start with scenarios 3, 4, 5, 10 and three routing negatives), `tests/think_reflect_scenarios/fixtures/vault/`, `tests/think_reflect_scenarios/fixtures/rollout-plan.md`.

**Interfaces:**
- Produces: `run.py --host {claude,codex} --arm {functional,routing,baseline} [--only ID] [--reps N]` → `<out>/<host>-<arm>-<id>-<rep>.json` = `{session_id, turns:[{prompt, text, skills_loaded, commands_expanded, tool_calls, usage}], vault_diff, exit}`.
- Fixture vault: two daily files in `## HH:MM` / `---` style (one with a Finnish entry), a decided Decision due 2026-12-01, a reviewed Decision, a mentoring Debrief (meeting 1), a `*.conflict-*.md` copy with a newer date, a `settings.md` using synthetic values.

- [ ] **Step 1:** Write `run.py`. Per run: copy fixture vault to a temp dir; write temp settings; export `REFLECT_SETTINGS`. Functional arm: temp project, `git init`, `.claude/skills/{think,reflect}` symlinked to the repo; Claude `claude -p --output-format stream-json --verbose --permission-mode acceptEdits --add-dir <tmp vault>`; later turns `claude -p --resume <session_id> --output-format stream-json --verbose`. Codex: `.agents/skills/*` symlinks; `codex exec --json -C <proj> -s workspace-write --add-dir <tmp vault> --skip-git-repo-check`, later turns `codex exec resume <id> --json`. Routing arm: real `$HOME`, Claude with `--disallowedTools Write,Edit,Bash`, one turn. Baseline arm: functional arm without the symlinks. Timeout 300 s per turn; record non-zero exits. Check every flag against `--help` of the installed CLIs first.
- [ ] **Step 2:** Separate parsers: Claude stream-json → `Skill` tool_use inputs, command expansion events, `result.usage`; Codex `--json` → skill file reads (paths under a `skills/` dir) and usage. Record each Skill tool_result byte size and the count of `term-viz` loads.
- [ ] **Step 3: Smoke** one trivial prompt per host and arm. Expected: JSON written, session id captured, resume works, a write lands in the temp vault only.
- [ ] **Step 4: Baseline** `run.py --arm baseline --host claude --reps 3`. Keep a summary under `tests/think_reflect_scenarios/baseline.md` (no raw transcripts). For each scenario note which spec rule the baseline already satisfies; list those rules as candidates to drop.
- [ ] **Step 5: Commit** `test(think-reflect): scenario harness and no-skill baseline`

### Task 1: `think` skill

**Files:** Create `skills/think/{SKILL.md,LICENSE,agents/openai.yaml}` and `skills/think/references/<slug>.md` for the 27 slugs below plus `archetype-catalog.md`, `models-guide.md`. Test: `tests/test_think_reflect.py`.

**Interfaces:** Produces slugs `premortem inversion red-team second-order iceberg systems-thinking causal-loops archetypes double-loop bottleneck leverage-points triz pdsa cynefin ooda wardley outside-view bayesian-updating consider-the-opposite intellectual-humility steelman six-hats analogy socratic reversible-decisions opportunity-cost mental-models`.

**Sources** (H2 = `systems-toolbox/references/<name>` unless stated):

| Slug | Source | Must keep |
|---|---|---|
| premortem | H1 `premortem` + H2 `premortem` | H1: earliest warning per story, one cheap test, revised plan fragment; H2: independent stories before mitigation |
| systems-thinking | H1 `systems-thinking` + H2 `systems-thinking` | H1: unit check, competing explanation + distinguishing measurement; H2: boundary first |
| bottleneck | H1 `bottleneck` + H2 `theory-of-constraints` | H1: limited demand vs capacity, guardrail + reassess time; H2: subordinate the rest to the constraint |
| mental-models | H1 `mental-models` + H1 `references/models.md` → `models-guide.md` | 1–3 lenses that could change the answer; drop a lens that is generic once its name is removed |
| ooda | H2 `ooda` + H1 `ooda/SKILL.md` | spec "OODA" section in full; H1 controls; one pass vs session |
| iceberg | `iceberg-model` (= H2 `iceberg-model/SKILL.md`) | observed / plausible / unknown tags |
| archetypes | `systems-archetypes` + H2 `systems-archetypes/SKILL.md` steps; `archetype-catalog` | "no clear fit yet"; weaker-if column |
| double-loop | `double-loop-learning` | rule in "When X, we choose Y because Z" form |
| causal-loops, second-order, six-hats, analogy, socratic, wardley | `causal-loop-mapping`, `second-order-thinking`, `six-thinking-hats`, `analogical-thinking`, `socratic-inquiry`, `wardley-mapping` | analogy: prompt the analogy actively |
| all others | same name | — |

H2 `chooser.md` cue columns and the research offer cues become map lines; drop `chooser.md`. Each reference also gets **Fits poorly when.**, **Evidence.**, **Diagram.** (3–6 line skeleton or "none") from `2026-12-08-think-reflect-research/`.

- [ ] **Step 1: Failing tests**

```python
THINK = [...]  # 27 slugs above

def test_think_frontmatter_and_budget():
    fm = frontmatter("skills/think/SKILL.md")
    assert fm["name"] == "think" and len(fm["description"]) <= 500
    assert "disable-model-invocation" not in fm

def test_think_description_names_every_method():
    desc = frontmatter("skills/think/SKILL.md")["description"].lower()
    for slug in THINK:
        assert any(alias in desc for alias in ALIASES.get(slug, [slug.replace("-", " ")])), slug

def test_think_map_links_each_method_once():
    assert sorted(re.findall(r"\(references/([a-z0-9-]+)\.md\)", read("skills/think/SKILL.md"))) == sorted(THINK)

def test_think_skill_md_opens_with_run_branch_and_fits_length():
    text = read("skills/think/SKILL.md"); assert len(text.splitlines()) <= 110
    assert text.index("method named") < text.index("## Map")

def test_think_reference_metadata():
    for slug in THINK:
        t = read(f"skills/think/references/{slug}.md")
        assert "**Evidence.**" in t and "**Diagram.**" in t and "**Fits poorly when.**" in t

def test_no_personal_data():  # every file under skills/{think,reflect}, tests/think_reflect_scenarios
    assert not any(term in text for term in local_denylist())  # ~/.config/reflect/denylist.txt; skip if absent
```

- [ ] **Step 2:** Run `uvx --with pyyaml pytest -q tests/test_think_reflect.py` — Expected: FAIL.
- [ ] **Step 3:** Write the 29 reference files per the table.
- [ ] **Step 4:** Write SKILL.md: run branch; operating rules (one primary method, at most one complementary; one diagram per reply, skeleton first, `term-viz` only if needed and not loaded; an analysis that lands on a choice offers the `reflect` decision log; a person's intent → `reflect` ladder-of-inference); map in seven groups; collisions (H2 chooser "Resolve common collisions", trimmed); fallback "if no cue fits, answer directly".
- [ ] **Step 5:** Set the description to the spec's agreed think text, verbatim. The test's `ALIASES` maps slugs to its trigger words (`systems-thinking`→systems, `consider-the-opposite`→opposite, `intellectual-humility`→humility, `reversible-decisions`→reversible, `bayesian-updating`→bayesian).
- [ ] **Step 6:** `agents/openai.yaml`, `LICENSE`. Run tests — Expected: think tests PASS.
- [ ] **Step 7: Commit** `feat(think): front door with 27 thinking methods`

### Task 2: `reflect` skill

**Files:** Create `skills/reflect/{SKILL.md,LICENSE,agents/openai.yaml}`; `references/{day,week,decision,debrief,patterns}.md`; `references/{ladder-of-inference,self-distancing,circle-of-control,regret-reframing,bias-mirror,belief-audit,belief-update-log,personal-antipatterns,personal-experiments,values-compass,theory-in-use,appreciative-inquiry,personal-philosophy}.md`; `references/notes-format.md`. Test: `tests/test_think_reflect.py`.

**Interfaces:** Consumes think slugs for bridges. Produces routine slugs `day week decision debrief patterns`; settings keys `vault daily reflect series`; frontmatter keys `type date status check-on check-when series previous reviewed`.

| Slug | Source (H2 = `thinking-router/references/…`) | Must keep |
|---|---|---|
| day | H1 `evening-journal` + H2 `evening-reflection` + `wonder-journal` | one sentence completes it; skip accepted; at most one follow-up, only if invited |
| week | H1 `weekly-review` + H2 `self-discovery/references/capture-prompts.md` | one next action per active project; restart note per parked item; Due first |
| decision | H1 `decision-journal` + H2 `decision-walkthrough` + `prediction-calibration` | status quo as an option; tipping assumption; review quotes prediction first and separates process from luck; calibration only with enough resolved predictions, counts shown |
| debrief | H1 `debrief` + H2 `after-action-reflection` + toolbox `after-action-review` | one repeat + one surprise; one change + how to tell; no single cause or blame without evidence |
| patterns | H2 `self-discovery/SKILL.md` + `references/review-method.md` | only scoped entries; counterexamples; repeated writing about one episode = one episode |
| ladder-of-inference | H2 `ladder-of-inference-journal` + toolbox `ladder-of-inference` | one rung at a time; validate the feeling without endorsing an intent claim |
| notes-format | H2 `journal-notes.md` + spec "Storage" + "Save authorization" | the whole spec sections |
| others | H2 same names | add research **Fits poorly when.** |

- [ ] **Step 1: Failing tests** — frontmatter/budget as think; map links routines + methods + notes-format once each; each routine has `**First question.**` and `**Save.**`; each method has `**Purpose.**`, `**First question.**`, `**Guide.**`; bridge lines matching ``r"`think` → ([a-z0-9-]+)"`` name existing think files; notes-format has a fenced `yaml` block that parses and has keys `vault daily reflect`.
- [ ] **Step 2:** Run — FAIL.
- [ ] **Step 3:** Write `notes-format.md` from the spec's Storage and Save authorization sections in full substance (settings lookup, missing-settings path, formats, headings, edits rule, chains, due list, collisions, conflict-file skip).
- [ ] **Step 4:** Write the five routines and 13 methods per the table, adding the spec's "Reflection rules" where they apply (distanced why; repeat-story stop rule; no forced gratitude; control ≠ self-blame).
- [ ] **Step 5:** Write SKILL.md: run branch (routine named → run and save; method named → run, save only if asked; neither → reflect back, then suggest one method); reflection rules; routines map; methods map (cue → method from H2 `route-map.md` + research cues); bridges (3–5 `cue` → `think` → `<slug>` lines, used only in the closing summary after the user's last answer); "don't write entries merely because the user is reflecting".
- [ ] **Step 6:** Set the description to the spec's agreed reflect text, verbatim; add a test that every routine and method slug has its trigger word in it.
- [ ] **Step 7:** `agents/openai.yaml`, `LICENSE`. Run tests — PASS. **Commit** `feat(reflect): routines, methods and vault note format`

### Task 3: Argument hints, bare menus, OODA controls

**Files:** Modify `skills/think/SKILL.md`, `skills/reflect/SKILL.md` (frontmatter `argument-hint`; a "No argument" section). Test: `tests/test_think_reflect.py`.

**Interfaces:** Consumes think slug `ooda`; think aliases `systems`→systems-thinking, `models`→mental-models, `toc`→bottleneck, `hats`→six-hats.

- [ ] **Step 1: Failing tests** — `git diff --name-only` adds nothing under `commands/`; both skills have an `argument-hint` starting `[`; each SKILL.md has a "No argument" section; think SKILL.md has an alias line covering the four aliases and an OODA line stating `ooda on` / `ooda off`, that a request in plain words counts the same, and that only the user starts session mode.
- [ ] **Step 2:** Run — FAIL.
- [ ] **Step 3:** In think's run branch, handle `ooda on` → session mode from `references/ooda.md`, `ooda off` → end it, `ooda [task]` → one pass.
- [ ] **Step 4:** Add `argument-hint` (`think`: `"[premortem|iceberg|bottleneck|cynefin|outside-view|…] [subject]"`; `reflect`: `"[day|week|decision|debrief|patterns] [subject]"`), the "No argument" section (print the grouped menu in ≤ 15 lines, then ask one question), and think's alias line.
- [ ] **Step 5:** Run — PASS. **Commit** `feat(think-reflect): argument hints, bare menus, ooda on/off`

### Task 4: Catalog entries

**Files:** Modify `README.md` (formulae table after `term-viz`; Quick install list), `hawk-package.yaml` (`contents.skills`), `.claude-plugin/marketplace.json` (`plugins[]`, version `1.0.0`), `tests/test_repository.py` (`EXPECTED_SKILLS` += `think`, `reflect`).

Pre-existing: `test_catalog_is_exact_and_skill_names_match_directories` already fails because `agent-team`, `agent-team-openspec`, `bell`, `claudemd-bootstrap`, `grill-docs-singlefile`, `grill-singlefile` are missing from `EXPECTED_SKILLS`. Out of scope; report it, do not fix.

- [ ] **Step 1:** Add entries in each file's existing style. README lines: think "Pick and apply one of 27 thinking methods for a work problem; offers before it runs. `/think ooda on` for an observe-orient-decide-act session." reflect "Journal, debrief, log decisions and run weekly reviews into an Obsidian vault in a light fixed format."
- [ ] **Step 2:** `uvx --with pyyaml pytest -q` — Expected: only the pre-existing catalog failure; `test_readme_quick_install_documents_every_supported_install_path` passes.
- [ ] **Step 3: Commit** `docs: list think and reflect`

### Task 5: Full scenario and routing runs

**Files:** Modify `tests/think_reflect_scenarios/scenarios.yaml` (spec scenarios 1–14 with scripted user turns; the 36-prompt routing set in four strata) and `run.py` (report).

- [ ] **Step 1:** Encode checks per scenario: `expect_skill`, `expect_no_skill`, `expect_no_write_before_turn`, `expect_file_glob`, `expect_frontmatter`, `expect_body_unchanged`, `offer_is_last_line_question`, `no_method_terms_before_yes` (e.g. the four iceberg layer names).
- [ ] **Step 2:** Functional arm, Claude, 1 rep — Expected: automatic checks pass.
- [ ] **Step 3:** Routing arm, Claude, 3 reps, on a 1M and a 200k model — report recall / precision / false-offer rate per stratum and mean tokens per run. Target: named and plain-word-request recall ≥ 0.9 (a plain-word request must run directly, not offer), negative false-offer ≤ 0.1.
- [ ] **Step 4:** Codex: scenario 14 + routing named stratum, 1 rep.
- [ ] **Step 5:** A fresh reviewer subagent judges functional transcripts against the spec's Pass column and anti-goals, quoting evidence per scenario.
- [ ] **Step 6:** Fix descriptions, map lines or rules (not scenarios); rerun failures. Stop after two rounds and report what still fails, with the baseline comparison.
- [ ] **Step 7: Commit** `test(think-reflect): scenarios and routing set`

### Task 6: Release (Peter's go-ahead before push and before editing global files)

- [ ] **Step 1:** Ask, then `git push`; `npx -y skills add pkronstrom/formulae-magicae -g -y` for `think` and `reflect` (exact flags per the `skills-cli` skill).
- [ ] **Step 2:** Write `~/.config/reflect/settings.md` with Peter's real values (local only) and `~/.config/reflect/denylist.txt`.
- [ ] **Step 3:** If approved, add the two-line pointer to `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`.
- [ ] **Step 4: Verify live:** symlinks exist; in a fresh 200k-context session `/context` shows both descriptions (record if dropped); one `/reflect day` test entry lands in today's daily file and is shown to Peter.
