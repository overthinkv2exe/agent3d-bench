"""Usage extraction on a synthetic stream: duplicates, partial usage, two cache TTLs, an interrupted response."""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "harness")); from metrics import extract
def se(ev): return {"type": "stream_event", "event": ev}
st = lambda i, **u: se({"type": "message_start", "message": {"id": i, "model": "claude-opus-5-6", "usage": u}}); de = lambda **u: se({"type": "message_delta", "usage": u})
A = {"type": "assistant", "message": {"id": "m1", "content": [{"type": "tool_use", "name": "Write"}], "usage": {"output_tokens": 3}}}
ev = [st("m1", input_tokens=10, output_tokens=1, cache_creation_input_tokens=300, cache_read_input_tokens=0, cache_creation={"ephemeral_5m_input_tokens": 100, "ephemeral_1h_input_tokens": 200}), A, dict(A, message=dict(A["message"], content=[])), de(output_tokens=500),
      {"type": "user", "message": {"content": [{"type": "tool_result", "is_error": True}]}}, st("m2", input_tokens=5, output_tokens=1, cache_read_input_tokens=300), de(output_tokens=250)]
res = {"type": "result", "subtype": "success", "is_error": False, "modelUsage": {"claude-opus-5-6": {"outputTokens": 750}}}
def go(e): p = pathlib.Path(tempfile.mkdtemp()) / "s"; p.write_text("".join(f"0.1\t{json.dumps(x)}\n" for x in e)); return extract(p, "claude-opus-5-6")
r = go(ev + [res]); t = r["tokens"]; assert (t["output"], t["input_uncached"], t["cache_write_5m"], t["cache_write_1h"], t["cache_read"], t["cache_write_unsplit"]) == (750, 15, 100, 200, 300, 0), t
assert r["crosscheck"]["matches"] and r["tool_calls"] == {"Write": 1} and r["tool_errors"] == 1 and r["status"] == "completed"
assert abs(r["est_api_list_usd"] - (15*4 + 100*5 + 200*8 + 300*.2 + 750*20) / 1e6) < 1e-5
r = go(ev); assert r["status"] == "no_result" and r["tokens"]["output"] == 750; print("metrics ok")
