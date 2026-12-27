# Results

Complete triples: 7 of 7. One run per cell, so differences are observations, not estimates of a population effect.

| Task | Engine | Pass (locked) | Pass (tolerant, post hoc) | Score | Output tokens | Blender/engine | Saving | List-price USD | Agent time s | Engine time ms | Builds (failed) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T1_flange_plate | blender | no | yes | 0.8 | 1,732 |  |  | 0.086 | 22 | 1982 | 1 (0) |
| T1_flange_plate | sculta | yes | yes | 1.0 | 555 | 3.12x | 68% | 0.054 | 12 | 33 | 1 (0) |
| T1_flange_plate | bob | yes | yes | 1.0 | 516 | 3.36x | 70% | 0.056 | 12 | 56 | 1 (0) |
| T2_clevis_joint | blender | yes | yes | 1.0 | 3,824 |  |  | 0.142 | 38 | 2201 | 1 (0) |
| T2_clevis_joint | sculta | yes | yes | 1.0 | 2,453 | 1.56x | 36% | 0.127 | 26 | 49 | 1 (0) |
| T2_clevis_joint | bob | yes | yes | 1.0 | 1,913 | 2.00x | 50% | 0.101 | 23 | 43 | 1 (0) |
| T3_jug | blender | yes | yes | 1.0 | 14,339 |  |  | 0.481 | 151 | 17202 | 3 (0) |
| T3_jug | sculta | yes | yes | 1.0 | 11,421 | 1.26x | 20% | 0.450 | 126 | 2199 | 4 (0) |
| T3_jug | bob | yes | yes | 1.0 | 13,101 | 1.09x | 9% | 0.520 | 136 | 1338 | 4 (1) |
| T4_retro_radio | blender | yes | yes | 1.0 | 15,173 |  |  | 0.539 | 136 | 5464 | 2 (0) |
| T4_retro_radio | sculta | yes | yes | 1.0 | 11,621 | 1.31x | 23% | 0.480 | 104 | 279 | 2 (0) |
| T4_retro_radio | bob | yes | yes | 1.0 | 9,896 | 1.53x | 35% | 0.403 | 97 | 146 | 2 (0) |
| T5_compact_car | blender | yes | yes | 1.0 | 25,013 |  |  | 0.842 | 250 | 24505 | 3 (0) |
| T5_compact_car | sculta | yes | yes | 1.0 | 30,222 | 0.83x | -21% | 1.066 | 282 | 2722 | 5 (2) |
| T5_compact_car | bob | yes | yes | 1.0 | 23,811 | 1.05x | 5% | 0.829 | 226 | 5325 | 3 (1) |
| T6_stone_arcade | blender | yes | yes | 1.0 | 18,033 |  |  | 0.634 | 166 | 6999 | 2 (0) |
| T6_stone_arcade | sculta | yes | yes | 1.0 | 17,993 | 1.00x | 0% | 0.697 | 172 | 389 | 4 (0) |
| T6_stone_arcade | bob | yes | yes | 1.0 | 16,875 | 1.07x | 6% | 0.626 | 161 | 133 | 3 (0) |
| T7_fox_sculpture | blender | yes | yes | 1.0 | 14,499 |  |  | 0.495 | 134 | 4744 | 2 (0) |
| T7_fox_sculpture | sculta | yes | yes | 1.0 | 14,131 | 1.03x | 3% | 0.585 | 136 | 92 | 4 (1) |
| T7_fox_sculpture | bob | yes | yes | 1.0 | 12,113 | 1.20x | 16% | 0.524 | 114 | 54 | 3 (0) |

## Totals over complete triples

| Engine | Passed | Output tokens | Blender/engine | List-price USD | USD per passed output, failures included | Agent time s |
|---|---:|---:|---:|---:|---:|---:|
| blender | 6/7 | 92,613 | 1.00x | 3.220 | 0.537 | 897 |
| sculta | 7/7 | 88,396 | 1.05x | 3.459 | 0.494 | 858 |
| bob | 7/7 | 78,225 | 1.18x | 3.059 | 0.437 | 770 |

Tasks where all three passed (locked criterion): 6 (T2_clevis_joint, T3_jug, T4_retro_radio, T5_compact_car, T6_stone_arcade, T7_fox_sculpture).
On those tasks only: Blender/Sculta 1.03x, Blender/Bob 1.17x, Sculta/Bob 1.13x output tokens.

Tasks where all three passed (tolerant, post hoc): 7 (T1_flange_plate, T2_clevis_joint, T3_jug, T4_retro_radio, T5_compact_car, T6_stone_arcade, T7_fox_sculpture).
On those tasks only: Blender/Sculta 1.05x, Blender/Bob 1.18x, Sculta/Bob 1.13x output tokens.

Passed under the tolerant criterion: blender 7/7, sculta 7/7, bob 7/7.
