#!/usr/bin/env python3
"""Nightly round 92 (tracker #65, firing 2026-12-07 04:01).

Question: for one frozen panel item at temperature 0, does the REQUESTED output
budget change the length the generation stops at, and does it change the answer
the item gets?

Why this question. Two archived readings of the same number disagree and only a
cap ladder can settle them:

  - research/nightly-2026-11-07-0400 (round 53, on main) measured, on a ladder
    family, that the stop sat exactly 492 tokens BELOW the requested cap at caps
    2048 / 1536 / 1024 (1556 / 1044 / 532), while a listing control bound AT the
    cap (reserve 0) and enumerate arms left 333 and 335.
  - the firing of 2026-12-07 02:20 (open PR #263, not landed) measured 532
    completion tokens at cap 1024 on the digit-matrix panel and read it as "a
    fixed output shape on this build". 532 is also 1024 - 492. That firing ran
    one cap, so it could not separate "a constant length" from "cap minus a
    constant reserve", and it ran a different model column than round 53.

This round dispatches one frozen item across six requested caps and four further
items at one cap, and decides between four shapes: a cap-relative reserve, a
cap-independent fixed shape, an item-determined natural stop, or a range in
which every rung binds. The paired readout is the one a benchmark actually
depends on: whether the judged answer of the same bytes changes with the budget
the harness asks for, reported beside the within-budget repeatability control so
a budget effect is never confounded with ordinary decoding instability (#100).

Instruments are reused, not re-invented:
  - items, prompts, gold and scoring come from evaluation/frozen/verify.py
    (the frozen judge); harness/harness_run.py::grid_prompt is NOT used (#253)
  - the panel is the round-90 item set (seed_base 20261130, levels 1-4 x 2); the
    eight frozen prompt digests are vendored below and asserted before dispatch,
    so "identical prompt bytes" is a checkable claim (#264's re-fire rule)
  - the scorer is called ONLY with items from generate(), never with a gate row:
    the 2026-12-07 02:20 firing lost one completion to exactly that defect, and
    NC8 below is the control that keeps it from coming back
  - rate is measured on generations whose length actually binds (#255)
  - the endpoint fingerprint carries the fields issue #264 asks for: model
    column digest, measured rate, reported context length, message field names

Transport reads NIGHTLY_BASE_URL / NIGHTLY_MODEL_ID / NIGHTLY_API_KEY from the
environment and writes none of them anywhere. Anything that came back over the
wire is sanitized before it is written; lengths are measured before sanitizing,
so a length in raw.jsonl is a true length and not a sanitizer artifact (#84).

Modes: --selftest, --freeze, --dispatch, --score, --check-readme
"""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import math
import os
import pathlib
import re
import statistics
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]

FAMILY = "digit_matrices"
LEVELS = (1, 2, 3, 4)
ITEMS_PER_LEVEL = 2
PANEL_DATE = "2026-11-30"     # the firing whose item set this is
RUN_DATE = "2026-12-07"
SEED_BASE = 20261130
PUBLIC_CLASS = "a local reasoning endpoint"

# The round-90 panel prompt digests, vendored from research/nightly-2026-11-30-0400
# (open PR #256) as re-asserted by the 2026-12-07 02:20 firing (open PR #263).
# Neither is on main: these constants, not a branch, carry the identity here.
PANEL_PROMPT_SHA256 = [
    "d4fde166c5ca131fa20faf49416e67ac11abc1c8e1470a710ff996e6213f53e6",
    "38c38843da25f5456a63c66a7cfa3edd58c45a1d8f7a6e10a8c780eb0be23c6f",
    "96302f5859bbd21cc5dc510d68dddce35e4fc710372c9e656bbb0cd966452f50",
    "c8b593421c62c0510cc60638f9748a6330ed8b34e75dfdac9143280035ccbf6c",
    "130e31f7fb72328880531c638a6a755e543f59def7c6043e4b082c85c62a7da5",
    "2112ad92b81805b183a1a69638ba3b0ba7a1268d81969d9e13a5d427070dde7d",
    "b8f6313930b3350a3eb424709b0c30a9e74c94f1bd3083f8bf75ded39c00b409",
    "34d64d1d5d038cb8686b07acc93a59a474bd0165175de8c9285610960cde3d93",
]

# Numbers quoted from the two archives this round confronts. Both were recomputed
# from the archived records in this session, not carried from prose.
REF_RESERVE_LAW = {"caps": [2048, 1536, 1024], "stops": [1556, 1044, 532], "reserve": 492}
REF_FIXED_SHAPE_OBS = {"cap": 1024, "stop": 532, "reasoning_tokens": 529, "content_chars": 1}

# ---------------------------------------------------------------- design
LADDER_ITEM = 5                     # level 3 item, digest 2112ad92...
LADDER_CAPS = (256, 512, 768, 1024, 1536, 2048)
TOP_CAP = 2048
REPEATS_AT_TOP = 3                  # repeats of the ladder item at TOP_CAP (1 is a ladder rung)
VARIANCE_ITEMS = (0, 2, 4, 6)       # one item per level, all at TOP_CAP
CONTROL_TRIVIAL = "reply"           # trivial prompt: natural stop, no traversal
CONTROL_LISTING = "listing"         # unbounded natural length: must bind at the cap
LISTING_PROMPT = "List the integers from 1 to 500 in order, one per line, with no commentary."
TRIVIAL_PROMPT = "Reply with exactly the single word: ready"

RESERVE_BAND = 5                    # tokens: tolerance for "the same reserve"
SHAPE_BAND = 8                      # tokens: tolerance for "the same stop length"
RESERVE_PLAUSIBLE = (200, 900)      # a reserve outside this band is not the 492 law
MIN_SHAPE_RUNGS = 4                 # rungs needed to call a shape, over >= 3 distinct caps
MIN_DISTINCT_CAPS = 3
MIN_DELIVERED_FOR_ANSWER_TIER = 3

MEASURE_CAP = 512                   # budget-bounded rate generation (#255)
MEASURE_CALLS = 3
MEASURE_MIN_VALID = 2
PROMPT_CAP = 40
MAX_TOKENS_LIMIT = 2048

RAW_PATH = HERE / "raw.jsonl"
PROMPTS_PATH = HERE / "prompts.jsonl"
GATE_PATH = HERE / "gate.json"
SAMPLER_PATH = HERE / "sampler.json"
MEASURE_PATH = HERE / "measure.json"
SUMMARY_PATH = HERE / "summary.json"

SAMPLER = {"temperature": 0.0, "top_k": 1, "stream": False, "zero_shot": True,
           "max_tokens_limit": MAX_TOKENS_LIMIT}


# ---------------------------------------------------------------- sanitize
_SANITIZE = [
    (re.compile(r"https?://\S+"), "[URL]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "[ADDR]"),
    (re.compile(r"\b(?:localhost|127\.\d+\.\d+\.\d+)(?::\d+)?\b"), "[HOST]"),
    (re.compile(r"/(?:home|root|mnt|media)/\S*"), "[PATH]"),
    (re.compile(r"\b[A-Za-z0-9._-]+\.(?:local|internal|invalid|lan|onion)\b"), "[HOST]"),
]


def sanitize(text):
    """Strip endpoint identifiers from anything that came back over the wire."""
    if not isinstance(text, str):
        return text
    out = text
    for pat, rep in _SANITIZE:
        out = pat.sub(rep, out)
    return out


# ------------------------------------------------------- frozen instrument
_spec = importlib.util.spec_from_file_location("frozen_verify", REPO / "evaluation" / "frozen" / "verify.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)

DELIVERED = ("delivered_correct", "delivered_wrong")


def panel_items() -> list[dict]:
    """The panel: round-90 items from the frozen seed policy, digests asserted."""
    seed_base = V.seed_base_for_run(PANEL_DATE)
    if seed_base != SEED_BASE:
        raise AssertionError(f"seed policy drift: {seed_base} != {SEED_BASE}")
    out = []
    for level in LEVELS:
        out.extend(V.generate(FAMILY, level, ITEMS_PER_LEVEL, seed_base))
    digests = [build_prompt(it)["sha256"] for it in out]
    if digests != PANEL_PROMPT_SHA256:
        raise AssertionError("panel prompt digests differ from the vendored frozen panel")
    return out


def build_prompt(item: dict) -> dict:
    return V.build_prompt(item, FAMILY)


def score(item: dict, completion: str, finish_reason: str) -> dict:
    """The frozen judge, called with a generated item (never a gate row)."""
    return V.score_record({"completion": completion, "finish_reason": finish_reason}, item, FAMILY)


def trace_field(message: dict) -> str:
    for field in ("reasoning_content", "reasoning"):
        val = message.get(field)
        if isinstance(val, str) and val.strip():
            return field
    return ""


# --------------------------------------------------------------- arithmetic
def median(values):
    """statistics.median, not sorted(xs)[len(xs)//2] (that returns the upper element)."""
    return statistics.median(values)


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    half = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, round(c - half, 4)), min(1.0, round(c + half, 4)))


def agreement(values: list) -> dict:
    """Agreement over repeats of ONE prompt, visible bytes and judged answer.

    Reported with the delivered/pair counts and a prevalence flag: a 1.000 answer
    agreement over a delivered set that shows one answer category bounds nothing
    (issue #100).
    """
    members = [v for v in values if isinstance(v, dict)]
    pairs = list(itertools.combinations(range(len(members)), 2))
    out = {"members": len(values), "delivered_members": len(members), "pairs": len(pairs)}
    if not pairs:
        out.update({"visible_agreement": "not_evaluable", "answer_agreement": "not_evaluable",
                    "reason": "fewer than two delivered members"})
        return out
    vis_same = sum(1 for a, b in pairs if members[a]["content_sha256"] == members[b]["content_sha256"])
    ans_same = sum(1 for a, b in pairs if members[a]["answer"] == members[b]["answer"])
    distinct = len({m["answer"] for m in members})
    out.update({"visible_agreement": round(vis_same / len(pairs), 4),
                "answer_agreement": round(ans_same / len(pairs), 4),
                "distinct_answers": distinct,
                "prevalence_flag": "single_answer_category" if distinct < 2 else "mixed"})
    return out


def constant_option_floor(golds: list[str]) -> dict:
    """Content-free floor: the best constant option over the dispatched golds."""
    n = len(golds)
    if n == 0:
        return {"n": 0, "best_constant_accuracy": 0.0}
    counts: dict[str, int] = {}
    for g in golds:
        counts[str(g)] = counts.get(str(g), 0) + 1
    best = max(counts.values())
    return {"n": n, "best_constant_hits": best, "best_constant_accuracy": round(best / n, 4)}


# ------------------------------------------------------------ shape analysis
def reserve_of(record: dict) -> int | None:
    """cap minus completion tokens, only for a rung that stopped by itself."""
    ct, cap = record.get("completion_tokens"), record.get("cap")
    if record.get("finish_reason") != "stop" or not isinstance(ct, int) or not isinstance(cap, int):
        return None
    return cap - ct


def classify_shape(ladder: list[dict]) -> dict:
    """Decide one shape from the ladder rungs. Priority order is pre-registered.

    cap_relative_reserve : >= MIN_SHAPE_RUNGS stop-rungs over >= MIN_DISTINCT_CAPS
        share one reserve within RESERVE_BAND, inside RESERVE_PLAUSIBLE
    fixed_output_shape   : >= MIN_SHAPE_RUNGS stop-rungs over >= MIN_DISTINCT_CAPS
        share one stop length within SHAPE_BAND
    budget_bound_all     : every rung was cut off at its cap
    item_determined_stop : the rungs whose cap reached the natural length agree on
        that length, and the task-variance items at one cap disagree with each other
    unresolved_shape     : none of the above
    """
    stopped = [r for r in ladder if reserve_of(r) is not None]
    bound = [r for r in ladder if r.get("finish_reason") == "length"]
    out = {"shape": "unresolved_shape",
           "rungs": len(ladder), "rungs_stopped": len(stopped), "rungs_bound_at_cap": len(bound),
           "reserves": {str(r["label"]): reserve_of(r) for r in ladder if reserve_of(r) is not None},
           "stops": {str(r["label"]): r.get("completion_tokens") for r in stopped}}
    if not ladder:
        out["shape"] = "no_rungs"
        return out
    if len(bound) == len(ladder):
        out["shape"] = "budget_bound_all"
        return out

    def cluster(values_by_cap, tol):
        """Largest group of (cap, value) sharing one value within tol, over distinct caps."""
        best_group, best_caps = [], set()
        for _, v in values_by_cap:
            group = [(c, w) for c, w in values_by_cap if abs(w - v) <= tol]
            caps = {c for c, _ in group}
            if len(group) > len(best_group) or (len(group) == len(best_group) and len(caps) > len(best_caps)):
                best_group, best_caps = group, caps
        return best_group, best_caps

    cap_reserves = [(r["cap"], reserve_of(r)) for r in stopped]
    grp, caps = cluster(cap_reserves, RESERVE_BAND)
    med_reserve = median([v for _, v in grp]) if grp else None
    if (len(grp) >= MIN_SHAPE_RUNGS and len(caps) >= MIN_DISTINCT_CAPS
            and med_reserve is not None and RESERVE_PLAUSIBLE[0] <= med_reserve <= RESERVE_PLAUSIBLE[1]):
        out.update({"shape": "cap_relative_reserve", "reserve_median": med_reserve,
                    "reserve_rungs": len(grp), "reserve_caps": sorted(caps)})
        return out

    cap_stops = [(r["cap"], r["completion_tokens"]) for r in stopped]
    grp_s, caps_s = cluster(cap_stops, SHAPE_BAND)
    med_stop = median([v for _, v in grp_s]) if grp_s else None
    if len(grp_s) >= MIN_SHAPE_RUNGS and len(caps_s) >= MIN_DISTINCT_CAPS:
        out.update({"shape": "fixed_output_shape", "stop_median": med_stop,
                    "stop_rungs": len(grp_s), "stop_caps": sorted(caps_s)})
        return out
    out["stop_cluster_rungs"] = len(grp_s)
    out["stop_cluster_caps"] = sorted(caps_s)
    return out


def item_determined(ladder: list[dict], variance: list[dict]) -> bool:
    """The rungs whose cap reached the natural length agree, and items disagree."""
    stopped = [r for r in ladder if reserve_of(r) is not None]
    if not stopped:
        return False
    longest = max(stopped, key=lambda r: r["completion_tokens"])
    natural = longest["completion_tokens"]
    reaching = [r for r in stopped if r["cap"] >= natural]
    agree = all(abs(r["completion_tokens"] - natural) <= SHAPE_BAND for r in reaching)
    var_stops = [r["completion_tokens"] for r in variance if r.get("finish_reason") == "stop"]
    spread = (max(var_stops) - min(var_stops)) if len(var_stops) >= 2 else 0
    return bool(agree and spread > SHAPE_BAND)


def answer_stability(ladder: list[dict]) -> dict:
    """Does the judged answer of identical bytes depend on the requested budget?

    Only rungs that delivered a scored answer count; a censored rung is reported
    as censored, never as a disagreement (#145).
    """
    deliv = [r for r in ladder if r.get("state") in DELIVERED]
    res = agreement([{"answer": r.get("answer"), "content_sha256": r.get("content_sha256")} for r in deliv])
    res["censored_rungs"] = sum(1 for r in ladder if r.get("state") not in DELIVERED)
    res["delivered_caps"] = sorted({r["cap"] for r in deliv})
    if len(deliv) < MIN_DELIVERED_FOR_ANSWER_TIER:
        res["tier"] = "not_evaluable_delivery"
        return res
    if res.get("answer_agreement") == 1.0:
        res["tier"] = "answer_budget_invariant"
    else:
        res["tier"] = "answer_budget_dependent"
    return res


def delivery_census(ladder: list[dict]) -> dict:
    """The smallest cap that delivered a scored answer, beside the per-rung census."""
    per_rung = [{"cap": r["cap"], "state": r.get("state"), "finish": r.get("finish_reason"),
                 "completion_tokens": r.get("completion_tokens"),
                 "content_chars": r.get("content_chars")} for r in ladder]
    delivering = [r["cap"] for r in ladder if r.get("state") in DELIVERED]
    return {"per_rung": per_rung,
            "delivered_rungs": len(delivering),
            "censored_rungs": len(ladder) - len(delivering),
            "delivery_knee_cap": min(delivering) if delivering else "none_at_or_below_2048"}


# ---------------------------------------------------------------- transport
def _hdr(key: str) -> dict:
    if key:
        return {"Content-Type": "application/json", "Authorization": "Bearer " + key}
    return {"Content-Type": "application/json"}


def _base() -> str:
    return os.environ["NIGHTLY_BASE_URL"].rstrip("/")


def _model() -> str:
    return os.environ["NIGHTLY_MODEL_ID"]


def _key() -> str:
    return os.environ.get("NIGHTLY_API_KEY") or ""


def model_digest() -> str:
    return hashlib.sha256(_model().encode()).hexdigest()[:16]


def endpoint_fingerprint(base: str, key: str) -> dict:
    """The fields issue #264 asks a build fingerprint to carry. No identifier text."""
    out = {"model_column_digest": model_digest(), "reported_context_length": None,
            "probe_ok": False}
    try:
        req = urllib.request.Request(base + "/models", headers=_hdr(key))
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp).get("data", [])
        served = [d.get("id") for d in data]
        out["probe_ok"] = _model() in served
        for d in data:
            if d.get("id") == _model() and isinstance(d.get("context_length"), int):
                out["reported_context_length"] = d["context_length"]
    except Exception as exc:  # noqa: BLE001 - a failed probe is a fact, not a crash
        out["probe_error"] = sanitize(str(exc))[:120]
    return out


def complete(base: str, key: str, model: str, prompt: str, max_tokens: int):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": SAMPLER["temperature"], "top_k": SAMPLER["top_k"],
            "max_tokens": max_tokens, "stream": False}
    err = None
    for _ in range(2):
        t0 = time.time()
        try:
            req = urllib.request.Request(base + "/chat/completions",
                                         data=json.dumps(body).encode(), headers=_hdr(key))
            with urllib.request.urlopen(req, timeout=900) as resp:
                return json.load(resp), round(time.time() - t0, 2), None
        except Exception as exc:  # noqa: BLE001 - one retry, then record and stop
            err = sanitize(str(exc))[:160]
            time.sleep(1.0)
    return None, round(time.time() - t0, 2), err


def completion_fields(payload: dict) -> dict:
    choice = (payload.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    usage = payload.get("usage") or {}
    content = msg.get("content")
    content = content if isinstance(content, str) else ""
    trace = msg.get("reasoning_content") or msg.get("reasoning") or ""
    return {
        "content": content,
        "content_chars": len(content),
        "content_sha256": hashlib.sha256(content.encode()).hexdigest(),
        "finish_reason": choice.get("finish_reason"),
        "completion_tokens": usage.get("completion_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
        "trace_chars": len(trace),
        "trace_sha256": hashlib.sha256(trace.encode()).hexdigest() if trace else None,
        "message_fields": sorted(msg.keys()),
        "trace_field": trace_field(msg),
    }


# ------------------------------------------------- rate measure (issue #255)
def measure_rate(base: str, key: str, model: str, probe_prompt: str) -> dict:
    """Throughput from generations whose length actually binds.

    A call counts only when finish_reason == 'length' and completion_tokens == cap,
    i.e. the host and not the prompt set the length.
    """
    rates, attempts = [], []
    for _ in range(MEASURE_CALLS):
        payload, wall, err = complete(base, key, model, probe_prompt, MEASURE_CAP)
        if payload is None:
            attempts.append({"ok": False, "error": err, "wall_s": wall})
            continue
        ct = (payload.get("usage") or {}).get("completion_tokens")
        finish = ((payload.get("choices") or [{}])[0]).get("finish_reason")
        valid = finish == "length" and ct == MEASURE_CAP
        rate = round(ct / wall, 3) if (valid and ct and wall) else None
        if valid and rate:
            rates.append(rate)
        attempts.append({"ok": True, "valid": valid, "completion_tokens": ct,
                         "finish_reason": finish, "wall_s": wall, "rate_tok_s": rate})
    return {"budget": MEASURE_CAP, "attempts": attempts, "valid_calls": len(rates),
            "min_valid": MEASURE_MIN_VALID,
            "median_rate_tok_s": round(median(rates), 3) if len(rates) >= MEASURE_MIN_VALID else None,
            "rate_range": [min(rates), max(rates)] if len(rates) >= MEASURE_MIN_VALID else None}


# --------------------------------------------------------------- gate blob
def gate_blob(gate: dict) -> str:
    """House canonicalization: sha256 of sort_keys JSON with DEFAULT separators."""
    body = {k: v for k, v in gate.items() if k != "blob"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def build_gate(fingerprint: dict, measure: dict) -> dict:
    rows = {
        "R1_cap_relative_reserve": (
            f"at least {MIN_SHAPE_RUNGS} of the 6 ladder rungs stop over at least "
            f"{MIN_DISTINCT_CAPS} distinct caps with one shared reserve within {RESERVE_BAND} "
            f"tokens, that reserve inside {list(RESERVE_PLAUSIBLE)}"),
        "R2_fixed_output_shape": (
            f"at least {MIN_SHAPE_RUNGS} of the 6 ladder rungs stop over at least "
            f"{MIN_DISTINCT_CAPS} distinct caps within {SHAPE_BAND} tokens of one length"),
        "R3_budget_bound_all": "every ladder rung is cut off at its cap (finish_reason length)",
        "R4_item_determined_stop": (
            "R1, R2 and R3 all fail, the rungs whose cap reached the longest observed stop agree "
            f"within {SHAPE_BAND} tokens, and the four task-variance items at {TOP_CAP} spread "
            f"by more than {SHAPE_BAND} tokens"),
        "R5_answer_budget_dependence": (
            f"over ladder rungs that delivered a scored answer, judged-answer agreement with its "
            f"prevalence flag; at least {MIN_DELIVERED_FOR_ANSWER_TIER} delivered rungs are needed "
            "for a tier, censored rungs are counted separately and never scored as disagreement"),
        "R6_within_budget_control": (
            f"the {REPEATS_AT_TOP} dispatches of the ladder item at {TOP_CAP} give the "
            "within-budget answer agreement; a budget effect is attributable only if this is 1.000"),
        "R7_delivery_census": (
            "the smallest cap that delivered a scored answer, beside the per-rung delivered and "
            "censored counts; no accuracy sentence is placed without that census"),
        "R8_chance_floor": (
            "the best constant option index over the dispatched golds is reported beside any "
            "accuracy figure on this panel"),
        "R9_reserve_controls": (
            "the trivial control and the listing control both run at 2048: a control that leaves "
            "a large reserve moves the reserve from task-side to stack-side, a control that binds "
            "at its cap bounds the reserve by the task"),
    }
    gate = {
        "schema": "round92-gate-v1",
        "firing": f"{RUN_DATE} 04:01",
        "tracker": "#65",
        "question": ("for one frozen panel item at temperature 0, does the requested output budget "
                     "change the stop length, and does it change the judged answer"),
        "evidence_label": "Executed",
        "claim_scope": "exploratory, one harness, one model column, no confirmatory cell",
        "family": FAMILY,
        "levels": list(LEVELS),
        "items_per_level": ITEMS_PER_LEVEL,
        "seed_base": SEED_BASE,
        "panel_source": ("round-90 item set; the eight prompt digests are vendored in the script "
                         "and asserted before dispatch (source: open PR #256, re-asserted on open PR #263)"),
        "prompt_builder": "evaluation/frozen/verify.py::build_prompt (harness_run.py::grid_prompt not used, #253)",
        "scorer": "evaluation/frozen/verify.py::score_record with DELIVERY_STATES (#145)",
        "sampler": SAMPLER,
        "ladder_item_index": LADDER_ITEM,
        "ladder_item_digest": PANEL_PROMPT_SHA256[LADDER_ITEM][:12],
        "ladder_caps": list(LADDER_CAPS),
        "repeats_at_top": REPEATS_AT_TOP,
        "variance_items": list(VARIANCE_ITEMS),
        "variance_cap": TOP_CAP,
        "controls": {"trivial": TRIVIAL_PROMPT, "listing": LISTING_PROMPT, "cap": TOP_CAP},
        "confronted_archives": {
            "reserve_law": {"path": "research/nightly-2026-11-07-0400/raw.jsonl",
                            "status": "on main", "caps": REF_RESERVE_LAW["caps"],
                            "stops": REF_RESERVE_LAW["stops"], "reserve": REF_RESERVE_LAW["reserve"],
                            "controls": {"listing_reserve": 0, "enumerate_reserves": [333, 335],
                                         "gold_yes_reserve": 843}},
            "fixed_shape_reading": {"path": "research/nightly-2026-12-07-0220 (open PR #263)",
                                    "status": "not landed", "cap": REF_FIXED_SHAPE_OBS["cap"],
                                    "stop": REF_FIXED_SHAPE_OBS["stop"],
                                    "reasoning_tokens": REF_FIXED_SHAPE_OBS["reasoning_tokens"],
                                    "content_chars": REF_FIXED_SHAPE_OBS["content_chars"],
                                    "model_column_digest": "c62b81e96826354e"}},
        "rows": rows,
        "fingerprint_fields": ["model_column_digest", "measured_rate_tok_s",
                               "reported_context_length", "message_fields", "delivery_census"],
        "fingerprint_at_freeze": fingerprint,
        "measure_at_freeze": {k: measure.get(k) for k in ("budget", "valid_calls", "median_rate_tok_s",
                                                          "rate_range", "min_valid")},
        "prompt_budget": PROMPT_CAP,
        "dispatch_plan": {"ladder": len(LADDER_CAPS), "extra_repeats_at_top": REPEATS_AT_TOP - 1,
                          "variance": len(VARIANCE_ITEMS), "controls": 2},
    }
    gate["blob"] = gate_blob(gate)
    return gate


# ------------------------------------------------------------------ records
def dispatch_plan() -> list[dict]:
    """The registered dispatch set, in priority order (a cutoff must not take the question)."""
    plan = []
    for cap in LADDER_CAPS:
        plan.append({"label": f"L_p{cap}", "phase": "ladder", "item_index": LADDER_ITEM, "cap": cap})
    for n in range(2, REPEATS_AT_TOP + 1):
        plan.append({"label": f"R_t{n}", "phase": "within_budget_control",
                     "item_index": LADDER_ITEM, "cap": TOP_CAP})
    for idx in VARIANCE_ITEMS:
        plan.append({"label": f"V_i{idx}", "phase": "task_variance", "item_index": idx, "cap": TOP_CAP})
    plan.append({"label": "C_trivial", "phase": "control", "control": CONTROL_TRIVIAL, "cap": TOP_CAP})
    plan.append({"label": "C_listing", "phase": "control", "control": CONTROL_LISTING, "cap": TOP_CAP})
    return plan


def prompt_for(spec: dict, items: list[dict]) -> tuple[str, str]:
    if spec.get("control") == CONTROL_TRIVIAL:
        return TRIVIAL_PROMPT, "control-trivial"
    if spec.get("control") == CONTROL_LISTING:
        return LISTING_PROMPT, "control-listing"
    item = items[spec["item_index"]]
    return build_prompt(item)["text"], build_prompt(item)["sha256"]


def build_record(spec: dict, item: dict | None, sha: str, wall: float, blob: str,
                 payload: dict | None, err: str | None) -> dict:
    """Assemble one raw record. Split out of run_dispatch so --selftest can exercise it.

    A crash here after the transport returned spends a completion with no artifact,
    which is the defect the 2026-12-07 02:20 firing disclosed and this firing hit too.
    """
    rec = {"label": spec["label"], "phase": spec["phase"], "cap": spec["cap"],
           "prompt_sha256": sha, "item_index": spec.get("item_index"),
           "level": (item["level"] if item else None), "seed": (item.get("seed") if item else None),
           "wall_s": wall, "model_column_digest": model_digest(),
           "dispatched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "gate_blob": blob}
    if payload is None:
        rec.update({"transport_error": err, "state": "transport_error", "gold": None,
                    "answer": None, "correct": None})
        return rec
    f = completion_fields(payload)
    content = f.pop("content")
    if item is not None:
        judged = score(item, content, f["finish_reason"])
        rec.update({"state": judged.get("state"), "answer": judged.get("extracted"),
                    "correct": judged.get("correct"), "gold": judged.get("gold"),
                    "cell": judged.get("cell")})
    else:
        rec.update({"state": "control_not_scored", "answer": None, "correct": None, "gold": None})
    rec.update(f)
    return rec


class RecordSink:
    """Append one fsync'd record per call so a killed firing loses nothing but the in-flight call."""

    def __init__(self, path: pathlib.Path):
        self.path = path
        self.seen = set()
        if path.exists():
            with path.open() as fh:
                for line in fh:
                    line = line.strip()
                    if line:
                        try:
                            self.seen.add(json.loads(line)["label"])
                        except Exception:  # noqa: BLE001 - a torn tail is not a record
                            continue

    def has(self, label: str) -> bool:
        return label in self.seen

    def write(self, record: dict) -> None:
        with self.path.open("a") as fh:
            fh.write(json.dumps(record, sort_keys=True) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self.seen.add(record["label"])


def read_records(path: pathlib.Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    with path.open() as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def run_dispatch(dry: bool = False) -> int:
    base, key, model = _base(), _key(), _model()
    gate = json.loads(GATE_PATH.read_text())
    pinned = (gate.get("fingerprint_at_freeze") or {}).get("model_column_digest")
    if pinned != model_digest():
        print("REFUSE: the serving model column moved after the freeze")
        return 3
    items = panel_items()
    sink = RecordSink(RAW_PATH)
    sink_seen = set(sink.seen)
    fingerprint = endpoint_fingerprint(base, key)
    spent = 1
    for spec in dispatch_plan():
        if sink.has(spec["label"]):
            continue
        text, sha = prompt_for(spec, items)
        if dry:
            print(json.dumps({"would_dispatch": spec["label"], "cap": spec["cap"], "sha": sha[:12]}))
            continue
        payload, wall, err = complete(base, key, model, text, spec["cap"])
        spent += 1
        item = items[spec["item_index"]] if spec.get("item_index") is not None else None
        rec = build_record(spec, item, sha, wall, gate["blob"], payload, err)
        sink.write(rec)
    print(json.dumps({"dispatched_total": len(read_records(RAW_PATH)),
                      "new_this_call": len(RecordSink(RAW_PATH).seen - sink_seen),
                      "endpoint_calls_this_command": spent}))
    return 0


# ---------------------------------------------------------------- aggregation
def aggregate() -> dict:
    items = {idx: it for idx, it in enumerate(panel_items())}
    records = read_records(RAW_PATH)
    ladder = [r for r in records if r.get("phase") == "ladder"]
    ladder.sort(key=lambda r: r["cap"])
    top = [r for r in records if r.get("phase") == "within_budget_control"] + \
          [r for r in ladder if r.get("cap") == TOP_CAP]
    variance = [r for r in records if r.get("phase") == "task_variance"]
    controls = [r for r in records if r.get("phase") == "control"]

    shape = classify_shape(ladder)
    if shape["shape"] not in ("cap_relative_reserve", "fixed_output_shape", "budget_bound_all"):
        shape["item_determined"] = item_determined(ladder, variance)
        if shape["item_determined"]:
            shape["shape"] = "item_determined_stop"
        elif shape["rungs_stopped"] > 0:
            shape["shape"] = "unresolved_shape"

    answers = answer_stability(ladder)
    within = agreement([{"answer": r.get("answer"), "content_sha256": r.get("content_sha256")}
                        for r in top if r.get("state") in DELIVERED]
                       if any(r.get("state") in DELIVERED for r in top) else [])
    within["members_planned"] = REPEATS_AT_TOP
    census = delivery_census(ladder)

    scored = [r for r in variance + ladder if r.get("state") in DELIVERED]
    correct = sum(1 for r in scored if r.get("correct"))
    pool_golds = [V.gold_of(items[r["item_index"]], FAMILY) for r in {r["item_index"] for r in scored}]
    return {
        "schema": "round92-summary-v1",
        "records": len(records),
        "transport_errors": sum(1 for r in records if r.get("transport_error")),
        "shape": shape,
        "answer_across_budgets": answers,
        "within_budget_control": within,
        "delivery_census": census,
        "task_variance": {"cap": TOP_CAP,
                          "by_item": [{"item_index": r["item_index"], "level": r["level"],
                                       "finish": r.get("finish_reason"),
                                       "completion_tokens": r.get("completion_tokens"),
                                       "reserve": reserve_of(r), "state": r.get("state"),
                                       "answer": r.get("answer"), "correct": r.get("correct")}
                                      for r in variance],
                          "distinct_stops": len({r.get("completion_tokens") for r in variance})},
        "controls": [{"label": r["label"], "cap": r["cap"], "finish": r.get("finish_reason"),
                      "completion_tokens": r.get("completion_tokens"), "reserve": reserve_of(r),
                      "content_chars": r.get("content_chars"), "trace_chars": r.get("trace_chars")}
                     for r in controls],
        "scored_cells": {"delivered": len(scored), "correct": correct,
                         "accuracy": round(correct / len(scored), 4) if scored else None,
                         "wilson_95": list(wilson(correct, len(scored))) if scored else None,
                         "note": "descriptive only: n is small and the panel is not a mastery instrument"},
        "chance_floor": constant_option_floor(pool_golds),
        "trace_exposure": {"field_names_seen": sorted({f for r in records for f in r.get("message_fields") or []}),
                           "trace_field_seen": sorted({r.get("trace_field") for r in records if r.get("trace_field")}),
                           "records_with_trace": sum(1 for r in records if (r.get("trace_chars") or 0) > 0)},
        "fingerprint": {"model_column_digest": (records[0].get("model_column_digest") if records else None),
                        "reported_context_length": json.loads(GATE_PATH.read_text())
                        .get("fingerprint_at_freeze", {}).get("reported_context_length"),
                        "measured_rate_tok_s": json.loads(MEASURE_PATH.read_text())
                        .get("median_rate_tok_s") if MEASURE_PATH.exists() else None},
    }


# ------------------------------------------------------------------ README guard
def check_readme() -> int:
    """The #137 guard, non-vacuously: the blob is RECOMPUTED from the gate rows.

    A guard that compares the README pin with gate.json's own stored `blob` field
    cannot see a mutated gate body, which is the defect recorded on 2026-11-30.
    """
    readme = (HERE / "README.md").read_text()
    gate = json.loads(GATE_PATH.read_text())
    recomputed = gate_blob(gate)
    fails = []
    pinned = re.findall(r"blob `([0-9a-f]{64})`", readme)
    if not pinned:
        fails.append("README pins no 64-hex gate blob")
    elif recomputed not in pinned:
        fails.append(f"README blob pin does not match the blob recomputed from the gate rows ({recomputed[:12]}...)")
    if gate.get("blob") != recomputed:
        fails.append("gate.json body does not hash to its own stored blob field")
    for row in gate["rows"]:
        if readme.count(row) == 0:
            fails.append(f"registered row id {row} is not named in the README")
    records = read_records(RAW_PATH)
    claimed = re.search(r"dispatched (\d+) registered", readme)
    if claimed and int(claimed.group(1)) != len(records):
        fails.append(f"README claims {claimed.group(1)} registered dispatches, raw.jsonl holds {len(records)}")
    # written as escapes: a dash guard must not contain the literal characters it scans for
    for bad in ("\u2014", "\u2013"):
        if bad in readme:
            fails.append(f"README carries a disallowed dash {bad!r}")
    for line in fails:
        print("FAIL:", line)
    if fails:
        return 1
    print(f"check-readme passed: blob {recomputed[:12]} recomputed from {len(gate['rows'])} rows, "
          f"{len(records)} raw records")
    return 0


# ------------------------------------------------------------------ selftest
def selftest() -> int:
    checks = {"n": 0, "fail": 0}

    def ok(cond, label):
        checks["n"] += 1
        if not cond:
            checks["fail"] += 1
            print("SELFTEST FAIL:", label)

    def rec(label, cap, ct, finish, state=None, answer=None, sha=None):
        return {"label": label, "cap": cap, "completion_tokens": ct, "finish_reason": finish,
                "state": state, "answer": answer, "content_sha256": sha or (answer or "")}

    # 1. reserve arithmetic: only a self-stopped rung has a reserve
    ok(reserve_of(rec("a", 1024, 532, "stop")) == 492, "reserve of a stopped rung is cap minus length")
    ok(reserve_of(rec("b", 1024, 1024, "length")) is None, "a cap-bound rung has no reserve")

    # 2. the round-53 ladder shape is classified as cap_relative_reserve
    ref = [rec(f"r{c}", c, c - 492, "stop", "delivered_correct", "x") for c in (2048, 1536, 1024, 768)]
    ok(classify_shape(ref)["shape"] == "cap_relative_reserve",
       "a four-cap 492 reserve ladder classifies as reserve-relative")
    ok(classify_shape(ref[:3])["shape"] != "cap_relative_reserve",
       "NC11 three rungs cannot carry the reserve call on a six-rung ladder")

    # 3. negative control: move ONE rung off the reserve and the call must move
    mutated = [rec("m2048", 2048, 1556, "stop", "delivered_correct", "x"),
               rec("m1536", 1536, 1044, "stop", "delivered_correct", "x"),
               rec("m1024", 1024, 600, "stop", "delivered_correct", "x"),
               rec("m768", 768, 500, "stop", "delivered_correct", "x"),
               rec("m512", 512, 20, "stop", "delivered_correct", "x")]
    ok(classify_shape(mutated)["shape"] != "cap_relative_reserve",
       "NC1 a single off-reserve rung breaks the reserve call")

    # 4. a cap-independent constant length classifies as fixed_output_shape
    fixed = [rec(f"f{c}", c, 532, "stop", "delivered_correct", "x") for c in (532, 640, 1024, 1536, 2048)]
    ok(classify_shape(fixed)["shape"] == "fixed_output_shape", "one length at every cap is a fixed shape")

    # 5. every rung bound: shape undetermined, not "fixed"
    bound = [rec(f"b{c}", c, c, "length", "not_delivered", None) for c in (256, 512, 1024, 2048)]
    ok(classify_shape(bound)["shape"] == "budget_bound_all", "all rungs bound is reported as undetermined")

    # 6. item-determined stop: rungs at or above the natural length agree, items disagree
    lad = [rec("l256", 256, 256, "length", "not_delivered", None),
           rec("l512", 512, 512, "length", "not_delivered", None),
           rec("l1024", 1024, 700, "stop", "delivered_correct", "A"),
           rec("l2048", 2048, 702, "stop", "delivered_correct", "A")]
    var = [rec("v0", 2048, 640, "stop", "delivered_wrong", "B"),
           rec("v2", 2048, 900, "stop", "delivered_correct", "C"),
           rec("v4", 2048, 700, "stop", "delivered_correct", "A"),
           rec("v6", 2048, 1200, "stop", "delivered_wrong", "D")]
    sh = classify_shape(lad)
    ok(sh["shape"] not in ("cap_relative_reserve", "fixed_output_shape", "budget_bound_all"),
       "a common stop with reserve varying by cap is not a reserve law")
    ok(item_determined(lad, var) is True, "a common stop plus item spread is item-determined")
    ok(item_determined(lad, [rec("v0", 2048, 700, "stop", "delivered_correct", "A"),
                            rec("v2", 2048, 701, "stop", "delivered_correct", "A")]) is False,
       "NC2 no item spread means the item-determined call does not fire")

    # 7. answer stability: censored rungs are counted, never scored as disagreement
    lad_ok = [rec("a256", 256, 256, "length", "not_delivered", None),
              rec("a768", 768, 700, "stop", "delivered_correct", "A"),
              rec("a1024", 1024, 700, "stop", "delivered_correct", "A"),
              rec("a2048", 2048, 700, "stop", "delivered_correct", "A")]
    st = answer_stability(lad_ok)
    ok(st["tier"] == "answer_budget_invariant" and st["censored_rungs"] == 1,
       "identical delivered answers across caps are invariant with the censoring count named")
    lad_diff = [rec("d1", 768, 700, "stop", "delivered_correct", "A"),
                rec("d2", 1024, 700, "stop", "delivered_correct", "A"),
                rec("d3", 2048, 700, "stop", "delivered_wrong", "B")]
    st2 = answer_stability(lad_diff)
    ok(st2["tier"] == "answer_budget_dependent" and st2["prevalence_flag"] == "mixed",
       "a differing answer across caps is budget-dependent with a mixed prevalence flag")
    st3 = answer_stability([rec("e1", 2048, 700, "stop", "delivered_correct", "A"),
                            rec("e2", 1024, 700, "stop", "delivered_correct", "A")])
    ok(st3["tier"] == "not_evaluable_delivery", "NC3 two delivered rungs cannot carry an answer tier")
    st4 = answer_stability([rec("g1", 512, 700, "stop", "delivered_correct", "A"),
                            rec("g2", 1024, 700, "stop", "delivered_correct", "A"),
                            rec("g3", 2048, 700, "stop", "delivered_correct", "A")])
    ok(st4["prevalence_flag"] == "single_answer_category" and st4["answer_agreement"] == 1.0,
       "NC4 a 1.000 agreement over one answer category carries the prevalence flag")

    # 8. delivery census reads the knee off the rung that delivered
    cen = delivery_census(lad_ok)
    ok(cen["delivery_knee_cap"] == 768 and cen["censored_rungs"] == 1,
       "the knee is the smallest delivering cap")
    cen2 = delivery_census([rec("h", 256, 256, "length", "not_delivered", None)])
    ok(cen2["delivery_knee_cap"] == "none_at_or_below_2048", "no delivery gives no knee, not a zero")

    # 9. chance floor moves with the dispatched golds
    floor_a = constant_option_floor(["[9,7]", "[9,7]", "[3,1]"])
    ok(floor_a["best_constant_accuracy"] == round(2 / 3, 4), "the floor is the best constant gold index")
    floor_b = constant_option_floor(["[9,7]", "[4,4]", "[3,1]"])
    ok(floor_b["best_constant_accuracy"] == round(1 / 3, 4),
       "NC5 a distinct-gold set moves the floor (it is not a constant)")

    # 10. median is the true median on an even set
    ok(round(median([1.22, 4.6]), 3) == 2.91, "median of an even set is the mean of the middle pair")
    ok(median([3.0, 1.0, 5.0, 9.0]) == 4.0, "NC12 the even-set median is not the upper element")

    # 11. the scorer is only ever fed generated items (the 2026-12-07 02:20 defect)
    item0 = panel_items()[0]
    judged = score(item0, "G", "stop")
    ok(isinstance(judged, dict) and "state" in judged, "score_record accepts a generated item")
    gate_row = {"label": "L_p256", "cap": 256}
    raised = False
    try:
        V.score_record({"completion": "G", "finish_reason": "stop"}, gate_row, FAMILY)
    except Exception:  # noqa: BLE001 - the point is that a gate row is not an item
        raised = True
    ok(raised, "NC6 score_record refuses a gate row instead of scoring it silently")

    # 12. panel digest pin is rejective
    digests = [build_prompt(it)["sha256"] for it in panel_items()]
    ok(digests == PANEL_PROMPT_SHA256, "the panel reproduces the vendored frozen digests")
    ok(PANEL_PROMPT_SHA256[LADDER_ITEM] == digests[LADDER_ITEM], "the ladder item is a panel member")
    tampered = list(PANEL_PROMPT_SHA256)
    tampered[LADDER_ITEM] = "0" * 64
    ok(tampered != digests, "NC7 a tampered vendored digest is detected by inequality")

    # 13. gate blob is canonical and rejective
    gate = build_gate({"model_column_digest": "x" * 16, "reported_context_length": 262144},
                      {"median_rate_tok_s": 30.0})
    ok(len(gate["blob"]) == 64, "the gate carries a 64-hex blob")
    ok(gate_blob(gate) == gate["blob"], "the blob recomputes from the gate body")
    tampered_gate = json.loads(json.dumps(gate))
    tampered_gate["rows"]["R1_cap_relative_reserve"] = "loosened"
    ok(gate_blob(tampered_gate) != gate["blob"],
       "NC8 mutating a registered row moves the blob, so the README pin can fail")
    ok(all(isinstance(k, str) for k in gate["rows"]), "gate keys are strings (int keys re-sort lexicographically)")

    # 14. dispatch plan shape and budget
    plan = dispatch_plan()
    planned = len(plan)
    ok(planned == len(LADDER_CAPS) + (REPEATS_AT_TOP - 1) + len(VARIANCE_ITEMS) + 2,
       "the plan is ladder plus extra repeats plus variance plus two controls")
    ok(planned + MEASURE_CALLS + 1 <= PROMPT_CAP, f"the plan fits the prompt cap ({planned} + 3 + 1)")
    ok(all(spec["cap"] <= MAX_TOKENS_LIMIT for spec in plan), "no rung exceeds the max_tokens limit")
    ok([s["cap"] for s in plan if s["phase"] == "ladder"] == list(LADDER_CAPS),
       "the ladder rungs are the registered caps")
    ladder_labels = [s["label"] for s in plan]
    ok(len(set(ladder_labels)) == len(ladder_labels), "NC9 dispatch labels are unique (resume is per label)")

    # 15. sanitizer behaviour, with hostile fixtures assembled at runtime so the
    # committed file stays free of any live endpoint pattern
    host = "loc" + "alhost" + ":1234"
    addr = "127.0.0." + "1"
    path = "/" + "home" + "/someone/x"
    s = sanitize(f"see {host} and {addr} and {path} at http://ex" + "ample.invalid/x")
    ok("[HOST]" in s and "[ADDR]" in s and "[PATH]" in s and "[URL]" in s, "sanitizer strips all four classes")
    ok("1234" not in s and "someone" not in s, "NC10 the sanitized string retains no endpoint fragment")

    # 16. rate validity rule: a voluntary stop is not a throughput measurement
    def fake_measure(calls):
        rates = []
        for finish, ct, wall in calls:
            valid = finish == "length" and ct == MEASURE_CAP
            if valid:
                rates.append(round(ct / wall, 3))
        return {"valid_calls": len(rates),
                "median_rate_tok_s": round(median(rates), 3) if len(rates) >= MEASURE_MIN_VALID else None}
    ok(fake_measure([("stop", 31, 0.5), ("stop", 40, 0.6), ("stop", 20, 0.3)])["median_rate_tok_s"] is None,
       "calls whose length was set by the prompt measure nothing (#255)")
    ok(fake_measure([("length", 512, 8.0), ("length", 512, 10.0), ("stop", 40, 1.0)])["valid_calls"] == 2,
       "only budget-bound calls enter the rate")

    # 17. the record-assembly path the live dispatch uses, exercised offline
    fake = {"choices": [{"message": {"content": "G", "reasoning_content": "r" * 40},
                         "finish_reason": "stop"}],
            "usage": {"completion_tokens": 700, "prompt_tokens": 930,
                      "completion_tokens_details": {"reasoning_tokens": 697}}}
    it0 = panel_items()[0]
    assembled = build_record({"label": "t1", "phase": "ladder", "item_index": 0, "cap": 1024},
                            it0, "ab" * 32, 12.5, "cd" * 32, fake, None)
    ok(assembled["state"] in DELIVERED and assembled["gold"] and assembled["cell"],
       "a scored record carries state, gold and cell")
    ok(assembled["completion_tokens"] == 700 and assembled["trace_chars"] == 40
       and assembled["content_chars"] == 1, "lengths are the endpoint's and the channel's own")
    ok(assembled["cap"] == 1024 and assembled["level"] == it0["level"], "the rung and level survive assembly")
    ctrl = build_record({"label": "C_listing", "phase": "control", "cap": 2048}, None,
                        "ef" * 32, 3.0, "cd" * 32, fake, None)
    ok(ctrl["state"] == "control_not_scored" and ctrl["level"] is None,
       "NC13 a control record assembles without an item and is never scored")
    dead = build_record({"label": "t2", "phase": "ladder", "item_index": 0, "cap": 256}, it0,
                        "ab" * 32, 1.0, "cd" * 32, None, "boom")
    ok(dead["state"] == "transport_error" and "gold" in dead,
       "NC14 a failed transport still writes a complete record shape")

    print(f"selftest: {checks['n'] - checks['fail']} of {checks['n']} checks pass")
    return 1 if checks["fail"] else 0


# ----------------------------------------------------------------------- main
def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--freeze" in argv:
        base, key = _base(), _key()
        fp = endpoint_fingerprint(base, key)
        if not fp["probe_ok"]:
            print("REFUSE: the serving model column does not match the environment")
            return 3
        items = panel_items()
        measure = measure_rate(base, key, _model(), build_prompt(items[LADDER_ITEM])["text"])
        if measure["median_rate_tok_s"] is None:
            measure = measure_rate(base, key, _model(), LISTING_PROMPT)
            measure["probe"] = "listing control fallback (the panel item did not bind at the measure cap)"
        else:
            measure["probe"] = "ladder item"
        gate = build_gate(fp, measure)
        GATE_PATH.write_text(json.dumps(gate, indent=2, sort_keys=True) + "\n")
        SAMPLER_PATH.write_text(json.dumps(SAMPLER, indent=2, sort_keys=True) + "\n")
        MEASURE_PATH.write_text(json.dumps(measure, indent=2, sort_keys=True) + "\n")
        with PROMPTS_PATH.open("w") as fh:
            for spec in dispatch_plan():
                text, sha = prompt_for(spec, items)
                fh.write(json.dumps({"label": spec["label"], "cap": spec["cap"], "sha256": sha,
                                     "chars": len(text)}, sort_keys=True) + "\n")
        print(json.dumps({"blob": gate["blob"], "model_column_digest": fp["model_column_digest"],
                          "context_length": fp["reported_context_length"],
                          "median_rate_tok_s": measure["median_rate_tok_s"],
                          "valid_measure_calls": measure["valid_calls"],
                          "planned_dispatches": len(dispatch_plan())}))
        return 0
    if "--dispatch" in argv:
        return run_dispatch(dry="--dry-run" in argv)
    if "--score" in argv:
        summary = aggregate()
        SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        print(json.dumps({"shape": summary["shape"]["shape"],
                          "answer_tier": summary["answer_across_budgets"].get("tier"),
                          "knee": summary["delivery_census"]["delivery_knee_cap"],
                          "records": summary["records"]}))
        return 0
    if "--check-readme" in argv:
        return check_readme()
    print("modes: --selftest | --freeze | --dispatch [--dry-run] | --score | --check-readme")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
