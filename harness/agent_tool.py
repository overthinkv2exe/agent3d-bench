"""build / preview / docs commands offered to the agent. Same limits, logging and output cap for every engine."""
import json, pathlib, shutil, subprocess, sys, time
from common import CFG, HERE, path
ctx_file = pathlib.Path(sys.argv[1]); cmd = sys.argv[2]; args = sys.argv[3:]
ctx = json.loads(ctx_file.read_text(encoding="utf-8"))
ws, art, eng = pathlib.Path(ctx["ws"]), pathlib.Path(ctx["artifacts"]), ctx["engine"]
log = art / "tool_log.jsonl"
events = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
CAP = 6000

def emit(**k):
    k = {"t": round(time.time() - ctx["t0"], 2), "cmd": cmd, **k}
    with log.open("a", encoding="utf-8") as f: f.write(json.dumps(k) + "\n")

def run(argv, timeout):
    t = time.perf_counter()
    try:
        p = subprocess.run(argv, cwd=ws, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, p.stdout + p.stderr, 1000 * (time.perf_counter() - t)
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout} s", 1000 * (time.perf_counter() - t)

def blender(script, *rest):
    return [path("blender"), "-b", "--factory-startup", "--python-exit-code", "3", "-P", str(HERE / script), "--", *map(str, rest)]

def marked(txt):
    return "\n".join(l[2:] for l in txt.splitlines() if l.startswith("@@"))

def show(s):
    print(s if len(s) <= CAP else s[:CAP] + "\n[output cut]")

if cmd == "build":
    n = sum(e["cmd"] == "build" for e in events) + 1
    src = ws / CFG["engines"][eng]["model_file"]
    if n > CFG["max_builds"]:
        print("Build limit reached. The last successful out.glb is your deliverable."); sys.exit(1)
    if not src.exists():
        print(f"{src.name} does not exist yet."); sys.exit(1)
    tmp = ws / "_new.glb"; tmp.unlink(missing_ok=True); extra = {}
    if eng == "blender":
        rc, txt, ms = run(blender("blender_build.py", src, tmp), CFG["build_timeout_s"])
        out = marked(txt) or txt[-1500:]
        for l in out.splitlines():
            if l.startswith("TIMING"): extra = {k: float(v) for k, v in (p.split("=") for p in l.split()[1:])}
        out = "\n".join(l for l in out.splitlines() if not l.startswith("TIMING"))
    elif eng == "sculta":
        rc, out, ms = run([path("sculta"), "eval", "--strict", "--critique", "--scene", "--no-fs", "--out", tmp.name, src.name], CFG["build_timeout_s"])
    else:
        rc, out, ms = run([path("bob"), "eval", "--scene", "--out", tmp.name, src.name], CFG["build_timeout_s"])
    ok = tmp.exists() and tmp.stat().st_size > 0 and (rc == 0)
    cp = art / "checkpoints"; cp.mkdir(exist_ok=True)
    shutil.copy(src, cp / f"build{n:02d}{src.suffix}")
    if ok:
        shutil.copy(tmp, cp / f"build{n:02d}.glb"); tmp.replace(ws / "out.glb")
    tmp.unlink(missing_ok=True)
    emit(n=n, ok=ok, rc=rc, engine_wall_ms=round(ms, 1), report=out[:CAP], **extra)
    show(out.replace("_new.glb", "out.glb")); print(f"[build {n}/{CFG['max_builds']}: {'wrote out.glb' if ok else 'FAILED, out.glb unchanged'}]")
elif cmd == "preview":
    n = sum(e["cmd"] == "preview" for e in events) + 1
    if n > CFG["max_previews"]: print("Preview limit reached."); sys.exit(1)
    if not (ws / "out.glb").exists(): print("No out.glb yet."); sys.exit(1)
    d = art / "previews"; d.mkdir(exist_ok=True)
    rc, txt, ms = run([sys.executable, str(HERE / "render.py"), "sheet", str(ws / "out.glb"), str(ws / "preview.png")], 90)
    ok = rc == 0 and (ws / "preview.png").exists()
    if ok: shutil.copy(ws / "preview.png", d / f"preview{n:02d}.png")
    emit(n=n, ok=ok, wall_ms=round(ms, 1), err=None if ok else txt[-800:])
    print(f"preview.png written [preview {n}/{CFG['max_previews']}]" if ok else "preview failed: " + txt[-300:])
elif cmd == "docs":
    topic = args[0] if args else ""
    if eng == "blender": rc, txt, ms = run(blender("blender_docs.py", topic), 60); txt = marked(txt)
    elif eng == "sculta": rc, txt, ms = run([path("sculta"), "spec", "--topic", topic], 20)
    else: rc, txt, ms = run([path("bob"), "spec", topic], 20)
    emit(topic=topic, rc=rc, chars=len(txt), wall_ms=round(ms, 1)); show(txt)
