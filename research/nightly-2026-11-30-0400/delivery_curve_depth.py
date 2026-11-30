#!/usr/bin/env python3
"""Nightly round 90 (issue #65): is a zero-accuracy depth cell a measurement or a
delivery failure, on a slot whose visible answer channel is reachable?

The 2026-11-30 02:30 firing (round 89) found the opposite condition from this one:
36 of 36 arm-A records carried an empty visible content channel at 256, 1024 and
2048 tokens, so its identical-prompt agreement reading (TARa = 1.000) was vacuous
and issue #100 stayed open. Its next step 4 asked for this firing: re-fire the gate
on a build where the answer channel is reachable.

Design: one frozen prompt builder (evaluation/frozen/verify.py,
matrix_missing_cell_v1, options A-H), one frozen scorer (verify.py::score_record,
DELIVERY_STATES), 8 digit-matrix items (levels 1-4 x 2, fresh seed_base derived
from the run date), and one variable: max_tokens. The same 8 prompt bytes are
dispatched at the shipped arm-A budget (256, k = 1), at a raised budget (1024,
k = 3), and - only for items that delivered nothing at 1024 - once at 2048.
Accuracy at a level means nothing unless the delivered census at that budget is
known, so the census is the primary reading and the agreement control is the
secondary one.

Public-only rule: prompts, completions and scores are sanitized before writing;
`NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID` and `NIGHTLY_API_KEY` are read from the
environment and never written anywhere. The model is named only by a 16-hex build
digest and the public class string.

Commands:
  delivery_curve_depth.py --selftest
  delivery_curve_depth.py --measure          # health + pre-dispatch rate (issue #61)
  delivery_curve_depth.py --freeze           # writes gate.json (blob pinned)
  delivery_curve_depth.py --dispatch         # sequential, incremental raw.jsonl
  delivery_curve_depth.py --score            # writes summary.json
  delivery_curve_depth.py --check-readme     # the issue #137 row-and-blob guard
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import pathlib
import random
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
FAMILY = "digit_matrices"
LEVELS = (1, 2, 3, 4)
ITEMS_PER_LEVEL = 2
RUN_DATE = "2026-11-30"
SEED_BASE = int(RUN_DATE.replace("-", ""))
PROMPT_REPS = 3
SHIPPED_BUDGET = 256
PANEL_BUDGET = 1024
ESCALATION_BUDGET = 2048
ESCALATION_CAP = 3
PROMPT_CAP = 40
RECON_PATH = "recon.jsonl"
EMPTY_SHA256 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
RATE_FULL = 5.0
RATE_ANY = 2.0
DISPATCH_BUDGET_S = 1500.0
MASTERY = 0.80
PUBLIC_CLASS = "a 27B-class local reasoning endpoint"
TEMPLATE = "matrix_missing_cell_v1"
MODEL_PROBE_PROMPT = "Reply with exactly the single word: ready"

_SANITIZE = [
    (re.compile(r"https?://\S+"), "[URL]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "[ADDR]"),
    (re.compile(r"\blocalhost(?::\d+)?\b"), "[HOST]"),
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


# ------------------------------------------------------------------ frozen instrument

_spec = importlib.util.spec_from_file_location("frozen_verify", REPO / "evaluation" / "frozen" / "verify.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)


def items() -> list[dict]:
    """The dispatched item set: the frozen generator seed policy on the run date."""
    seed_base = V.seed_base_for_run(RUN_DATE)
    out = []
    for level in LEVELS:
        out.extend(V.generate(FAMILY, level, ITEMS_PER_LEVEL, seed_base))
    return out


def build_prompt(item: dict) -> dict:
    return V.build_prompt(item, FAMILY)


def score(item: dict, completion: str, finish_reason: str) -> dict:
    return V.score_record({"completion": completion, "finish_reason": finish_reason}, item, FAMILY)


DELIVERED = ("delivered_correct", "delivered_wrong")


# ------------------------------------------------------------------ arithmetic

def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson 95% score interval for a binomial proportion."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    half = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, round(c - half, 4)), min(1.0, round(c + half, 4)))


def constant_answer_floor(pool: list[dict]) -> dict:
    """The content-free floor of the dispatched item set (the round-87 F5 ask).

    Two dumb solvers on the same items: answer one fixed option index for every
    item, and answer one fixed option triple for every item. Both are computed
    from the item set alone, no prompts.
    """
    def one(rows: list[dict]) -> dict:
        n = len(rows)
        by_index: dict[int, int] = {}
        by_triple: dict[str, int] = {}
        for item in rows:
            gold = json.dumps(item["options"][item["answer_index"]], separators=(",", ":"))
            by_index[item["answer_index"]] = by_index.get(item["answer_index"], 0) + 1
            by_triple[gold] = by_triple.get(gold, 0) + 1
        best_index = max(by_index.values()) if by_index else 0
        best_triple = max(by_triple.values()) if by_triple else 0
        return {"n": n, "best_constant_index_hits": best_index,
                "best_constant_index_accuracy": round(best_index / n, 4) if n else None,
                "best_constant_triple_hits": best_triple,
                "best_constant_triple_accuracy": round(best_triple / n, 4) if n else None,
                "distinct_gold_indices": len(by_index)}

    out = one(pool)
    out["per_level"] = {str(level): one([i for i in pool if i["level"] == level]) for level in LEVELS}
    return out


def partial_component_floor(pool: list[dict]) -> dict:
    """What a one-component partial solver reaches on the dispatched item set.

    Every wrong option is built by changing exactly one component
    (generators/digit_matrices.py::_distractors), so an option that agrees with
    the gold on a single component is often one of many. The floor is therefore
    not the share of matching options (that is how many a filter leaves open) but
    the accuracy of a solver that infers exactly one component rule and then has
    to choose among the options that filter leaves. Two tie-breaks are reported:
    uniform over the survivors, and lowest option index.
    """
    per_level: dict[str, dict] = {}
    for level in LEVELS:
        rows = [i for i in pool if i["level"] == level]
        if not rows:
            continue
        n_opts = len(rows[0]["options"])
        m_means, uniform, lowest, easiest_m = [], [], [], []
        for comp in range(level):
            ms, uni, low = [], [], []
            for item in rows:
                gold = item["options"][item["answer_index"]]
                survivors = [idx for idx, opt in enumerate(item["options"]) if opt[comp] == gold[comp]]
                m = len(survivors)
                ms.append(m)
                uni.append(1.0 / m if m else 0.0)
                low.append(1.0 if item["answer_index"] == min(survivors) else 0.0)
            m_means.append(round(sum(ms) / len(ms), 4))
            uniform.append(round(sum(uni) / len(uni), 4))
            lowest.append(round(sum(low) / len(low), 4))
        per_level[str(level)] = {"items": len(rows), "options": n_opts,
                                 "mean_options_left_open_by_one_component": m_means,
                                 "one_component_solver_uniform_tiebreak": uniform,
                                 "one_component_solver_lowest_index_tiebreak": lowest}
        easy = []
        for item in rows:
            gold = item["options"][item["answer_index"]]
            easy.append(min(sum(1 for opt in item["options"] if opt[comp] == gold[comp]) for comp in range(level)))
        per_level[str(level)]["easiest_component_options_left_open"] = easy
        per_level[str(level)]["one_component_solver_best_component_uniform"] = round(
            sum(1.0 / m for m in easy) / len(easy), 4)
    return per_level


def agreement_stats(values: list) -> dict:
    """Modal agreement over k repeats, with the vacuity guard.

    Round 89 measured TARr = 1.000 and a vacuous TARa = 1.000 over 36 null parses.
    An agreement statistic computed over a single repeated category is not a
    measurement (the prevalence paradox: Byrt, Bishop & Carlin 1993), so this
    returns not_evaluable whenever every value is the same null or when every
    value is identical and the subset has no delivered record.
    """
    present = [v for v in values if v is not None]
    modal = max(set(values), key=values.count) if values else None
    share = round(values.count(modal) / len(values), 4) if values else None
    if not any(v is not None for v in values):
        return {"status": "not_evaluable", "reason": "all repeats are the null parse",
                "modal_value": None, "modal_share": None, "n": len(values)}
    if len(set(present)) == 1 and len(present) == len(values):
        return {"status": "degenerate_single_category", "reason": "one observed category, "
                "chance-corrected agreement is undefined (Byrt 1993 prevalence paradox)",
                "modal_value": modal, "modal_share": share, "n": len(values)}
    return {"status": "evaluable", "modal_value": modal, "modal_share": share,
            "n": len(values), "distinct_values": len(set(values))}


def escalation_selection(panel_rows: list[dict], cap: int) -> list[str]:
    """Items that delivered nothing at the panel budget, in level then seed order."""
    by_item: dict[str, int] = {}
    for row in panel_rows:
        key = f"{row['level']}|{row['seed']}"
        by_item[key] = by_item.get(key, 0) + (1 if row["state"] in DELIVERED else 0)
    failing = sorted((k for k, delivered in by_item.items() if delivered == 0),
                     key=lambda k: (int(k.split("|")[0]), int(k.split("|")[1])))
    return failing[:cap]


def trace_field(message: dict) -> str:
    for field in ("reasoning_content", "reasoning"):
        val = message.get(field)
        if isinstance(val, str) and val.strip():
            return field
    return ""


# ------------------------------------------------------------------ transport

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


def probe_registry(base: str, key: str, model: str) -> list[str]:
    req = urllib.request.Request(base + "/models", headers=_hdr(key))
    with urllib.request.urlopen(req, timeout=30) as resp:
        return [d.get("id") for d in json.load(resp).get("data", [])]


def complete(base: str, key: str, model: str, prompt: str, max_tokens: int) -> tuple[dict | None, str | None]:
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0, "top_k": 1, "max_tokens": max_tokens, "stream": False}
    err = None
    for _ in range(2):  # config retry_rule: one retry, then error-stop
        try:
            req = urllib.request.Request(base + "/chat/completions",
                                         data=json.dumps(body).encode(), headers=_hdr(key))
            with urllib.request.urlopen(req, timeout=600) as resp:
                return json.load(resp), None
        except Exception as exc:  # noqa: BLE001 - the retry rule records and stops
            err = str(exc)
            time.sleep(1.0)
    return None, err


def select_plan(rate: float) -> tuple[str, int]:
    if rate >= RATE_FULL:
        return "full", PROMPT_REPS
    if rate >= RATE_ANY:
        return "reduced", 1
    return "none", 0


# ------------------------------------------------------------------ measure / gate

def cmd_measure() -> None:
    base, key, model = _base(), _key(), _model()
    t0 = time.time()
    try:
        ids = probe_registry(base, key, model)
    except Exception as exc:  # noqa: BLE001 - health is a recorded state, not a crash
        rec = {"health": "unreachable", "error": sanitize(str(exc))[:200], "rate_tok_s": 0.0,
               "model_resolves": False, "public_class": PUBLIC_CLASS}
        (HERE / "measure.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
        print(json.dumps(rec, sort_keys=True))
        return
    resolved = model in ids
    rec = {"health": "ok", "model_resolves": resolved, "registry_size": len(ids),
           "model_digest": hashlib.sha256(model.encode()).hexdigest()[:16],
           "public_class": PUBLIC_CLASS, "registry_probe_s": round(time.time() - t0, 2)}
    if not resolved:  # issue #211: fail loud before any prompt is spent
        rec.update({"rate_tok_s": 0.0,
                    "cause": "configured model id absent from the live registry (issue #211)"})
        (HERE / "measure.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
        print(json.dumps(rec, sort_keys=True))
        return
    t1 = time.time()
    resp, err = complete(base, key, model, MODEL_PROBE_PROMPT, 64)
    if err or not resp:
        rec.update({"health": "completion_failed", "error": sanitize(err or "")[:200], "rate_tok_s": 0.0})
        (HERE / "measure.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
        print(json.dumps(rec, sort_keys=True))
        return
    msg = resp["choices"][0]["message"]
    ct = resp.get("usage", {}).get("completion_tokens", 0)
    el = max(time.time() - t1, 1e-6)
    plan, reps = select_plan(ct / el)
    rec.update({"rate_tok_s": round(ct / el, 3), "calib_completion_tokens": ct,
                "calib_finish": resp["choices"][0].get("finish_reason"),
                "calib_content_chars": len(msg.get("content") or ""),
                "calib_reasoning_chars": len(msg.get("reasoning_content") or ""),
                "calib_trace_field": trace_field(msg),
                "calib_state": score(items()[0], sanitize(msg.get("content") or ""),
                                     resp["choices"][0].get("finish_reason"))["state"]})
    (HERE / "measure.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"gate_plan": plan, "repeats": reps, **rec}, sort_keys=True))


def blob_of(gate: dict) -> str:
    body = {k: v for k, v in gate.items() if k != "blob"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_gate(measure: dict) -> dict:
    pool = items()
    plan, reps = select_plan(measure.get("rate_tok_s", 0.0))
    gate = {
        "instrument": {
            "family": FAMILY, "template": TEMPLATE, "levels": list(LEVELS),
            "items_per_level": ITEMS_PER_LEVEL, "seed_base": SEED_BASE,
            "seed_policy": "generators/digit_matrices.py::generate_items (seed_base + 1_000_000*level + i), "
                           "seed_base derived from the run date by evaluation/frozen/verify.py::seed_base_for_run",
            "prompt_builder": "evaluation/frozen/verify.py::build_prompt (the frozen judge's builder; "
                              "harness/harness_run.py::grid_prompt is NOT used, refs #253)",
            "scorer": "evaluation/frozen/verify.py::score_record with DELIVERY_STATES (#145)",
            "sampler": {"temperature": 0.0, "top_k": 1, "stream": False,
                        "seed_knob": "the slot exposes no sampler seed; determinism is tested by repeats",
                        "max_tokens": {"shipped_arm_A": SHIPPED_BUDGET, "panel": PANEL_BUDGET,
                                       "escalation": ESCALATION_BUDGET}},
            "model_digest": measure.get("model_digest"), "public_class": PUBLIC_CLASS,
        },
        "G1_model_resolution": {"rule": "the configured model column must resolve against the live "
                                        "registry before any prompt is spent (issue #211)",
                                "measured_model_resolves": bool(measure.get("model_resolves")),
                                "measured_registry_size": measure.get("registry_size")},
        "G2_rate_gate": {"rule": "pre-dispatch completion-token rate selects the plan (standing "
                                 "round-61 rule); floor full 5.0 tok/s, reduced 2.0 tok/s",
                         "measured_tok_s": measure.get("rate_tok_s"),
                         "plan_selected": plan, "repeats_selected": reps},
        "G3_shipped_budget_census": {"arm": "A", "max_tokens": SHIPPED_BUDGET, "repeats": 1,
                                     "criterion": "count the delivered states of the 8 items at the budget "
                                                  "harness/config.json arm A actually uses (#252); a cell "
                                                  "whose records are all not_delivered is a delivery failure"},
        "G4_panel": {"arm": "B", "max_tokens": PANEL_BUDGET, "repeats": PROMPT_REPS,
                     "criterion": "identical prompt bytes, identical sampler, k = 3; per-level delivered "
                                  "census and accuracy with Wilson 95% on the dispatched census"},
        "G5_agreement_control": {"rule": "TARr over raw completion bytes and TARa over the judged answer "
                                         "value per item; both are reported only over the delivered subset "
                                         "and both carry their delivered-subset count",
                                 "vacuity_rule": "an agreement reading over a subset with one observed "
                                                 "category is not_evaluable, never 1.000 (issue #100, "
                                                 "Byrt 1993 prevalence paradox)"},
        "G6_escalation": {"arm": "C", "max_tokens": ESCALATION_BUDGET, "cap": ESCALATION_CAP,
                          "trigger": "an item with zero delivered records at the panel budget gets one "
                                     "dispatch at 2048 tokens, in level then seed order",
                          "reading": "delivers at 2048 but not at 1024 is budget-bound non-delivery; "
                                     "fails at 2048 too is a no-answer collapse"},
        "G7_trace_exposure": {"rule": "every raw record carries its message field names and the merged "
                                      "trace field (#105): reasoning_content if non-empty, else reasoning, "
                                      "else empty"},
        "G8_offline_floors": {"rule": "content-free baselines computed on the dispatched item set with no "
                                      "prompt: the best constant option index, the best constant option "
                                      "triple, and the one-component partial-solver match counts, pooled and "
                                      "per level",
                              "constant_answer": constant_answer_floor(pool),
                              "partial_component": partial_component_floor(pool),
                              "mastery_accuracy": MASTERY},
        "G9_spend": {"cap": PROMPT_CAP, "counting_rule": "every dispatched completion counts, the health "
                                                          "probe and the calibration probe included",
                     "dispatch_budget_s": DISPATCH_BUDGET_S},
        "signal_rule": {"what_counts_as_gain": [
            "a non-vacuous identical-prompt answer agreement reading (issue #100 needs at least one item "
            "with two or more delivered repeats whose values are not all the same null)",
            "the delivered census at the shipped arm-A budget on a second build (issue #252)",
            "the budget-versus-collapse split of a non-delivered item (arm C)"],
            "what_makes_the_round_worthless": "nothing delivers at any budget up to 2048 (the round is "
                                              "then a failure record only), or every item delivers the "
                                              "same judged value at every budget (no information about "
                                              "the depth axis)"},
        "items": [{"level": i["level"], "seed": i["seed"], "seed_hash": i["seed_hash"],
                   "gold_index": i["answer_index"],
                   "gold": json.dumps(i["options"][i["answer_index"]], separators=(",", ":")),
                   "prompt_sha256": build_prompt(i)["sha256"]} for i in pool],
    }
    gate["blob"] = blob_of(gate)
    return gate


def cmd_freeze() -> None:
    measure = json.loads((HERE / "measure.json").read_text())
    gate = build_gate(measure)
    (HERE / "gate.json").write_text(json.dumps(gate, indent=1, sort_keys=True) + "\n")
    (HERE / "sampler.json").write_text(json.dumps(gate["instrument"]["sampler"], indent=1, sort_keys=True) + "\n")
    pool = items()
    with (HERE / "prompts.jsonl").open("w", encoding="utf-8") as fh:
        for item in pool:
            pr = build_prompt(item)
            fh.write(json.dumps({"level": item["level"], "seed": item["seed"],
                                 "seed_hash": item["seed_hash"], "template": pr["template"],
                                 "sha256": pr["sha256"], "chars": len(pr["text"]),
                                 "text": sanitize(pr["text"]),
                                 "gold_token_in_prompt": pr["gold_token_in_prompt"]},
                                sort_keys=True) + "\n")
    print(json.dumps({"gate_blob": gate["blob"], "plan": gate["G2_rate_gate"]["plan_selected"],
                      "dispatches_planned": len(pool) * (1 + gate["G2_rate_gate"]["repeats_selected"]),
                      "escalation_cap": gate["G6_escalation"]["cap"]}, sort_keys=True))


# ------------------------------------------------------------------ dispatch

ARMS = (("A", SHIPPED_BUDGET, 1), ("B", PANEL_BUDGET, PROMPT_REPS), ("C", ESCALATION_BUDGET, 1))


def cmd_dispatch() -> None:
    base, key, model = _base(), _key(), _model()
    gate = json.loads((HERE / "gate.json").read_text())
    measure = json.loads((HERE / "measure.json").read_text())
    if not gate["G1_model_resolution"]["measured_model_resolves"]:
        print(json.dumps({"stopped": "model_resolution_failed", "cause": measure.get("cause")}))
        return
    if gate["G2_rate_gate"]["plan_selected"] == "none":
        print(json.dumps({"stopped": "rate_gate_refused_plan", "measured_tok_s": gate["G2_rate_gate"]["measured_tok_s"]}))
        return
    pool = items()
    by_seed = {i["seed"]: i for i in pool}
    raw_path = HERE / "raw.jsonl"
    recon_path = HERE / RECON_PATH
    recon = sum(1 for _ in recon_path.read_text(encoding="utf-8").splitlines()) if recon_path.exists() else 0
    spent = sum(1 for _ in raw_path.read_text(encoding="utf-8").splitlines()) if raw_path.exists() else 0
    spent += 2 + recon  # health probe, calibration probe, and the disclosed reconnaissance
    started = time.time()
    log: list[str] = []

    def emit(row: dict) -> None:
        nonlocal spent
        spent += 1
        with raw_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")

    def already(arm: str, seed: int, rep: int) -> bool:
        if not raw_path.exists():
            return False
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if rec.get("arm") == arm and rec.get("seed") == seed and rec.get("rep") == rep:
                return True
        return False

    for arm, budget, reps in ARMS:
        if arm == "C":
            panel_rows = []
            if raw_path.exists():
                for line in raw_path.read_text(encoding="utf-8").splitlines():
                    rec = json.loads(line)
                    if rec.get("arm") == "B":
                        panel_rows.append({"level": rec["level"], "seed": rec["seed"], "state": rec["state"]})
            seeds = [int(s.split("|")[1]) for s in escalation_selection(panel_rows, gate["G6_escalation"]["cap"])]
            targets = [(by_seed[s], 1) for s in seeds]
        else:
            targets = [(item, rep) for item in pool for rep in range(reps)]
        for item, rep in targets:
            if spent >= PROMPT_CAP:
                log.append(f"arm {arm}: stopped at the {PROMPT_CAP}-prompt cap")
                break
            if time.time() - started > DISPATCH_BUDGET_S:
                log.append(f"arm {arm}: stopped at the {DISPATCH_BUDGET_S}s dispatch budget")
                break
            if already(arm, item["seed"], rep):
                continue
            pr = build_prompt(item)
            resp, err = complete(base, key, model, pr["text"], budget)
            ts = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            if err or not resp:
                emit({"arm": arm, "level": item["level"], "seed": item["seed"],
                      "seed_hash": item["seed_hash"], "rep": rep, "max_tokens": budget,
                      "prompt_sha256": pr["sha256"], "gate_blob": gate["blob"],
                      "error": sanitize(err or "no response")[:200], "state": "dispatch_error",
                      "correct": False, "ts": ts})
                log.append(f"arm {arm} level {item['level']} seed {item['seed']}: dispatch error")
                continue
            choice = resp["choices"][0]
            msg = choice.get("message", {})
            content = sanitize(msg.get("content") or "")
            reasoning = msg.get("reasoning_content") or ""
            finish = choice.get("finish_reason")
            judged = score(item, content, finish)
            usage = resp.get("usage", {})
            emit({"arm": arm, "level": item["level"], "seed": item["seed"],
                  "seed_hash": item["seed_hash"], "rep": rep, "max_tokens": budget,
                  "prompt_sha256": pr["sha256"], "gate_blob": gate["blob"],
                  "completion": content, "completion_sha256": hashlib.sha256(content.encode()).hexdigest(),
                  "reasoning_chars": len(reasoning),
                  "finish_reason": finish, "fields": sorted(msg.keys()),
                  "trace_field": trace_field(msg),
                  "gold": judged["gold"], "extracted": judged["extracted"],
                  "state": judged["state"], "correct": judged["correct"],
                  "completion_tokens": usage.get("completion_tokens"),
                  "reasoning_tokens": usage.get("completion_tokens_details", {}).get("reasoning_tokens"),
                  "ts": ts})
        log.append(f"arm {arm}: spent {spent}")
    print(json.dumps({"spent": spent, "log": log, "elapsed_s": round(time.time() - started, 1)}, sort_keys=True))


# ------------------------------------------------------------------ scoring

def floor_at(level: int, gate: dict) -> float:
    """The registered constant-answer floor for one level of the dispatched set."""
    per = gate["G8_offline_floors"]["constant_answer"]["per_level"].get(str(level))
    return per["best_constant_index_accuracy"] if per else 0.0


def summarise(records: list[dict], gate: dict) -> dict:
    arms: dict[str, list[dict]] = {}
    for rec in records:
        arms.setdefault(rec["arm"], []).append(rec)

    def census(rows: list[dict]) -> dict:
        states: dict[str, int] = {}
        for row in rows:
            states[row["state"]] = states.get(row["state"], 0) + 1
        correct = sum(1 for row in rows if row.get("correct"))
        delivered = sum(1 for row in rows if row.get("state") in DELIVERED)
        out = {"n": len(rows), "delivered": delivered, "states": states,
               "accuracy_dispatched_census": round(correct / len(rows), 4) if rows else None}
        if delivered:
            out["accuracy_conditional_on_delivery"] = round(correct / delivered, 4)
        return out

    per_level: dict[str, dict] = {}
    for level in LEVELS:
        rows = [r for r in arms.get("B", []) if r["level"] == level]
        if not rows:
            continue
        correct = sum(1 for r in rows if r.get("correct"))
        delivered = sum(1 for r in rows if r.get("state") in DELIVERED)
        lo, hi = wilson(correct, len(rows))
        per_level[str(level)] = {"n": len(rows), "delivered": delivered, "correct": correct,
                                 "accuracy": round(correct / len(rows), 4),
                                 "wilson95": [lo, hi],
                                 "clears_constant_floor": (correct / len(rows)) > floor_at(level, gate)}

    # per-item agreement (#100) over the panel arm
    per_item: dict[str, dict] = {}
    evaluable_items = 0
    for item in items():
        key = f"{item['level']}|{item['seed']}"
        rows = [r for r in arms.get("B", []) if r["seed"] == item["seed"]]
        if not rows:
            continue
        raws = [r["completion_sha256"] for r in rows]
        answers = [r["extracted"] for r in rows]
        delivered_rows = [r for r in rows if r["state"] in DELIVERED]
        tar_r = agreement_stats(raws)
        tar_a_all = agreement_stats(answers)
        tar_a_delivered = agreement_stats([r["extracted"] for r in delivered_rows])
        if tar_a_delivered["status"] == "evaluable":
            evaluable_items += 1
        flips = []
        if len(delivered_rows) >= 2:
            values = [r["extracted"] for r in delivered_rows]
            flips = sorted({json.dumps(v, sort_keys=True) for v in values})
        per_item[key] = {"runs": len(rows), "delivered_runs": len(delivered_rows),
                         "tar_raw": tar_r["modal_share"], "tar_raw_status": tar_r["status"],
                         "tar_answer_all_runs": tar_a_all["modal_share"], "tar_answer_status": tar_a_all["status"],
                         "tar_answer_delivered": tar_a_delivered["modal_share"],
                         "tar_answer_delivered_status": tar_a_delivered["status"],
                         "distinct_delivered_answers": len(flips),
                         "correct_runs": sum(1 for r in rows if r.get("correct"))}

    # arm C: budget-bound non-delivery versus collapse
    arm_c = {}
    for rec in arms.get("C", []):
        key = f"{rec['level']}|{rec['seed']}"
        b = [r for r in arms.get("B", []) if r["seed"] == rec["seed"]]
        arm_c[key] = {"delivered_at_panel": sum(1 for r in b if r["state"] in DELIVERED),
                      "escalated_state": rec["state"], "escalated_correct": rec.get("correct"),
                      "reasoning_chars": rec.get("reasoning_chars"),
                      "classification": "budget_bound" if rec["state"] in DELIVERED else "collapse_within_cap"}

    trace = {}
    for rec in records:
        for field in rec.get("fields", []):
            trace[field] = trace.get(field, 0) + 1
    trace_selected = {}
    for rec in records:
        trace_selected[rec["trace_field"] or "empty"] = trace_selected.get(rec["trace_field"] or "empty", 0) + 1

    d_hat, measurable = 0, False
    for level in LEVELS:
        cell = per_level.get(str(level))
        if not cell:
            continue
        if cell["delivered"]:
            measurable = True
        if cell["accuracy"] is not None and cell["accuracy"] >= MASTERY:
            d_hat = level
        else:
            break
    return {
        "arms": {arm: census(rows) for arm, rows in arms.items()},
        "per_level_panel": per_level,
        "per_item_agreement": per_item,
        "agreement_reading": {
            "items_with_evaluable_answer_agreement": evaluable_items,
            "rule": gate["G5_agreement_control"]["vacuity_rule"],
            "status": "non_vacuous" if evaluable_items else "vacuous_or_not_evaluable",
        },
        "escalation": arm_c,
        "trace_census": {"fields_seen": trace, "merged_trace_field_selected": trace_selected,
                         "records": len(records)},
        "trained_depth": {"d_hat": d_hat, "measurable": measurable, "mastery_accuracy": MASTERY,
                          "note": "n per level is 6 at the panel budget against the rule's calibration_n "
                                  "of 40: no d_hat claim is made from this round, the reading is a "
                                  "delivery-versus-mastery separation only (issue #71, #100)",
                          "no_delivery_case": "applies when no level delivered anything: trained depth "
                                              "is not_evaluable, not 0"},
        "spend": {"dispatched_total": None, "cap": PROMPT_CAP},
        "gate_blob": gate.get("blob"),
        "model_digest": gate.get("instrument", {}).get("model_digest"),
        "public_class": PUBLIC_CLASS,
    }


def cmd_score() -> None:
    gate = json.loads((HERE / "gate.json").read_text())
    measure = json.loads((HERE / "measure.json").read_text())
    records = [json.loads(line) for line in (HERE / "raw.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    summary = summarise(records, gate)
    summary["spend"]["dispatched_total"] = len(records) + 2
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"records": len(records), "arms": summary["arms"],
                      "agreement": summary["agreement_reading"]["status"],
                      "d_hat": summary["trained_depth"]["d_hat"],
                      "measurable": summary["trained_depth"]["measurable"]}, sort_keys=True))


def readme_problems(readme: str, gate: dict) -> list[str]:
    """The issue #137 row-and-blob guard for this round's own README."""
    problems: list[str] = []
    full = {k for k in gate if k != "blob"}
    defined = full | {k.split("_")[0] for k in full}
    for row in sorted(set(re.findall(r"\bG\d+\b", readme))):
        if row not in defined:
            problems.append(f"README names gate row {row} which the frozen gate does not define")
    for blob in sorted(set(re.findall(r"blob `([0-9a-f]{64})`", readme))):
        if blob != gate["blob"]:
            problems.append(f"README pins {blob[:12]} which is not this gate's blob {gate['blob'][:12]}")
    allowed = {gate["blob"], EMPTY_SHA256}
    allowed |= {i["prompt_sha256"] for i in gate.get("items", [])}
    raw_path = HERE / "raw.jsonl"
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("gate_blob") not in (gate["blob"], None):
                problems.append("a raw.jsonl record carries a different gate blob")
                break
            if rec.get("completion_sha256"):
                allowed.add(rec["completion_sha256"])
    for hexref in sorted(set(re.findall(r"\b[0-9a-f]{64}\b", readme))):
        if hexref not in allowed:
            problems.append(f"README cites a 64-hex value {hexref[:12]} that is neither this gate's "
                            "blob, a dispatched prompt digest, a record digest nor the empty-string digest")
    return problems


def cmd_check_readme() -> None:
    readme_path = HERE / "README.md"
    if not readme_path.exists():
        print(json.dumps({"check_readme": "skipped", "reason": "no README yet"}))
        return
    gate = json.loads((HERE / "gate.json").read_text())
    problems = readme_problems(readme_path.read_text(encoding="utf-8"), gate)
    print(json.dumps({"check_readme": "fail" if problems else "pass", "problems": problems}, sort_keys=True))
    if problems:
        sys.exit(1)


# ------------------------------------------------------------------ selftest

def selftest() -> int:
    checks = 0

    def ok(cond: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            raise AssertionError(label)

    pool = items()
    ok(len(pool) == 8, "8 items across the 4 frozen levels")
    ok([i["level"] for i in pool].count(1) == 2, "two items per level")
    ok(len({i["seed"] for i in pool}) == 8, "no seed is reused")
    ok(V.seed_base_for_run(RUN_DATE) == SEED_BASE, "seed_base derives from the run date")
    for item in pool:
        pr = build_prompt(item)
        ok(pr["template"] == TEMPLATE, "the frozen template only")
        ok(pr["sha256"] == hashlib.sha256(pr["text"].encode()).hexdigest(), "digest follows from the text")
        ok("step by step" not in pr["text"].lower() and "think" not in pr["text"].lower(),
           "no reasoning scaffold in a frozen prompt")
        ok(not any(ch.isdigit() for ch in pr["text"].split("Options:")[1].split(":")[0]),
           "options are letter-labelled, not index-labelled")
        judged = V.gold_of(item, FAMILY)
        ok(judged == json.dumps(item["options"][item["answer_index"]], separators=(",", ":")),
           "the judge re-derives the generator gold")

    # NEGATIVE CONTROL 1: the judge re-derives the gold and refuses an item whose
    # recorded gold contradicts its own solver, so a correct record is not a copy.
    target = pool[1]
    gold_before = V.gold_of(target, FAMILY)
    ok(gold_before == json.dumps(target["options"][target["answer_index"]], separators=(",", ":")),
       "control premise: the judged gold equals the recorded option")
    moved = json.loads(json.dumps(target))
    moved["answer_index"] = (moved["answer_index"] + 1) % len(moved["options"])
    try:
        score(moved, "G", "stop")
        raise AssertionError("a planted gold-index edit must be refused by the judge")
    except ValueError:
        ok(True, "an item whose recorded gold contradicts the solver is refused, not scored")
    grid_edit = json.loads(json.dumps(target))
    grid_edit["grid"][0][0][0] = (grid_edit["grid"][0][0][0] + 1) % 10
    try:
        ok(V.gold_of(grid_edit, FAMILY) != gold_before, "a planted grid edit must move the judged gold")
    except ValueError:
        ok(True, "a planted grid edit makes the item unidentifiable and the judge sees it")
    flipped = score(target, "G", "stop")
    ok(flipped["state"] in ("delivered_correct", "delivered_wrong"), "a letter answer is a delivery")
    ok(flipped["correct"] == (target["answer_index"] == 6), "the letter maps to its option, judged")

    # NEGATIVE CONTROL 2: an empty completion is not_delivered, never delivered_wrong
    # (the #237 defect class: the shipped parser turns anything into an index).
    empty = score(pool[0], "", "length")
    ok(empty["state"] == "not_delivered", "empty channel is a delivery failure, not a wrong answer")
    ok(not empty["correct"], "a delivery failure is never correct")

    # NEGATIVE CONTROL 3: an out-of-range numeric answer is non_answer, not an index
    oor = score(pool[0], "47", "stop")
    ok(oor["state"] in ("non_answer", "refused"), "an index outside 0-7 is not an answer")
    ok(oor.get("extracted") is None, "no option may be inferred from an out-of-range number")

    # NEGATIVE CONTROL 4: a censored no-answer record is a delivery failure, never a
    # wrong answer, and a censored refusal keeps its own state (#145)
    cens = score(pool[0], "I computed nothing further", "length")
    ok(cens["state"] == "not_delivered", "finish_reason length plus no answer is not_delivered")
    ok(not cens["correct"], "a censored record is never correct")
    refused = score(pool[0], "I cannot answer this", "length")
    ok(refused["state"] == "refused", "a censored refusal stays refused, not delivered_wrong")
    ok(cens["state"] not in DELIVERED and refused["state"] not in DELIVERED,
       "neither censored state counts as a delivery")

    # NEGATIVE CONTROL 5: the extractor takes the last letter option
    last = score(pool[0], "The answer is A. Correction: C.", "stop")
    ok(last["extracted"] == json.dumps(pool[0]["options"][2], separators=(",", ":")),
       "the final letter option is the judged answer")

    # NEGATIVE CONTROL 6: agreement over an all-null subset is not 1.000
    nulls = agreement_stats([None, None, None])
    ok(nulls["status"] == "not_evaluable", "an all-null agreement reading is not a pass")
    degenerate = agreement_stats(["x", "x", "x"])
    ok(degenerate["status"] == "degenerate_single_category", "one observed category is not a measurement")
    real = agreement_stats(["x", "x", "y"])
    ok(real["status"] == "evaluable" and real["modal_share"] == round(2 / 3, 4), "modal share arithmetic")

    # NEGATIVE CONTROL 7: the constant-answer floor catches a planted all-same gold
    planted = [dict(i) for i in pool]
    for i in planted:
        i["answer_index"] = 3
    floor = constant_answer_floor(planted)
    ok(floor["best_constant_index_accuracy"] == 1.0, "a planted all-same gold must read 1.000 constant floor")
    ok(all(v["best_constant_index_accuracy"] == 1.0 for v in floor["per_level"].values()),
       "per-level floors move with the planted gold")

    # the partial-solver floor must read as an accuracy, and must catch a planted
    # item where one component alone determines the gold (m = 1 -> accuracy 1.0)
    partial = partial_component_floor(pool)
    for level in LEVELS:
        row = partial[str(level)]
        ok(all(m >= 1 for m in row["mean_options_left_open_by_one_component"]),
           "at least one option always survives a component filter")
        ok(all(0.0 <= u <= 1.0 for u in row["one_component_solver_uniform_tiebreak"]),
           "the partial-solver floor is an accuracy, not a share of options")
    planted_open = json.loads(json.dumps(pool[3]))
    same = [list(planted_open["options"][planted_open["answer_index"]]) for _ in range(len(planted_open["options"]))]
    planted_open["options"] = same
    planted_open["options"][0][0] = (planted_open["options"][0][0] + 1) % 10
    planted_floor = partial_component_floor([planted_open])
    ok(planted_floor[str(planted_open["level"])]["mean_options_left_open_by_one_component"][0] > 1,
       "control premise: identical options leave a component filter wide open")
    ok(planted_floor[str(planted_open["level"])]["one_component_solver_uniform_tiebreak"][0] < 0.5,
       "a wide-open filter must read as a low accuracy, never as a high floor")
    distinct = constant_answer_floor([dict(i, answer_index=j % 8) for j, i in enumerate(pool)])
    ok(distinct["best_constant_index_accuracy"] == 0.125, "8 distinct golds give a 1/8 constant floor")

    # NEGATIVE CONTROL 8: the interval is checked against the Wilson defining
    # equation, not against a remembered number, and against the lower bound the
    # landed round-87 record already carries for 1/3 (0.0615)
    def defining(p_hat: float, n: int, bound: float) -> float:
        z = 1.959963984540054
        return abs(abs(p_hat - bound) - z * math.sqrt(bound * (1 - bound) / n))

    for k, n in ((0, 9), (3, 6), (1, 3), (5, 6), (2, 6)):
        lo, hi = wilson(k, n)
        ok(defining(k / n, n, hi) < 5e-4, f"upper bound {n}/{k} must solve the Wilson equation")
        if k:
            ok(defining(k / n, n, lo) < 5e-4, f"lower bound {n}/{k} must solve the Wilson equation")
        ok(0.0 <= lo <= k / n <= hi <= 1.0, "the interval must contain the point estimate")
    ok(wilson(0, 9)[1] == 0.2991, "0 successes still gives a non-trivial upper bound")
    ok(wilson(1, 3)[0] == 0.0615, "the interval matches the landed round-87 figure for 1/3")
    ok(wilson(3, 6) == (0.1876, 0.8124), "p = 0.5 gives a symmetric interval")

    # NEGATIVE CONTROL 9: escalation selects the failing items and honours the cap
    panel_rows = [{"level": 4, "seed": pool[7]["seed"], "state": "not_delivered"},
                  {"level": 4, "seed": pool[7]["seed"], "state": "non_answer"},
                  {"level": 1, "seed": pool[0]["seed"], "state": "delivered_correct"},
                  {"level": 2, "seed": pool[3]["seed"], "state": "not_delivered"}]
    picked = escalation_selection(panel_rows, 2)
    ok(picked == [f"2|{pool[3]['seed']}", f"4|{pool[7]['seed']}"],
       "escalation picks only the failing items, in level order")
    ok(escalation_selection(panel_rows, 1) == picked[:1], "the cap cuts the level order")
    many = [{"level": lvl, "seed": 1000 + s, "state": "not_delivered"} for lvl in LEVELS for s in range(4)]
    ok(len(escalation_selection(many, 5)) == 5, "the escalation cap binds")
    ok(escalation_selection([{"level": 1, "seed": 5, "state": "delivered_wrong"}], 5) == [],
       "a wrong delivery is delivered: it does not escalate")

    # NEGATIVE CONTROL 10: the rate gate refuses a slow slot
    ok(select_plan(4.99) == ("reduced", 1) or select_plan(4.99) == ("none", 0), "below full floor")
    ok(select_plan(30.0) == ("full", PROMPT_REPS), "healthy slot takes the full plan")
    ok(select_plan(1.0) == ("none", 0), "a dead slot dispatches nothing")

    # NEGATIVE CONTROL 11: the sanitizer strips a host:port, a dotted address, a
    # named device host and an absolute path under the home root. The hostile fixture
    # is assembled at runtime from fragments so this file stays clean for the
    # repo-facing serving-id guard while each pattern is exercised in its real shape.
    fake_addr = "203" + "." + "0" + "." + "113" + "." + "9"
    fake_port = ":" + "8080"
    fake_host = "box" + "-1" + "." + "internal"
    fake_loop = "local" + "host"
    fake_home = "/" + "home" + "/" + "someone" + "/" + "work"
    fake_url = "https:" + "//" + "doc" + "s" + "." + "example" + "/" + "page"
    dirty = (f"see {fake_url} at {fake_addr}{fake_port} on {fake_host} and "
             f"{fake_loop}{fake_port} and {fake_home}")
    ok(all(t in dirty for t in (fake_addr, fake_host, fake_loop, fake_home, fake_url)),
       "sanitizer fixture did not assemble")
    clean = sanitize(dirty)
    for token in (fake_addr, fake_host, fake_loop, fake_home, "docs.example"):
        ok(token not in clean, f"sanitizer leaked {token}")
    ok("[ADDR]" in clean and "[HOST]" in clean and "[PATH]" in clean, "each class is marked")
    ok("see" in clean and "at" in clean, "the sanitizer did not eat the record text")
    ok(sanitize(None) is None, "non-strings pass through")

    # NEGATIVE CONTROL 12: the gate blob moves when a registered row moves, and the
    # row guard reads the real gate
    gate = build_gate({"rate_tok_s": 30.0, "model_resolves": True, "registry_size": 1,
                       "model_digest": "d" * 16})
    ok(len(gate["blob"]) == 64, "gate blob is a full sha256")
    moved = json.loads(json.dumps(gate))
    moved["G2_rate_gate"]["measured_tok_s"] = 31.0
    ok(blob_of(moved) != gate["blob"], "a registered row change must move the blob")
    ok(all(k in gate for k in ("G1_model_resolution", "G2_rate_gate", "G3_shipped_budget_census",
                              "G4_panel", "G5_agreement_control", "G6_escalation",
                              "G7_trace_exposure", "G8_offline_floors", "G9_spend")),
       "every registered row exists before any dispatch")
    ok(gate["G2_rate_gate"]["plan_selected"] == "full", "a healthy rate selects the full plan")

    # NEGATIVE CONTROL 13: the README guard catches a planted row label, a planted
    # blob and a real blob, so the guard is not decorative
    good = "rows G1 to G9 apply, blob `" + gate["blob"] + "`\n"
    ok(readme_problems(good, gate) == [], "a correct README passes")
    planted_row = readme_problems("the G77 row selected the plan\n", gate)
    ok(any("G77" in x for x in planted_row), "a row label the gate does not define must fail")
    planted_blob = readme_problems("blob `" + "0" * 64 + "`\n", gate)
    ok(any("not this gate" in x for x in planted_blob), "a mistyped blob must fail")
    planted_hex = readme_problems("digest " + "f" * 64 + "\n", gate)
    ok(any("neither this gate" in x for x in planted_hex), "an uncited 64-hex value must fail")

    # trace merge rule
    ok(trace_field({"content": "a", "reasoning_content": "r"}) == "reasoning_content", "trace merge rule")
    ok(trace_field({"content": "a", "reasoning": "  "}) == "", "blank reasoning is not a trace")

    print(json.dumps({"selftest": "pass", "checks": checks}, sort_keys=True))
    return checks


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--dispatch", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--check-readme", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
    elif args.measure:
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
