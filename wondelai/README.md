# wondelai — Wondel.ai Agent Skills

66 agent skills ported verbatim from [wondelai/skills](https://github.com/wondelai/skills) (MIT, © 2025 Wondel.ai sp. z o.o.): 52 book-derived frameworks plus 14 guided-journey metaskills. See `LICENSE` for the upstream license.

Layout: `skills/<name>/SKILL.md` (+ `references/`). Skills are instruction-only (no Python tools). Metaskills keep state in the user's project `docs/` folder.

Upstream's generated plugin trees (`plugins/`, `.agents/`, IDE sync dirs) are intentionally not copied; this folder is a single plugin, `wondelai-skills`.
