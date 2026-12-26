# Doc Watch (compact)

Monitor documentation freshness using pre-computed drift signals.

Resolve the installed skill symlink first. Set `INTERWATCH_ROOT` to the plugin
directory two levels above the resolved skill directory. Keep the working
directory at the target project; plugin scripts inspect that working directory.
Resolve phase/reference files against the skill directory. Use available host
tools for the named workflows; slash commands are not shell commands.

## Algorithm

### Step 1: Run Pre-computation

```bash
python3 "$INTERWATCH_ROOT/scripts/interwatch-scan.py" --discover --save-state
```

This auto-discovers watchable docs on first run and caches the config in `.interwatch/watchables.yaml`. Use `--rediscover` to force re-detection after adding new docs. Use `--discover-only` to write config without scanning.

The `--save-state` flag persists baselines to `.interwatch/last-scan.json` so subsequent scans use snapshot deltas instead of absolute counts (prevents false positives after a refresh).

Read the JSON output. Each watchable has: `path`, `exists`, `score`, `confidence`, `signals`, `recommended_action`, `generator`, `generator_args`.

### Step 2: Apply Action Matrix

For each watchable, act on its `confidence` tier:

| Confidence | Action |
|------------|--------|
| **Certain** | Invoke generator silently. Apply result. |
| **High** | Invoke generator. Tell user: "Refreshed [doc] — [reason]." |
| **Medium** | Ask user via AskUserQuestion: "Drift detected in [doc] (score: N). Refresh now?" |
| **Low** | Report only: "[doc] has minor drift (score: N). No action needed." |
| **Green** | Skip — no drift. |

### Step 3: Invoke Generators

Each watchable specifies a `generator` skill and `generator_args`:

```
Skill(skill: "[generator]", args: "[generator_args]")
```

Common generators:
- `interwatch:aleph-docs` — code documentation (AGENTS.md, `generate` mode)
- none (`null`) — roadmap, PRD, vision and others: report the drift, refresh nothing

### Step 4: Update State

State is auto-managed when `--save-state` is passed in Step 1. After **refreshing** a specific doc (Steps 2-3), record the refresh **before committing**:

```bash
python3 "$INTERWATCH_ROOT/scripts/interwatch-scan.py" --record-refresh <watchable-name>
```

This resets bead count baselines and detects no-op refreshes (generator produced byte-identical output → outcome `no-op`, baselines untouched, daily auto-fire budget not consumed). Order is **generator → record-refresh → commit**: the post-commit hook updates the baseline `content_hash`, so calling `--record-refresh` after committing breaks no-op detection.

Budget refunds require the originating auto-fire's recorded attempt identity.
When the hook supplies an auto-fire attempt ID, append `--attempt-id <that-id>`
to the record-refresh command. Manual refreshes omit it; never select an ID
from another attempt just to obtain a refund.
Legacy entries without that identity remain charged; no attribution is guessed.
The cooldown still applies after a no-op to prevent repeated refresh loops.

## Modes

- **scan** — run Steps 1-2 only (detect + assess, no refresh)
- **status** — read `.interwatch/drift.json` and display last scan results
- **refresh** — skip detection, invoke the generator of a specific watchable directly. No generator (empty, `null` or `interpath:...`, which is retired): report the drift and stop
- **audit** — stranger-perspective correctness check (see `/interwatch:audit` command)

## Output Format

Present results as a table:

```
Doc Watch — Drift Scan
────────────────────────────────────
roadmap     docs/roadmap.md        [tier]  score: N
prd         docs/PRD.md            [tier]  score: N
────────────────────────────────────
```

---

*For edge cases, signal definitions, or confidence tier details, read the full SKILL.md and its phase/reference files.*
