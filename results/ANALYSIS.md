# Secondary analysis

Descriptive only. These breakdowns were not all fixed in advance.

## Output tokens, thinking and visible

| Engine | Total | Thinking | Visible | Blender/engine, thinking | Blender/engine, visible |
|---|---:|---:|---:|---:|---:|
| blender | 92,613 | 43,531 | 49,082 | 1.00x | 1.00x |
| sculta | 88,396 | 46,815 | 41,581 | 0.93x | 1.18x |
| bob | 78,225 | 41,956 | 36,269 | 1.04x | 1.35x |

## Ratio by task group

| Group | Blender/Sculta | Blender/Bob |
|---|---:|---:|
| Exact CAD (T1, T2), ratio of sums | 1.85x | 2.29x |
| Visual and complex (T3 to T7), ratio of sums | 1.02x | 1.15x |
| All seven, ratio of sums | 1.05x | 1.18x |
| Median of the seven task ratios | 1.26x | 1.20x |
| Geometric mean of the seven task ratios | 1.31x | 1.47x |

## Where the estimated cost comes from, USD

| Engine | Output | Cache writes | Cache reads | Uncached input | Total |
|---|---:|---:|---:|---:|---:|
| blender | 1.852 | 1.249 | 0.118 | 0.000 | 3.220 |
| sculta | 1.768 | 1.513 | 0.178 | 0.000 | 3.459 |
| bob | 1.565 | 1.334 | 0.160 | 0.000 | 3.059 |

## Work pattern, sums over seven tasks

| Engine | API responses | Builds (failed) | Previews | Docs lookups | Permission denials | Tool errors incl. denials | Engine time s | Agent time s | Final script characters |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blender | 34 | 14 (0) | 14 | 1 | 4 | 4 | 63.1 | 897 | 70,479 |
| sculta | 45 | 21 (3) | 16 | 31 | 2 | 4 | 5.8 | 858 | 38,456 |
| bob | 42 | 17 (2) | 15 | 12 | 3 | 5 | 7.1 | 770 | 36,596 |

## Final script characters by task

| Task | Blender | Sculta | Bob |
|---|---:|---:|---:|
| T1_flange_plate | 1,845 | 257 | 210 |
| T2_clevis_joint | 3,983 | 1,543 | 1,394 |
| T3_jug | 8,965 | 2,974 | 3,908 |
| T4_retro_radio | 12,092 | 7,276 | 7,299 |
| T5_compact_car | 18,391 | 11,164 | 10,501 |
| T6_stone_arcade | 13,311 | 8,444 | 7,289 |
| T7_fox_sculpture | 11,892 | 6,798 | 5,995 |
