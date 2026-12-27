"""Runs complete triples in pre-registered order. usage: run_triple.py T1_flange_plate [T2_... ...] [--model auto]
Guards: subscription login only, time ceiling for a whole triple, stop on any limit or auth problem."""
import datetime as dt, json, os, pathlib, subprocess, sys
from common import CFG, HERE, REPO, path
ENV = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CLAUDE", "ANTHROPIC"))}; ENV["CLAUDE_CONFIG_DIR"] = path("claude_config_dir")
def auth():
    p = subprocess.run([path("claude"), "auth", "status"], env=ENV, capture_output=True, text=True, encoding="utf-8"); s = json.loads(p.stdout or "{}")
    if not s.get("loggedIn"): raise SystemExit("STOP: the Claude CLI is not logged in")
    if "api" in str(s.get("authMethod", "")).lower() or "console" in str(s.get("authMethod", "")).lower() or s.get("apiProvider") != "firstParty": raise SystemExit("STOP: not a subscription login")
def probe(model):
    p = subprocess.run([path("claude"), "-p", "Reply with OK.", "--model", model, "--effort", "low", "--safe-mode", "--strict-mcp-config", "--tools", "", "--no-session-persistence", "--output-format", "json"], env=ENV, cwd=path("raw_log_root"), capture_output=True, text=True, encoding="utf-8", timeout=90)
    r = json.loads(p.stdout or "{}"); ok = not r.get("is_error", True) and model in r.get("modelUsage", {}); return ok, {"model": model, "ok": ok, "usage": r.get("modelUsage"), "error": r.get("api_error") or (r.get("result") if not ok else None)}
def choose():
    f = REPO / "runs" / "model_choice.json"
    if f.exists(): return json.loads(f.read_text())["model"]
    log = []
    for m in (CFG["model_preferred"], CFG["model_fallback"]):
        ok, i = probe(m); log.append(i)
        if ok: f.write_text(json.dumps({"model": m, "chosen_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "probes": log}, indent=1)); return m
        if "limit" in str(i["error"]).lower() or "credential" in str(i["error"]).lower(): break
    raise SystemExit(f"STOP: no model available: {log}")
def main():
    pathlib.Path(path("raw_log_root")).mkdir(parents=True, exist_ok=True); auth(); model = choose(); print("model", model, flush=True)
    for task in sys.argv[1:]:
        now = dt.datetime.now(); h, m = map(int, CFG["last_run_must_end_by_local"].split(":")); left = (now.replace(hour=h, minute=m, second=0) - now).total_seconds() / 60
        todo = [e for e in CFG["order"][task] if not (REPO / "runs" / f"{task}__{e}" / "result.json").exists()]
        if left < len(todo) * (CFG["max_minutes"] + 0.6): raise SystemExit(f"STOP: {left:.0f} min left, not enough for {len(todo)} more runs of {task}")
        for e in todo:
            rd = REPO / "runs" / f"{task}__{e}"
            subprocess.run([sys.executable, "-B", str(HERE / "run_one.py"), task, e, model])
            f = rd / "result.json"
            if not f.exists(): raise SystemExit(f"STOP: {task} {e} produced no record")
            r = json.loads(f.read_text(encoding="utf-8")); rl = r.get("rate_limit") or {}
            infra = r["tokens"]["output"] == 0 or (r["status"] not in ("completed", "error_max_turns", "no_result") and not r["timed_out"])
            if infra:   # kept on disk, reported, and the only case in which a cell may be run again
                n = len(list(rd.parent.glob(f"{task}__{e}.infra*"))) + 1; rd.rename(rd.parent / f"{task}__{e}.infra{n}"); raise SystemExit(f"STOP: infrastructure failure ({r['status']}), stored as .infra{n}")
            if rl.get("status") not in (None, "allowed"): raise SystemExit(f"STOP: rate limit status {rl.get('status')}")
            u = {k: v.get("utilization") or 0 for k, v in (rl.get("unifiedWindows") or {}).items()}; print("plan utilization", u, flush=True)
            if u.get("five_hour", 0) >= 0.85 or u.get("seven_day", 0) >= 0.95 or rl.get("isUsingOverage"): raise SystemExit("STOP: close to a plan limit")
        subprocess.run([sys.executable, "-B", str(HERE / "postprocess.py"), task])
if __name__ == "__main__": main()
