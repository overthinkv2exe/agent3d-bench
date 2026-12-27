"""Secondary, descriptive analysis from result.json and final scripts. Writes results/ANALYSIS.md."""
import json, math, pathlib, statistics as st
from common import CFG, REPO
E = ("blender", "sculta", "bob"); T = CFG["tasks"]; R = {(t, e): json.loads((REPO / "runs" / f"{t}__{e}" / "result.json").read_text(encoding="utf-8")) for t in T for e in E}
o = lambda t, e: R[t, e]["tokens"]["output"]; th = lambda t, e: R[t, e]["tokens"]["thinking_of_output"]
O = ["# Secondary analysis", "", "Descriptive only. These breakdowns were not all fixed in advance.", "", "## Output tokens, thinking and visible", "", "| Engine | Total | Thinking | Visible | Blender/engine, thinking | Blender/engine, visible |", "|---|---:|---:|---:|---:|---:|"]
S = {e: (sum(o(t, e) for t in T), sum(th(t, e) for t in T)) for e in E}
for e in E: a, b = S[e]; O.append(f"| {e} | {a:,} | {b:,} | {a-b:,} | {S['blender'][1]/b:.2f}x | {(S['blender'][0]-S['blender'][1])/(a-b):.2f}x |")
O += ["", "## Ratio by task group", "", "| Group | Blender/Sculta | Blender/Bob |", "|---|---:|---:|"]
for n, g in (("Exact CAD (T1, T2)", T[:2]), ("Visual and complex (T3 to T7)", T[2:]), ("All seven", T)): O.append(f"| {n}, ratio of sums | " + " | ".join(f"{sum(o(t,'blender') for t in g)/sum(o(t,e) for t in g):.2f}x" for e in E[1:]) + " |")
O.append("| Median of the seven task ratios | " + " | ".join(f"{st.median(o(t,'blender')/o(t,e) for t in T):.2f}x" for e in E[1:]) + " |"); O.append("| Geometric mean of the seven task ratios | " + " | ".join(f"{math.exp(st.mean(math.log(o(t,'blender')/o(t,e)) for t in T)):.2f}x" for e in E[1:]) + " |")
O += ["", "## Where the estimated cost comes from, USD", "", "| Engine | Output | Cache writes | Cache reads | Uncached input | Total |", "|---|---:|---:|---:|---:|---:|"]
P = CFG["price_usd_per_mtok"][R[T[0], "blender"]["model_requested"]]
for e in E:
    s = lambda k: sum(R[t, e]["tokens"][k] for t in T) / 1e6; c = [s("output") * P["output"], s("cache_write_1h") * P["cache_write_1h"] + s("cache_write_5m") * P["cache_write_5m"], s("cache_read") * P["cache_read"], s("input_uncached") * P["input"]]; O.append(f"| {e} | " + " | ".join(f"{x:.3f}" for x in c) + f" | {sum(c):.3f} |")
O += ["", "## Work pattern, sums over seven tasks", "", "| Engine | API responses | Builds (failed) | Previews | Docs lookups | Permission denials | Tool errors incl. denials | Engine time s | Agent time s | Final script characters |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for e in E:
    q = lambda k: sum(R[t, e][k] for t in T); n = sum(len(next((REPO / "runs" / f"{t}__{e}").glob("final_*")).read_text(encoding="utf-8")) for t in T)
    O.append(f"| {e} | {q('api_responses')} | {q('builds')} ({q('builds_failed')}) | {q('previews')} | {q('docs_calls')} | {q('permission_denials')} | {q('tool_errors')} | {q('engine_wall_ms_total')/1000:.1f} | {q('agent_wall_s'):.0f} | {n:,} |")
O += ["", "## Final script characters by task", "", "| Task | Blender | Sculta | Bob |", "|---|---:|---:|---:|"]
for t in T: O.append(f"| {t} | " + " | ".join(f"{len(next((REPO / 'runs' / f'{t}__{e}').glob('final_*')).read_text(encoding='utf-8')):,}" for e in E) + " |")
(REPO / "results" / "ANALYSIS.md").write_text("\n".join(O) + "\n", encoding="utf-8"); print("\n".join(O))
