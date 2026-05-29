# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

This is a **skills library** for Claude AI and Claude Code — 338 production-ready skill packages (v2.9.0) across 16 domain folders, distributed as 62 marketplace plugins. Skills bundle domain expertise, Python automation tools, reference guides, agent personas, and slash commands. Teams download skill folders and deploy them into their own Claude workflows.

**This is NOT a traditional application.** There is no server, no frontend, no build step. The primary artifacts are markdown files (`SKILL.md`), Python scripts, and JSON manifests.

## Common Commands

### Validation (run before any PR)

```bash
# Validate a single skill's structure and quality
python3 engineering/skills/skill-tester/scripts/skill_validator.py <path/to/skill>
python3 engineering/skills/skill-tester/scripts/quality_scorer.py <path/to/skill> --json

# Test all Python scripts in a skill (verifies --help passes, exit codes)
python3 engineering/skills/skill-tester/scripts/script_tester.py <path/to/skill> --verbose

# Security audit (zero CRITICAL/HIGH required)
python3 engineering/skills/skill-security-auditor/scripts/skill_security_auditor.py <path/to/skill> --strict

# Matt Pocock 6-item review checklist
python3 engineering/write-a-skill/skills/write-a-skill/scripts/skill_review_checklist_runner.py <path/to/skill>
```

### Repository-Wide Checks

```bash
# Validate all plugin.json manifests (blocking in CI)
python3 scripts/check_plugin_json.py --all

# Python syntax check across all domain folders (blocking in CI)
python -m compileall marketing-skill product-team c-level-advisor engineering-team ra-qm-team engineering business-growth finance project-management scripts

# Repo-wide skill audit (~30s, aggregates PASS/WARN/FAIL across all 338 skills)
python3 scripts/audit_skills.py
```

### Docs and Sync

```bash
# Regenerate MkDocs docs pages from SKILL.md files (maintainer-only step post-merge)
python3 scripts/generate-docs.py

# Sync skills to cross-platform directories (maintainer-only, never in PRs)
python3 scripts/sync-codex-skills.py
python3 scripts/sync-gemini-skills.py
python3 scripts/sync-hermes-skills.py
python3 scripts/sync-vibe-skills.py
```

### Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Architecture

### Skill Package Pattern

Every skill is a self-contained directory under a domain folder:

```
<domain>/<skill-name>/
├── SKILL.md                    # Required — main skill file (≤500 lines)
├── .claude-plugin/
│   └── plugin.json             # Optional — standalone marketplace manifest
├── scripts/                    # Optional — stdlib-only Python CLI tools
├── references/                 # Optional — detailed reference docs cited by SKILL.md
└── assets/                     # Optional — user-facing templates and examples
```

Knowledge flows: `references/` content → cited in `SKILL.md` workflows → executed via `scripts/` → applied using `assets/` templates.

### Domain Folders → Plugin Registry

Each top-level domain folder rolls up into a marketplace plugin. The flow is:

1. Individual `SKILL.md` files define skill behaviors
2. A domain-level `plugin.json` (under `.claude-plugin/`) lists which skill paths belong to the plugin via the `skills` field
3. The repo-wide registry at `.claude-plugin/marketplace.json` indexes all 62 plugins
4. `scripts/check_plugin_json.py --all` validates every manifest against the schema

Plugins can be structured two ways:
- **Domain bundle**: one `plugin.json` points to `./skills` (a subdirectory listing multiple skills)
- **Single-skill plugin**: `plugin.json` at the skill root with `"skills": ["./"]`

### Skill Quality Pipeline

New skills must pass a multi-stage quality check (mirrored in CI):

```
SKILL.md authored
    → skill_validator.py       (structure: H1, trigger description, sections)
    → quality_scorer.py        (content quality 0-100, target ≥75)
    → script_tester.py         (all scripts pass --help, correct exit codes)
    → skill_security_auditor.py (0 CRITICAL/HIGH findings)
    → skill_review_checklist_runner.py (Matt Pocock 6-item: trigger, description, structure, scripts, security, references)
```

CI (`ci-quality-gate.yml`) runs: Python compileall + `check_plugin_json.py` + yamllint on workflows + `safety` on requirements files. The CI does **not** run the per-skill quality scripts — those are for authors to run locally.

### Cross-Platform Sync Architecture

Skills sync to multiple AI tool directories via scripts, not Git. After a PR merges to `dev` (and then `main`), maintainers run:

- `sync-codex-skills.py` → writes symlinks/copies to `.codex/skills/`
- `sync-gemini-skills.py` → writes to `.gemini/skills/`
- `sync-hermes-skills.py` → writes to a Hermes-compatible layout
- `sync-vibe-skills.py` → writes to `~/.vibe/skills/claude-skills/`

**Never manually edit `.codex/`, `.gemini/`, or `marketplace.json`.** These are auto-generated and will be overwritten.

### Docs Site Pipeline

`scripts/generate-docs.py` walks every domain folder, reads `SKILL.md` files, and emits pages into `docs/`. The `mkdocs.yml` nav is updated manually by maintainers post-generation. Deployed via GitHub Pages (`static.yml` workflow). Do not create or edit files under `docs/` in PRs.

## Key Conventions

### SKILL.md Frontmatter

Only two fields allowed — PRs with extra fields are rejected:

```yaml
---
name: "skill-name"
description: "Use when the user asks to [specific trigger]. Covers [key capabilities]."
---
```

### plugin.json Critical Rules

- `author` must be an **object** `{"name": "...", "url": "..."}`, never a plain string
- `skills` paths must use `./` prefix: `["./"]`, `"./skills"`, `["./sub1", "./sub2"]`
- Only 8 required fields + 2 approved extensions (`source`, `attribution`)
- `version` must match repo version (currently `2.9.0`)

### Python Scripts

All scripts in `scripts/` subdirectories must:
- Use **stdlib only** — no pip dependencies
- Support `python3 script.py --help`
- Support `--json` flag for machine-readable output
- Use exit codes: `0` = success, `1` = warnings, `2` = critical errors
- Include `if __name__ == "__main__":` guard
- Never make LLM/API calls (scripts must be deterministic)

### Git Workflow

```
feature/<skill-name>   →  PR to dev  →  dev  →  PR to main
```

- All PRs target `dev`, never `main`
- Conventional commits: `feat(domain): description`, `fix(skill): description`
- Never push to `main` directly — it requires PR approval

### What NOT to Touch in PRs

| Auto-generated / Curated | Why |
|--------------------------|-----|
| `.codex/`, `.gemini/` directories | Auto-synced post-merge |
| `.claude-plugin/marketplace.json` | Curated by maintainers |
| `docs/` generated pages | Auto-generated by `generate-docs.py` |
| `mkdocs.yml` nav | Updated by maintainers |

## Domain-Specific Guidance

Each domain folder has its own `CLAUDE.md` with domain-specific conventions:

| Domain | CLAUDE.md |
|--------|-----------|
| Agents (cs-* + personas) | `agents/CLAUDE.md` |
| Marketing | `marketing-skill/CLAUDE.md` |
| Product | `product-team/CLAUDE.md` |
| Engineering Core | `engineering-team/CLAUDE.md` |
| C-Level Advisory | `c-level-advisor/CLAUDE.md` |
| Project Management | `project-management/CLAUDE.md` |
| RA/QM Compliance | `ra-qm-team/CLAUDE.md` |
| Business & Growth | `business-growth/CLAUDE.md` |
| Finance | `finance/CLAUDE.md` |
| Research Operations | `research-ops/CLAUDE.md` |
| Standards Library | `standards/CLAUDE.md` |
| Templates | `templates/CLAUDE.md` |

## Maintainer-Local Folders (gitignored)

These exist on the maintainer's disk but are not in the public tree: `documentation/`, `eval-workspace/`, `megaprompts/`, `tests/`, `.autoresearch/`, `AUDIT_REPORT.md`. In-repo references to `documentation/implementation/...` are intentionally dead links on GitHub.
