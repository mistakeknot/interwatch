# Refresh Orchestration Phase

Based on confidence assessment, take the appropriate action for each watchable.

## Action Matrix

| Confidence | Action |
|------------|--------|
| **Certain** | Invoke generator silently. Apply result. Record in history. |
| **High** | Invoke generator. Apply result. Tell user: "Refreshed [doc] — [reason]." |
| **Medium** | Show drift summary. Use AskUserQuestion: "Drift detected in [doc] (score: N). Refresh now?" |
| **Low** | Report only: "[doc] has minor drift (score: N). No action needed." |
| **Green** | Skip — no drift detected. |

## Generator Invocation

Each watchable has a `generator` field that specifies which plugin's skill to invoke:

- `interwatch:aleph-docs` (`generate` mode) — for code documentation (AGENTS.md, CLAUDE.md)

To invoke a generator, use the Skill tool:

```
Skill(skill: "[generator]", args: "[generator_args]")
```

For example, for AGENTS.md:
```
Skill(skill: "interwatch:aleph-docs", args: "generate AGENTS.md")
```

A watchable without a generator (`generator: null`), such as a roadmap, PRD or vision, is **report only** at every confidence, also in a forced refresh: say which doc is out of date and which signals say so. Update it by hand only when the user asks.

**No generator, no refresh.** Take the generator from the scan (`.interwatch/drift.json` or `interwatch-scan.py`), not from the raw registry: a project may still name a retired one. A generator that is empty, `null` or starts with `interpath:` counts as none. Then report which signals say that the doc is out of date, and stop.

## Diff Review

Before applying a refresh:
1. Read the current doc
2. Generate the new version
3. Compare for significant changes
4. If changes are trivial (whitespace, dates only): apply silently even for Medium confidence
5. If changes are substantial: follow the confidence-based action matrix

## State Update

State is managed automatically by the scanner:

- **`--save-state`** (on scan): Writes `drift.json` (full scan results) and `last-scan.json` (bead count baselines + content hashes per doc).
- **`--record-refresh <name>`** (after refresh): Resets bead count baselines for the refreshed doc so the next scan sees zero delta. Also detects no-op refreshes (generator output is byte-identical to existing content) and declines to consume freshness budget in that case.

After invoking a generator for any watchable, always record the refresh **before committing**:

```bash
# 1. Generator runs and rewrites the doc
# 2. Record the refresh (compares hash vs. baseline → real or no-op)
python3 "$INTERWATCH_ROOT/scripts/interwatch-scan.py" --record-refresh <watchable-name>
# 3. Commit (the post-commit hook will then update baselines to the new state)
```

**Ordering matters.** The post-commit hook overwrites the baseline content_hash to whatever is in HEAD. If you commit before calling `--record-refresh`, the comparison will be hash-vs-itself and the refresh is misclassified as a no-op. The skill must enforce: generator → record-refresh → commit.

For an auto-fire, append `--attempt-id <hook-supplied-id>` from the originating
advisory or command handoff. Only that bound attempt can receive a no-op budget
refund. Manual refreshes omit the ID; legacy unbound fires remain charged.
Keep the target project as the working directory and use the resolved plugin
path for `INTERWATCH_ROOT`. Cooldown still includes no-op fires.

The output JSON tells you what happened:
```json
{"recorded_refresh": "roadmap", "outcome": "refreshed", "baselines_updated": true}
{"recorded_refresh": "roadmap", "outcome": "no-op", "baselines_updated": false}
```

A `no-op` outcome means the generator produced semantically identical output. The doc still shows up as drift-y on the next scan (because no real refresh happened), and the auto-fire daily budget is not consumed.

## Force Refresh

When invoked with mode=refresh and a specific watchable name:
1. Skip detection and assessment
2. Invoke the generator directly, unless there is none (below)
3. Apply the result
4. Update state
