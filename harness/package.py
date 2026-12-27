"""Prepares the folder for publication: strips local paths from run logs, scans for private data, writes SHA256SUMS."""
import json, os, pathlib, re, sys
from common import REPO, LOCAL, sha256
TXT = {".md", ".json", ".jsonl", ".csv", ".py", ".txt", ".pipe", ".sculta", ".sh", ".html"}
user = pathlib.Path.home().name
SUBS = [(re.compile(r"[A-Za-z]:(?:\\\\|\\|/)+[^\s\"'<>|]*?_private(?:\\\\|\\|/)+ws(?:\\\\|\\|/)+[0-9a-f]{12}", re.I), "<workspace>"),
        (re.compile(r"[A-Za-z]:(?:\\\\|\\|/)+Users(?:\\\\|\\|/)+[^\\/\s\"']+", re.I), "<home>"), (re.compile(r"[A-Za-z]:(?:\\\\|\\|/)+AIResearchLab", re.I), "<lab>")]
for p in (REPO / "runs").rglob("*"):
    if p.suffix in TXT and p.name != "prompt.md":
        s = p.read_text(encoding="utf-8"); n = s
        for r, t in SUBS: n = r.sub(t, n)
        if n != s: p.write_text(n, encoding="utf-8", newline="\n"); print("sanitized", p.relative_to(REPO))
for p in (REPO / "runs").glob("*/result.json"):   # account limit data stays in the private raw log
    r = json.loads(p.read_text(encoding="utf-8"))
    if r.pop("rate_limit", None): p.write_text(json.dumps(r, indent=1), encoding="utf-8")
extra = [x for x in os.environ.get("A3D_PRIVATE_TERMS", "").split(",") if x]
BAD = re.compile("|".join([re.escape(user)] + [re.escape(x) for x in extra] + [r"[A-Za-z]:\\\\?Users", r"sk-ant-", r"oauth", r"\"session_id\"", r"[\w.+-]+@[\w-]+\.(?:com|net|org|de|es)\b"]), re.I)
hits = []
for p in sorted(REPO.rglob("*")):
    if p.is_file() and "__pycache__" not in p.parts and p.name != "local_paths.json":
        b = p.read_bytes(); s = b.decode("utf-8", "ignore") if p.suffix in TXT else b.decode("latin-1")
        rx = BAD if p.suffix in TXT else re.compile("|".join([r"[A-Za-z]:[\\/]Users", r"sk-ant-"] + [re.escape(x) for x in extra if len(x) > 5]))
        for m in rx.finditer(s):
            if p.name != "package.py": hits.append(f"{p.relative_to(REPO)}: {m.group(0)[:40]}")
print("private-data scan:", "clean" if not hits else "\n  ".join([f"{len(hits)} hit(s)"] + hits[:20]))
files = [p for p in sorted(REPO.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.name not in ("SHA256SUMS", "local_paths.json")]
(REPO / "SHA256SUMS").write_text("".join(f"{sha256(p)}  {p.relative_to(REPO).as_posix()}\n" for p in files), encoding="utf-8", newline="\n"); print(len(files), "files hashed"); sys.exit(bool(hits))
