# Public release · 27 December 2026

This release packages the 26 December pilot, without rerunning any models or changing any experimental result.

## Provenance and changes

- The original experiment manifest covers 465 files. Before editorial changes, all 465 matched the source manifest. In this release, 463 of those files retain their original bytes; only README.md and LICENSE_NOTES.md have been edited for publication clarity. The full original manifest remains in ORIGINAL_SHA256SUMS.
- The release adds the numeric per-response ledger (121 records), its verifier and explanatory note, third-party notices, the public release verification script, the optional geometry revalidation script, a reproducible summary infographic and its source, and Git attributes preserving original bytes across checkouts.
- The original preregistration is preserved. The post-study lock check reports differences in PROTOCOL.md and harness/analysis.py, package.py, postprocess.py, run_triple.py and validate.py, plus the later added verify_ledger.py. The experiment protocol records the two validator amendments, including the T5 verdict correction; the deposited records are the post-amendment dataset, not a byte-identical checkout of the original lock. No thresholds were changed in the documented amendments. The pre-amendment-2 CSV is supplied separately. The source manifest and original lock verify different stages of the study.
- No raw transcripts, account data, local configuration, unpublished social drafts, model executables, or private credentials are included.

## Release verification

- All 21 metric rows matched the corresponding run JSON and the CLI output-token cross-check; 121 per-response usage rows reconciled to their recorded run totals.
- All 21 prompt hashes matched the run JSON. All 21 GLBs parsed using the bundled GLB reader, with the archived triangle counts and mesh-node counts unchanged and all vertex coordinates finite.
- Token extraction synthetic tests passed. All 15 validator calibration expectations (valid and deliberately defective fixtures) passed using the pinned Python dependencies.
- The archived final full validator results remain 6/7 Blender, 7/7 Sculta, 7/7 Bob under the locked criterion and 7/7 for all three under the separately reported tolerant criterion. The release also reran both locked and tolerant geometry validations for every one of the 21 saved GLBs. All 42 verdicts and scores matched the archive exactly. Full geometry revalidation is available via media/revalidate_models.py; it can be slow on complex assets. These are repeat checks of the same artefacts, not new model runs or a new quality study.
- The public README's relative links were checked against actual files. SHA256SUMS covers the release payload, excluding itself and local Git metadata. The SHA-256 manifest is a file-integrity check, not a signature from a model provider.

No new human quality ratings are claimed. At initial publication no general reuse licence was selected. On 27 December 2026 the owner approved MIT for original benchmark code and CC BY 4.0 for original reports and graphics. The precise scope is in LICENSE.md; third-party notices and experimental artefacts remain unchanged.
