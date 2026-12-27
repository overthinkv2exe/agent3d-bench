"""Validation, neutral renders, blinded sheets and tables. usage: postprocess.py [task ...] (tables are always rebuilt)"""
import csv, json, pathlib, random, sys, concurrent.futures as cf, subprocess
from common import CFG, HERE, REPO, LOCAL
import validate
RUNS, RES = REPO / "runs", REPO / "results"
def render(task, e):
    rd = RUNS / f"{task}__{e}"; out = rd / "renders"
    if not (rd / "out.glb").exists() or (out / "clay_threequarter.png").exists(): return
    out.mkdir(exist_ok=True); subprocess.run([sys.executable, "-B", str(HERE / "render.py"), "final", str(rd / "out.glb"), str(out), "1200", ",".join(map(str, validate.SPHERE[task[:2]]))])
def sheets(task):
    from PIL import Image, ImageDraw, ImageFont
    eng = CFG["order"][task]; f = ImageFont.truetype(str(pathlib.Path(__import__("matplotlib").get_data_path()) / "fonts/ttf/DejaVuSans.ttf"), 26); T = 600
    def sheet(rows, p):
        im = Image.new("RGB", (4 * T, len(rows) * T), (235, 235, 235)); d = ImageDraw.Draw(im)
        for y, (lab, e) in enumerate(rows):
            r = RUNS / f"{task}__{e}" / "renders"
            for x, n in enumerate(("original_front", "original_right", "original_threequarter", "clay_threequarter")):
                if (r / f"{n}.png").exists(): im.paste(Image.open(r / f"{n}.png").convert("RGB").resize((T, T), Image.LANCZOS), (x * T, y * T))
                else: d.text((x * T + 200, y * T + 280), "no output", font=f, fill=(120, 0, 0))
            d.text((14, y * T + 10), lab, font=f, fill=(0, 0, 0))
        im.save(p, quality=92)
    (RES / "sheets").mkdir(parents=True, exist_ok=True); (RES / "blind").mkdir(exist_ok=True)
    sheet([(CFG["engines"][e]["name"], e) for e in ("blender", "sculta", "bob")], RES / "sheets" / f"{task}.jpg")
    key = pathlib.Path(LOCAL.get("raw_log_root", str(REPO / "runs"))) / "blind_key.json"; K = json.loads(key.read_text()) if key.exists() else {}
    if task not in K: s = ["blender", "sculta", "bob"]; random.SystemRandom().shuffle(s); K[task] = dict(zip("ABC", s)); key.write_text(json.dumps(K))
    sheet(list(K[task].items()), RES / "blind" / f"{task}_blind.jpg")
def tables():
    rows = []
    for task in CFG["tasks"]:
        for e in ("blender", "sculta", "bob"):
            f = RUNS / f"{task}__{e}" / "result.json"
            if not f.exists(): continue
            r = json.loads(f.read_text(encoding="utf-8")); v = r.get("validation", {}); t = r["tokens"]
            rows.append({"task": task, "engine": e, "model": r["model_requested"], "status": "timed_out" if r["timed_out"] else r["status"], "pass": v.get("pass"), "pass_tolerant_posthoc": v.get("pass_tolerant"), "score": v.get("score"), "required_passed": v.get("required_passed"), "output_tokens": t["output"], "thinking_tokens_in_output": t["thinking_of_output"], "input_uncached": t["input_uncached"],
                "cache_write_5m": t["cache_write_5m"], "cache_write_1h": t["cache_write_1h"], "cache_write_unsplit": t["cache_write_unsplit"], "cache_read": t["cache_read"], "est_api_list_usd": r["est_api_list_usd"], "agent_wall_s": r["agent_wall_s"], "engine_wall_ms_total": r["engine_wall_ms_total"], "engine_wall_ms_last_ok": r["engine_wall_ms_last_ok"],
                "preview_wall_ms_total": r["preview_wall_ms_total"], "builds": r["builds"], "builds_failed": r["builds_failed"], "previews": r["previews"], "docs_calls": r["docs_calls"], "api_responses": r["api_responses"], "tool_errors": r["tool_errors"], "api_retries": r["api_retries"], "triangles": v.get("triangles"), "mesh_nodes": v.get("mesh_nodes"), "cpu_pct_mean": r["load"]["cpu_pct_mean"], "ram_used_gb_mean": r["load"]["ram_used_gb_mean"], "start": r["start"], "end": r["end"]})
    if not rows: return print("no results yet")
    with (RES / "metrics.csv").open("w", newline="", encoding="utf-8") as fo: w = csv.DictWriter(fo, rows[0]); w.writeheader(); w.writerows(rows)
    by = {(r["task"], r["engine"]): r for r in rows}; full = [t for t in CFG["tasks"] if all((t, e) in by for e in CFG["engines"])]; O = ["# Results", "", f"Complete triples: {len(full)} of {len(CFG['tasks'])}. One run per cell, so differences are observations, not estimates of a population effect.", "",
        "| Task | Engine | Pass (locked) | Pass (tolerant, post hoc) | Score | Output tokens | Blender/engine | Saving | List-price USD | Agent time s | Engine time ms | Builds (failed) |", "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for t in CFG["tasks"]:
        for e in ("blender", "sculta", "bob"):
            r = by.get((t, e)); b = by.get((t, "blender"))
            if not r: O.append(f"| {t} | {e} | not run | | | | | | | | | |"); continue
            q = b["output_tokens"] / r["output_tokens"] if b and r["output_tokens"] else None
            O.append(f"| {t} | {e} | {'yes' if r['pass'] else 'no'} | {'yes' if r['pass_tolerant_posthoc'] else 'no'} | {r['score']} | {r['output_tokens']:,} | {f'{q:.2f}x' if q and e != 'blender' else ''} | {f'{100*(1-1/q):.0f}%' if q and e != 'blender' else ''} | {r['est_api_list_usd']:.3f} | {r['agent_wall_s']:.0f} | {r['engine_wall_ms_total']:.0f} | {r['builds']} ({r['builds_failed']}) |")
    if full:
        O += ["", "## Totals over complete triples", "", "| Engine | Passed | Output tokens | Blender/engine | List-price USD | USD per passed output, failures included | Agent time s |", "|---|---:|---:|---:|---:|---:|---:|"]; S = {}
        for e in ("blender", "sculta", "bob"):
            R = [by[t, e] for t in full]; S[e] = {"pass": sum(bool(r["pass"]) for r in R), "out": sum(r["output_tokens"] for r in R), "usd": sum(r["est_api_list_usd"] for r in R), "s": sum(r["agent_wall_s"] for r in R)}; x = S[e]
            O.append(f"| {e} | {x['pass']}/{len(R)} | {x['out']:,} | {S['blender']['out']/x['out']:.2f}x | {x['usd']:.3f} | {x['usd']/x['pass']:.3f} | {x['s']:.0f} |" if x["pass"] else f"| {e} | 0/{len(R)} | {x['out']:,} | {S['blender']['out']/x['out']:.2f}x | {x['usd']:.3f} | none passed | {x['s']:.0f} |")
        for k, lab in (("pass", "locked criterion"), ("pass_tolerant_posthoc", "tolerant, post hoc")):
            T = [t for t in full if all(by[t, e][k] for e in CFG["engines"])]; O += ["", f"Tasks where all three passed ({lab}): {len(T)} ({', '.join(T) or 'none'})."]
            if T: B = {e: sum(by[t, e]["output_tokens"] for t in T) for e in CFG["engines"]}; O += [f"On those tasks only: Blender/Sculta {B['blender']/B['sculta']:.2f}x, Blender/Bob {B['blender']/B['bob']:.2f}x, Sculta/Bob {B['sculta']/B['bob']:.2f}x output tokens."]
        O += ["", "Passed under the tolerant criterion: " + ", ".join(f"{e} {sum(bool(by[t, e]['pass_tolerant_posthoc']) for t in full)}/{len(full)}" for e in ("blender", "sculta", "bob")) + "."]
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
        C = {"blender": "#4C6A92", "sculta": "#C8553D", "bob": "#3A8F6B"}; fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
        for a, k, l in ((ax[0], "output_tokens", "Output tokens per run"), (ax[1], "est_api_list_usd", "Estimated API list price per run, USD")):
            for i, e in enumerate(("blender", "sculta", "bob")):
                bars = a.bar(np.arange(len(full)) + (i - 1) * .27, [by[t, e][k] for t in full], .25, color=C[e], label=CFG["engines"][e]["name"])
                for q, t in zip(bars, full):
                    if not by[t, e]["pass"]: q.set_hatch("///"); q.set_edgecolor("white")
            a.set_title(l, loc="left", fontsize=11); a.set_xticks(range(len(full)), [t.split("_", 1)[1].replace("_", "\n") for t in full], fontsize=8); a.spines[["top", "right"]].set_visible(False)
        ax[0].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=C[e], label=CFG["engines"][e]["name"]) for e in C], frameon=False, fontsize=9); fig.supxlabel("Hatched bars failed the validator. One run per bar.", fontsize=9); fig.savefig(RES / "tokens_and_cost.png", dpi=160); plt.close(fig)
    (RES / "TABLES.md").write_text("\n".join(O) + "\n", encoding="utf-8"); print("\n".join(O[4:]))
if __name__ == "__main__":
    for task in sys.argv[1:]:
        for e in CFG["engines"]:
            f = RUNS / f"{task}__{e}" / "result.json"
            if not f.exists(): continue
            r = json.loads(f.read_text(encoding="utf-8")); g = f.parent / "out.glb"
            v = validate.run(task, str(g)) if g.exists() else {"task": task, "pass": False, "score": 0.0, "checks": [{"id": "glb_exists", "ok": False, "required": True, "detail": "no deliverable"}]}
            (f.parent / "validation.json").write_text(json.dumps(v, indent=1, default=str), encoding="utf-8"); r["validation"] = {k: x for k, x in v.items() if k != "checks"}; r["validation"]["failed_checks"] = [c["id"] for c in v["checks"] if not c["ok"]]
            w = validate.run(task, str(g), tolerant=True) if g.exists() else v; r["validation"].update(pass_tolerant=w["pass"], score_tolerant=w["score"], reoriented_zero_area_triangles=w.get("reoriented_zero_area_triangles", 0)); f.write_text(json.dumps(r, indent=1), encoding="utf-8")
        with cf.ThreadPoolExecutor(2) as ex: list(ex.map(lambda e: render(task, e), CFG["engines"]))
        sheets(task)
    tables()
