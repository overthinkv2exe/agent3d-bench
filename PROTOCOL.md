# Protocol (pre-registered)

Written before any measured run. `PREREGISTRATION.json` holds the lock time and the SHA-256 of this file, every prompt file, the harness and the validator. Later changes go in the "Changes" section below, never silently into the text above it.

## Questions

1. Sculta's README reports 3.49x fewer completion tokens than Blender `bpy` over 67 paired trials. Does a reduction also appear in agent sessions on other kinds of objects?
2. How does Bob compare with Sculta and with Blender under the same conditions?

This is one run per cell. It can show what happened in these runs. It cannot establish significance, causes or a general saving.

## Design

- Seven tasks and three engines, at most 21 measured runs, no repetitions. Tasks run in the order T1 to T7 and only as complete triples. The engine order inside each triple is fixed in `harness/config.json`.
- **Model:** Claude Opus 5.6 (`claude-opus-5-6`) if a one-word probe succeeds on the subscription login, otherwise Claude Sonnet 5.6 (`claude-sonnet-5-6`). The first success fixes the model for all runs. Effort `high`.
- **Harness:** Claude Code CLI 2.1.358 in print mode, one new process and one empty working directory per run, no session persistence. `--safe-mode`, no MCP servers, skills, memory or web tools. Tools: Bash, Read, Write, Edit. Permitted project commands: `./build`, `./preview`, `./docs`.
- **Ceilings, equal for all engines:** 10 minutes wall clock, 8 builds, 4 previews, 60 turns, 90 seconds per engine execution.
- Runs are sequential. No two benchmark jobs share the machine. The owner's other work continues, so CPU and RAM load are sampled every 2 seconds and reported.
- **Prompts:** `tasks/common_prompt.md` plus an engine section plus the task text. Only the engine name, file name and engine section differ.

## Choices that affect fairness

- Sculta and Bob receive the output of their own `spec` command, about 2,100 and 3,200 characters. Blender receives a short note, because the model already knows `bpy`. This makes the inputs unequal. Input tokens are therefore reported separately from output tokens.
- The agents do not receive Sculta's `SKILL.md`: it contains a complete solution to the flange task. Bob's skill is left out as well, for symmetry.
- Sculta and Bob print a topology report by themselves. Stock Blender does not. The harness adds a comparable report and the GLB export for Blender, which removes some boilerplate. This is likely to help Blender, so it works against finding a saving.
- All agents see the same neutral Workbench preview, not the renderers of Sculta or Bob. The comparison is about modelling, not about rendering features.
- Sculta's published trials used API calls with no tools, at most three turns and mostly low reasoning effort. This study uses an agent with tools at high effort. It is a test of transfer, not a replication.
- Blender is 4.5.10 LTS here. Sculta used 5.3 and Bob used 4.0.2.

## Outcomes

- **Primary:** output tokens per run, including thinking tokens, all retries and failed builds. Ratio = Blender output / engine output. Saving = 1 - engine output / Blender output.
- **Token counting:** each API response is counted once by message ID with its final usage. The total is compared with the CLI's own `modelUsage`. Uncached input, 5-minute cache writes, 1-hour cache writes and cache reads are reported separately.
- **Cost:** an estimate at API list prices. It is not money paid and not a share of a subscription limit.
- **Time:** agent wall clock, engine execution time (process start, geometry, export) and preview time are separate columns.
- **Pass:** every required check in `harness/validate.py` holds for the final GLB. **Score:** share of all checks that hold.
- Token ratios are always shown next to pass results. A separate line covers only tasks that all three engines passed. Cost per passed output counts the cost of failed runs.
- **Visual quality:** identical Blender EEVEE renders, original materials and clay. Sheets are labelled A, B, C in random order. The key stays unread until the assessment is written. The owner has a separate scoring sheet. An AI assessment is not a human preference study.

## Failures

- A run that hits a ceiling is a recorded result with whatever it delivered. It is not repeated.
- A run stopped by login, rate limit or API outage is stored as `.infraN` and reported. Only such a cell may run again.
- Nothing is deleted or left out. Unfinished triples are reported and excluded from totals.

## Stop rules

No run starts unless the whole remaining triple fits before 03:45 local time on 2026-12-26. The runner stops at any rate limit warning. API keys are never passed on.

## Validator calibration

`tests/fixtures.py` builds synthetic models that must pass and defective ones that must fail, for all seven tasks. They are not benchmark results.

## Changes

**Amendment 1, 2026-12-26 00:23, after the T1 triple and before T2.** The Blender flange failed the locked criterion. The cause is two zero-area triangles with inconsistent winding. The validator also crashed on that mesh instead of recording a failed check.

- The crash is fixed. A mesh that the geometry kernel rejects now counts as a failed check. The locked verdict for T1 does not change.
- A second verdict, "tolerant, post hoc", is reported for every run of every engine. It makes winding consistent only where all affected triangles have practically zero area, then applies the same checks. It was added after seeing a result, so it is secondary. The locked verdict stays primary.
- The runner also stops when 85% of the 5-hour plan limit or 95% of the weekly limit is used.
- Prompts, limits, order, model and all thresholds are unchanged. `PREREGISTRATION.json` keeps the original hashes.

**Amendment 2, 2026-12-26 01:18, after all 21 runs.** The contact check ran out of memory on the 228,468-triangle Blender car (T5), and the validator recorded that as a failed run. Memory exhaustion says nothing about the model.

- The check now handles points in batches of 50. The distances are the same, only the memory use changes. Running out of memory now stops the validator instead of producing a verdict.
- All 21 results were validated again. T5 Blender changed from fail to pass. The other 20 locked verdicts and scores stayed the same.
- No threshold and no required check changed. The first record is kept in `results/metrics_before_amendment2.csv`.
