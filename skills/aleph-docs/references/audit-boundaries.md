# Aleph Docs — Boundary Audit & Progressive Disclosure Reference

## Boundary Rules & Line Budgets

| File | Allowed Scope | Target | Cap | Action When Over Cap |
|---|---|---|---|---|
| `CLAUDE.md` | Claude Code config only (plugins, hooks, tool prefs, permissions) | 30–60 lines | 80 lines | Move project knowledge to `AGENTS.md` and leave a 1-line pointer |
| `AGENTS.md` section | Architecture, build/test commands, conventions, gotchas | 50–80 lines | 100 lines | Extract to `docs/<topic>.md` with a concise summary + relative link |
| `MEMORY.md` | Volatile session notes pending graduation | 100–150 lines | 200 lines | Run `intermem:aleph-memory` (`tidy` / `synthesize`) |

## Health Grading Rubric

| Grade | Criteria |
|---|---|
| **A** | 0 boundary violations, `CLAUDE.md` <60 lines, 0 duplicates, 0 stale refs |
| **B** | 1–2 violations OR 60–80 lines OR 1–2 duplicates |
| **C** | 3–5 violations OR 80–120 lines OR 3–5 duplicates |
| **D** | 6+ violations OR >120 lines OR 6+ duplicates |
| **F** | `AGENTS.md` missing OR >50% of `CLAUDE.md` is project knowledge |

## Multi-Level Hierarchy Consolidation

1. Map the loading tree from highest scope (workspace/monorepo root) → project → subproject.
2. **Identical guidance:** Keep once at the highest applicable level; remove lower duplicates.
3. **Specialized guidance:** Keep both where child adds project-specific rules.
4. **Contradictory guidance:** Flag explicitly for operator resolution instead of silently dropping either rule.
