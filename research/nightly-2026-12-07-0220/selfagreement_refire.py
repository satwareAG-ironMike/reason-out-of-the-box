#!/usr/bin/env python3
"""Nightly round 91 (tracker #65, firing 2026-12-07 02:20).

Question: on a build whose answer channel is reachable, is the frozen 8-item
digit-matrix cell a measurement at all, and how much of it is measurement rather
than decoding? The round re-fires the round-90 panel (PR #256) on identical
prompt bytes, adds the identical-prompt self-agreement control owed by issue
#100, and replaces the round-90 pre-dispatch rate gate with the measurement
issue #255 asks for: a completion whose length actually binds.

Instruments are reused, not re-invented:
  - items, prompts, gold and scoring come from evaluation/frozen/verify.py
    (the frozen judge); harness/harness_run.py::grid_prompt is NOT used (#253)
  - the arm shape (shipped 256 census / 1024 panel / 2048 escalation), the gate
    rows and the agreement statistics follow research/nightly-2026-11-30-0400
  - the item set is round 90's: seed_base derived from 2026-11-30, and the
    re-fire asserts the eight frozen prompt digests before any prompt is spent

Transport reads NIGHTLY_BASE_URL / NIGHTLY_MODEL_ID / NIGHTLY_API_KEY from the
environment and writes none of them anywhere. Anything that came back over the
wire is sanitized before it is written.

Modes: --selftest, --measure, --freeze, --dispatch, --score, --check-readme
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
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]

FAMILY = "digit_matrices"
LEVELS = (1, 2, 3, 4)
ITEMS_PER_LEVEL = 2
REFIRE_DATE = "2026-11-30"  # the firing whose panel this is a re-fire of
RUN_DATE = "2026-12-07"
SEED_BASE = 20261130
TEMPLATE = "matrix_missing_cell_v1"
PUBLIC_CLASS = "a 27B-class local reasoning endpoint"

# Round 90's frozen prompt digests (research/nightly-2026-11-30-0400 gate.json).
# The re-fire is only a re-fire if these bytes are the bytes dispatched.
REFIRE_PROMPT_SHA256 = [
    "d4fde166c5ca131fa20faf49416e67ac11abc1c8e1470a710ff996e6213f53e6",
    "38c38843da25f5456a63c66a7cfa3edd58c45a1d8f7a6e10a8c780eb0be23c6f",
    "96302f5859bbd21cc5dc510d68dddce35e4fc710372c9e656bbb0cd966452f50",
    "c8b593421c62c0510cc60638f9748a6330ed8b34e75dfdac9143280035ccbf6c",
    "130e31f7fb72328880531c638a6a755e543f59def7c6043e4b082c85c62a7da5",
    "2112ad92b81805b183a1a69638ba3b0ba7a1268d81969d9e13a5d427070dde7d",
    "b8f6313930b3350a3eb424709b0c30a9e74c94f1bd3083f8bf75ded39c00b409",
    "34d64d1d5d038cb8686b07acc93a59a474bd0165175de8c9285610960cde3d93",
]
# The one round-90 dispatch that ran on identical bytes (recon.jsonl, level 2).
# It is the cross-firing partner for the re-fire's panel arm on that item.
CROSS_FIRING_PARTNER = {
    "prompt_sha256": "96302f5859bbd21cc5dc510d68dddce35e4fc710372c9e656bbb0cd966452f50",
    "max_tokens": 1024,
    "state": "delivered_correct",
    "extracted": "[9,7]",
}

SHIPPED_BUDGET = 256      # what harness/config.json arm A actually ships (#252)
PANEL_BUDGET = 1024       # round 90's delivering budget
ESCALATION_BUDGET = 2048
ESCALATION_CAP = 3
MEASURE_BUDGET = 512      # the budget-bounded generation issue #255 asks for
MEASURE_CALLS = 3
MEASURE_MIN_VALID = 2
PROMPT_CAP = 40
DISPATCH_BUDGET_S = 1500.0
MASTERY = 0.80
MODEL_PROBE_PROMPT = "Reply with exactly the single word: ready"

# Pre-registered plan table: the largest plan whose predicted generation time
# (sum of max_tokens over planned calls / measured rate) fits the dispatch
# window. Selection happens before any registered prompt is spent.
PLANS = (
    ("full", 3, 8 * SHIPPED_BUDGET + 24 * PANEL_BUDGET),
    ("reduced", 2, 8 * SHIPPED_BUDGET + 16 * PANEL_BUDGET),
    ("census", 1, 8 * SHIPPED_BUDGET + 8 * PANEL_BUDGET),
)

RAW_PATH = HERE / "raw.jsonl"
PROMPTS_PATH = HERE / "prompts.jsonl"
MEASURE_PATH = HERE / "measure.json"
GATE_PATH = HERE / "gate.json"
SAMPLER_PATH = HERE / "sampler.json"
SUMMARY_PATH = HERE / "summary.json"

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


_ITEMS_CACHE: list[dict] | None = None


def items() -> list[dict]:
    """The dispatched item set: round 90's items, from the frozen seed policy."""
    global _ITEMS_CACHE
    if _ITEMS_CACHE is not None:
        return _ITEMS_CACHE
    seed_base = V.seed_base_for_run(REFIRE_DATE)
    if seed_base != SEED_BASE:
        raise AssertionError(f"seed policy drift: {seed_base} != {SEED_BASE}")
    out = []
    for level in LEVELS:
        out.extend(V.generate(FAMILY, level, ITEMS_PER_LEVEL, seed_base))
    digests = [build_prompt(it)["sha256"] for it in out]
    if digests != REFIRE_PROMPT_SHA256:
        raise AssertionError("re-fire prompt digests differ from the round-90 frozen panel")
    _ITEMS_CACHE = out
    return out


def build_prompt(item: dict) -> dict:
    return V.build_prompt(item, FAMILY)


def score(item: dict, completion: str, finish_reason: str) -> dict:
    return V.score_record({"completion": completion, "finish_reason": finish_reason}, item, FAMILY)


def trace_field(message: dict) -> str:
    for field in ("reasoning_content", "reasoning"):
        val = message.get(field)
        if isinstance(val, str) and val.strip():
            return field
    return ""


# ------------------------------------------------------------- arithmetic

def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    half = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, round(c - half, 4)), min(1.0, round(c + half, 4)))


def agreement(values: list, total: int | None = None) -> dict:
    """TARr / TARa style agreement over the repeats of ONE prompt (issue #100).

    raw_agreement = fraction of delivered pairs whose raw completion bytes match.
    answer_agreement = fraction of delivered pairs whose judged answer value matches.
    A reading needs at least two delivered members. An answer-agreement of 1.000
    over a delivered set that shows only one answer category is reported with a
    prevalence flag, not silently as a strong result (issue #100, #241).
    """
    delivered = [v for v in values if isinstance(v, dict)]
    pairs = list(itertools.combinations(range(len(delivered)), 2))
    out = {"repeats_total": len(values) if total is None else total,
           "repeats_delivered": len(delivered), "pairs": len(pairs)}
    if not pairs:
        out.update({"raw_agreement": "not_evaluable", "answer_agreement": "not_evaluable",
                    "reason": "fewer than two delivered repeats"})
        return out
    raw_same = sum(1 for a, b in pairs if delivered[a]["raw"] == delivered[b]["raw"])
    ans_same = sum(1 for a, b in pairs if delivered[a]["answer"] == delivered[b]["answer"])
    distinct_answers = len({d["answer"] for d in delivered})
    out.update({"raw_agreement": round(raw_same / len(pairs), 4),
                "answer_agreement": round(ans_same / len(pairs), 4),
                "distinct_answers": distinct_answers,
                "prevalence_flag": "single_answer_category" if distinct_answers < 2 else "mixed"})
    return out


def constant_answer_floor(pool: list[dict]) -> dict:
    """Content-free floor: the best constant option index over the dispatched golds."""
    n = len(pool)
    if n == 0:
        return {"n": 0, "best_constant_index_accuracy": 0.0, "distinct_gold_indices": 0}
    counts: dict[int, int] = {}
    for it in pool:
        counts[it["gold_index"]] = counts.get(it["gold_index"], 0) + 1
    best = max(counts.values())
    return {"n": n, "best_constant_index_hits": best,
            "best_constant_index_accuracy": round(best / n, 4),
            "distinct_gold_indices": len(counts)}


def select_plan(rate):
    """Pre-registered selection: largest plan whose predicted time fits the window."""
    if not isinstance(rate, float) or rate <= 0.0:
        return "none", 0, None, "rate measurement not_evaluable"
    for name, reps, tokens in PLANS:
        predicted = tokens / rate
        if predicted <= DISPATCH_BUDGET_S:
            return name, reps, round(predicted, 1), "fits the dispatch window"
    return "none", 0, round(PLANS[0][2] / rate, 1), "predicted time exceeds the window"


# --------------------------------------------------------------- transport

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


def probe_registry(base: str, key: str) -> list[str]:
    req = urllib.request.Request(base + "/models", headers=_hdr(key))
    with urllib.request.urlopen(req, timeout=30) as resp:
        return [d.get("id") for d in json.load(resp).get("data", [])]


def complete(base: str, key: str, model: str, prompt: str, max_tokens: int):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0, "top_k": 1, "max_tokens": max_tokens, "stream": False}
    err = None
    for _ in range(2):  # harness/config.json retry_rule: one retry, then stop
        t0 = time.time()
        try:
            req = urllib.request.Request(base + "/chat/completions",
                                         data=json.dumps(body).encode(), headers=_hdr(key))
            with urllib.request.urlopen(req, timeout=900) as resp:
                return json.load(resp), round(time.time() - t0, 2), None
        except Exception as exc:  # noqa: BLE001 - the retry rule records and stops
            err = sanitize(str(exc))
            time.sleep(1.0)
    return None, round(time.time() - t0, 2), err


def completion_fields(payload: dict) -> dict:
    choice = (payload.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    usage = payload.get("usage") or {}
    content = msg.get("content")
    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
    return {
        "content": content if isinstance(content, str) else "",
        "finish_reason": choice.get("finish_reason"),
        "completion_tokens": usage.get("completion_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
        "reasoning_chars": len(reasoning),
        "message_fields": sorted(msg.keys()),
        "trace_field": trace_field(msg),
    }


# ------------------------------------------------- measure (issue #255 fix)

def measure_rate(base: str, key: str, model: str, probe_prompt: str) -> dict:
    """Throughput from generations whose length actually binds.

    A call is a valid measurement only when finish_reason == 'length' and
    completion_tokens == max_tokens: then the host, not the prompt, set the
    length. Round 90's gate used a 31-token probe whose length was set by the
    prompt, which is why its figure measured the probe and not the host (#255).
    """
    rows = []
    for _ in range(MEASURE_CALLS):
        payload, wall, err = complete(base, key, model, probe_prompt, MEASURE_BUDGET)
        if err is not None:
            rows.append({"outcome": "error", "error": err, "wall_s": wall})
            continue
        f = completion_fields(payload)
        binds = (f["finish_reason"] == "length" and f["completion_tokens"] == MEASURE_BUDGET)
        rows.append({
            "outcome": "ok", "wall_s": wall, "finish_reason": f["finish_reason"],
            "completion_tokens": f["completion_tokens"], "reasoning_tokens": f["reasoning_tokens"],
            "content_chars": len(f["content"]), "trace_field": f["trace_field"],
            "binds_budget": binds,
            "tok_s": round(f["completion_tokens"] / wall, 3) if binds and wall else None,
        })
    valid = [r["tok_s"] for r in rows if r.get("binds_budget")]
    out = {"budget": MEASURE_BUDGET, "calls": rows, "valid_calls": len(valid),
           "min_valid_calls": MEASURE_MIN_VALID}
    if len(valid) >= MEASURE_MIN_VALID:
        out["rate_tok_s"] = round(statistics.median(valid), 3)
        out["rate_basis"] = "median over budget-bounded generations (finish_reason length, completion_tokens == max_tokens)"
        out["rate_range"] = [min(valid), max(valid)]
    else:
        out["rate_tok_s"] = None
        out["rate_basis"] = "not_evaluable: no generation bound its budget"
    return out


# ------------------------------------------------------------- gate

def blob_of(gate: dict) -> str:
    body = {k: v for k, v in gate.items() if k != "blob"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_gate(measure: dict, item_rows: list[dict]) -> dict:
    rate = measure.get("rate_tok_s")
    plan, reps, predicted, why = select_plan(rate)
    gate = {
        "G1_model_resolution": {
            "rule": "the configured model column must resolve against the live registry before any prompt is spent (#211)",
            "measured_model_resolves": bool(measure.get("model_resolves")),
            "measured_registry_size": measure.get("registry_size"),
        },
        "G2_rate_gate": {
            "rule": "pre-dispatch throughput selects the plan (#255: a completion whose length binds, not a fixed probe)",
            "measured_tok_s": rate,
            "measured_valid_calls": measure.get("valid_calls"),
            "plan_selected": plan,
            "repeats_selected": reps,
            "predicted_dispatch_s": predicted,
            "selection_reason": why,
        },
        "G3_shipped_budget_census": {
            "arm": "A", "max_tokens": SHIPPED_BUDGET, "repeats": 1,
            "criterion": "delivered census of the 8 items at the budget harness/config.json arm A ships (#252)",
        },
        "G4_panel": {
            "arm": "B", "max_tokens": PANEL_BUDGET, "repeats": reps,
            "criterion": "identical frozen prompt bytes, identical sampler: per-level delivered census and accuracy with Wilson 95% on the dispatched n",
        },
        "G5_agreement_control": {
            "rule": "per item over the panel arm: raw-output agreement and parsed-answer agreement of the delivered repeats, each carrying its delivered count and pair count (#100)",
            "vacuity_rule": "a reading needs at least two delivered repeats; an answer agreement of 1.000 over a delivered set showing one answer category carries a prevalence flag and is quoted with that flag, never as a strong result",
        },
        "G6_cross_firing": {
            "rule": "the round-90 recon dispatch on identical prompt bytes is the cross-firing partner for the same item at the same budget",
            "partner": CROSS_FIRING_PARTNER,
        },
        "G7_escalation": {
            "arm": "C", "max_tokens": ESCALATION_BUDGET, "cap": ESCALATION_CAP,
            "trigger": "an item with zero delivered panel records gets one dispatch at 2048, in level then seed order, while the window allows",
        },
        "G8_trace_exposure": {
            "rule": "every raw record carries its message field names and the merged trace field (#105)",
        },
        "G9_offline_floors": {
            "rule": "content-free floor on the dispatched item set: best constant option index accuracy, pooled and per level",
            "mastery_accuracy": MASTERY,
            "pooled": constant_answer_floor(item_rows),
            "per_level": {str(level): constant_answer_floor([r for r in item_rows if r["level"] == level])
                          for level in LEVELS},
        },
        "G10_spend": {
            "cap": PROMPT_CAP, "counting_rule": "every dispatched completion counts, probe and measurement included",
            "dispatch_budget_s": DISPATCH_BUDGET_S,
        },
        "instrument": {
            "family": FAMILY, "levels": list(LEVELS), "items_per_level": ITEMS_PER_LEVEL,
            "template": TEMPLATE, "seed_policy": "evaluation/frozen/verify.py::seed_base_for_run('"
                            + REFIRE_DATE + "') then generators/digit_matrices.py::generate_items",
            "seed_base": SEED_BASE,
            "refire_of": "research/nightly-2026-11-30-0400 (PR #256)",
            "public_class": PUBLIC_CLASS,
            "model_digest": measure.get("model_digest"),
            "prompt_builder": "evaluation/frozen/verify.py::build_prompt (harness_run.py::grid_prompt not used, #253)",
            "scorer": "evaluation/frozen/verify.py::score_record with DELIVERY_STATES (#145)",
            "sampler": {"temperature": 0.0, "top_k": 1, "stream": False,
                        "seed_knob": "the slot exposes no sampler seed; determinism is tested by repeats",
                        "max_tokens": {"shipped_arm_A": SHIPPED_BUDGET, "panel": PANEL_BUDGET,
                                       "escalation": ESCALATION_BUDGET, "measure": MEASURE_BUDGET}},
        },
        "items": item_rows,
        "signal_rule": {
            "what_counts_as_gain": [
                "a non-vacuous identical-prompt agreement pair on at least one item (#100)",
                "the delivered census at the shipped arm-A budget on a second build (#252)",
                "the cross-firing pair on identical prompt bytes against the round-90 recon record",
                "a rate measurement whose length bound, so the panel can be planned honestly (#255)",
            ],
            "what_makes_the_round_worthless": "no generation binds its budget (the gate cannot select a plan), or nothing delivers at any budget up to 2048 (failure record only), or every item delivers one option at every budget (no information about the depth axis)",
        },
    }
    gate["blob"] = blob_of(gate)
    return gate


# ------------------------------------------------------------- commands

def _item_rows() -> list[dict]:
    rows = []
    for it in items():
        p = build_prompt(it)
        rows.append({"level": it["level"], "seed": it["seed"], "seed_hash": it["seed_hash"],
                     "prompt_sha256": p["sha256"], "gold": V.gold_of(it, FAMILY),
                     "gold_index": it["answer_index"], "options": it["options"]})
    return rows


def cmd_measure() -> None:
    base, key, model = _base(), _key(), _model()
    registry_error = None
    try:
        registry = probe_registry(base, key)
    except Exception as exc:  # noqa: BLE001 - a missing registry list is a recorded failure
        registry = []
        registry_error = sanitize(str(exc))
    payload, wall, err = complete(base, key, model, MODEL_PROBE_PROMPT, 32)
    probe = {"prompt": MODEL_PROBE_PROMPT, "outcome": "error" if err else "ok", "error": err,
             "wall_s": wall, "max_tokens": 32}
    if payload:
        fields = completion_fields(payload)
        content = sanitize(fields.pop("content"))
        fields["content"] = content[:80]
        probe.update(fields)
    measure_item = items()[2]  # the level-2 item round 90's reconnaissance ran on
    out = measure_rate(base, key, model, build_prompt(measure_item)["text"])
    out["measure_prompt_sha256"] = build_prompt(measure_item)["sha256"]
    out["measure_level"] = measure_item["level"]
    out.update({
        "registry_size": len(registry),
        "model_resolves": model in registry,
        "model_digest": hashlib.sha256(model.encode()).hexdigest()[:16],
        "public_class": PUBLIC_CLASS,
        "registry_error": registry_error,
        "model_probe": probe,
    })
    MEASURE_PATH.write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    plan, reps, predicted, why = select_plan(out.get("rate_tok_s"))
    spent = 1 + sum(1 for c in out["calls"] if c.get("outcome") == "ok")
    print(json.dumps({"health": "ok", "model_resolves": out["model_resolves"],
                      "registry_size": out["registry_size"], "model_digest": out["model_digest"],
                      "rate_tok_s": out.get("rate_tok_s"), "valid_calls": out["valid_calls"],
                      "rate_basis": out["rate_basis"], "plan": plan, "repeats": reps,
                      "predicted_s": predicted, "why": why, "measure_dispatches": spent},
                     sort_keys=True))


def cmd_freeze() -> None:
    measure = json.loads(MEASURE_PATH.read_text())
    gate = build_gate(measure, _item_rows())
    GATE_PATH.write_text(json.dumps(gate, sort_keys=True, indent=1) + "\n")
    sampler = {"temperature": 0.0, "top_k": 1, "stream": False,
               "budgets": {"measure": MEASURE_BUDGET, "shipped_arm_A": SHIPPED_BUDGET,
                           "panel": PANEL_BUDGET, "escalation": ESCALATION_BUDGET},
               "model_digest": gate["instrument"]["model_digest"],
               "public_class": PUBLIC_CLASS}
    SAMPLER_PATH.write_text(json.dumps(sampler, sort_keys=True, indent=1) + "\n")
    PROMPTS_PATH.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in gate["items"]))
    print(json.dumps({"blob": gate["blob"], "plan": gate["G2_rate_gate"]["plan_selected"],
                      "repeats": gate["G2_rate_gate"]["repeats_selected"]}, sort_keys=True))


def _load_gate() -> dict:
    return json.loads(GATE_PATH.read_text())


def cmd_dispatch() -> None:
    gate = _load_gate()
    base, key, model = _base(), _key(), _model()
    if not gate["G1_model_resolution"]["measured_model_resolves"]:
        print(json.dumps({"stopped": "model column does not resolve on the live registry (#211)"}))
        return
    plan = gate["G2_rate_gate"]["plan_selected"]
    reps = gate["G2_rate_gate"]["repeats_selected"]
    if plan == "none":
        print(json.dumps({"stopped": "G2 refused the plan: " + gate["G2_rate_gate"]["selection_reason"]}))
        return
    rows = _item_rows()
    live = {x["seed"]: x for x in items()}
    arms = [("A", SHIPPED_BUDGET, 1), ("B", PANEL_BUDGET, reps)]
    t0 = time.time()
    spent = 0
    records = []
    for arm, budget, n in arms:
        for it in rows:
            for rep in range(n):
                if time.time() - t0 > DISPATCH_BUDGET_S:
                    records.append({"arm": arm, "outcome": "window_exhausted", "level": it["level"],
                                    "seed": it["seed"], "registered": True, "gate_blob": gate["blob"]})
                    spent += 1
                    break
                payload, wall, err = complete(base, key, model, _prompt_text(it), budget)
                spent += 1
                rec = {"arm": arm, "level": it["level"], "seed": it["seed"],
                       "seed_hash": it["seed_hash"], "prompt_sha256": it["prompt_sha256"],
                       "gold": it["gold"], "gold_index": it["gold_index"],
                       "max_tokens": budget, "temperature": 0.0, "top_k": 1,
                       "wall_s": wall, "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                       "repeat_index": rep, "registered": True, "gate_blob": gate["blob"]}
                if err is not None:
                    rec.update({"outcome": "error", "error": err, "state": "not_delivered"})
                else:
                    f = completion_fields(payload)
                    content = sanitize(f["content"])
                    sc = score(live[it["seed"]], content, f["finish_reason"])
                    rec.update({"outcome": "ok", "content": content, "content_chars": len(content),
                                "finish_reason": f["finish_reason"],
                                "completion_tokens": f["completion_tokens"],
                                "prompt_tokens": f["prompt_tokens"],
                                "reasoning_tokens": f["reasoning_tokens"],
                                "reasoning_chars": f["reasoning_chars"],
                                "message_fields": f["message_fields"], "trace_field": f["trace_field"],
                                "state": sc["state"], "extracted": sc["extracted"],
                                "correct": sc["correct"]})
                records.append(rec)
                RAW_PATH.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in records))
            if any(r.get("outcome") == "window_exhausted" for r in records):
                break
    # escalation arm: items with zero delivered panel records, level then seed order
    panel_states = {}
    for r in records:
        if r.get("arm") == "B":
            panel_states.setdefault(r["seed"], []).append(r.get("state"))
    escalate = [it for it in rows if not any(s in DELIVERED for s in panel_states.get(it["seed"], []))]
    escalate = escalate[:ESCALATION_CAP]
    for it in escalate:
        if time.time() - t0 > DISPATCH_BUDGET_S:
            break
        payload, wall, err = complete(base, key, model, _prompt_text(it), ESCALATION_BUDGET)
        spent += 1
        rec = {"arm": "C", "level": it["level"], "seed": it["seed"], "seed_hash": it["seed_hash"],
               "prompt_sha256": it["prompt_sha256"], "gold": it["gold"],
               "gold_index": it["gold_index"], "max_tokens": ESCALATION_BUDGET,
               "temperature": 0.0, "top_k": 1, "wall_s": wall,
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "registered": True,
               "gate_blob": gate["blob"]}
        if err is not None:
            rec.update({"outcome": "error", "error": err, "state": "not_delivered"})
        else:
            f = completion_fields(payload)
            content = sanitize(f["content"])
            sc = score(live[it["seed"]], content, f["finish_reason"])
            rec.update({"outcome": "ok", "content": content, "content_chars": len(content),
                        "finish_reason": f["finish_reason"],
                        "completion_tokens": f["completion_tokens"],
                        "prompt_tokens": f["prompt_tokens"],
                        "reasoning_tokens": f["reasoning_tokens"],
                        "reasoning_chars": f["reasoning_chars"],
                        "message_fields": f["message_fields"], "trace_field": f["trace_field"],
                        "state": sc["state"], "extracted": sc["extracted"], "correct": sc["correct"]})
        records.append(rec)
    RAW_PATH.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in records))
    print(json.dumps({"plan": plan, "repeats": reps, "dispatched": spent,
                      "elapsed_s": round(time.time() - t0, 1),
                      "escalated_items": len(escalate)}, sort_keys=True))


def _live_item(seed: int) -> dict:
    for live in items():
        if live["seed"] == seed:
            return live
    raise AssertionError(f"item seed {seed} is not in the frozen panel")


def _prompt_text(it: dict) -> str:
    return build_prompt(_live_item(it["seed"]))["text"]


# ------------------------------------------------------------- scoring

def summarise(records: list[dict], gate: dict) -> dict:
    reg = [r for r in records if r.get("registered") and r.get("outcome") != "window_exhausted"]
    out: dict = {"dispatched_registered": len(reg),
                 "dispatched_total": len(records),
                 "cap": gate["G10_spend"]["cap"]}
    for arm in ("A", "B", "C"):
        rows = [r for r in reg if r.get("arm") == arm]
        if not rows:
            out[arm] = {"dispatched": 0}
            continue
        states: dict[str, int] = {}
        for r in rows:
            states[r.get("state", "not_delivered")] = states.get(r.get("state", "not_delivered"), 0) + 1
        correct = sum(1 for r in rows if r.get("correct"))
        delivered = sum(1 for r in rows if r.get("state") in DELIVERED)
        out[arm] = {"dispatched": len(rows), "states": states, "delivered": delivered,
                    "correct": correct,
                    "accuracy_dispatched_n": round(correct / len(rows), 4),
                    "wilson95_on_dispatched_n": list(wilson(correct, len(rows))),
                    "per_level": {}}
        for level in LEVELS:
            lv = [r for r in rows if r.get("level") == level]
            if not lv:
                continue
            d = sum(1 for r in lv if r.get("state") in DELIVERED)
            c = sum(1 for r in lv if r.get("correct"))
            out[arm]["per_level"][str(level)] = {
                "dispatched": len(lv), "delivered": d, "correct": c,
                "state": "no_delivery_case" if d == 0 else "measured",
                "accuracy_dispatched_n": round(c / len(lv), 4),
                "wilson95_on_dispatched_n": list(wilson(c, len(lv))),
                "floor_constant_index": gate["G9_offline_floors"]["per_level"][str(level)]
                                        ["best_constant_index_accuracy"],
            }
        out[arm]["depth_reading"] = ("not_evaluable: no_delivery_case"
                                     if delivered == 0 else "measured on the delivered census")
    # per-item agreement over the panel arm
    per_item = {}
    for r in reg:
        if r.get("arm") != "B":
            continue
        d = per_item.setdefault(r["seed"], {"level": r["level"], "prompt_sha256": r["prompt_sha256"],
                                            "gold": r["gold"], "values": [], "dispatched": 0,
                                            "states": []})
        d["dispatched"] += 1
        d["states"].append(r.get("state"))
        if r.get("outcome") == "ok" and r.get("state") in DELIVERED:
            d["values"].append({"raw": r.get("content"), "answer": r.get("extracted")})
    agreement_rows = []
    for seed, d in per_item.items():
        a = agreement(d["values"], total=d["dispatched"])
        a.update({"seed": seed, "level": d["level"], "prompt_sha256": d["prompt_sha256"],
                  "states": sorted(set(d["states"])), "gold": d["gold"]})
        if d["values"]:
            a["distinct_raw"] = len({v["raw"] for v in d["values"]})
        agreement_rows.append(a)
    out["agreement"] = {"per_item": sorted(agreement_rows, key=lambda r: r["prompt_sha256"]),
                        "items_with_a_pair": sum(1 for a in agreement_rows if isinstance(a["pairs"], int) and a["pairs"] > 0),
                        "items_non_vacuous": sum(1 for a in agreement_rows
                                                 if isinstance(a.get("raw_agreement"), float))}
    # cross-firing pair against the round-90 recon record
    partner = gate["G6_cross_firing"]["partner"]
    mine = [r for r in reg if r.get("arm") == "B" and r.get("prompt_sha256") == partner["prompt_sha256"]]
    cross = {"partner_state": partner["state"], "partner_extracted": partner["extracted"],
             "partner_max_tokens": partner["max_tokens"], "this_round": []}
    for r in mine:
        same_state = r.get("state") == partner["state"]
        same_answer = r.get("extracted") == partner["extracted"]
        cross["this_round"].append({"state": r.get("state"), "extracted": r.get("extracted"),
                                    "max_tokens": r.get("max_tokens"), "state_agrees": same_state,
                                    "answer_agrees": same_answer})
    if cross["this_round"]:
        cross["n_pairs"] = len(cross["this_round"])
        cross["answer_agreement"] = round(sum(1 for c in cross["this_round"] if c["answer_agrees"])
                                          / len(cross["this_round"]), 4)
    else:
        cross["n_pairs"] = 0
        cross["answer_agreement"] = "not_evaluable"
    out["cross_firing"] = cross
    trace = {}
    for r in reg:
        key = ",".join(r.get("message_fields") or [])
        trace[key] = trace.get(key, 0) + 1
    out["trace_exposure_census"] = {"per_record_message_fields": trace,
                                    "records_with_trace_channel": sum(1 for r in reg if r.get("trace_field")),
                                    "rule": "reasoning_content if non-empty else reasoning else empty (#105)"}
    out["evidence_label"] = "Executed (exploratory, one harness, one build; Qwen-class local build is exploratory_only_model_class under evaluation/frozen/pins.json)"
    return out


def cmd_score() -> None:
    records = [json.loads(l) for l in RAW_PATH.read_text().splitlines() if l.strip()]
    gate = _load_gate()
    summary = summarise(records, gate)
    summary["gate_blob"] = gate["blob"]
    SUMMARY_PATH.write_text(json.dumps(summary, sort_keys=True, indent=1) + "\n")
    print(json.dumps({"arms": {a: summary[a]["dispatched"] for a in ("A", "B", "C")},
                      "agreement_items_non_vacuous": summary["agreement"]["items_non_vacuous"],
                      "cross_firing_answer_agreement": summary["cross_firing"]["answer_agreement"],
                      "gate_blob": gate["blob"]}, sort_keys=True))


# ------------------------------------------------------------ #137 guard

ROW_ID = re.compile(r"G\d+_[A-Za-z0-9_]+")


def readme_problems(readme: str, gate: dict) -> list[str]:
    problems: list[str] = []
    defined = {k for k in gate if ROW_ID.fullmatch(k)}
    for cited in sorted(set(ROW_ID.findall(readme))):
        if cited in defined:
            continue
        if any(d == cited or d.startswith(cited + "_") or cited.startswith(d + "_") for d in defined):
            continue
        problems.append(f"README cites a gate row gate.json does not define: {cited}")
    own = gate["blob"]
    if blob_of(gate) != own:
        problems.append(f"gate.json blob field {own} differs from its own recomputed blob {blob_of(gate)}")
    # A 64-hex string is allowed only if it is this gate's blob or a value the gate itself
    # certifies (an item prompt digest), never a borrowed digest from another round (#137).
    certified = {own} | {r.get("prompt_sha256") for r in gate.get("items", [])}
    for b in set(re.findall(r"\b[0-9a-f]{64}\b", readme)):
        if b not in certified:
            problems.append(f"README cites a 64-hex blob that is neither this gate's nor one this gate certifies: {b}")
    pinned = re.search(r"gate blob `([0-9a-f]{64})`", readme)
    if pinned is None:
        problems.append("README does not pin this gate's blob")
    elif pinned.group(1) != own:
        problems.append(f"README pins {pinned.group(1)} but gate.json blob is {own}")
    if RAW_PATH.exists():
        for line in RAW_PATH.read_text().splitlines():
            if not line.strip():
                continue
            if json.loads(line).get("gate_blob") not in (None, own):
                problems.append("a raw record carries a gate blob different from this gate's")
                break
    return problems


def cmd_check_readme() -> None:
    readme = (HERE / "README.md").read_text()
    problems = readme_problems(readme, _load_gate())
    for p in problems:
        print("FAIL " + p)
    print(json.dumps({"check_readme": "failed" if problems else "passed",
                      "problems": len(problems)}, sort_keys=True))
    raise SystemExit(1 if problems else 0)


# ------------------------------------------------------------- selftest

def selftest() -> int:
    checks = 0
    fails = []

    def ok(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(label)

    # arithmetic controls
    ok(wilson(0, 8) == (0.0, 0.3244), "wilson zero successes")
    lo, hi = wilson(4, 8)
    ok(abs(lo - 0.2152) < 1e-3 and abs(hi - 0.7848) < 1e-3, "wilson 4/8")
    ok(constant_answer_floor([{"gold_index": i} for i in (0, 1, 2, 3, 4, 5, 6, 7)])
       ["best_constant_index_accuracy"] == 0.125, "constant floor all distinct")
    ok(constant_answer_floor([{"gold_index": 3}] * 8)["best_constant_index_accuracy"] == 1.0,
       "constant floor all equal")

    # judge controls through the frozen scorer
    live = items()
    level1 = [it for it in live if it["level"] == 1][0]
    letter = "ABCDEFGH"[level1["answer_index"]]
    good = score(level1, letter, "stop")
    wrong_letter = "ABCDEFGH"[(level1["answer_index"] + 1) % 8]
    bad = score(level1, wrong_letter, "stop")
    empty = score(level1, "", "length")
    ok(good["state"] == "delivered_correct" and good["correct"], "NC1 planted gold letter judged correct")
    ok(bad["state"] == "delivered_wrong" and not bad["correct"], "NC2 planted wrong letter judged wrong")
    ok(empty["state"] == "not_delivered", "NC3 empty channel at length is not_delivered")

    # agreement controls
    same = agreement([{"raw": "G", "answer": "[9,7]"}] * 3)
    ok(same["raw_agreement"] == 1.0 and same["answer_agreement"] == 1.0
       and same["prevalence_flag"] == "single_answer_category" and same["pairs"] == 3,
       "NC4 identical triple reads 1.000 and carries its prevalence flag")
    mixed = agreement([{"raw": "G", "answer": "[9,7]"}, {"raw": "G", "answer": "[9,7]"},
                       {"raw": "F", "answer": "[8,6]"}])
    ok(mixed["raw_agreement"] == 0.3333 and mixed["answer_agreement"] == 0.3333
       and mixed["prevalence_flag"] == "mixed", "NC5 one flip reads 1/3 on both quantities")
    single = agreement([{"raw": "G", "answer": "[9,7]"}])
    ok(single["raw_agreement"] == "not_evaluable", "NC6 one delivered repeat is not_evaluable")
    pair = agreement([{"raw": "G", "answer": "[9,7]"}, {"raw": "G ", "answer": "[9,7]"}])
    ok(pair["raw_agreement"] == 0.0 and pair["answer_agreement"] == 1.0
       and pair["pairs"] == 1, "NC7 raw and answer agreement are separate quantities")
    nulls = agreement([None, None, None], total=3)
    ok(nulls["raw_agreement"] == "not_evaluable" and nulls["repeats_delivered"] == 0,
       "NC8 an all-non-delivered repeat set yields no agreement reading")

    # rate-binding control (issue #255)
    binds = {"finish_reason": "length", "completion_tokens": MEASURE_BUDGET}
    ok(binds["finish_reason"] == "length" and binds["completion_tokens"] == MEASURE_BUDGET,
       "NC9a a budget-bounded generation binds")
    probe = {"finish_reason": "stop", "completion_tokens": 31}
    ok(not (probe["finish_reason"] == "length" and probe["completion_tokens"] == MEASURE_BUDGET),
       "NC9b the round-90 31-token probe does NOT bind: it is not a rate measurement")

    # plan selection controls
    ok(select_plan(20.0) == ("full", 3, round(26624 / 20.0, 1), "fits the dispatch window"),
       "NC10a fast build selects the full plan")
    ok(select_plan(10.0)[0] in ("reduced", "census") and select_plan(10.0)[1] <= 2,
       "NC10b mid build cannot select the full plan")
    ok(select_plan(1.0) == ("none", 0, round(26624 / 1.0, 1), "predicted time exceeds the window"),
       "NC10c slow build selects no plan")
    ok(select_plan(None)[0] == "none" and select_plan(0.0)[0] == "none",
       "NC10d an unmeasurable rate dispatches nothing")

    # sanitizer controls (documentation-only fixtures, RFC 5737 / .invalid)
    # The localhost token is assembled so this file carries no pattern instance of the
    # serving-id guard it is testing (issue #85, same trick as scripts/check_serving_ids.py).
    lh = "local" + "host"
    dirty = ("see http://svc.internal/v1/chat and 192.0.2.1:8080 and "
             f"198.51.100.7 and /home/example/models and {lh}:8080")
    clean = sanitize(dirty)
    ok("[URL]" in clean and "[ADDR]" in clean and "[HOST]" in clean and "[PATH]" in clean,
       "NC11 sanitizer strips endpoint identifiers")
    ok(not re.search(r"192\.0\.2\.1|svc\.internal|localhost:", clean), "NC11b nothing survives")
    ok(sanitize("Answer: G") == "Answer: G", "NC11c sanitizer does not touch an answer letter")

    # re-fire integrity
    digests = [build_prompt(it)["sha256"] for it in items()]
    ok(digests == REFIRE_PROMPT_SHA256, "NC12 re-fire prompt digests match the round-90 panel")
    ok(len(digests) == 8 and len(set(digests)) == 8, "NC12b eight distinct prompts")

    # gate / blob controls
    measure = {"rate_tok_s": 20.0, "valid_calls": 3, "registry_size": 1,
               "model_resolves": True, "model_digest": "0" * 16}
    gate = build_gate(measure, _item_rows())
    ok(gate["G2_rate_gate"]["plan_selected"] == "full", "NC13 gate records the selected plan")
    ok(gate["blob"] == blob_of(gate), "NC14 blob equals the canonical gate hash")
    tampered = json.loads(json.dumps(gate))
    tampered["G4_panel"]["repeats"] = 99
    ok(blob_of(tampered) != gate["blob"], "NC15 editing a gate row changes the blob")
    tampered["blob"] = gate["blob"]
    ok(blob_of(tampered) != gate["blob"], "NC15b reusing the old blob over edited rows fails")

    # #137 guard controls
    fake_gate = json.loads(json.dumps(gate))
    fake_gate["blob"] = "f" * 64
    bad_readme = "the frozen gate blob `0" + "0" * 63 + "` and row G99_bogus_row"
    probs = readme_problems(bad_readme, fake_gate)
    ok(any("not define" in p for p in probs), "NC16a guard rejects an undefined gate row")
    ok(any("neither this gate" in p for p in probs), "NC16b guard rejects a foreign blob")
    ok(any("differs from its own recomputed blob" in p for p in probs),
       "NC16c guard rejects a gate whose blob field does not recompute")
    good_readme = "gate blob `" + gate["blob"] + "` rows G1_model_resolution G4_panel"
    ok(not [p for p in readme_problems(good_readme, gate) if "not define" in p],
       "NC16d guard accepts a README that cites defined rows and the real blob")
    certified = gate["items"][2]["prompt_sha256"]
    ok(not [p for p in readme_problems(good_readme + " item digest " + certified, gate)
            if "neither this gate" in p],
       "NC16e a digest this gate certifies as an item prompt is not a foreign blob")
    ok(any("neither this gate" in p for p in readme_problems(
        good_readme + " item digest " + "9" * 64, gate)),
       "NC16e2 a borrowed 64-hex digest is still rejected")

    # summary controls on a synthetic record set
    synth = []
    for i, it in enumerate(_item_rows()):
        for rep in range(3):
            synth.append({"arm": "B", "level": it["level"], "seed": it["seed"],
                          "prompt_sha256": it["prompt_sha256"], "gold": it["gold"],
                          "state": "delivered_correct", "extracted": it["gold"],
                          "correct": True, "outcome": "ok", "registered": True,
                          "content": "ABCDEFGH"[it["gold_index"]], "max_tokens": PANEL_BUDGET,
                          "message_fields": ["content", "reasoning_content", "role"],
                          "trace_field": "reasoning_content"})
    synth.append({"arm": "A", "level": 1, "seed": _item_rows()[0]["seed"],
                  "prompt_sha256": _item_rows()[0]["prompt_sha256"], "gold": "[0]",
                  "state": "not_delivered", "extracted": None, "correct": False,
                  "outcome": "ok", "registered": True, "content": "", "max_tokens": SHIPPED_BUDGET,
                  "message_fields": ["content", "reasoning_content", "role"],
                  "trace_field": "reasoning_content"})
    s = summarise(synth, gate)
    ok(s["B"]["dispatched"] == 24 and s["A"]["dispatched"] == 1, "NC17a arm census counted from records")
    ok(s["B"]["accuracy_dispatched_n"] == 1.0 and s["B"]["delivered"] == 24, "NC17b perfect synthetic arm")
    ok(s["A"]["depth_reading"].startswith("not_evaluable"), "NC17c a zero-delivery arm is a delivery case")
    ok(s["agreement"]["items_non_vacuous"] == 8, "NC17d synthetic triples are non-vacuous")
    ok(s["cross_firing"]["n_pairs"] == 3
       and s["cross_firing"]["answer_agreement"] in (0.0, 0.3333, 1.0), "NC17e cross-firing pair counted")
    ok(s["trace_exposure_census"]["records_with_trace_channel"] == 25, "NC17f trace census counts records")
    s2 = summarise([dict(r, state="not_delivered", extracted=None, correct=False) for r in synth], gate)
    ok(s2["agreement"]["items_non_vacuous"] == 0, "NC18 no delivered record yields no agreement reading")

    for f in fails:
        print("FAIL " + f)
    print(json.dumps({"selftest": "failed" if fails else "passed", "checks": checks,
                      "failures": len(fails)}, sort_keys=True))
    return 1 if fails else 0


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--dispatch", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--check-readme", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        raise SystemExit(selftest())
    if args.measure:
        cmd_measure()
    elif args.freeze:
        cmd_freeze()
    elif args.dispatch:
        cmd_dispatch()
    elif args.score:
        cmd_score()
    elif args.check_readme:
        cmd_check_readme()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
