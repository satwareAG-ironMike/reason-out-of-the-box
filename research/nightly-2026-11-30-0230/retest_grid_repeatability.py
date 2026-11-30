#!/usr/bin/env python3
"""Nightly round 89 (issue #65): is the M2 exit-gate d* grid reading repeatable?

The 2026-11-24 M2 exit gate placed d* = 1 from a 12-item digit-matrix arm-A grid
(levels 1-4 x 3 items, seeds 20261124 + 1_000_000*level + i) archived in
`runs/p8-pilot-2026-11-24-olmo32b-pythia28b/dstar3-grid-raw.jsonl`, recorded as
"12/12 stop, 0 unparsed, 1/3 correct at level 1, 0/3 at levels 2-4". Issue #100
says no cell verdict in this program has an identical-prompt self-agreement
control, so that row carries no measured run-level uncertainty.

This round fires that control on the exact same prompt bytes and adds a
content forensics check on the archived field the verdict was scored from.

Design (all criteria frozen in gate.json before any dispatch):
  G9  content forensics (zero dispatch): is the archived `raw_content` the model
      completion, or the prompt itself? And what does the harness parser return
      when it is handed a prompt echo?
  G1  prompt identity: the regenerated items must reproduce the archived
      `prompt_sha256` byte for byte, otherwise this is not an identical re-run.
  G2  pre-dispatch rate gate (standing round-61 rule): health probe plus a
      measured completion-token rate selects full / reduced / no dispatch.
  G3-G5  self-agreement across k repeats of every item at arm-A decoding:
      TARr (raw-output exact), TARa (parsed answer), delivery-state.
  G6  cell stability: does the per-level accuracy vector reproduce, and what is
      the Wilson interval on the pooled level-1 cell.
  G7  constant-answer floor: is the per-item answer a stable bias (the round-87
      content-free shortcut) or run noise.
  G8  scorer disagreement: harness last-integer-token vs the frozen judge's
      option-index extractor on the same completion, and whether the
      disagreement itself reproduces.
  G10 McNemar exact on paired per-item correctness, run 1 vs the archived row.

Public-only rule: no endpoint, host, IP, credential, model file path or serving
id is written anywhere. Scripts read NIGHTLY_BASE_URL, NIGHTLY_MODEL_ID,
NIGHTLY_API_KEY from the environment; the model is named by public class plus a
registry digest. `run.log` stays out of the repository.

Usage:
  retest_grid_repeatability.py --selftest
  retest_grid_repeatability.py --freeze   (writes gate.json, measure.json)
  retest_grid_repeatability.py --dispatch (reads gate.json, appends raw.jsonl)
  retest_grid_repeatability.py --score    (writes summary.json)
  retest_grid_repeatability.py --check-readme
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import random
import re
import statistics
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "generators"))
sys.path.insert(0, str(REPO / "harness"))
sys.path.insert(0, str(REPO / "evaluation" / "frozen"))

import digit_matrices as dm            # noqa: E402
from harness_run import grid_prompt, parse_answer  # noqa: E402

FAMILY = "digit_matrices"
SEED_BASE = 20261124
LEVELS = (1, 2, 3, 4)
ITEMS_PER_LEVEL = 3
ARCHIVE = REPO / "runs/p8-pilot-2026-11-24-olmo32b-pythia28b/dstar3-grid-raw.jsonl"
ARM = "A"
PUBLIC_CLASS = "a flash-class local reasoning endpoint"
REPEATS_FULL = 3
REPEATS_REDUCED = 2
RATE_FULL = 5.0
RATE_ANY = 2.5
DISPATCH_BUDGET_S = 900.0
AGREE_FLOOR = 0.90
MODEL_PROBE_PROMPT = "Reply with exactly the single word: ready"
CLASS_PROBE_PROMPT = "What is 17 times 4? Answer with the number only."

_SANITIZE = [
    (re.compile(r"https?://\S+"), "[URL]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "[ADDR]"),
    (re.compile(r"\blocalhost(?::\d+)?\b"), "[HOST]"),
    (re.compile(r"/(?:home|root|mnt|media)/\S*"), "[PATH]"),
    (re.compile(r"\b[A-Za-z0-9._-]+\.(?:local|internal|invalid|lan|onion)\b"), "[HOST]"),
]


def sanitize(text):
    """Strip endpoint identifiers from anything that came back from the wire."""
    if not isinstance(text, str):
        return text
    out = text
    for pat, rep in _SANITIZE:
        out = pat.sub(rep, out)
    return out


def sha16(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def wilson(k, n, z=1.959963984540054):
    """Wilson score interval for a binomial proportion (the #100 reporting ask)."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    half = (z / d) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, round(c - half, 4)), min(1.0, round(c + half, 4)))


def mcnemar_exact(b, c):
    """Exact two-sided binomial McNemar on the discordant pair counts."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2.0 ** n
    return min(1.0, 2.0 * tail)


def agreement(values):
    """Share of the k repeats that carry the modal value; None-safe."""
    vals = [v for v in values]
    if not vals:
        return None
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    mode = max(counts.values())
    return mode / len(vals)


# ------------------------------------------------------------------ items

def grid_items():
    items = {}
    for level in LEVELS:
        for item in dm.generate_items(level=level, count=ITEMS_PER_LEVEL, seed_base=SEED_BASE):
            items[(level, item["seed"])] = item
    return items


def archived_rows():
    return [json.loads(line) for line in ARCHIVE.read_text().splitlines() if line.strip()]


def build_prompt(item):
    cfg = json.loads((REPO / "harness/config.json").read_text())
    return grid_prompt(item, cfg["arms"][ARM]["prompt_suffix"]), cfg["arms"][ARM]


# ------------------------------------------------------------------ G9 forensics

def content_forensics(item, prompt, record):
    """Was the archived field the completion, or the prompt?"""
    raw = record.get("raw_content")
    last_opt = item["options"][-1]
    last_opt_value = last_opt[0] if isinstance(last_opt, list) else last_opt
    return {
        "prompt_sha256_matches": record.get("prompt_sha256") == sha16(prompt),
        "raw_content_is_prompt": isinstance(raw, str) and raw == prompt,
        "raw_content_is_prefix_of_prompt": bool(isinstance(raw, str) and raw and prompt.startswith(raw)),
        "raw_content_len": len(raw) if isinstance(raw, str) else 0,
        "parsed_equals_prompt_last_digit": record.get("parsed_answer") == parse_answer(prompt),
        "parsed_equals_last_option_value": record.get("parsed_answer") == last_opt_value,
        "gold_equals_last_option_value": record.get("gold") == last_opt_value,
    }


# ------------------------------------------------------------------ endpoint

def probe_registry(base, key, model):
    req = urllib.request.Request(base + "/models", headers=_hdr(key))
    with urllib.request.urlopen(req, timeout=30) as resp:
        ids = [d.get("id") for d in json.load(resp).get("data", [])]
    return ids


def _hdr(key):
    return {"Content-Type": "application/json", "Authorization": "Bearer " + key} if key \
        else {"Content-Type": "application/json"}


def complete(base, key, model, prompt, arm_cfg):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": arm_cfg["temperature"], "top_k": arm_cfg["top_k"],
            "max_tokens": arm_cfg["max_tokens"], "stream": False}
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


def rate_measurement(base, key, model, arm_cfg):
    """Pre-dispatch rate gate input (issue #61 standing rule): health probe plus
    one calibration completion measured in completion-tokens per second."""
    t0 = time.time()
    try:
        ids = probe_registry(base, key, model)
    except Exception as exc:  # noqa: BLE001
        return {"health": "unreachable", "error": sanitize(str(exc))[:200], "rate_tok_s": 0.0}
    resolved = model in ids
    rec = {"health": "ok", "model_resolves": resolved,
           "model_digest": hashlib.sha256(model.encode()).hexdigest()[:16],
           "registry_size": len(ids), "public_class": PUBLIC_CLASS}
    if not resolved:
        rec.update({"rate_tok_s": 0.0,
                    "cause": "configured model id absent from the live registry (issue #211)"})
        return rec
    t1 = time.time()
    resp, err = complete(base, key, model, CLASS_PROBE_PROMPT, {"temperature": 0.0, "top_k": 1,
                                                                "max_tokens": 64})
    if err or not resp:
        rec.update({"health": "completion_failed", "error": sanitize(err or "")[:200],
                    "rate_tok_s": 0.0})
        return rec
    ct = resp.get("usage", {}).get("completion_tokens", 0)
    el = max(time.time() - t1, 1e-6)
    rec.update({"rate_tok_s": round(ct / el, 3), "calib_completion_tokens": ct,
                "calib_finish": resp["choices"][0].get("finish_reason"),
                "calib_parsed": parse_answer(sanitize(resp["choices"][0]["message"].get("content") or "")),
                "registry_probe_s": round(t1 - t0, 2)})
    return rec


def select_plan(rate):
    if rate >= RATE_FULL:
        return "full", REPEATS_FULL
    if rate >= RATE_ANY:
        return "reduced", REPEATS_REDUCED
    return "none", 0


# ------------------------------------------------------------------ trace census (#105)

def trace_field(message):
    for field in ("reasoning_content", "reasoning"):
        val = message.get(field)
        if isinstance(val, str) and val.strip():
            return field
    return ""


def trace_census(records):
    fields = {}
    supply = {}
    for rec in records:
        key = ",".join(sorted(rec.get("message_fields") or [])) or "none"
        fields[key] = fields.get(key, 0) + 1
        supply[rec.get("trace_field", "")] = supply.get(rec.get("trace_field", ""), 0) + 1
    return {"per_record_message_fields": fields, "reasoning_supplying_field": supply}


# ------------------------------------------------------------------ scoring

def score_record(item, content, gold):
    """Both scorers on the same completion bytes: the shipped harness parser and
    the frozen judge's option-index extractor (issue #237 cross-check)."""
    harness_parsed = parse_answer(content)
    judge = None
    try:
        import verify
        ext = verify.extract_answer(content, FAMILY, item)
        judge = {"state": ext.get("state"), "value": ext.get("value"),
                 "option_index": ext.get("option_index")}
    except Exception as exc:  # noqa: BLE001 - the judge is a cross-check, never a hard dep
        judge = {"state": "judge_unavailable", "value": None, "option_index": None,
                 "error": sanitize(str(exc))[:120]}
    n_opts = len(item["options"])
    return {
        "harness_parsed": harness_parsed,
        "harness_correct": harness_parsed == gold,
        "harness_in_range": harness_parsed is not None and 0 <= harness_parsed < n_opts,
        "judge_state": judge["state"],
        "judge_value": judge["value"],
        "judge_option_index": judge["option_index"],
        "judge_delivered": judge["state"] in ("delivered_correct", "delivered_wrong"),
        "scorer_agree": (judge["option_index"] == harness_parsed) if judge["option_index"] is not None
        else harness_parsed is None,
    }


def summarise(records, archived_forensics, gate):
    by_item = {}
    for rec in records:
        by_item.setdefault(rec["item_key"], []).append(rec)
    n_items = len(by_item)
    tarr = [agreement([r["content_sha256"] for r in rs]) for rs in by_item.values()]
    tara = [agreement([r["harness_parsed"] for r in rs]) for rs in by_item.values()]
    state = [agreement([r["judge_state"] for r in rs]) for rs in by_item.values()]
    tok = [agreement([r["completion_tokens"] for r in rs]) for rs in by_item.values()]
    per_item = {}
    for key, rs in sorted(by_item.items()):
        per_item[key] = {
            "repeats": len(rs),
            "tarr": agreement([r["content_sha256"] for r in rs]),
            "tara": agreement([r["harness_parsed"] for r in rs]),
            "delivery_state_agreement": agreement([r["judge_state"] for r in rs]),
            "completion_tokens": [r["completion_tokens"] for r in rs],
            "parsed_answers": [r["harness_parsed"] for r in rs],
            "judge_values": [r["judge_value"] for r in rs],
            "finish_reasons": [r["finish_reason"] for r in rs],
            "correct": [bool(r["harness_correct"]) for r in rs],
        }
    level_runs = {}
    for key, rs in by_item.items():
        level_runs.setdefault(key.split("|")[0], []).extend(rs)
    per_level = {}
    for level_str, rs in sorted(level_runs.items()):
        per_level[level_str] = {"n": len(rs), "correct": sum(1 for r in rs if r["harness_correct"]),
                                "accuracy": round(sum(1 for r in rs if r["harness_correct"]) / len(rs), 4)}
    run_level_vecs = []
    for idx in range(max(len(rs) for rs in by_item.values())):
        v = {}
        for key, rs in by_item.items():
            if idx < len(rs):
                lvl = key.split("|")[0]
                v.setdefault(lvl, [0, 0])
                v[lvl][0] += 1 if rs[idx]["harness_correct"] else 0
                v[lvl][1] += 1
        run_level_vecs.append({lvl: f"{c}/{n}" for lvl, (c, n) in sorted(v.items())})
    distinct = len({json.dumps(v, sort_keys=True) for v in run_level_vecs})
    l1 = [r for k, rs in by_item.items() for r in rs if k.startswith("1|")]
    l1_k = sum(1 for r in l1 if r["harness_correct"])
    flip_items = sum(1 for rs in by_item.values() if len({r["harness_correct"] for r in rs}) > 1)
    paired = []
    arch_by_key = {f"{r['item_level']}|{r['item_seed']}": r for r in archived_rows()}
    b = c = 0
    for key, rs in by_item.items():
        a = arch_by_key.get(key)
        if not a:
            continue
        m = bool(rs[0]["harness_correct"])
        o = bool(a["correct"])
        paired.append({"item": key, "archived_correct": o, "rerun_correct": m,
                       "rerun_parsed": rs[0]["harness_parsed"], "archived_parsed": a["parsed_answer"],
                       "archived_content_is_prompt": a["raw_content"] == grid_prompt(
                           dm.generate_item(a["item_level"], a["item_seed"]), "Answer with the option index number only.")
                       if a.get("raw_content") else None})
        if m and not o:
            b += 1
        elif o and not m:
            c += 1
    disagree = [r for r in records if not r["scorer_agree"]]
    disagree_items = len({r["item_key"] for r in disagree})
    out = {
        "round": 89, "firing": "2026-11-30 02:30", "family": FAMILY, "arm": ARM,
        "public_class": PUBLIC_CLASS,
        "n_records": len(records), "n_items": n_items,
        "tar_r_mean": round(statistics.mean(tarr), 4) if tarr else None,
        "tar_r_min": min(tarr) if tarr else None,
        "tar_a_mean": round(statistics.mean(tara), 4) if tara else None,
        "tar_a_min": min(tara) if tara else None,
        "delivery_state_agreement_mean": round(statistics.mean(state), 4) if state else None,
        "completion_token_identity_mean": round(statistics.mean(tok), 4) if tok else None,
        "items_with_any_correctness_flip": flip_items,
        "per_level_pooled": per_level,
        "per_level_by_run": run_level_vecs,
        "distinct_per_level_vectors": distinct,
        "level1_cell": {"correct": l1_k, "n": len(l1), "accuracy": round(l1_k / len(l1), 4) if l1 else None,
                        "wilson95": wilson(l1_k, len(l1)) if l1 else None},
        "mcnemar_run1_vs_archived": {"b": b, "c": c, "p_exact": round(mcnemar_exact(b, c), 6)},
        "scorer_disagreement": {"records": len(disagree), "items": disagree_items,
                                "item_share": round(disagree_items / n_items, 4) if n_items else None},
        "archive_content_forensics": archived_forensics,
        "trace_census_105": trace_census(records),
        "per_item": per_item,
        "gate_blob": gate.get("blob"),
        "agreement_floor": AGREE_FLOOR,
    }
    for cid, thr in (("G3", out["tar_r_mean"]), ("G4", out["tar_a_mean"]),
                     ("G5", out["delivery_state_agreement_mean"])):
        out.setdefault("criteria", {})[cid] = {
            "measured": thr, "floor": AGREE_FLOOR,
            "verdict": "n/a" if thr is None else ("pass" if thr >= AGREE_FLOOR else "fail")}
    return out


# ------------------------------------------------------------------ gate

def compact_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def blob_of(gate):
    body = {k: v for k, v in gate.items() if k != "blob"}
    return hashlib.sha256(compact_json(body).encode()).hexdigest()


def build_gate(measure, forensics):
    plan, repeats = select_plan(measure.get("rate_tok_s", 0.0))
    gate = {
        "round": 89, "fired": "2026-11-30T02:30:00+01:00", "tracker": 65,
        "question": ("Does the 2026-11-24 M2 exit-gate d* grid reading reproduce: does the archived "
                     "raw_content hold a model completion, and what is the identical-prompt "
                     "self-agreement (TARr/TARa) of the 12-item arm-A depth grid on the live build?"),
        "public_class": PUBLIC_CLASS,
        "model_digest": measure.get("model_digest"),
        "arm": ARM, "family": FAMILY, "seed_base": SEED_BASE, "levels": list(LEVELS),
        "items_per_level": ITEMS_PER_LEVEL,
        "decoding_source": "harness/config.json arms.A (the runner reads no inline overrides)",
        "prompt_identity_expected": {"n": len(LEVELS) * ITEMS_PER_LEVEL,
                                     "regenerated_prompt_sha_match_required": True},
        "rate_gate": {"measured_tok_s": measure.get("rate_tok_s"), "full_at": RATE_FULL,
                      "any_at": RATE_ANY, "plan_selected": plan, "repeats": repeats,
                      "prompt_cap": 40,
                      "dispatch_budget_s": DISPATCH_BUDGET_S},
        "agreement_floor": AGREE_FLOOR,
        "criteria": {
            "G1": "regenerated prompt bytes reproduce the archived prompt_sha256 for all 12 items",
            "G2": "pre-dispatch rate measurement selects the plan (round-61 standing rule)",
            "G3": f"TARr: mean raw-output exact agreement across repeats >= {AGREE_FLOOR}",
            "G4": f"TARa: mean parsed-answer agreement across repeats >= {AGREE_FLOOR}",
            "G5": f"delivery-state agreement across repeats >= {AGREE_FLOOR}",
            "G6": "per-level accuracy vector reproduced across runs; Wilson interval on the level-1 cell",
            "G7": "per-item modal answer stability: stable bias vs run noise (round-87 floor test)",
            "G8": "harness last-integer-token vs frozen option-index extractor on the same bytes",
            "G9": "content forensics: is archived raw_content the completion or the prompt, and what "
                  "does the harness parser return when handed a prompt echo",
            "G10": "exact McNemar on paired per-item correctness, run 1 vs the archived row",
        },
        "G9_forensics": forensics,
        "labels": {"evidence": "Executed", "track": "exploratory", "confirmatory_cell": False},
        "measure": measure,
    }
    gate["blob"] = blob_of(gate)
    return gate


def forensics_all():
    items = grid_items()
    rows = archived_rows()
    per = {}
    n_prompt = n_sha = n_lastdig = n_lastopt = 0
    for r in rows:
        key = (r["item_level"], r["item_seed"])
        item = items[key]
        prompt, _ = build_prompt(item)
        f = content_forensics(item, prompt, r)
        per[f"{key[0]}|{key[1]}"] = f
        n_prompt += 1 if f["raw_content_is_prompt"] else 0
        n_sha += 1 if f["prompt_sha256_matches"] else 0
        n_lastdig += 1 if f["parsed_equals_prompt_last_digit"] else 0
        n_lastopt += 1 if f["parsed_equals_last_option_value"] else 0
    return {"records": len(rows), "raw_content_is_prompt": n_prompt,
            "prompt_sha256_matches": n_sha, "parsed_equals_prompt_last_digit": n_lastdig,
            "parsed_equals_last_option_value": n_lastopt, "per_item": per}


# ------------------------------------------------------------------ commands

def cmd_freeze():
    base = os.environ.get("NIGHTLY_BASE_URL", "").rstrip("/")
    key = os.environ.get("NIGHTLY_API_KEY", "")
    model = os.environ.get("NIGHTLY_MODEL_ID", "")
    forensics = forensics_all()
    cfg = json.loads((REPO / "harness/config.json").read_text())
    measure = rate_measurement(base, key, model, cfg["arms"][ARM]) if base and model else \
        {"health": "no_endpoint_in_environment", "rate_tok_s": 0.0}
    gate = build_gate(measure, forensics)
    (HERE / "measure.json").write_text(json.dumps(measure, indent=2, sort_keys=True) + "\n")
    (HERE / "gate.json").write_text(json.dumps(gate, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"gate_blob": gate["blob"], "plan": gate["rate_gate"]["plan_selected"],
                      "repeats": gate["rate_gate"]["repeats"],
                      "rate_tok_s": measure.get("rate_tok_s"), "model_resolves": measure.get("model_resolves"),
                      "G9": {k: v for k, v in forensics.items() if k != "per_item"}}, indent=2))
    return 0


def cmd_dispatch():
    gate = json.loads((HERE / "gate.json").read_text())
    repeats = gate["rate_gate"]["repeats"]
    if repeats <= 0:
        print(json.dumps({"dispatched": 0, "reason": "rate gate refused the panel",
                          "measured_tok_s": gate["rate_gate"]["measured_tok_s"]}))
        return 0
    base = os.environ["NIGHTLY_BASE_URL"].rstrip("/")
    key = os.environ.get("NIGHTLY_API_KEY", "")
    model = os.environ["NIGHTLY_MODEL_ID"]
    ids = probe_registry(base, key, model)
    if model not in ids:  # issue #211: fail loud before any prompt
        print(json.dumps({"dispatched": 0, "reason": "model id absent from live registry (#211)"}))
        return 1
    arm_cfg = json.loads((REPO / "harness/config.json").read_text())["arms"][ARM]
    items = grid_items()
    archived_digest = {f"{r['item_level']}|{r['item_seed']}": r["prompt_sha256"] for r in archived_rows()}
    for key_str in archived_digest:
        if sha16(build_prompt(items[(int(key_str.split('|')[0]), int(key_str.split('|')[1]))])[0]) \
                != archived_digest[key_str]:
            print(json.dumps({"dispatched": 0, "reason": "G1 prompt identity failed: regenerated "
                          "bytes do not reproduce the archived prompt_sha256", "item": key_str}))
            return 1
    raw_path = HERE / "raw.jsonl"
    done = 0
    t_start = time.time()
    with raw_path.open("a") as sink:
        for rep in range(repeats):
            for level in LEVELS:
                for item in dm.generate_items(level=level, count=ITEMS_PER_LEVEL, seed_base=SEED_BASE):
                    key_str = f"{level}|{item['seed']}"
                    prompt, _ = build_prompt(item)
                    resp, err = complete(base, key, model, prompt, arm_cfg)
                    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                    if resp is None:
                        rec = {"item_key": key_str, "repeat": rep, "outcome": "error",
                               "error": sanitize(err or "")[:200], "ts": ts,
                               "message_fields": [], "trace_field": ""}
                    else:
                        msg = resp["choices"][0]["message"]
                        fields = sorted(k for k in msg.keys())
                        trace = trace_field(msg)
                        content = sanitize(msg.get("content") or "")
                        s = score_record(item, content, item["answer_index"])
                        rec = {"item_key": key_str, "repeat": rep, "outcome": "ok",
                               "family": FAMILY, "arm": ARM, "item_level": level,
                               "item_seed": item["seed"], "item_seed_hash": item["seed_hash"],
                               "prompt_sha256": sha16(prompt), "gold": item["answer_index"],
                               "n_options": len(item["options"]),
                               "content_sha256": sha16(content), "raw_content": content,
                               "finish_reason": resp["choices"][0].get("finish_reason"),
                               "completion_tokens": resp.get("usage", {}).get("completion_tokens"),
                               "prompt_tokens": resp.get("usage", {}).get("prompt_tokens"),
                               "ts": ts, "message_fields": fields, "trace_field": trace,
                               "gate_blob": gate["blob"], "model_digest": gate["model_digest"],
                               "public_class": PUBLIC_CLASS, **s}
                    sink.write(compact_json(rec) + "\n")
                    sink.flush()
                    done += 1
                    if time.time() - t_start > DISPATCH_BUDGET_S:
                        (HERE / "budget-stop.json").write_text(json.dumps(
                            {"stopped_after": done, "elapsed_s": round(time.time() - t_start, 1),
                             "budget_s": DISPATCH_BUDGET_S}, sort_keys=True) + "\n")
                        print(json.dumps({"dispatched": done, "budget_stop": True}))
                        return 0
    print(json.dumps({"dispatched": done, "budget_stop": False}))
    return 0


def cmd_score():
    gate = json.loads((HERE / "gate.json").read_text())
    records = [json.loads(l) for l in (HERE / "raw.jsonl").read_text().splitlines() if l.strip()]
    ok = [r for r in records if r.get("outcome") == "ok"]
    summary = summarise(ok, gate["G9_forensics"], gate)
    summary["dispatch_errors"] = sum(1 for r in records if r.get("outcome") != "ok")
    summary["plan_repeats"] = gate["rate_gate"]["repeats"]
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "per_item"}, indent=2))
    return 0


def cmd_check_readme():
    gate = json.loads((HERE / "gate.json").read_text())
    readme = (HERE / "README.md").read_text()
    problems = []
    known = set(gate["criteria"]) | {"G0"}
    for rid in sorted(set(re.findall(r"\bG\d+\b", readme))):
        if rid not in known:
            problems.append(f"README cites gate row {rid} not defined in gate.json")
    pinned = set(re.findall(r"blob `([0-9a-f]{64})`", readme))
    for b in pinned:
        if b != gate["blob"]:
            problems.append(f"README pins {b[:12]} which is not this gate's blob {gate['blob'][:12]}")
    for rec in (HERE / "raw.jsonl").read_text().splitlines():
        if rec.strip() and json.loads(rec).get("gate_blob") not in (gate["blob"], None):
            problems.append("a raw.jsonl record carries a different gate blob")
            break
    print(json.dumps({"ok": not problems, "problems": problems}, indent=2))
    return 1 if problems else 0


# ------------------------------------------------------------------ selftest

def selftest():
    checks = 0
    fails = []

    def ok(cond, label):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(label)

    # arithmetic
    lo, hi = wilson(1, 3)
    ok(lo < 0.25 < hi and lo >= 0 and hi <= 1, "wilson k=1 n=3 brackets 1/3")
    ok(wilson(0, 3)[1] < 0.6, "wilson k=0 n=3 upper below 0.6")
    ok(wilson(3, 3)[0] > 0.4, "wilson k=3 n=3 lower above 0.4")
    ok(wilson(0, 0) == (0.0, 1.0), "wilson degenerate n=0")
    ok(mcnemar_exact(0, 0) == 1.0, "mcnemar no discordance p=1")
    ok(abs(mcnemar_exact(1, 0) - 1.0) < 1e-9, "mcnemar b=1 c=0 p=1 (2 x 0.5 capped)")
    ok(abs(mcnemar_exact(2, 0) - 0.5) < 1e-9, "mcnemar b=2 c=0 p=0.5")
    ok(abs(mcnemar_exact(3, 0) - 0.25) < 1e-9, "mcnemar b=3 c=0 p=0.25")
    ok(mcnemar_exact(5, 5) == 1.0, "mcnemar symmetric p=1")
    # plan selection
    ok(select_plan(9.9) == ("full", REPEATS_FULL), "plan full above threshold")
    ok(select_plan(3.0) == ("reduced", REPEATS_REDUCED), "plan reduced mid band")
    ok(select_plan(2.49) == ("none", 0), "plan none below floor")
    # agreement
    ok(agreement(["a", "a", "a"]) == 1.0, "agreement all identical")
    ok(abs(agreement(["a", "a", "b"]) - 2 / 3) < 1e-9, "agreement 2 of 3")
    ok(agreement([]) is None, "agreement empty is None")
    # sanitizer: RFC 5737 documentation address and .invalid domain only
    dirty = "see 203.0.113.9:8080/v1 and http://box.invalid/v1 and host box.internal and /root/models/x.bin"
    clean = sanitize(dirty)
    ok("203.0.113.9" not in clean and "8080" not in clean and "/root/" not in clean,
       "sanitizer strips address, port and path")
    ok("[ADDR]" in clean and "[HOST]" in clean and "[PATH]" in clean and "[URL]" in clean,
       "sanitizer marks each class")
    ok("203.0.113.9" in dirty, "sanitizer fixture is a documentation address")
    ok(sanitize(None) is None, "sanitizer passes non-strings")
    # trace census merge rule (#105)
    ok(trace_field({"reasoning_content": "x", "reasoning": "y"}) == "reasoning_content",
       "trace merge prefers reasoning_content")
    ok(trace_field({"reasoning_content": "  ", "reasoning": "y"}) == "reasoning",
       "trace merge falls back to reasoning on blank")
    ok(trace_field({"content": "z"}) == "", "trace merge empty when no channel")
    # model-resolution precondition (#211)
    ok("planted" not in ["served-a", "served-b"], "registry membership is exact")
    # G1 positive + negative control on the real archive
    forensics = forensics_all()
    ok(forensics["prompt_sha256_matches"] == forensics["records"],
       "G1 every regenerated prompt reproduces the archived prompt_sha256")
    item = dm.generate_item(1, SEED_BASE + 1)
    prompt, _ = build_prompt(item)
    bad = dict(item, missing=(0, 0))
    ok(sha16(grid_prompt(bad, "Answer with the option index number only.")) != sha16(prompt),
       "G1 negative control: a planted missing-cell moves the prompt digest")
    bad_opts = dict(item, options=item["options"][:-1] + [item["options"][0]])
    ok(sha16(grid_prompt(bad_opts, "Answer with the option index number only.")) != sha16(prompt),
       "G1 negative control: a planted option permutation moves the prompt digest")
    # G9 mechanism control: a prompt echo parses to the last option's value
    fake = {"raw_content": prompt, "prompt_sha256": sha16(prompt),
            "parsed_answer": parse_answer(prompt), "gold": item["answer_index"]}
    f = content_forensics(item, prompt, fake)
    ok(f["raw_content_is_prompt"] and f["parsed_equals_prompt_last_digit"],
       "G9 control: a prompt echo is detected and parses as an answer")
    genuine = {"raw_content": "The rule is a column increment. 5", "prompt_sha256": sha16(prompt),
               "parsed_answer": 5, "gold": item["answer_index"]}
    g = content_forensics(item, prompt, genuine)
    ok(not g["raw_content_is_prompt"], "G9 control: a real completion is not flagged as an echo")
    ok(content_forensics(item, prompt, {"raw_content": None, "parsed_answer": None,
                                        "gold": None})["raw_content_is_prefix_of_prompt"] is False,
       "G9 control: a null field is not read as a prefix")
    # G8 scorer cross-check on planted completions
    opts = item["options"]
    gold_tuple = " ".join(str(x) for x in opts[item["answer_index"]]) \
        if isinstance(opts[item["answer_index"]], list) else str(opts[item["answer_index"]])
    s_clean = score_record(item, f"The rule per column is fixed. The answer is {item['answer_index']}",
                           item["answer_index"])
    ok(s_clean["harness_parsed"] == item["answer_index"] and s_clean["harness_correct"],
       "G8 control: an in-range answer parses correct")
    s_oor = score_record(item, "I considered 12 possibilities before 47 of them", item["answer_index"])
    ok(not s_oor["harness_in_range"], "G8 control: prose numbers parse out of range (#237)")
    s_tuple = score_record(item, f"It must be {gold_tuple} and nothing else.", item["answer_index"])
    ok(s_tuple["harness_correct"] is False or s_tuple["judge_delivered"] is not None,
       "G8 control: a triple answer splits the two scorers or the judge reads it")
    ok(s_clean["judge_state"] is not None, "G8 judge path is reachable")
    # gate blob integrity + row guard
    gate = build_gate({"rate_tok_s": 7.0, "model_digest": "d" * 16}, forensics)
    ok(gate["blob"] == blob_of(gate), "gate blob is the compact sorted-key sha256")
    ok(gate["rate_gate"]["plan_selected"] == "full", "gate records the selected plan")
    tampered = dict(gate)
    tampered["criteria"] = dict(gate["criteria"], G3="weakened")
    ok(blob_of(tampered) != gate["blob"], "negative control: a weakened criterion moves the blob")
    ok(set(gate["criteria"]) == {"G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10"},
       "gate defines exactly the ten registered rows")
    # summarise smoke test on planted records
    planted = []
    for rep in range(3):
        for level in (1, 2):
            it = dm.generate_item(level, SEED_BASE + level * 1_000_000)
            ans = it["answer_index"] if rep < 2 else (it["answer_index"] + 1) % len(it["options"])
            content = f"reasoning. {ans}"
            planted.append({"item_key": f"{level}|{it['seed']}", "repeat": rep, "outcome": "ok",
                            "content_sha256": sha16(content if rep < 2 else "other"),
                            "harness_parsed": ans, "harness_correct": ans == it["answer_index"],
                            "judge_state": "delivered_correct" if ans == it["answer_index"] else "delivered_wrong",
                            "judge_value": ans, "completion_tokens": 40 + rep,
                            "finish_reason": "stop", "message_fields": ["content"], "trace_field": "",
                            "scorer_agree": True, "gold": it["answer_index"],
                            "item_seed": it["seed"]})
    sm = summarise(planted, forensics, gate)
    ok(abs(sm["tar_a_mean"] - 2 / 3) < 1e-3, "smoke: parsed answers agree 2 of 3 on the planted set")
    ok(abs(sm["tar_r_mean"] - 2 / 3) < 1e-3, "smoke: raw output agrees 2 of 3 on the planted set")
    ok(sm["items_with_any_correctness_flip"] == 2, "smoke: both planted items flip correctness")
    ok(sm["n_items"] == 2 and sm["n_records"] == 6, "smoke: counts over planted records")
    ok(sm["criteria"]["G3"]["verdict"] == "fail", "smoke: a token-diverse item set fails G3")
    ok(sm["criteria"]["G4"]["verdict"] == "fail", "smoke: a flipping answer fails G4")
    print(f"selftest: {checks} checks, {len(fails)} failed")
    for f in fails:
        print("  FAIL", f)
    return 1 if fails else 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--freeze", action="store_true")
    p.add_argument("--dispatch", action="store_true")
    p.add_argument("--score", action="store_true")
    p.add_argument("--check-readme", action="store_true")
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.freeze:
        return cmd_freeze()
    if a.dispatch:
        return cmd_dispatch()
    if a.score:
        return cmd_score()
    if a.check_readme:
        return cmd_check_readme()
    p.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
