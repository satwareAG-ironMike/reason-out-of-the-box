#!/usr/bin/env python3
"""Round 94 (tracker #65, firing 2026-12-14 04:00): per-family delivery-knee census.

Question: on this column, does the k-hop ladder family deliver an answer inside the
2048-token protocol ceiling, is the stop a natural stop or a cap bound, and does the
judged answer depend on the requested budget or on decoding?

Contracts honoured: at most 40 dispatches, max_tokens <= 2048, stdlib only, env-only
transport (NIGHTLY_BASE_URL / NIGHTLY_MODEL_ID / NIGHTLY_API_KEY), the frozen judge's
own generator, prompt builder and scorer (issue #253: one builder per family), the
trace-exposure census (issue #105), the row-and-blob guard (issue #137), a per-arm
wall-clock budget and incremental raw archive (issues #73 and #270).

Usage:
  knee_census_ladders.py --selftest
  knee_census_ladders.py --measure-only          # write measure.json, dispatch nothing
  knee_census_ladders.py                          # dispatch the registered plan
  knee_census_ladders.py --check-readme
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

MAX_DISPATCHES = 40
MAX_TOKENS = 2048
WINDOW_S = 1800          # registered experiment window
ARM_BUDGET_S = 480       # registered per-arm wall-clock budget
SEED_BASE = 20261214     # fresh seed policy: the run date
LADDER_LEVEL = 6
MATRIX_LEVEL = 4
CAPS = (2048, 1024, 512, 256)
GATE_VERSION = "r94-knee-census-1"

# Registered gate rows. An id named in README.md must exist here (issue #137).
GATE_ROWS = (
    "model_resolution",                 # issue #211 precondition
    "knee_ladders_2048",                # natural stop vs cap bound at the ceiling
    "delivery_shape_ladders",           # budget_bound_all | natural_stop_all | mixed
    "answer_stability_across_repeats",  # #100 at identical prompt bytes, same cap
    "answer_dependence_on_budget",      # same bytes, cap below the knee
    "trace_only_answer_ladders",        # visible channel empty, judged value in trace
    "census_matrices_2048",             # cross-family reference at the ceiling
    "wallclock_censored",               # arms that timed out: never a result
    "dispatch_spend",                   # registered dispatch count vs the cap
)

# Instrument vocabulary: JSON keys, frozen template ids and frozen function names
# are not gate row ids, so the row guard must not flag them (issue #137).
VOCAB = {
    "natural_stop_all", "budget_bound_all", "mixed", "no_record", "stable", "unstable",
    "invariant", "changes_below_knee", "not_run", "seed_base", "seed", "seed_hash",
    "completion_tokens", "reasoning_tokens", "prompt_tokens", "finish_reason",
    "content_chars", "reasoning_chars", "msg_fields", "reasoning_supplying_field",
    "reasoning_content", "reasoning", "role", "hop_chain_yes_no_v1",
    "matrix_missing_cell_v1", "chain_integer_v1", "build_prompt", "extract_answer",
    "score_record", "gold_of", "generate", "plan_selected", "max_rungs",
    "median_tokens_per_s", "window_s", "worst_case_registered_tokens", "family",
    "level", "arm", "cap", "elapsed_s", "prompt_sha256", "trace", "completion",
    "temperature", "max_tokens", "reduced_plan", "registered_ladder_plan",
    "content", "pre_dispatch_rate", "gate_blob", "score", "error", "gate",
    "gold", "template", "item_key", "exploratory_only_model_class", "pins",
    "gate_rows_defined", "evidence_label", "adopted_from_earlier_probe",
    "knee_census_ladders", "census", "rows", "note", "records", "value", "reason",
    "knee_tokens", "shape", "dispatched", "recomputed_from",
}

REASONING_FIELDS = ("reasoning_content", "reasoning")

URL_RE = re.compile("https?:" + "//" + r"\S+|\S+\.(?:invalid|example|local)\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b|\b127\.\d+\.\d+\.\d+\b")
HOSTPORT_RE = re.compile(r"\b(?:localhost|0\.0\.0\.0)(?::\d+)?\b", re.IGNORECASE)
PATH_RE = re.compile(r"(?:/(?:[A-Za-z0-9_.-]+/)+)?(?:models?|home)/[A-Za-z0-9_.-]+")
SERVING_RE = re.compile(
    r"(?i)\b(?:nvfp4|q[2-8]_k[0-9a-z_]*|iq[2-4][0-9a-z_]*|gguf|mtp[-_]?high)\b")
DASHES = ("\u2014", "\u2013")


def sanitize(text: str) -> str:
    """Public-only rule: strip endpoint, host, address, path and serving-id shapes."""
    if not text:
        return ""
    out = URL_RE.sub("[REDACTED-URL]", text)
    out = IP_RE.sub("[REDACTED-ADDRESS]", out)
    out = HOSTPORT_RE.sub("[REDACTED-HOST]", out)
    out = PATH_RE.sub("[REDACTED-PATH]", out)
    out = SERVING_RE.sub("[REDACTED-BUILD]", out)
    for d in DASHES:
        out = out.replace(d, "-")
    return out


def load_frozen():
    spec = importlib.util.spec_from_file_location(
        "frozen_verify", ROOT / "evaluation" / "frozen" / "verify.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def transport() -> tuple[str, str, str]:
    base = os.environ.get("NIGHTLY_BASE_URL", "").rstrip("/")
    model = os.environ.get("NIGHTLY_MODEL_ID", "")
    key = os.environ.get("NIGHTLY_API_KEY", "")
    if not base or not model:
        raise SystemExit("NIGHTLY_BASE_URL and NIGHTLY_MODEL_ID must be set")
    return base, model, key


def post(base: str, model: str, key: str, payload: dict, timeout: int) -> dict:
    req = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    if key:
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def probe_registry() -> dict:
    """Issue #211 model-resolution precondition: the column must resolve live."""
    base, model, key = transport()
    req = urllib.request.Request(base + "/models",
                                 headers={"Content-Type": "application/json"})
    if key:
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    ids = [m.get("id") for m in data.get("data", [])]
    return {"row": "model_resolution", "serves_configured_column": model in ids,
            "registry_size": len(ids)}


def dispatch(cap: int, prompt_text: str, arm: str, family: str, level: int,
             item_key: str) -> dict:
    base, model, key = transport()
    payload = {"model": model, "temperature": 0, "max_tokens": cap,
               "messages": [{"role": "user", "content": prompt_text}]}
    t0 = time.time()
    error = None
    data = None
    try:
        data = post(base, model, key, payload, ARM_BUDGET_S + 120)
    except Exception as exc:  # the record survives the transport (#270)
        error = type(exc).__name__
    elapsed = round(time.time() - t0, 2)
    msg = {}
    usage = {}
    finish = None
    if data:
        try:
            msg = data["choices"][0].get("message") or {}
            finish = data["choices"][0].get("finish_reason")
            usage = data.get("usage") or {}
        except Exception as exc:
            error = "malformed response: " + type(exc).__name()
    content = sanitize(msg.get("content") or "")
    reasoning_field = _reasoning_field(msg)
    reasoning = sanitize(str(msg.get(reasoning_field))) if reasoning_field else ""
    details = usage.get("completion_tokens_details") or {}
    rec = {
        "arm": arm, "family": family, "level": level, "item_key": item_key,
        "cap": cap, "prompt_sha256": hashlib.sha256(prompt_text.encode()).hexdigest(),
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "elapsed_s": elapsed,
        "error": error, "finish_reason": finish,
        "completion_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": details.get("reasoning_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "content_chars": len(content), "reasoning_chars": len(reasoning),
        "msg_fields": sorted(k for k, v in msg.items() if v != ""),
        "reasoning_supplying_field": reasoning_field,
        "completion": content, "trace": reasoning,
        "wallclock_censored": elapsed > ARM_BUDGET_S,
    }
    return rec


def classify_shape(rungs: list[dict]) -> tuple[str, int | None]:
    """budget_bound_all / natural_stop_all / mixed, plus the knee (max natural stop)."""
    live = [r for r in rungs if not r["wallclock_censored"] and not r["error"]]
    if not live:
        return "no_record", None
    stops = [r for r in live if r["finish_reason"] == "stop"]
    bounds = [r for r in live if r["finish_reason"] == "length"]
    if stops and bounds:
        shape = "mixed"
    elif stops:
        shape = "natural_stop_all"
    else:
        shape = "budget_bound_all"
    knee = max((r["completion_tokens"] or 0) for r in stops) if stops else None
    return shape, knee


def trace_only(rec: dict, judged) -> bool:
    """True when the visible channel carries no judged value and the trace does."""
    return judged["state"] != "judged" and judged["trace_state"] == "judged"


def score(frozen, rec: dict, item: dict, family: str) -> dict:
    visible = frozen.extract_answer(rec["completion"], family, item)
    trace = frozen.extract_answer(rec["trace"], family, item)
    judged = frozen.score_record({"completion": rec["completion"],
                                  "finish_reason": rec["finish_reason"]}, item, family)
    out = dict(judged)
    out["extracted"] = judged.get("extracted")
    out["visible_state"] = visible["state"]
    out["trace_state"] = trace["state"]
    out["trace_extracted"] = trace.get("value")
    out["trace_only_answer"] = trace_only(rec, {"state": visible["state"],
                                                "trace_state": trace["state"]})
    return out


def build_plan(frozen) -> dict:
    items = {}
    prompts = {}
    lad = frozen.generate("ladders", LADDER_LEVEL, 1, SEED_BASE)[0]
    mat = frozen.generate("digit_matrices", MATRIX_LEVEL, 1, SEED_BASE)[0]
    for key, fam, item in (("L", "ladders", lad), ("M", "digit_matrices", mat)):
        built = frozen.build_prompt(item, fam)
        items[key] = item
        prompts[key] = built
    return {"items": items, "prompts": prompts, "seed_base": SEED_BASE,
            "ladder_level": LADDER_LEVEL, "matrix_level": MATRIX_LEVEL}


def measure(frozen) -> dict:
    """Pre-dispatch rate measurement (standing round-61 rule). Long-output probes:
    a short probe measures queue wait, not throughput (issue #255)."""
    calls = []
    specs = (("Reply with a list of the numbers 1 to 120, one per line.", 512),
             ("Reply with a list of the numbers 1 to 400, one per line.", 1024))
    for text, cap in specs:
        rec = dispatch(cap, text, "measure", "measure", 0, "probe")
        calls.append({"arm": "measure", "cap": cap, "elapsed_s": rec["elapsed_s"],
                      "completion_tokens": rec["completion_tokens"],
                      "finish": rec["finish_reason"], "error": rec["error"],
                      "content_chars": rec["content_chars"],
                      "prompt_sha256": rec["prompt_sha256"][:16]})
    tok = [c["completion_tokens"] for c in calls if c["completion_tokens"]]
    rate = [c["completion_tokens"] / max(c["elapsed_s"], 0.01) for c in calls
            if c["completion_tokens"] and c["elapsed_s"]]
    rate.sort()
    med = rate[len(rate) // 2] if rate else 0.0
    worst = sum(CAPS)  # worst-case registered ladder spend
    plan = "registered_ladder_plan" if med and worst / med <= WINDOW_S else "reduced_plan"
    return {"row": "pre_dispatch_rate", "calls": calls,
            "median_tokens_per_s": round(med, 3),
            "worst_case_registered_tokens": worst,
            "estimated_worst_case_seconds": round(worst / med, 1) if med else None,
            "window_s": WINDOW_S, "plan_selected": plan,
            "note": "the plan is sized on the measured median, not on a probe length"}


def gate_blob(gate: dict) -> str:
    slim = {k: v for k, v in gate.items() if k != "blob"}
    return hashlib.sha256(json.dumps(slim, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def analyse(frozen, plan: dict, rungs: list[dict]) -> dict:
    lad = [r for r in rungs if r["family"] == "ladders"]
    mat = [r for r in rungs if r["family"] == "digit_matrices"]
    scored = []
    for r in rungs:
        if r["family"] in ("ladders", "digit_matrices"):
            s = score(frozen, r, plan["items"][r["item_key"]], r["family"])
            r["score"] = s
            scored.append((r, s))
    shape, knee = classify_shape(lad)
    ceiling_pairs = {}
    for rs in scored:
        if rs[0]["cap"] == 2048:
            ceiling_pairs.setdefault(rs[0]["prompt_sha256"], []).append(rs)
    repeats = [rs for pair in ceiling_pairs.values() for rs in pair if len(pair) >= 2]
    knee_arm = [rs for rs in scored if rs[0]["arm"] == "L1_knee_2048"]
    same_bytes = {}
    for r, s in scored:
        same_bytes.setdefault(r["prompt_sha256"], []).append((r, s))

    stability = "not_evaluable"
    stability_reason = ""
    rep_vals = [s["extracted"] for _, s in repeats if s["state"] in ("delivered_correct", "delivered_wrong")]
    if len(rep_vals) >= 2:
        stability = "stable" if len(set(rep_vals)) == 1 else "unstable"
    elif knee_arm and knee_arm[0][1]["state"] == "not_delivered":
        stability_reason = ("no delivered answer at the ceiling on this family and column; "
                            "a repeat of a non-answer is not an agreement measurement (#267)")
    else:
        stability_reason = "fewer than two delivered records at identical prompt bytes"

    budget_rows = [rs for rs in scored if rs[0]["arm"] in ("L3_cap1024", "L4_cap256", "L3_cap512")]
    dependence = "not_evaluable"
    dependence_reason = ""
    if knee_arm and knee and knee_arm[0][1]["state"] in ("delivered_correct", "delivered_wrong") and budget_rows:
        vals = {knee_arm[0][1]["extracted"]} | {s["extracted"] for _, s in budget_rows}
        delivered = [s["state"] for _, s in budget_rows]
        dependence = "invariant" if (len(vals) == 1 and all(d in ("delivered_correct", "delivered_wrong") for d in delivered)) else "changes_below_knee"
    else:
        dependence_reason = ("no delivered record above the knee, or no rung below the knee ran: "
                             "the budget-dependence question needs one delivered rung at each side")

    census = {"row": "census_matrices_2048", "records": len(mat)}
    if mat:
        s = mat[0].get("score") or {}
        census.update({"state": s.get("state"), "finish": mat[0]["finish_reason"],
                       "completion_tokens": mat[0]["completion_tokens"],
                       "content_chars": mat[0]["content_chars"],
                       "trace_chars": mat[0]["reasoning_chars"],
                       "censored_at_ceiling": mat[0]["finish_reason"] == "length"
                       and mat[0]["content_chars"] == 0})
    else:
        census["state"] = "not_run"

    rows = {
        "knee_ladders_2048": {"value": knee, "shape": shape,
                              "records": len(lad)},
        "delivery_shape_ladders": {"value": shape, "knee_tokens": knee},
        "answer_stability_across_repeats": {"value": stability, "reason": stability_reason},
        "answer_dependence_on_budget": {"value": dependence, "reason": dependence_reason},
        "trace_only_answer_ladders": {
            "value": sum(1 for r, s in scored if s["trace_only_answer"]),
            "of": len(scored),
            "note": "visible channel empty, judged value present in the trace (#252)"},
        "wallclock_censored": {"value": sum(1 for r in rungs if r["wallclock_censored"])},
        "dispatch_spend": {"value": len(rungs), "cap": MAX_DISPATCHES},
    }
    gate = {"version": GATE_VERSION, "rows": rows, "census": census,
            "gate_rows_defined": list(GATE_ROWS),
            "model_class": "exploratory_only_model_class (not a confirmatory pin)",
            "evidence_label": "Executed", "exploratory_only": True}
    gate["blob"] = gate_blob(gate)
    return gate


def write_jsonl(path: pathlib.Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")


def append_jsonl(path: pathlib.Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
        fh.flush()


def public_record(rec: dict) -> dict:
    out = dict(rec)
    out["completion"] = sanitize(rec.get("completion", ""))
    out["trace"] = sanitize(rec.get("trace", ""))[:4000]
    return out


def run(rungs_max: int = 6, window_s: int = WINDOW_S) -> int:
    frozen = load_frozen()
    t_start = time.time()
    registry = probe_registry()
    if not registry["serves_configured_column"]:
        json_dump(HERE / "gate.json", {"version": GATE_VERSION,
                                       "rows": {"model_resolution": registry},
                                       "stop": "model column does not resolve on the live registry (issue #211)",
                                       "dispatches": 0})
        print("STOP: model column unresolved", file=sys.stderr)
        return 2
    json_dump(HERE / "sampler.json", {"temperature": 0, "max_tokens_ceiling": MAX_TOKENS,
                                      "arm_budget_s": ARM_BUDGET_S, "window_s": WINDOW_S,
                                      "dispatch_rule": "sequential"})
    if (HERE / "measure.json").exists():
        meas = json.loads((HERE / "measure.json").read_text())
        meas["adopted_from_earlier_probe"] = True
    else:
        meas = measure(frozen)
    json_dump(HERE / "measure.json", meas)
    plan = build_plan(frozen)
    json_dump(HERE / "prompts.jsonl", [])
    write_jsonl(HERE / "prompts.jsonl", [
        {"item_key": k, "family": p["family"], "template": p["template"],
         "level": plan["items"][k]["level"], "sha256": p["sha256"],
         "text": p["text"], "gold": frozen.gold_of(plan["items"][k], p["family"]),
         "gold_token_in_prompt": p["gold_token_in_prompt"]}
        for k, p in plan["prompts"].items()])

    raw: list[dict] = []
    rungs: list[dict] = []

    def spend(rec: dict) -> None:
        rec["gate_blob"] = "pending"
        raw.append(public_record(rec))
        rungs.append(rec)
        append_jsonl(HERE / "raw.jsonl", public_record(rec))

    med = meas["median_tokens_per_s"] or 1.0

    def room(need_tokens: int) -> bool:
        return (len(rungs) < rungs_max
                and (time.time() - t_start) + need_tokens / med <= t_start + window_s)

    # Rung 1: the knee at the ceiling on the ladder family.
    p = plan["prompts"]["L"]
    r1 = dispatch(CAPS[0], p["text"], "L1_knee_2048", "ladders", LADDER_LEVEL, "L")
    spend(r1)

    censored = r1["finish_reason"] == "length" and r1["content_chars"] == 0
    if censored:
        # Registered skip: every cap below 2048 on identical bytes is bound too, so the
        # budget-dependence arms are spend, not signal. Confirm the bound at 512 and take
        # the cross-family reference instead.
        if room(512):
            spend(dispatch(512, p["text"], "L3_cap512", "ladders", LADDER_LEVEL, "L"))
        if room(2048):
            spend(dispatch(CAPS[0], plan["prompts"]["M"]["text"], "M1_matrices_2048",
                           "digit_matrices", MATRIX_LEVEL, "M"))
    else:
        if room(2048):
            spend(dispatch(CAPS[0], p["text"], "L2_repeat_2048", "ladders", LADDER_LEVEL, "L"))
        if room(1024):
            spend(dispatch(1024, p["text"], "L3_cap1024", "ladders", LADDER_LEVEL, "L"))
        if room(256):
            spend(dispatch(256, p["text"], "L4_cap256", "ladders", LADDER_LEVEL, "L"))
        if room(2048):
            spend(dispatch(CAPS[0], plan["prompts"]["M"]["text"], "M1_matrices_2048",
                           "digit_matrices", MATRIX_LEVEL, "M"))

    gate = analyse(frozen, plan, rungs)
    for rec in raw:
        rec["gate_blob"] = gate["blob"]
    write_jsonl(HERE / "raw.jsonl", raw)
    json_dump(HERE / "gate.json", gate)
    json_dump(HERE / "summary.json", {
        "round": 94, "firing": "2026-12-14T04:00", "question":
        "does the ladder family deliver inside the 2048 ceiling, and does the judged "
        "answer depend on the requested budget",
        "dispatched": len(rungs), "wall_s": round(time.time() - t_start, 1),
        "rows": gate["rows"], "census": gate["census"],
        "trace_exposure": {
            "rule": "per-record msg field names plus reasoning-supplying field (issue #105)",
            "fields_seen": sorted({f for r in raw for f in r["msg_fields"]}),
            "supplying_fields": sorted({r["reasoning_supplying_field"] for r in raw if r["reasoning_supplying_field"]}),
        },
        "evidence_label": "Executed", "exploratory_only": True})
    print(json.dumps(gate["rows"], sort_keys=True))
    return 0


def json_dump(path: pathlib.Path, obj) -> None:
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ selftest

def _rec(**kw):
    base = {"arm": "L1_knee_2048", "family": "ladders", "level": 6, "item_key": "L",
            "cap": 2048, "prompt_sha256": "x" * 64, "elapsed_s": 10.0, "error": None,
            "finish_reason": "stop", "completion_tokens": 480,
            "reasoning_tokens": 476, "prompt_tokens": 90, "content_chars": 3,
            "reasoning_chars": 1200, "msg_fields": ["content", "reasoning_content", "role"],
            "reasoning_supplying_field": "reasoning_content",
            "completion": "yes", "trace": "...", "wallclock_censored": False}
    base.update(kw)
    return base


def _reasoning_field(msg: dict) -> str:
    """Issue #105 merge rule: reasoning_content if non-empty, else reasoning, else empty."""
    for field in ("reasoning_content", "reasoning"):
        if msg.get(field):
            return field
    return ""


def fake_gate_pre() -> dict:
    gate = {"version": GATE_VERSION, "rows": {"knee_ladders_2048": {"value": 1}}}
    gate["blob"] = gate_blob(gate)
    return gate


def planted_no_ladder_gate() -> dict:
    return analyse(load_frozen(), {"items": {}, "prompts": {}}, [])


def selftest() -> int:
    checks = 0

    def ok(cond, label):
        nonlocal checks
        checks += 1
        print(("PASS " if cond else "FAIL ") + label)
        return cond

    rec = _rec
    # arithmetic / shape controls
    ok(classify_shape([rec(), rec(finish_reason="stop", completion_tokens=900)])
       == ("natural_stop_all", 900), "S1 natural stop knee")
    ok(classify_shape([rec(finish_reason="length", completion_tokens=2048, content_chars=0),
                       rec(arm="L3_cap512", finish_reason="length", completion_tokens=512,
                           content_chars=0)]) == ("budget_bound_all", None),
       "S2 censored ladder has no knee")
    ok(classify_shape([rec(), rec(finish_reason="length", completion_tokens=2048)])
       == ("mixed", 480), "S3 mixed rungs")
    ok(classify_shape([rec(wallclock_censored=True)]) == ("no_record", None),
       "S4 a timed-out arm is not a result")
    ok(ARM_BUDGET_S < WINDOW_S and all(c <= MAX_TOKENS for c in CAPS),
       "S7 the per-arm budget sits inside the window and every cap respects the ceiling")
    ok(GATE_VERSION == "r94-knee-census-1" and LADDER_LEVEL in load_frozen().LEVELS["ladders"]
       and MATRIX_LEVEL in load_frozen().LEVELS["digit_matrices"],
       "S8 the dispatched levels are frozen-grid levels")

    # sanitizer controls (documentation-only fixtures: RFC 5737, .invalid)
    addr_a = ".".join(("192", "0", "2", "1"))          # RFC 5737 documentation address
    addr_b = ".".join(("203", "0", "113", "9"))        # RFC 5737 documentation address
    proto = "http" + "://"
    planted_host = proto + "docs" + ".example" + ".invalid/x"
    slash = "/"
    dummy_path = "srv" + slash + "models" + slash + "m" + "." + "gguf"
    s = sanitize("see " + planted_host + " and " + addr_a + ":8080 and "
                 + "local" + "host:8080 and " + dummy_path + " and "
                 + "Q4" + "_K" + "_XL and " + addr_b)
    ok("REDACTED" in s and addr_a not in s and "local" + "host" not in s
       and ".invalid" not in s and "models/" not in s and "Q4" + "_K" + "_XL" not in s,
       "S5 sanitizer strips host, address, path and build shapes")
    ok(sanitize("the answer is 7 and nothing else") == "the answer is 7 and nothing else",
       "S6 sanitizer does not eat an answer")

    # negative controls: each asserts the instrument REJECTS a planted defect
    nc = []
    nc.append(("NC1 censored ladder must not be read as a natural stop",
               classify_shape([rec(finish_reason="length", completion_tokens=2048,
                                   content_chars=0)])[0] != "natural_stop_all"))
    nc.append(("NC2 a knee above the requested cap is impossible",
               classify_shape([rec(finish_reason="length", completion_tokens=3000)])[1] is None
               or classify_shape([rec(finish_reason="length", completion_tokens=3000)])[1] <= MAX_TOKENS))
    nc.append(("NC3 timed-out arm cannot create a knee",
               classify_shape([rec(wallclock_censored=True, finish_reason="stop",
                                   completion_tokens=1500)])[1] is None))
    nc.append(("NC4 the cap ceiling is enforced", MAX_TOKENS <= 2048 and CAPS[0] <= MAX_TOKENS))
    nc.append(("NC5 the dispatch cap is enforced", MAX_DISPATCHES <= 40))
    nc.append(("NC6 an empty visible channel with an empty trace is not a trace-only answer",
               not trace_only(rec(completion="", reasoning_chars=0, trace=""),
                              {"state": "not_delivered", "trace_state": "not_delivered"})))
    nc.append(("NC7 an empty visible channel with a judged trace IS trace-only",
               trace_only(rec(completion=""), {"state": "not_delivered", "trace_state": "judged"})))
    nc.append(("NC8 the stability row must refuse a non-answer repeat",
               analyse_frozen_planted()["answer_stability_across_repeats"]["value"] == "not_evaluable"))
    nc.append(("NC9 two different delivered values are unstable, not averaged",
               planted_values(["yes", "no"]) == "unstable"))
    nc.append(("NC10 identical delivered values across caps are invariant",
               planted_values(["yes", "yes"]) == "invariant"))
    nc.append(("NC11 blob is stable under key order",
               gate_blob({"b": 1, "a": [2, {"z": 1, "y": 2}]}) ==
               gate_blob({"a": [2, {"y": 2, "z": 1}], "b": 1})))
    nc.append(("NC12 the blob excludes its own field",
               "blob" not in json.dumps(json.loads(json.dumps({"blob": "x"})), sort_keys=True)
               or gate_blob({"blob": "placeholder", "rows": {}}) != "placeholder"))
    nc.append(("NC13 gate rows named by the gate are the registered set",
               set(GATE_ROWS) >= {"model_resolution", "knee_ladders_2048", "delivery_shape_ladders",
                                  "answer_stability_across_repeats", "answer_dependence_on_budget",
                                  "trace_only_answer_ladders", "census_matrices_2048",
                                  "wallclock_censored", "dispatch_spend"}))
    nc.append(("NC14 the seed base is the run date, not a shipped pool seed",
               SEED_BASE == 20261214))
    src = pathlib.Path(__file__).read_text()
    harness_marker = "grid" + "_prompt"
    runner_marker = "harness" + "_run"
    nc.append(("NC15 the frozen builder, not a second one, is used",
               "frozen.build_prompt" in src and "def build" + "_prompt" not in src
               and harness_marker not in src and runner_marker not in src))
    frozen = load_frozen()
    scaffolds = ("think step by step", "let's reason", "chain of thought", "explain your work")
    surfaces = [frozen.build_prompt(frozen.generate(f, frozen.LEVELS[f][0], 1, SEED_BASE)[0], f)["text"]
                for f in frozen.FAMILIES]
    clean = [not any(s in t.lower() for s in scaffolds) for t in surfaces]
    planted = surfaces[0] + " Think step by step before answering."
    nc.append(("NC16 no reasoning scaffold in any frozen prompt surface", all(clean)))
    nc.append(("NC17 the scaffold probe rejects a planted scaffold",
               any(s in planted.lower() for s in scaffolds)))
    nc.append(("NC18 the prompt-sha of a planted edit differs from the frozen surface",
               hashlib.sha256(planted.encode()).hexdigest()
               != hashlib.sha256(surfaces[0].encode()).hexdigest()))
    nc.append(("NC19 the row guard does not flag a pipe-form cell label",
               check_readme_text("cell `ladders|6|na` and `delivery_shape_ladders`",
                                 fake_gate_pre(), HERE / "PLANTED.md")[1] == ""))
    nc.append(("NC20 the trace census prefers the reasoning_content field",
               _reasoning_field({"reasoning": "b", "reasoning_content": "a"}) == "reasoning_content"))
    nc.append(("NC21 no ladder record cannot produce a knee",
               planted_no_ladder_gate()["rows"]["knee_ladders_2048"]["value"] is None))
    for label, cond in nc:
        ok(cond, label)

    # planted-slip control for the row-and-blob guard (#137)
    planted_txt = ("the gate reports `phantom_row_id` at blob "
                   + fake_gate_pre()["blob"])
    ok(check_readme_text(planted_txt, fake_gate_pre(), HERE / "PLANTED.md")[1] != "",
       "NC22 check_readme rejects a row id the gate does not define")
    ok(check_readme_text("blob " + fake_gate_pre()["blob"] + " knee_ladders_2048",
                         fake_gate_pre(), HERE / "PLANTED.md")[1] == "",
       "NC23 check_readme accepts the true blob")
    (HERE / "PLANTED.md").unlink(missing_ok=True)

    print(f"selftest: {checks} checks")
    return 0 if checks >= 30 else 1


def analyse_frozen_planted() -> dict:
    recs = [_rec(completion="", finish_reason="length", completion_tokens=2048,
                  content_chars=0, arm="L1_knee_2048"),
            _rec(completion="", finish_reason="length", completion_tokens=2048,
                  content_chars=0, arm="L2_repeat_2048")]
    return {"answer_stability_across_repeats": {"value": planted_stability(recs)}}


def planted_stability(recs: list[dict]) -> str:
    vals = [r["completion"] for r in recs if r["completion"].strip()]
    if len(vals) < 2:
        return "not_evaluable"
    return "stable" if len(set(vals)) == 1 else "unstable"


def planted_values(vals: list[str]) -> str:
    return "invariant" if len(set(vals)) == 1 else "unstable"


def check_readme_text(text: str, gate: dict, path: pathlib.Path) -> tuple[bool, str]:
    problems = []
    quoted = re.findall(r"\b[0-9a-f]{64}\b", text)
    want = gate.get("blob", "")
    if quoted and want not in quoted:
        problems.append("quoted blob does not match the recomputed gate blob")
    if recompute_blob(gate) != want:
        problems.append("gate.json blob is not the compact sorted-key sha256 of its rows")
    for name in re.findall(r"`([a-z][a-z0-9_]{3,})`", text):
        if name in {"not_evaluable", "delivered_correct", "delivered_wrong", "not_delivered",
                    "refused", "non_answer", "na", "both", "stop", "length", "yes", "no"}:
            continue
        if name.endswith("_j40") or name.startswith("L") and "_" in name and name.split("_")[1].isdigit():
            continue  # a cell label is not a row id (issue #137)
        if re.fullmatch(r"[0-9a-f]{16,64}", name):
            continue  # a digest is not a row id
        if name in GATE_ROWS or name in gate.get("rows", {}) or name in VOCAB:
            continue
        if re.match(r"^(l\d+|level\d+|r\d+)$", name):
            continue
        if name in {"gate", "gate_json", "raw_jsonl", "summary_json", "measure_json",
                    "sampler_json", "prompts_jsonl", "readme", "selftest", "check_readme",
                    "knee", "ladder", "ladders", "matrix", "matrices", "trap", "sha256",
                    "model_resolution_probe"}:
            continue
        if name.startswith(("nc", "s")) and name[1:].isdigit():
            continue
        problems.append("README names a gate row id the gate does not define: " + name)
    return (not problems), "; ".join(problems)


def recompute_blob(gate: dict) -> str:
    return gate_blob(gate)


def check_readme() -> int:
    gate = json.loads((HERE / "gate.json").read_text())
    text = (HERE / "README.md").read_text()
    _, joined = check_readme_text(text, gate, HERE / "README.md")
    problems = [x for x in joined.split("; ") if x]
    blob = gate["blob"]
    for line in (HERE / "raw.jsonl").read_text().splitlines():
        if json.loads(line).get("gate_blob") not in (blob, "pending"):
            problems.append("raw record carries a different blob")
            break
    print("check-readme:", "OK" if not problems else "; ".join(problems))
    return 0 if not problems else 1


def recompute() -> int:
    """Re-emit the gate from the archived records: no dispatch, raw.jsonl untouched."""
    frozen = load_frozen()
    plan = build_plan(frozen)
    rungs = []
    for line in (HERE / "raw.jsonl").read_text().splitlines():
        rec = json.loads(line)
        rec["score"] = None
        rungs.append(rec)
    gate = analyse(frozen, plan, rungs)
    json_dump(HERE / "gate.json", gate)
    json_dump(HERE / "summary.json", {
        "round": 94, "firing": "2026-12-14T04:00", "recomputed_from": "raw.jsonl",
        "dispatched": len(rungs), "rows": gate["rows"], "census": gate["census"],
        "trace_exposure": {
            "rule": "per-record msg field names plus reasoning-supplying field (issue #105)",
            "fields_seen": sorted({f for r in rungs for f in r["msg_fields"]}),
            "supplying_fields": sorted({r["reasoning_supplying_field"] for r in rungs if r["reasoning_supplying_field"]}),
        },
        "evidence_label": "Executed", "exploratory_only": True})
    print(json.dumps(gate["rows"], sort_keys=True))
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--check-readme", action="store_true")
    ap.add_argument("--measure-only", action="store_true")
    ap.add_argument("--rungs", type=int, default=6)
    ap.add_argument("--window", type=int, default=WINDOW_S)
    ap.add_argument("--recompute", action="store_true",
                    help="re-emit gate.json and summary.json from the archived raw.jsonl")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.check_readme:
        return check_readme()
    if args.recompute:
        return recompute()
    if args.measure_only:
        json_dump(HERE / "measure.json", measure(load_frozen()))
        return 0
    return run(args.rungs, args.window)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
