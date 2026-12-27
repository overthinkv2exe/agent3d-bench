# Agent 3D Bench · Field Notes 001

**Do specialised 3D modelling tools actually save Claude Code tokens?**

An independent, AI-assisted pilot comparing Blender (Python), Sculta and Bob on seven identical modelling tasks. Every task has one measured run per engine: **21 runs, 21 GLB outputs, 121 per-response usage records.** No new model requests are needed to audit the results. The release reran all 21 locked and tolerant geometry validations and matched every archived verdict and score.

[Results](#results-at-a-glance) · [See the models](#what-the-models-look-like) · [Audit the data](#verify-the-evidence) · [Reproduce](#reproduce-the-experiment) · [Limitations](#limitations)

<p align="center">
  <img src="media/benchmark-overview.png" width="780" alt="Output-token comparison: Blender 92,613, Sculta 88,396 (4.6% fewer), Bob 78,225 (15.5% fewer), with changes for each of seven tasks.">
</p>

> **The takeaway:** in this pilot, specialised tools saved many tokens on simple CAD, but the savings were much smaller on more complex objects. Sculta used 21% more on the car. A shorter modelling script is not necessarily a shorter agent session.

## Results at a glance

| Metric (all seven tasks) | Blender | Sculta | Bob |
|:--|--:|--:|--:|
| Output tokens (thinking included) | 92,613 | 88,396 | 78,225 |
| Change vs Blender | baseline | **−4.6%** | **−15.5%** |
| Estimated API-equivalent cost | $3.22 | $3.46 | $3.06 |
| Agent wall time | 897 s | 858 s | 770 s |
| Engine execution time | 63.1 s | 5.8 s | 7.1 s |
| Locked technical pass | 6/7 | 7/7 | 7/7 |
| Post-hoc tolerant pass | 7/7 | 7/7 | 7/7 |

The five visual/complex tasks alone gave only **1.02×** and **1.15×** Blender-to-engine output-token ratios for Sculta and Bob respectively. The two exact CAD tasks gave 1.85× and 2.29×.

**Why test this?** Sculta's [published benchmark](https://github.com/wrong-nebula/sculta) reports a 3.49× aggregate completion-token ratio on smaller CAD tasks across multiple models. Bob's [benchmark](https://github.com/Bndrwe/bob) reports engine speed, not whole-agent token savings. This study asks whether those benefits transfer to a high-effort agent workflow covering more varied assets. It is not a replication or refutation of either benchmark. See the [versioned source claims and checksums](REFERENCES.md).

### Task-by-task output tokens

| Task | Blender | Sculta | Bob | Inspect all three |
|:--|--:|--:|--:|:--|
| Flange plate | 1,732 | 555 | **516** | [T1](results/sheets/T1_flange_plate.jpg) |
| Clevis joint | 3,824 | 2,453 | **1,913** | [T2](results/sheets/T2_clevis_joint.jpg) |
| Jug | 14,339 | **11,421** | 13,101 | [T3](results/sheets/T3_jug.jpg) |
| Retro radio | 15,173 | 11,621 | **9,896** | [T4](results/sheets/T4_retro_radio.jpg) |
| Compact car | 25,013 | 30,222 | **23,811** | [T5](results/sheets/T5_compact_car.jpg) |
| Stone arcade | 18,033 | 17,993 | **16,875** | [T6](results/sheets/T6_stone_arcade.jpg) |
| Fox sculpture | 14,499 | 14,131 | **12,113** | [T7](results/sheets/T7_fox_sculpture.jpg) |

The cheapest output-token count is not automatically the best model. T1 Blender failed the locked topology/IoU checks (two degenerate triangles): it passes a separately reported tolerant test added after the first triple. For details on quality, cache costs, run time, and the denominator, see [findings](results/FINDINGS.md), [complete tables](results/TABLES.md), and [analysis](results/ANALYSIS.md).

## What the models look like

Actual final GLBs rendered through the same Blender setup. Click the comparison sheets for full-size views.

| Retro radio | Compact car | Fox sculpture |
|:--:|:--:|:--:|
| [![Radio comparison](results/sheets/T4_retro_radio.jpg)](results/sheets/T4_retro_radio.jpg) | [![Car comparison](results/sheets/T5_compact_car.jpg)](results/sheets/T5_compact_car.jpg) | [![Fox comparison](results/sheets/T7_fox_sculpture.jpg)](results/sheets/T7_fox_sculpture.jpg) |

- [Browse all seven labelled sheets](results/sheets) or [blind A/B/C sheets](results/blind).
- [Download the comparison video](media/process_edit.mp4) made from recorded previews.
- [Inspect the per-run sources, GLBs, checkpoint builds, validations and images](runs).
- [Read the one blind AI assessment](results/BLIND_ASSESSMENT.md). It is **not** a human preference study. The same model family made and judged the outputs; blinding was imperfect. No human scores are claimed.

## How the experiment was run

| | Configuration |
|:--|:--|
| Model | Claude Opus 5.6, high effort, Claude Code CLI 2.1.358 |
| Engines | Blender 4.5.10 LTS, Sculta 0.5.1, Bob 1.3 |
| Design | Seven task triples, one run per cell, sequential, fixed engine order within each triple |
| Agent tools | Bash, Read, Write, Edit; comparable build, preview and docs wrappers |
| Ceilings | 10 min, 8 builds, 4 previews, 60 turns, 90 s per engine execution |
| Not used | MCP servers, skills, memory, web tools |
| Hardware | Ryzen 5 5500, 48 GB RAM, RX 590 GME, Windows 11 Pro; other work continued |

The primary outcome is all reported output tokens, including thinking tokens, retries and failed builds. Counts were cross-checked against the CLI's final modelUsage totals. Estimated API prices are not actual subscription fees or an estimate of quota consumption. The [pre-registered protocol](PROTOCOL.md) and [original lock file](PREREGISTRATION.json) describe the test design and two disclosed validator amendments.

## Verify the evidence

Start with the evidence that supports the headline rather than trusting a screenshot.

| Evidence | What it contains |
|:--|:--|
| [metrics.csv](results/metrics.csv) | 21 task/engine rows; output, thinking, input, cache, time, scores and more |
| [usage_ledger.csv](results/usage_ledger.csv) | 121 sanitised per-response numeric token records |
| [USAGE_LEDGER.md](results/USAGE_LEDGER.md) | Extraction scope, cross-check and privacy limits |
| [runs/](runs) | Final models, code, prompts, intermediate builds, technical checks, and run metadata |
| [PREREGISTRATION.json](PREREGISTRATION.json) | Original hash lock and timestamp |
| [ORIGINAL_SHA256SUMS](ORIGINAL_SHA256SUMS) | Original experiment manifest, unchanged |
| [SHA256SUMS](SHA256SUMS) | Manifest of this public release, excluding itself and Git metadata |
| [RELEASE_NOTES.md](RELEASE_NOTES.md) | Publication deltas and final verification |
| [tests/](tests) | Synthetic validator fixtures and token extraction tests |

The full raw transcripts are kept privately; the ledger contains the derived numeric evidence, not original messages or credentials. It is not a signed provider receipt. The public release preserves the original artefacts and documents edits made for readability.

### Quick local checks

Python 3.12+ suffices for the token ledger and manifest checks (no AI calls, no installed engines, no login):

```bash
git clone https://github.com/overthinkv2exe/agent3d-bench.git
cd agent3d-bench
python harness/verify_ledger.py
python tests/test_metrics.py
python media/verify_release.py
```

With the published Python dependencies installed, run the validator calibration:

```bash
python -m pip install -r requirements.txt
python tests/fixtures.py
python media/revalidate_models.py
```

The [release verifier](media/verify_release.py) checks file hashes, 21 run-level counts, prompt hashes, and the published totals. Use [make_overview.py](media/make_overview.py) to regenerate the infographic from the CSV using Pillow.

## Reproduce the experiment

**A fresh experiment will consume model usage.** The original process control was tested on Windows. The archive is evidence; use a separate, unversioned clean copy (without .git) for a new experiment, so you never overwrite it.

1. Get the exact engine versions from [REFERENCES.md](REFERENCES.md) and verify binary checksums.
2. Create a Python 3.12 virtual environment and install [requirements.txt](requirements.txt).
3. In a separate working copy, create a git-ignored `harness/local_paths.json` or set the corresponding `A3D_` environment variables: `claude`, `claude_config_dir`, `blender`, `sculta`, `bob`, `bash`, `workspace_root`, `raw_log_root`. The latter two must point to separate scratch directories under your control.
4. Sign in to Claude Code via the intended subscription configuration. The runner refuses API keys.
5. Update `last_run_must_end_by_local` in [harness/config.json](harness/config.json). In the new working copy only, move the copied original results out of the scratch run directory and create an empty runs/ directory. Preserve the original public archive unchanged. Review the [protocol](PROTOCOL.md) before running.
6. Run `python harness/lock.py check`. Differences from the original lock are expected: the protocol/validator amendments, the later ledger verifier, and any new configuration. Do not silently overwrite the original lock.
7. Once you're ready to spend usage, run `python harness/run_triple.py T1_flange_plate`. Run the remaining complete triples in task order; `python harness/package.py` creates a manifest.

## Limitations

This is **a pilot, not statistical proof**. One run per cell means no estimate of run-to-run variance. One model, one reasoning effort, one environment. The input prompts differ by engine-specific references; the Blender wrapper removes some boilerplate. Automated technical pass does not measure beauty, and neither the single AI judge nor the images constitute a human preference study. The original validator changed twice, with amendments recorded rather than hidden. Read the [full limitations](LIMITATIONS.md) before quoting results.

The highest-value follow-up would be 3–5 repetitions on T1, T4 and T5, then a separate test of Blender wrappers, skills and MCP. No such results are included here.

## Licensing & attribution

Original benchmark code is [MIT-licensed](LICENSES/MIT.txt). Original research reports and benchmark graphics are [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [LICENSE.md](LICENSE.md) for the precise scope and attribution. Third-party excerpts retain their respective MIT and GPL-3.0 licences, with notices included separately. See [LICENSE_NOTES.md](LICENSE_NOTES.md) and [third-party licences](third_party_licenses/). The modelling engines themselves are not bundled.

Independent AI-assisted experiment by **overthinkv2exe** · December 2026.
