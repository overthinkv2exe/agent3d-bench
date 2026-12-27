"""One measured run: fresh Claude Code CLI session, empty workspace, fixed ceilings, full usage capture.
usage: run_one.py <task> <engine> <model>"""
import ctypes, datetime as dt, json, os, pathlib, platform, shutil, subprocess, sys, threading, time, uuid
import psutil
from common import CFG, HERE, REPO, path, sha256
from metrics import extract
task, eng, model = sys.argv[1:4]
assert task in CFG["tasks"] and eng in CFG["engines"] and model in CFG["price_usd_per_mtok"]
rid = f"{task}__{eng}"; rd = REPO / "runs" / rid
if (rd / "result.json").exists(): raise SystemExit(f"{rid} already has a result; runs are never overwritten")
now = dt.datetime.now(); hh, mm = map(int, CFG["last_run_must_end_by_local"].split(":"))
deadline = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
limit_s = CFG["max_minutes"] * 60
if (deadline - now).total_seconds() < limit_s + 30: raise SystemExit("REFUSED: not enough time before the hard stop")
if any(os.environ.get(k) for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")): print("note: API credentials in the parent environment are not passed on")

rd.mkdir(parents=True, exist_ok=True)
ws = pathlib.Path(path("workspace_root")) / uuid.uuid4().hex[:12]; ws.mkdir(parents=True)
raw = pathlib.Path(path("raw_log_root")); raw.mkdir(parents=True, exist_ok=True)
ctxf = raw / f"{rid}.ctx.json"
for c in ("build", "preview", "docs"):
    (ws / c).write_text(f'#!/bin/bash\nexec "{pathlib.Path(sys.executable).as_posix()}" "{(HERE/"agent_tool.py").as_posix()}" "{ctxf.as_posix()}" {c} "$@"\n', encoding="utf-8", newline="\n")
E_ = CFG["engines"][eng]; T = REPO / "tasks"
notes = (T / f"engine_{eng}.md").read_text(encoding="utf-8").strip()
if "{SPEC}" in notes: notes = notes.replace("{SPEC}", subprocess.run([path(eng), "spec"], capture_output=True, text=True, encoding="utf-8").stdout.strip())
prompt = (T / "common_prompt.md").read_text(encoding="utf-8")
for k, v in {"ENGINE_NOTES": notes, "TASK_SPEC": (T / f"{task}.md").read_text(encoding="utf-8").strip(), "ENGINE_NAME": E_["name"], "MODEL_FILE": E_["model_file"],
             "MAX_BUILDS": CFG["max_builds"], "MAX_PREVIEWS": CFG["max_previews"], "MAX_MINUTES": CFG["max_minutes"]}.items(): prompt = prompt.replace("{" + k + "}", str(v))
(rd / "prompt.md").write_text(prompt, encoding="utf-8", newline="\n")

keep = ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "APPDATA", "LOCALAPPDATA", "PROGRAMDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "OS", "PATH", "HOME", "LANG")
env = {k: v for k, v in os.environ.items() if k.upper() in keep}
env.update(CLAUDE_CONFIG_DIR=path("claude_config_dir"), CLAUDE_CODE_GIT_BASH_PATH=path("bash").replace("/", "\\"), DISABLE_AUTOUPDATER="1", DISABLE_TELEMETRY="1", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
argv = [path("claude"), "-p", "--model", model, "--effort", CFG["effort"], "--safe-mode", "--strict-mcp-config", "--no-chrome", "--disable-slash-commands", "--no-session-persistence",
        "--tools", "Bash,Read,Write,Edit", "--permission-mode", "acceptEdits", "--permission-prompts", "none", "--allowedTools", "Bash(./build)", "Bash(./preview)", "Bash(./docs:*)",
        "--max-turns", str(CFG["max_turns"]), "--output-format", "stream-json", "--include-partial-messages", "--verbose"]

# kill-on-close job object: if this harness dies, the CLI and every child die with it
k32 = ctypes.WinDLL("kernel32", use_last_error=True) if os.name == "nt" else None
def job_for(pid):
    from ctypes import wintypes as w
    class B(ctypes.Structure): _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
    class X(ctypes.Structure): _fields_ = [("Basic", B), ("io", ctypes.c_uint64 * 6), ("p", ctypes.c_size_t * 4)]
    k32.CreateJobObjectW.restype = w.HANDLE; k32.OpenProcess.restype = w.HANDLE
    j = k32.CreateJobObjectW(None, None); x = X(); x.Basic.LimitFlags = 0x2000
    if not k32.SetInformationJobObject(w.HANDLE(j), 9, ctypes.byref(x), ctypes.sizeof(x)): raise OSError(ctypes.get_last_error())
    h = k32.OpenProcess(0x1F0FFF, False, pid)
    if not k32.AssignProcessToJobObject(w.HANDLE(j), w.HANDLE(h)): raise OSError(ctypes.get_last_error())
    return j

load, stop = [], threading.Event()
def sampler():
    psutil.cpu_percent()
    while not stop.wait(2): load.append((psutil.cpu_percent(), psutil.virtual_memory().used / 2**30))
pre = psutil.cpu_percent(1.0)
t0 = time.time(); start = dt.datetime.now().astimezone()
ctxf.write_text(json.dumps({"ws": str(ws), "artifacts": str(rd), "engine": eng, "t0": t0}), encoding="utf-8")
threading.Thread(target=sampler, daemon=True).start()
rawf = raw / f"{rid}.stream.jsonl"; timed_out = False
with rawf.open("wb") as fo, (raw / f"{rid}.stderr.txt").open("wb") as fe:
    # the prompt comes from a file: writing it to a pipe could block before the time limit starts
    with (rd / "prompt.md").open("rb") as fi: p = subprocess.Popen(argv, cwd=ws, env=env, stdin=fi, stdout=subprocess.PIPE, stderr=fe)
    job = job_for(p.pid) if k32 else None
    def pump():
        for line in p.stdout:   # prefix every event with its arrival time so tool and API time can be separated
            fo.write(b"%.3f\t" % (time.time() - t0) + line); fo.flush()
    th = threading.Thread(target=pump, daemon=True); th.start()
    try: p.wait(limit_s)
    except subprocess.TimeoutExpired:
        timed_out = True
        if job: k32.TerminateJobObject(ctypes.c_void_p(job), 1)
        else: p.kill()
        p.wait(20)
    th.join(10)
wall = time.time() - t0; stop.set()
if (ws / "out.glb").exists(): shutil.copy(ws / "out.glb", rd / "out.glb")
src = ws / E_["model_file"]
if src.exists(): shutil.copy(src, rd / ("final_" + src.name))
m = extract(rawf, model)
tl = [json.loads(l) for l in (rd / "tool_log.jsonl").read_text(encoding="utf-8").splitlines()] if (rd / "tool_log.jsonl").exists() else []
b = [e for e in tl if e["cmd"] == "build"]
res = {"run_id": rid, "task": task, "engine": eng, "engine_version": E_["version"], "model_requested": model, "effort": CFG["effort"], "cli_version": "2.1.358",
       "start": start.isoformat(timespec="seconds"), "end": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "agent_wall_s": round(wall, 1), "timed_out": timed_out, "exit_code": p.returncode,
       "has_glb": (rd / "out.glb").exists(), "builds": len(b), "builds_failed": sum(not e["ok"] for e in b), "previews": sum(e["cmd"] == "preview" for e in tl), "docs_calls": sum(e["cmd"] == "docs" for e in tl),
       "engine_wall_ms_total": round(sum(e["engine_wall_ms"] for e in b), 1), "engine_wall_ms_last_ok": next((e["engine_wall_ms"] for e in reversed(b) if e["ok"]), None),
       "preview_wall_ms_total": round(sum(e.get("wall_ms", 0) for e in tl if e["cmd"] == "preview"), 1), "manual_intervention_s": 0, **m,
       "load": {"cpu_pct_before": pre, "cpu_pct_mean": round(sum(c for c, _ in load) / max(1, len(load)), 1), "cpu_pct_max": max((c for c, _ in load), default=None), "ram_used_gb_mean": round(sum(r for _, r in load) / max(1, len(load)), 1)},
       "prompt_sha256": sha256(rd / "prompt.md"), "harness_config_sha256": sha256(HERE / "config.json")}
(rd / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps({k: res[k] for k in ("run_id", "agent_wall_s", "timed_out", "has_glb", "builds", "builds_failed", "previews", "status", "tokens", "est_api_list_usd", "rate_limit")}))
