"""Shared paths and helpers. Tool locations come from environment variables or a git-ignored local_paths.json."""
import json, os, pathlib, hashlib
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
_local = HERE / "local_paths.json"
LOCAL = json.loads(_local.read_text(encoding="utf-8")) if _local.exists() else {}

def path(key):
    v = os.environ.get("A3D_" + key.upper()) or LOCAL.get(key)
    if not v:
        raise SystemExit(f"Set A3D_{key.upper()} or add '{key}' to harness/local_paths.json (see README)")
    return v

def sha256(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
