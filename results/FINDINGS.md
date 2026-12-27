# Findings

Claude Opus 5.6 at high effort, 21 runs, seven tasks, one run per task and engine, 26 December 2026.

## Short answer

Sculta's large token reduction appeared on the simple flange plate and mostly disappeared on complex objects. Over all seven tasks, Sculta used 1.05x fewer output tokens than Blender and Bob used 1.18x fewer. These are single runs, so differences of this size may be chance.

| | Blender | Sculta | Bob |
|---|---:|---:|---:|
| Output tokens, seven tasks | 92,613 | 88,396 | 78,225 |
| Blender / engine | 1.00x | 1.05x | 1.18x |
| Exact CAD tasks only (T1, T2) | 1.00x | 1.85x | 2.29x |
| Visual and complex tasks only (T3 to T7) | 1.00x | 1.02x | 1.15x |
| Estimated API list price | $3.22 | $3.46 | $3.06 |
| Passed, locked criterion | 6/7 | 7/7 | 7/7 |
| Passed, tolerant criterion added later | 7/7 | 7/7 | 7/7 |
| Agent time | 897 s | 858 s | 770 s |
| Engine time within that | 63.1 s | 5.8 s | 7.1 s |

Output token ratio, Blender / engine, by task:

| Task | Sculta | Bob |
|---|---:|---:|
| T1 Flange plate | 3.12x | 3.36x |
| T2 Clevis joint | 1.56x | 2.00x |
| T3 Jug | 1.26x | 1.09x |
| T4 Retro radio | 1.31x | 1.53x |
| T5 Compact car | 0.83x | 1.05x |
| T6 Stone arcade | 1.00x | 1.07x |
| T7 Fox sculpture | 1.03x | 1.20x |

A value below 1 means that the engine used more tokens than Blender.

## What the records show

- **Scripts are shorter, sessions are not.** The final Sculta and Bob scripts have about half as many characters as the Blender scripts (38,456 and 36,596 against 70,479). Thinking tokens are about the same for all three (46,815 and 41,956 against 43,531). Thinking makes up about half of the output.
- **More steps.** The Sculta and Bob agents looked up documentation 31 and 12 times, Blender once. They needed 21 and 17 builds, Blender 14. All five failed builds were in Sculta (3) and Bob (2).
- **Cost differs less than output tokens.** Cache writes are 39% to 44% of the estimated cost. Sculta was the most expensive in total although it wrote fewer output tokens than Blender.
- **Fast engines saved little session time.** Sculta and Bob built about ten times faster than Blender. But the engine accounts for only 7% of agent time with Blender and under 1% with the others.
- **Quality was close.** All 21 runs delivered a complete, recognisable object. In the blind AI assessment the totals were Blender 138, Bob 135 and Sculta 129 of 140. That gap is small, comes from one AI judge and is not a ranking.
- **The one locked failure is minor.** The Blender flange contains two zero-area triangles with reversed winding. Its shape and volume match the other two.

## What this does not show

- It does not refute Sculta's benchmark. That study used other models, mostly low effort, no tools and small CAD parts. On the closest task here, the flange, the ratio was similar (3.12x against 3.49x).
- It does not test Bob's speed claims under Bob's conditions. Engine times here include process start on a busy Windows machine.
- It does not show that one engine causes lower token use. That needs repeated runs and more models.

## Next step that would add the most

Three to five repetitions per cell for T1, T4 and T5. That would show whether the differences on complex objects are larger than the variation between runs.
