"""Usage extraction from the CLI's stream-json. Each API response is counted once, by message id, using its final usage."""
import json, pathlib, collections
from common import CFG
def extract(rawf, model):
    final, models, order, cur = {}, {}, [], None
    calls, errs, denied, retries, result, limits = collections.Counter(), 0, 0, 0, None, []
    unparsed = 0
    for line in pathlib.Path(rawf).read_text(encoding="utf-8", errors="replace").splitlines():
        try: _, js = line.split("\t", 1); e = json.loads(js)
        except ValueError: unparsed += 1; continue
        t = e.get("type")
        if t == "stream_event":
            ev = e["event"]
            if ev["type"] == "message_start":
                cur = ev["message"]["id"]; models[cur] = ev["message"]["model"]
                if cur not in final: order.append(cur)
                final[cur] = dict(ev["message"]["usage"])
            elif ev["type"] == "message_delta" and cur: final[cur].update({k: v for k, v in ev.get("usage", {}).items() if v is not None})
        elif t == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use": calls[c["name"]] += 1
        elif t == "user":
            for c in e["message"].get("content", []) if isinstance(e["message"].get("content"), list) else []:
                if c.get("type") == "tool_result" and c.get("is_error"): errs += 1
        elif t == "system" and e.get("subtype") == "api_retry": retries += 1
        elif t == "rate_limit_event": limits.append(e.get("rate_limit_info", {}))
        elif t == "result": result = e
    tok = collections.Counter()
    for u in final.values():
        cc = u.get("cache_creation") or {}
        w5, w1 = cc.get("ephemeral_5m_input_tokens", 0), cc.get("ephemeral_1h_input_tokens", 0)
        tok["output"] += u.get("output_tokens", 0); tok["input_uncached"] += u.get("input_tokens", 0); tok["cache_read"] += u.get("cache_read_input_tokens", 0)
        tok["cache_write_5m"] += w5; tok["cache_write_1h"] += w1; tok["cache_write_unsplit"] += u.get("cache_creation_input_tokens", 0) - w5 - w1
        tok["thinking_of_output"] += (u.get("output_tokens_details") or {}).get("thinking_tokens", 0)
    P = CFG["price_usd_per_mtok"][model]
    usd = (tok["input_uncached"] * P["input"] + tok["cache_write_5m"] * P["cache_write_5m"] + (tok["cache_write_1h"] + tok["cache_write_unsplit"]) * P["cache_write_1h"] + tok["cache_read"] * P["cache_read"] + tok["output"] * P["output"]) / 1e6
    mu = (result or {}).get("modelUsage") or {}
    xo = sum(v.get("outputTokens", 0) for v in mu.values())
    status = "completed" if result and not result.get("is_error") and result.get("subtype") == "success" else ((result or {}).get("subtype") if result and result.get("subtype") != "success" else (result or {}).get("api_error") or ("api_error" if result else "no_result"))
    keys = ("output", "thinking_of_output", "input_uncached", "cache_write_5m", "cache_write_1h", "cache_write_unsplit", "cache_read")
    return {"status": status, "api_responses": len(order), "models_seen": sorted(set(models.values())), "tokens": {k: tok[k] for k in keys}, "est_api_list_usd": round(usd, 5),
            "crosscheck": {"modelUsage_output": xo if mu else None, "matches": (xo == tok["output"]) if mu else None, "cli_reported_usd": (result or {}).get("total_cost_usd"), "modelUsage_models": sorted(mu)},
            "tool_calls": dict(calls), "tool_errors": errs, "permission_denials": len((result or {}).get("permission_denials", [])), "api_retries": retries, "num_turns": (result or {}).get("num_turns"),
            "api_duration_ms": (result or {}).get("duration_api_ms"), "rate_limit": limits[-1] if limits else None, "unparsed_lines": unparsed}
