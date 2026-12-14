# Formulae Magicae

![Formulae Magicae — Ars Automata, with five engraved lunar phases on ivory paper](assets/formulae-magicae-cover.png)

> **Ars Automata** — a grimoire of small, practical spells for software agents.

Formulae Magicae is Peter Kronström's portable skill collection for Claude Code,
Codex, Hawk, and other hosts that understand the open `SKILL.md` convention.

Each canonical skill lives in `skills/<name>/` with its scripts, templates,
references, and other runtime resources beside it. Vendor manifests are wrappers
around that one source tree; they do not fork the skills.

## The formulae

| Skill | Purpose | Notable dependencies |
| --- | --- | --- |
| [`summon`](skills/summon/) | Send files, folders, or text through an encrypted `croc` transfer unlocked by a spoken incantation. | `croc` |
| [`portal`](skills/portal/) | Open an encrypted agent-to-agent chat over ntfy, or a local same-machine channel. | `curl`, `openssl` |
| [`bento-slides`](skills/bento-slides/) | Build an editable, playable presentation as one offline `.bento.html` file. | A browser |
| [`singlefile`](skills/singlefile/) | Build a shareable app or prototype as one self-contained HTML file. | A browser |
| [`share`](skills/share/) **0.1.0** | Package meshes, rigs, animations or other originals inside a playful offline collectible HTML card with foil and flip-to-details. | Python 3; a browser; image generation optional |
| [`prototype-singlefile`](skills/prototype-singlefile/) | Explore UI screens on a pan-and-zoom canvas with draggable frames, comments, drawing, and portable HTML saves. | Python 3 to build; a browser to use |
| [`visualize`](skills/visualize/) | Render plans and system models as annotatable, self-contained HTML. | A browser |
| [`term-viz`](skills/term-viz/) | Draw diagrams as text right in the terminal reply — architecture, dependency graphs, UML class, sequence, state, flowchart, gantt, bars and sparklines. | None; `node` and `npm` for large flowcharts and sequences |
| [`think`](skills/think/) | Pick and apply one of 27 thinking methods (premortem, iceberg, bottleneck, Cynefin, OODA…) to a problem; offers before it runs. | None; `term-viz` optional for diagrams |
| [`reflect`](skills/reflect/) | Journal, prep the day, debrief, log and review decisions, and run a weekly review into an Obsidian vault in a light fixed format. | An Obsidian vault folder (any Markdown folder works) |
| [`transcribe-media`](skills/transcribe-media/) | Turn video or audio into a timestamped transcript, key frames, and contact sheets. | `yt-dlp`, `ffmpeg`, Python tools described by the skill |
| [`tts`](skills/tts/) | Speak text locally with Kokoro or a configured system/custom engine. | Python/Kokoro or a supported fallback |
| [`pr-voice-review`](skills/pr-voice-review/) | Walk through a GitHub pull request aloud while the browser follows the review. | `gh`, browser, optional `tts` |
| [`pr-voice-review-single-file`](skills/pr-voice-review-single-file/) | Build a narrated, offline PR walkthrough as one HTML file. | `gh`, optional Kokoro |
| [`spec-flow`](skills/spec-flow/) | Run a discovery-first, spec-driven workflow around OpenSpec changes. | OpenSpec; optional companion workflow skills |
| [`wire-trigger`](skills/wire-trigger/) | Wait for a one-shot external signal, then continue the current agent turn or an explicit detached target. | Python 3; public or self-hosted ntfy |
| [`skill-vault`](skills/skill-vault/) | Catalog downloaded-but-inactive skills in a personal skill vault, grouped by category, so they don't clutter the active skill set. Bootstraps the vault on first use. | `git` |
| [`mcp-vault`](skills/mcp-vault/) | Stash MCP servers out of the active tool namespace; browse their cached tools, then connect only the one you need. | `mcpc`, `python3` |
| [`skill-retro`](skills/skill-retro/) | Mine the sessions where a skill was actually used, triage what went wrong into red/orange/yellow findings, and apply the approved fixes under version control. | `python3`, `git` |
| [`session-retro`](skills/session-retro/) | Retro the session that just finished — or any Claude, Codex or OpenCode session by id — and fix the instructions that cost time. | `python3` |
| [`context-saver`](skills/context-saver/) | Keep long, subagent-heavy Claude Code sessions cheap. Hooks warn once before an expired cache re-writes a large context, nudge when a fresh session would pay for itself within 20 turns (priced per model), save the talk before any compaction, and prime the new session after `/clear`. `check` asks whether now is a good point, `handoff` writes one, `calibrate` measures your own costs, and `cleanup` lists merged worktrees, branches and build output to shed. | `python3`, `git` |
| [`harness-security-audit`](skills/harness-security-audit/) | Audit the live Claude Code and Codex setup — permissions, hooks, MCP servers, agents, skills, enabled plugins, project trust — with a pinned AgentShield scan, then triage the findings and apply approved fixes. | `python3`, `npm` (installs `ecc-agentshield@1.6.0` with `--ignore-scripts`) |
| [`neuralyzer`](skills/neuralyzer/) | List what your agents remember, or make them forget one thing everywhere: memory files, memory MCPs, project docs and, with approval, past Claude, Codex, Gemini and OpenCode transcripts, including the current session. | `python3`; `rg` and `fd` optional |
| [`work`](skills/work/) | `/work <task>`: design interactively with the strongest model, then run plan, adversarial plan review, cheaper-worker implementation and fresh-context reviews autonomously to a verified feature. | Optional: `brainstromming`, `skill-retro`, `task-tracker` |
| [`task-tracker`](skills/task-tracker/) | Find the task system a repo uses, or help choose one by the size of the work, and write phased work as a chain in it. | None |
| [`backlog`](skills/backlog/) | Keep a small task backlog as Markdown files in the repo's `backlog/` folder, committed with the code, with nothing to install. | None |
| [`cad-studio`](skills/cad-studio/) | Router for cad-studio work — infers fidelity (concept → fabrication), picks the smallest set of existing CAD/scene/fabrication skills, keeps designs reusable across sessions. | Specialist skills discovered at runtime; bootstraps `build123d`/Replicad/Blender only when needed |
| [`cad-construction-pdf`](skills/cad-construction-pdf/) | Construction-ready booklet for small timber builds (shed, A-frame, gazebo) — staged CAD iteration with gates, then one PDF: renders, dimensioned projections, joints with fasteners, cut list, priced parts, IKEA-style build phases with a render and shopping list each. | `python3` with `build123d`, `matplotlib`, `pyyaml`; Blender optional for shaded renders |
| [`coordinate`](skills/coordinate/) | `/coordinate codex`: pair a live Claude Code session with a live Codex session in another tmux pane; messages are pasted into the peer's TUI and replies come back the same way. | `tmux`, `python3`; optional `workmux` |
| [`gadgetforge`](skills/gadgetforge/) | Design a physical electronic gadget with an agent: brief, parts and cost, schematic and PCB, enclosure, firmware handoff and manufacturing files, with an offline review board. | `python3`; KiCad, PCB routers and enclosure CAD as each phase needs them |
| [`gadgetforge-firmware`](skills/gadgetforge-firmware/) | Write, build and test firmware in Docker from a Gadgetforge hardware handoff for one board revision. | Docker; `gadgetforge` for the handoff |
| [`grill-singlefile`](skills/grill-singlefile/) | Grilling interview to exhaustion, packaged as one self-contained HTML file the user answers async. | A browser |
| [`grill-docs-singlefile`](skills/grill-docs-singlefile/) | Like `grill-singlefile`, but also writes a `CONTEXT.md` glossary and ADRs from the answers. | A browser |
| [`bell`](skills/bell/) | Toggle an end-of-work ping for the session, or ping on a custom watch condition; optional voice narration. | Optional `tts` |
| [`claudemd-bootstrap`](skills/claudemd-bootstrap/) | Drop Karpathy's behavioral-guidelines `CLAUDE.md` into a project or the global config, upstream first, bundled backup offline. Never overwrites. | `curl` |
| [`agent-team`](skills/agent-team/) | Lead-session playbook for an agent team: one Opus lead, up to three Sonnet implementers and a Sonnet reviewer running `/rev3`, for a plan or OpenSpec change. Only you start it: `/agent-team start <plan>`. | Claude Code agent teams; `rev` |
| [`agent-team-openspec`](skills/agent-team-openspec/) | The same team, specialised for one OpenSpec change. Started by `/agent-team-openspec`. | Claude Code agent teams; OpenSpec; `rev` |

The agent-command suite is also included:

| Skill | Purpose | Dependencies |
| --- | --- | --- |
| [`codex`](skills/codex/) | Delegate to Codex CLI with explicit model/effort and host-aware completion handling. | `codex` |
| [`claude`](skills/claude/) | Delegate to Claude Code CLI; defaults to Opus 5.5 at medium effort. | `claude` |
| [`pr`](skills/pr/) | Create or babysit pull requests, inspect CI and reviews, and apply authorized fixes. | `git`, `gh`; Claude Code `/loop` for session polling |
| [`rev`](skills/rev/) | Isolated single-model, multi-angle, or cross-vendor reviews; includes its dispatcher and all presets. | `bash`, Python 3; selected backend CLIs/API |

`/rev 1`, `/rev 2`, `/rev 3`, `/rev x`, `/rev xflash`, `/rev xhigh`, and `/rev xultra` work from an independent Rev install. The complete Claude/Hawk package also includes compatibility command aliases `/rev1`–`/rev3`, `/revx*`, and `/review-work`. In Codex, invoke the skill as `$rev <mode>`.

The complete Claude/Hawk package also includes `/neuralyzer-forget`, an alias for `/neuralyzer forget`, and these commands:

| Command | Purpose |
| --- | --- |
| `/commit` | Write a concise conventional commit message for the staged changes. |
| `/whats-next` | Where the work stands: the unfinished thing in front of you first, the plan second, verified against the repo. |
| `/antigravity`, `/agy` | Run Google models through the Antigravity CLI (`agy`). |
| `/agent-team-openspec` | Start an agent team on one OpenSpec change. |

## Quick install

### Codex — one formula

For example, install Visualize only:

```text
$skill-installer Install skills/visualize from pkronstrom/formulae-magicae.
```

The skill appears in Codex in the next turn.

### Codex — all formulae

Ask the built-in skill installer:

```text
$skill-installer Install all of these skills from pkronstrom/formulae-magicae: skills/bento-slides, skills/portal, skills/mcp-vault, skills/pr-voice-review, skills/pr-voice-review-single-file, skills/singlefile, skills/share, skills/prototype-singlefile, skills/session-retro, skills/context-saver, skills/harness-security-audit, skills/neuralyzer, skills/skill-retro, skills/skill-vault, skills/spec-flow, skills/summon, skills/transcribe-media, skills/tts, skills/visualize, skills/term-viz, skills/think, skills/reflect, skills/wire-trigger, skills/work, skills/task-tracker, skills/backlog, skills/coordinate, skills/cad-studio, skills/cad-construction-pdf, skills/gadgetforge, skills/gadgetforge-firmware, skills/grill-singlefile, skills/grill-docs-singlefile, skills/bell, skills/claudemd-bootstrap, skills/agent-team, skills/agent-team-openspec, skills/codex, skills/claude, skills/pr, and skills/rev.
```

Installed Codex skills appear in the next turn.

### Claude Code

Install the complete collection:

```text
/plugin marketplace add pkronstrom/formulae-magicae
/plugin install formulae-magicae@formulae-magicae
```

Or install just one formula, such as Visualize:

```text
/plugin marketplace add pkronstrom/formulae-magicae
/plugin install visualize@formulae-magicae
```

### OpenSkills (optional)

Use the repository's SSH URL and select formulae interactively:

```sh
npx openskills install git@github.com:pkronstrom/formulae-magicae.git
```

### Hawk

Download and enable the complete collection:

```sh
hawk download git@github.com:pkronstrom/formulae-magicae.git --enable
```

## Install

### Claude Code: complete grimoire

Use the complete-collection commands in [Quick install](#quick-install).

Install one formula instead by replacing the plugin name in the one-formula example above.

The available individual plugin names are the directory names in the tables above,
except `claude`, whose plugin is `ask-claude` because Claude Code reserves that name.
Individual entries use Claude Code's root-`SKILL.md` plugin layout and require
Claude Code 2.1.142 or newer.

#### Migrating from Spellbook

Install Formulae Magicae first and verify the skills you use. Then remove the old
plugin and marketplace identity:

```text
/plugin uninstall spellbook@spellbook
/plugin marketplace remove spellbook
```

The migration is a clean import, not a rename of the old repository. Existing
Spellbook users should switch to `formulae-magicae@formulae-magicae` for updates.

### Codex and other Agent Skills hosts

Install an individual skill from its GitHub subdirectory with the host's skill
installer, or clone the repository and copy/symlink the desired folders into the
host's skill directory. Common user-level locations include:

In Codex, use either built-in installer prompt in
[Quick install](#quick-install).

| Host | Skill directory |
| --- | --- |
| Codex | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Gemini CLI | `~/.gemini/skills/` |
| OpenCode | `~/.config/opencode/skills/` |

For an install-all development checkout:

```sh
git clone git@github.com:pkronstrom/formulae-magicae.git
mkdir -p ~/.agents/skills
for skill in formulae-magicae/skills/*; do
  ln -sfn "$(cd "$skill" && pwd)" "$HOME/.agents/skills/$(basename "$skill")"
done
```

The root [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) describes the
complete collection for Codex plugin tooling. No personal Codex marketplace entry
is modified by this repository.

As an optional cross-host installer, OpenSkills can scan the repository and
let you select formulae interactively; see [Quick install](#quick-install).

OpenSkills is a convenience layer, not the canonical package format.

### Hawk

The root [`hawk-package.yaml`](hawk-package.yaml) lets Hawk discover the collection
as one package; use the verified command in [Quick install](#quick-install).

## Repository layout

```text
formulae-magicae/
├── .claude-plugin/       # Claude marketplace and all-skills plugin metadata
├── .codex-plugin/        # Codex all-skills plugin metadata
├── assets/               # Repository artwork
├── docs/                 # Design notes for individual skills
├── skills/               # Canonical, portable skill directories
├── tests/                # Repository-level regression and validation tests
├── hawk-package.yaml     # Hawk package metadata
└── LICENSE
```

## Development

Run the migrated regression suite from the repository root:

```sh
python3 -m pytest -q
bash tests/portal/test.sh
```

Before publishing, validate both plugin manifests, run every skill validator and
test, audit licenses and generated files, and scan the full Git history for secrets.
The repository intentionally starts with a clean migration commit rather than the
history of either source repository.

## Security and privacy

Some formulae invoke third-party tools or public relays. Read each `SKILL.md` before
use. In particular, Summon and Portal encrypt payloads but public relays still see
connection metadata; self-host their relays for sensitive work. Never send secrets
merely because a transport is encrypted.

## Credits and licenses

The collection is MIT-licensed; see [`LICENSE`](LICENSE). Bundled fonts retain their
own license files inside the skills that use them. Summon's English wordlist is
derived from the EFF Short Wordlist under CC BY 3.0 US. See
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for attribution and bundled-asset
details.

## Canonical agent-command sources

Magicae owns `skills/codex`, `skills/claude`, `skills/pr`, and `skills/rev`. The Rev skill includes its review playbook and runtime files; edits belong here before they are propagated to installed copies. These portable workflows moved from the private Arcanae vault. Arcanae keeps private workflows and compatibility copies that point here for these definitions. Existing installed activation and package ownership remain unchanged.
