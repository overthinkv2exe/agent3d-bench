# References and cited claims

Read on 2026-12-26. The numbers in this file are the authors' claims. This project did not measure them.

## Sculta

- Repository: https://github.com/wrong-nebula/sculta, GPL-3.0. Release v0.5.1, commit `6b63c235f32a2a57ebeb0b914f04cd6b4e669208`.
- Binary: `sculta-windows-x86_64.zip`, SHA-256 `34cb428eb7bfc8f0e9391e2efd12511395beeaa3183711d9cf2ead05947faf47`, equal to the published checksum.
- README claim: 294,661 completion tokens with `bpy` against 84,551 with Sculta, 3.49x fewer, over 67 paired trials with 12 models. Pass@3 79.1% against 95.5%.
- Method, from `docs/EXTENDED_BENCHMARK_REPORT.md` and `bench/eval_matrix.py`: six small tasks (flange plate, pipe tee, beveled enclosure, hex nut, mug, pedestal bowl), up to three turns per trial, chat API without tools, low reasoning effort for the models in the aggregate except one without reasoning, Blender 5.3.
- The per-model ratios in that report range from 1.94x to 15.47x. For `claude-opus-5.5` at low effort it is 12.77x (9,333 against 731 tokens).
- The aggregate is a ratio of sums, so models that write long answers weigh more. One model contributes a single trial.
- For the models that are in the public log `bench/results/matrix_trials.jsonl`, the low-effort token sums we recomputed agree with the report.
- The flange dimensions in task T1 come from `bench/tasks.py`. The wording of our task is our own.

## Bob

- Repository: https://github.com/Bndrwe/bob, MIT. Release v1.3, commit `f899abce6d7add180bce23f9413791fc6e7f9896`.
- Binary: `bob-windows-x86_64.exe`, SHA-256 `39ae64aa19bb745cef1671aaa6828683031d19d1bb134e64b7780f730abee8a2`, equal to `SHA256SUMS`. Its README calls the Windows build experimental and says that each release is checked for output identical to the Linux build.
- README claim: 265x faster than Blender 4.0.2 and 2.0x faster than Sculta 0.5.0 on average for start, build and GLB export of 31 small parts (geometric means). The README adds that Blender's start-up time dominates its numbers there.
- `bench/results/BLENDER.md` compares script length: `bpy` body / Bob 1.96x, and 10.26x with the helper header.
- These are claims about engine speed and script size. We found no claim in the README about completion tokens or cost of a whole agent session against Blender.
- Bob's language follows Sculta's, so the two are not independent designs.

## Blender

- Blender 4.5.10 LTS, build hash `6dc0b208d1b5`, https://www.blender.org, GPL.

## Claude

- Prices: https://platform.claude.com/docs/en/about-claude/pricing. USD per million tokens, Opus 5.6: input 4, 5-minute cache write 5, 1-hour cache write 8, cache read 0.20, output 20. Sonnet 5.6: 2, 2.50, 4, 0.10, 10.
- Caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching. Writes cost 1.25x or 2x the input price, and reads cost 0.05x for these two models.
