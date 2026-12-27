"""Writes or checks PREREGISTRATION.json: hashes of everything that defines the test. usage: lock.py write|check"""
import datetime as dt, json, sys
from common import REPO, sha256
F = ["PROTOCOL.md"] + sorted(p.relative_to(REPO).as_posix() for d, g in (("tasks", "*.md"), ("harness", "*.py"), ("harness", "config.json"), ("tests", "*.py")) for p in (REPO / d).glob(g))
L = REPO / "PREREGISTRATION.json"; now = {f: sha256(REPO / f) for f in F}
if sys.argv[1] == "write":
    if L.exists(): raise SystemExit("already locked")
    L.write_text(json.dumps({"locked_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "measured_runs_before_lock": len(list((REPO / "runs").glob("*/result.json"))), "sha256": now}, indent=1), encoding="utf-8"); print("locked", len(F), "files")
else:
    old = json.loads(L.read_text(encoding="utf-8"))["sha256"]; d = [f for f in sorted(set(old) | set(now)) if old.get(f) != now.get(f)]; print("unchanged" if not d else f"CHANGED since lock: {d}"); sys.exit(bool(d))
