#!/usr/bin/env python3
"""Nightly round 97 (2026-12-28 02:23, issue #65): what does the wall measure?

Question, registered before any prompt: on one deep name-walk item and one column, does the
position the model actually reaches along the queried path track (a) the number of steps it is
asked to walk, or (b) the number of completion tokens the requested cap permits? Round 96
(this issue, PR #283) established the two facts this round is built on: the traversal stops
voluntarily leaving 491 to 492 tokens of a 2048 rung unused (532 tokens at a 1024 rung), and the
deep failures name a node that is ON the correct path but 25 hops short. A binary correct/wrong
cell verdict cannot tell those two readings apart; a position along the gold path can.

Instrument shape: the round-96 item machinery (a port of the round-61 port of the round-55
name-space stack, landed at research/nightly-2026-11-13-0348/name_walk_panel_r63.py), the same
seed base and load-floor selection, so every swept cell is byte-identical to the archived panel;
the new column is the gold-path position of the declared name, scored against an independent
walk re-derived here. Readout is the visible answer channel only (issue #94); the trace is kept
for the issue #105 exposure census and never used to recover an answer (round 50 failure).

Usage:
  wall_progress_r97.py --selftest
  wall_progress_r97.py --measure      # registry probe (issue #211) + arm-shaped rate probe
  wall_progress_r97.py --run          # freezes the gate, dispatches, assembles
  wall_progress_r97.py --recompute    # re-derive summary and gate from raw.jsonl
  wall_progress_r97.py --check-readme # issue #137 row-and-blob guard over README.md

NIGHTLY_BASE_URL, NIGHTLY_MODEL_ID and NIGHTLY_API_KEY are read from the environment and are
never written into any artifact.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import random
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "generators"))

import ladders  # noqa: E402  (the shipped generator: every item is byte-identical to its)

ROUND_DIR = "nightly-2026-12-28-0223"
GATE_VERSION = "r97-wall-progress-1"

SEED_BASE = 20261005          # round 51's seed base: the k = 48 anchor is the archived item
SCAN = 300                    # round 51's scan width (the issue #129 measurement table)
MAX_TOKENS = 2048             # protocol cap: no requested cap may exceed it
RUNG_MID = 1024               # the rung contrast (issue #267)
CALL_CAP = 40                 # protocol cap on dispatched prompts
TIMEOUT_S = 900
DISPATCH_BUDGET_S = 1500      # registered wall-clock guard on the dispatch phase
ARM_BUDGET_S = 600            # per-arm wall-clock censor marker
RATE_DISCOUNT = 0.75          # round 95 measured probe optimism (issue #255)
MIN_RATE_TOK_S = 6.0          # below this the deep panel is not deliverable in the budget
FULL_GRID_RATE_TOK_S = 12.0   # below this the registered grid halves (see GRID_RULE)
MAX_RETRIES_TOTAL = 2
NONE_GOLD = "NONE"

PERM_N = 2000
PERM_SEED = 20261228
RHO_MIN = 0.5
P_MAX = 0.05
DEPTH_BAND = 0.75             # reached ratio at or above this: the rung buys tokens, not depth
TOKEN_BAND = 0.5              # reached ratio at or below this: depth scales with permitted tokens
MIN_CURVE_CELLS = 4           # an arm with fewer delivered cells makes the curve row not_evaluable

# Pricing per arm in completion tokens, from the landed and open records of this family:
# round 96 measured the deep cells at 1556 to 1558 at the 2048 rung, the 1024 rung cell at 532,
# and the archived anchor at 364 on the 2026-12-21 build.
PRICE = {"deep": 1560, "rung1024": 540, "anchor": 400}

ARCHIVED_K48 = {"seed": 116261051, "yesno_digest16": "068bc6a1fb0620fb"}
ARCHIVED_R61 = {"A48_j8": {"declared": "trackst", "gold": "trackst"}}

# Round 96's frozen plan (open PR #283, research/nightly-2026-12-21-0400/prompts.jsonl). The
# certifier refuses to dispatch unless this firing reproduces those prompt bytes.
ROUND96 = {
    "A48_j8": {"j": 8, "cap": 2048, "gold": "trackst", "n_facts": 96,
               "prompt_sha256": "cec71db935bf42f9b0707da23f6973c622dd8b780fc9abc68f1f33edd5716260"},
    "C64_j8": {"j": 8, "cap": 2048, "gold": "crilt", "n_facts": 128,
               "prompt_sha256": "0246fedd916f5074dceba89a5b98f3c4d355af1c38270c4a87d1c5858e5adf5b"},
    "C64_j32": {"j": 32, "cap": 2048, "gold": "knalt", "n_facts": 128,
                "prompt_sha256": "205a74d52d6cd23e415dbe2fb34b30b90494e78bd11796dcf0ef27102478acab"},
    "C64_j64": {"j": 64, "cap": 2048, "gold": "brelt", "n_facts": 128,
                "prompt_sha256": "c1ef6c20bfd84e2fd30a6eaefa22caf1dfb4663280b0824cac72e89f298eea7e"},
    "C64_j64_rung1024": {"j": 64, "cap": 1024, "gold": "brelt", "n_facts": 128,
                         "prompt_sha256": "c1ef6c20bfd84e2fd30a6eaefa22caf1dfb4663280b0824cac72e89f298eea7e"},
}

FULL_GRID = (8, 16, 24, 32, 40, 48, 56, 64)
REDUCED_GRID = (8, 24, 40, 64)
GRID_RULE = ("the progress grid is the 8-point sweep at a discounted arm-shaped rate of at least "
             "12 tokens/s and the 4-point sweep between 6 and 12 tokens/s; below 6 the panel is "
             "registered owed and nothing dispatches")


def tier1_progress(grid: tuple[int, ...]) -> list:
    return [(f"C64_j{j}", "C64", j, MAX_TOKENS, "name", "deep") for j in grid]


def tier2_agreement() -> list:
    return [("C64_j64_dup", "C64", 64, MAX_TOKENS, "name", "deep")]


def tier3_rung() -> list:
    return [("C64_j64_rung1024", "C64", 64, RUNG_MID, "name", "rung1024")]


GATE_ROWS = (
    "model_resolution",                # issue #211
    "archived_anchor_certified",       # the k = 48 item reproduces offline
    "round96_prompt_identity",         # the swept cells are the archived prompt bytes
    "anchor_replication",              # the archived anchor's declared name on this build
    "pre_dispatch_rate",               # issue #255: arm-shaped measurement
    "dispatch_spend",
    "grid_selected",
    "progress_curve_rho",
    "progress_curve_p",
    "progress_curve_binds",
    "prefix_mastered_j",
    "max_position_reached",
    "turnover_shape",
    "budget_pair",
    "budget_binding_ratio",
    "budget_binding_verdict",
    "self_agreement_j64",
    "termination_census",              # issue #281
    "trace_exposure",                  # issue #105
)

PANEL_CELLS = tuple(f"C64_j{j}" for j in FULL_GRID)
AGREEMENT_PAIR = ("C64_j64", "C64_j64_dup")
RUNG_PAIR = ("C64_j64", "C64_j64_rung1024")


# ---------------------------------------------------------------- sanitizer (public-only rule)

URL_RE = re.compile("https?:" + "//" + r"\S+|\S+\.(?:invalid|example|local)\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b")
HOSTPORT_RE = re.compile(r"\b(?:local" + r"host|0\.0\.0\.0)(?::\d{2,5})?\b", re.IGNORECASE)
NAMEDHOST_RE = re.compile(r"(?<![\w.-])[a-z][a-z0-9]*(-[a-z0-9]+)+\s*:\d{2,5}\b")
PATH_RE = re.compile(r"(?:/(?:[A-Za-z0-9_.-]+/)+)?(?:models?|home)/[A-Za-z0-9_.-]+")
SERVING_RE = re.compile(r"\b[a-z0-9][a-z0-9._-]*-(?:iq\d+|q\d+|ud-q\d+)(?:[_-]?[a-z0-9]+)*\b")
GGUF_RE = re.compile(r"[\w.-]+\.gguf\b")
DASHES = ("\u2014", "\u2013")


def sanitize(text, limit: int = 6000) -> str:
    """Strip endpoint, address, host, path, build-label and file-name shapes from written text."""
    if text is None:
        return ""
    out = str(text)
    out = URL_RE.sub("[REDACTED-URL]", out)
    out = IP_RE.sub("[REDACTED-ADDRESS]", out)
    out = HOSTPORT_RE.sub("[REDACTED-HOST]", out)
    out = NAMEDHOST_RE.sub("[REDACTED-HOST]", out)
    out = PATH_RE.sub("[REDACTED-PATH]", out)
    out = SERVING_RE.sub("[REDACTED-BUILD]", out)
    out = GGUF_RE.sub("[REDACTED-FILE]", out)
    for name in ("NIGHTLY_BASE_URL", "NIGHTLY_API_KEY", "NIGHTLY_MODEL_ID", "NIGHTLY_MODEL_LABEL"):
        val = os.environ.get(name)
        if val and len(val) > 3:
            out = out.replace(val, "[REDACTED-ENV]")
    for d in DASHES:
        out = out.replace(d, "-")
    out = out.replace("\r", "")
    return out[:limit]


# ---------------------------------------------------------------- frozen loaders (issue #268)

def _load_frozen(name: str, rel: str):
    path = ROOT / rel
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def wilson_interval(k: int, n: int) -> tuple[float, float] | None:
    """The frozen Wilson interval, loaded, not re-implemented (issue #268)."""
    return _load_frozen("frozen_score", "evaluation/frozen/score.py").wilson(k, n)


# ---------------------------------------------------------------- transport

def transport():
    base = os.environ.get("NIGHTLY_BASE_URL", "").rstrip("/")
    model = os.environ.get("NIGHTLY_MODEL_ID", "")
    key = os.environ.get("NIGHTLY_API_KEY", "")
    if not base or not model:
        raise SystemExit("NIGHTLY_BASE_URL and NIGHTLY_MODEL_ID must be set")
    return base, model, key


def get_models() -> list:
    base, _, key = transport()
    req = urllib.request.Request(base + "/models", headers={"Content-Type": "application/json"})
    if key:
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    return [m.get("id") for m in data.get("data", [])]


def chat(prompt_text: str, cap: int) -> dict:
    """One dispatch. The record survives a transport failure (issue #270)."""
    base, model, key = transport()
    payload = {"model": model, "temperature": 0, "max_tokens": cap,
               "messages": [{"role": "user", "content": prompt_text}]}
    t0 = time.time()
    data, error = None, None
    try:
        req = urllib.request.Request(base + "/chat/completions",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        if key:
            req.add_header("Authorization", "Bearer " + key)
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
            data = json.load(resp)
    except Exception as exc:
        error = type(exc).__name__
    elapsed = round(time.time() - t0, 2)
    msg: dict = {}
    usage: dict = {}
    finish = None
    if data:
        try:
            msg = data["choices"][0].get("message") or {}
            finish = data["choices"][0].get("finish_reason")
            usage = data.get("usage") or {}
        except Exception as exc:
            error = "malformed response: " + type(exc).__name__
    details = usage.get("completion_tokens_details") or {}
    rc = msg.get("reasoning_content") or ""
    rr = msg.get("reasoning") or ""
    supply = "reasoning_content" if rc else ("reasoning" if rr else "")
    return {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "elapsed_s": elapsed,
        "error": error,
        "finish_reason": finish,
        "cap": cap,
        "completion_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": details.get("reasoning_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "msg_fields": sorted(k for k, v in msg.items() if v != ""),
        "reasoning_supplying_field": supply,
        "content": sanitize(msg.get("content") or "", 2000),
        "trace": sanitize(rc or rr, 6000),
        "content_chars": len(sanitize(msg.get("content") or "", 2000)),
        "trace_chars": len(sanitize(rc or rr, 6000)),
        "wallclock_censored": elapsed > ARM_BUDGET_S,
    }


# ---------------------------------------------------------------- item machinery (round-61 port)

def series_scan(level: int) -> list:
    out = []
    for i in range(SCAN):
        seed = SEED_BASE + 2_000_000 * level + i
        try:
            out.append(ladders.generate_item(level, seed))
        except RuntimeError:
            continue
    return out


def load_floor(level: int) -> list:
    """Items whose fact count is exactly 2 * level: two chains, the smallest load in the corpus
    (issue #129). Deterministic in the seed base: no selection happens at run time."""
    return [it for it in series_scan(level) if len(it["facts"]) == 2 * level]


def check_item(item: dict) -> None:
    lvl, facts = item["level"], item["facts"]
    assert len(facts) == 2 * lvl, ("not a load-floor item", lvl, len(facts))
    out: dict = {}
    inc: dict = {}
    for s, _, t in facts:
        out[s] = out.get(s, 0) + 1
        inc[t] = inc.get(t, 0) + 1
    assert out and all(v == 1 for v in out.values()), "a chain node has two out-edges"
    heads = [e for e in out if inc.get(e, 0) == 0]
    tails = [e for e in inc if out.get(e, 0) == 0]
    assert len(heads) == 2 and len(tails) == 2, ("expected two disjoint paths", lvl)


def adjacency(item: dict) -> dict:
    adj: dict = {}
    for s, _, t in item["facts"]:
        assert s not in adj, "out-degree above one"
        adj[s] = t
    return adj


def terminal_at(item: dict, src: str, steps: int):
    """Independent solver: the node reached from src by exactly `steps` direct links, else None."""
    adj = adjacency(item)
    cur = src
    for _ in range(steps):
        nxt = adj.get(cur)
        if nxt is None:
            return None
        cur = nxt
    return cur


def gold_path(item: dict, src: str) -> list:
    """The whole queried path: position p holds the node reached from src by exactly p links."""
    path = [src]
    while True:
        nxt = adjacency(item).get(path[-1])
        if nxt is None:
            return path
        path.append(nxt)


def cell_src(item: dict, kind: str) -> str:
    if kind == "dead_end":
        adj = adjacency(item)
        return sorted(t for t in {t for _, _, t in item["facts"]} if t not in adj)[0]
    return item["query"][0]


def fact_block(item: dict) -> str:
    return "\n".join(f"{s} {r} {t}." for s, r, t in item["facts"])


def render_name(item: dict, src: str, j: int) -> str:
    """Byte-identical to the round-55/round-61/round-96 name-walk template."""
    return (f"{item['rule']}\nFacts:\n{fact_block(item)}\n\n"
            f"Task: start at {src} and follow the direct links for exactly {j} steps. "
            "Answer with exactly one entity name, or the single word NONE if the links run out "
            f"before {j} steps.")


def render_yesno(item: dict) -> str:
    """The frozen hop_chain_yes_no_v1 shape used only to certify the archived anchor block."""
    qs, qrel, qt = item["query"]
    return (f"{item['rule']}\nFacts:\n{fact_block(item)}\n\n"
            f"Question: does {qs} {qrel} {qt}?\n"
            "Answer with exactly one word: yes or no.")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


_ITEMS: dict = {}


def select_items() -> dict:
    anchor = next(it for it in load_floor(48) if it["seed"] == ARCHIVED_K48["seed"])
    check_item(anchor)
    _ITEMS.clear()
    _ITEMS["A48"] = anchor
    lf = load_floor(64)
    assert lf, "level 64 produced no load-floor items in the scan"
    check_item(lf[0])
    _ITEMS["C64"] = lf[0]
    return _ITEMS


def certify() -> dict:
    """Offline preconditions, checked before any prompt is spent (issue #211 adjacent): the
    archived k = 48 item is the archived item, and the swept cells are round 96's prompt bytes."""
    item = _ITEMS["A48"]
    c64 = _ITEMS["C64"]
    out = {"anchor": {"row": "archived_anchor_certified", "seed": item["seed"],
                      "yesno_digest16": sha256(render_yesno(item))[:16],
                      "expected16": ARCHIVED_K48["yesno_digest16"],
                      "match": sha256(render_yesno(item))[:16] == ARCHIVED_K48["yesno_digest16"],
                      "n_facts": len(item["facts"])}
           }
    checks = []
    for label, want in ROUND96.items():
        key = "A48" if label.startswith("A48") else "C64"
        src = cell_src(_ITEMS[key], "name")
        prompt = render_name(_ITEMS[key], src, want["j"])
        gold = terminal_at(_ITEMS[key], src, want["j"]) or NONE_GOLD
        checks.append({"label": label, "match": sha256(prompt) == want["prompt_sha256"],
                       "gold_match": gold == want["gold"], "n_facts_match":
                       len(_ITEMS[key]["facts"]) == want["n_facts"],
                       "prompt_sha256": sha256(prompt)})
    out["round96"] = {"row": "round96_prompt_identity",
                      "cells": checks,
                      "all_match": all(c["match"] and c["gold_match"] and c["n_facts_match"]
                                       for c in checks),
                      "level": c64["level"], "seed": c64["seed"],
                      "chain_length": len(gold_path(c64, cell_src(c64, "name"))) - 1}
    return out


def expand(plan: list) -> list:
    out = []
    for label, key, j, cap, kind, price_key in plan:
        item = _ITEMS[key]
        src = cell_src(item, kind)
        gold = terminal_at(item, src, j)
        gold = NONE_GOLD if gold is None else gold
        assert (gold == NONE_GOLD) == (kind == "dead_end"), (label, gold)
        prompt = render_name(item, src, j)
        out.append({"label": label, "item_key": key, "level": item["level"], "seed": item["seed"],
                    "src": src, "j": j, "cap": cap, "kind": kind, "gold": gold,
                    "n_facts": len(item["facts"]), "path_len": len(gold_path(item, src)) - 1,
                    "prompt": prompt, "prompt_sha256": sha256(prompt), "price_key": price_key})
    return out


def priced_tokens(rows: list) -> int:
    return sum(PRICE[r["price_key"]] for r in rows)


# ---------------------------------------------------------------- registered scoping rule

def select_plan(rate: float | None) -> dict:
    """Frozen before dispatch (the standing round-61 rule plus this round's registered grid rule):
    the progress grid is 8 points at a discounted arm-shaped rate of at least 12 tokens/s, 4 points
    between 6 and 12, and nothing dispatches below 6 - a refused panel is registered owed, never
    dispatched, and a later tier never rides on top of a tier that was not admitted."""
    eff = None if rate is None else rate * RATE_DISCOUNT
    grid = FULL_GRID
    grid_name = "full8"
    status: dict[str, str] = {}
    if eff is None or eff < MIN_RATE_TOK_S:
        grid, grid_name = (), "none"
        status = {name: "refused_by_rate_floor" for name in ("tier1_progress", "tier2_agreement",
                                                             "tier3_rung")}
    else:
        if eff < FULL_GRID_RATE_TOK_S:
            grid, grid_name = REDUCED_GRID, "reduced4"
        tiers = (("tier1_progress", tier1_progress(grid)), ("tier2_agreement", tier2_agreement()),
                 ("tier3_rung", tier3_rung()))
        chosen, total, times = [], 0, {}
        for name, tier in tiers:
            add = priced_tokens(expand(tier))
            so_far = (total + add) / eff
            times[name] = round(so_far, 1)
            limit = 2 * DISPATCH_BUDGET_S if name == "tier1_progress" else DISPATCH_BUDGET_S
            if so_far > limit:
                status[name] = "owed_registered_not_dispatched"
                break
            status[name] = "dispatched"
            chosen.append(tier)
            total += add
        grid = grid if "tier1_progress" in status and status["tier1_progress"] == "dispatched" else ()
    plan = [c for tier in chosen for c in tier] if eff and eff >= MIN_RATE_TOK_S else []
    return {"grid": list(grid), "grid_name": grid_name, "rule": GRID_RULE, "status": status,
            "cells": [c[0] for c in plan], "priced_tokens": priced_tokens(expand(plan)),
            "measured_rate": rate, "effective_rate": None if eff is None else round(eff, 3),
            "priced_time_s": None if eff is None or not plan else round(
                priced_tokens(expand(plan)) / eff, 1), "budget_s": DISPATCH_BUDGET_S,
            "full_grid_rate_floor": FULL_GRID_RATE_TOK_S, "min_rate": MIN_RATE_TOK_S,
            "discount": RATE_DISCOUNT}


# ---------------------------------------------------------------- readout

NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*")


def declared_answer(content: str, vocab: set) -> tuple[str | None, bool]:
    """The last entity name in the visible answer field, else the NONE sentinel. An empty answer
    field is not a delivery (issue #252)."""
    if not content or not content.strip():
        return None, False
    ents = [t.lower() for t in NAME_RE.findall(content) if t.lower() in vocab]
    if ents:
        return ents[-1], True
    if re.search(r"\bnone\b", content, re.I):
        return NONE_GOLD, True
    return None, True


def delivery_state(rec: dict) -> str:
    if rec.get("error"):
        return "not_evaluable"
    if not rec.get("delivered"):
        return "not_delivered" if rec.get("finish_reason") == "length" else "non_answer"
    return "delivered_correct" if rec.get("correct") else "delivered_wrong"


def position_readout(rec: dict, item: dict) -> dict:
    """The new measurement axis: where along the queried path the declared name actually sits.

    Registered convention: `reached` is the path position of the declared name when that name is
    on the queried path (0 is the start node), and 0 for NONE, for a name off the path, and for
    no answer at all. `position_class` keeps the distinctions the scalar collapses:
      gold            the asked node (delta 0)
      on_path_under   a node on the path, short of the ask (delta < 0)  - the round-96 shape
      on_path_over    a node on the path, past the ask (delta > 0)
      none            the NONE sentinel
      off_path        a name that is not on the queried path at all
      no_answer       nothing parseable in the visible channel
    """
    src = rec["src"]
    path = gold_path(item, src)
    pos_of = {name: p for p, name in enumerate(path)}
    declared = rec.get("declared")
    j = rec["j"]
    if rec.get("state") in ("not_evaluable", "not_delivered", "non_answer"):
        return {"position_class": "no_answer", "reached": 0, "delta": -j}
    if declared == NONE_GOLD:
        return {"position_class": "none", "reached": 0, "delta": -j}
    if declared is None:
        return {"position_class": "no_answer", "reached": 0, "delta": -j}
    if declared not in pos_of:
        return {"position_class": "off_path", "reached": 0, "delta": -j}
    p = pos_of[declared]
    if p == j:
        return {"position_class": "gold", "reached": p, "delta": 0}
    return {"position_class": ("on_path_under" if p < j else "on_path_over"),
            "reached": p, "delta": p - j}


def plateau_census(records: list) -> dict:
    """Issue #281: a completion-token count shared by records with distinct prompt digests is a
    plateau, not a delivery shape."""
    groups: dict[int, set] = {}
    for r in records:
        n = r.get("completion_tokens")
        if n is None:
            continue
        groups.setdefault(n, set()).add(r.get("prompt_sha256") or "")
    plateaus = {n: sorted(h)[:4] for n, h in groups.items() if len(h) >= 2}
    return {"n_records": len(records), "distinct_counts": len(groups), "plateaus": plateaus,
            "unused_rung": {r["label"]: r.get("cap", 0) - r["completion_tokens"] for r in records
                            if r.get("completion_tokens") is not None},
            "finish_reasons": {fr: sum(1 for r in records if r.get("finish_reason") == fr)
                               for fr in sorted({str(r.get("finish_reason")) for r in records})}}


def trace_census(records: list) -> dict:
    """Issue #105 exposure census plus the gold-in-trace column, which is census only: no answer
    is ever recovered from the trace (round 50 calibration failure)."""
    supply = {}
    gold_in_trace = []
    for r in records:
        supply[r["label"]] = r.get("reasoning_supplying_field") or ""
        if r.get("state") in ("delivered_wrong", "not_delivered", "non_answer") and r.get("gold"):
            if r["gold"] != NONE_GOLD and r["gold"] in (r.get("trace") or ""):
                gold_in_trace.append(r["label"])
    fields = {tuple(r.get("msg_fields") or []) for r in records}
    return {"supply_field": supply, "answer_only_in_trace": 0,
            "gold_name_present_in_trace_labels": gold_in_trace,
            "distinct_msg_field_sets": [list(f) for f in sorted(fields)],
            "note": "the visible channel is the readout; the trace column is census"}


# ---------------------------------------------------------------- statistics

def _ranks(xs: list) -> list:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(xs: list, ys: list) -> float | None:
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = sum((a - mx) ** 2 for a in rx) ** 0.5
    dy = sum((b - my) ** 2 for b in ry) ** 0.5
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def permutation_p(xs: list, ys: list, observed: float, n: int = PERM_N,
                  seed: int = PERM_SEED) -> float:
    rng = random.Random(seed)
    hit, total = 0, 0
    pool = list(ys)
    for _ in range(n):
        shuffled = pool[:]
        rng.shuffle(shuffled)
        rho = spearman(xs, shuffled)
        if rho is None:
            continue
        total += 1
        if abs(rho) >= abs(observed):
            hit += 1
    return 1.0 if total == 0 else hit / total


def progress_curve(cells: list) -> dict:
    """cells: list of (j, reached) over delivered tier1 cells."""
    if len(cells) < MIN_CURVE_CELLS:
        return {"rho": None, "p": None, "binds": "not_evaluable",
                "n": len(cells), "note": f"fewer than {MIN_CURVE_CELLS} delivered cells"}
    xs = [c[0] for c in cells]
    ys = [c[1] for c in cells]
    rho = spearman(xs, ys)
    if rho is None:
        return {"rho": None, "p": None, "binds": "not_evaluable", "n": len(cells),
                "note": "degenerate ranks"}
    p = permutation_p(xs, ys, rho)
    binds = "yes" if (rho >= RHO_MIN and p < P_MAX) else "no"
    return {"rho": round(rho, 4), "p": round(p, 4), "binds": binds, "n": len(cells),
            "note": f"rho >= {RHO_MIN} and p < {P_MAX}, {PERM_N} seeded permutations, two-sided"}


def budget_binding(pos_2048: int | None, pos_1024: int | None,
                   tok_2048: int | None, tok_1024: int | None) -> dict:
    """The rung contrast in progress form (issue #267): identical prompt bytes and the same ask at
    two requested caps. Ratio bands are registered before dispatch."""
    if pos_2048 is None or pos_1024 is None:
        return {"ratio": None, "verdict": "not_evaluable", "note": "a rung did not dispatch"}
    if pos_2048 == 0:
        return {"ratio": None, "verdict": "not_evaluable",
                "note": "the 2048 rung reached 0, so the ratio has no denominator"}
    ratio = pos_1024 / pos_2048
    if ratio >= DEPTH_BAND:
        verdict = "depth_bound_progress"
    elif ratio <= TOKEN_BAND:
        verdict = "token_bound_progress"
    else:
        verdict = "mixed_progress"
    tok_ratio = None if not tok_2048 or tok_1024 is None else round(tok_1024 / tok_2048, 4)
    return {"ratio": round(ratio, 4), "verdict": verdict, "token_ratio": tok_ratio,
            "bands": {"depth_bound_at_least": DEPTH_BAND, "token_bound_at_most": TOKEN_BAND},
            "note": "reached(1024) / reached(2048) on identical prompt bytes"}


def self_agreement(primary: dict | None, dup: dict | None) -> dict:
    """Issue #100 control at the wall cell."""
    if primary is None or dup is None:
        return {"verdict": "not_evaluable", "note": "a member of the pair did not dispatch"}
    same_state = primary.get("state") == dup.get("state")
    same_pos = primary.get("position_class") == dup.get("position_class") and \
        primary.get("reached") == dup.get("reached")
    if same_state and same_pos:
        verdict = "agrees_state_and_reached"
    elif same_state:
        verdict = "agrees_state_differs_reached"
    else:
        verdict = "differs_state"
    return {"verdict": verdict, "primary_state": primary.get("state"),
            "dup_state": dup.get("state"), "primary_reached": primary.get("reached"),
            "dup_reached": dup.get("reached"), "primary_class": primary.get("position_class"),
            "dup_class": dup.get("position_class")}


def prefix_mastered(cells: list, grid: tuple[int, ...]) -> int | None:
    """Largest swept j such that every swept cell at or below it delivered the gold node."""
    ok = {j for j, rec in cells if rec.get("position_class") == "gold"}
    best = None
    for j in sorted(grid):
        if j not in ok:
            return best
        best = j
    return best


# ---------------------------------------------------------------- gate plumbing

def gate_blob(gate: dict) -> str:
    body = {k: v for k, v in gate.items() if k != "blob"}
    return sha256(json.dumps(body, sort_keys=True, separators=(",", ":")))


def gate_assembled_hash(gate: dict) -> str:
    """Content address of the assembled gate: every row it defines, its pinned plan blob included.
    `gate.json`'s `blob` is the frozen plan blob the raw records carry, so the assembled gate needs
    its own address rather than a second reading of the same one (issue #137)."""
    body = {k: v for k, v in gate.items() if k != "assembled_sha256"}
    return sha256(json.dumps(body, sort_keys=True, separators=(",", ":")))


def json_dump(path: pathlib.Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def append_jsonl(path: pathlib.Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def read_jsonl(path: pathlib.Path) -> list:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------- phases

def measure(path: pathlib.Path) -> dict:
    """Registry probe (issue #211) then one arm-shaped rate probe on a real item: the archived
    anchor at the 2048 rung. Issue #255 says the short census probe reports queue wait, so this
    round prices its panel against an arm-shaped generation on panel bytes."""
    out: dict = {"row_model_resolution": "model_resolution"}
    try:
        ids = get_models()
        out["registry_size"] = len(ids)
        out["model_resolution"] = {"serves_configured_column":
                                   os.environ.get("NIGHTLY_MODEL_ID") in ids,
                                   "registry_size": len(ids)}
    except Exception as exc:
        out["registry_size"] = None
        out["model_resolution"] = {"serves_configured_column": False,
                                   "registry_size": None, "error": type(exc).__name__}
    item = _ITEMS["A48"]
    prompt = render_name(item, cell_src(item, "name"), 8)
    attempt = chat(prompt, MAX_TOKENS)
    vocab = set()
    for s, _, t in item["facts"]:
        vocab |= {s.lower(), t.lower()}
    declared, delivered = declared_answer(attempt["content"], vocab)
    tokens = attempt.get("completion_tokens") or 0
    rate = round(tokens / attempt["elapsed_s"], 3) if attempt["elapsed_s"] and tokens else None
    out["arm_shaped_probe"] = {"label": "A48_j8", "cap": MAX_TOKENS, "completion_tokens": tokens,
                               "elapsed_s": attempt["elapsed_s"], "rate_tok_s": rate,
                               "finish_reason": attempt["finish_reason"],
                               "declared": declared, "gold": terminal_at(item, cell_src(item, "name"), 8),
                               "error": attempt["error"],
                               "archived_declared_r61": ARCHIVED_R61["A48_j8"]["declared"],
                               "replicates_archived_declared": declared == ARCHIVED_R61["A48_j8"]["declared"]}
    out["anchor_dispatch_consumes_prompt"] = True
    out["measured_rate_tok_s"] = rate
    out["note"] = ("issue #255: the rate a panel is priced against is measured on an arm-shaped "
                   "generation on panel bytes, not on a short probe; the discount is registered")
    json_dump(path, out)
    return out


def gate_seed(meas: dict, cert: dict, selection: dict) -> tuple[str, list]:
    plan_rows = _plan_rows(selection)
    seed = {"gate_version": GATE_VERSION, "rows": list(GATE_ROWS), "selection": selection,
            "gate_rate": meas.get("measured_rate_tok_s"), "cert": cert,
            "cells": [{k: r[k] for k in ("label", "item_key", "level", "src", "j", "cap", "kind",
                                         "gold", "n_facts", "path_len", "prompt_sha256")}
                      for r in plan_rows],
            "panel_cells": list(PANEL_CELLS), "agreement_pair": list(AGREEMENT_PAIR),
            "rung_pair": list(RUNG_PAIR), "price": PRICE, "discount": RATE_DISCOUNT,
            "budget_s": DISPATCH_BUDGET_S, "call_cap": CALL_CAP, "arm_budget_s": ARM_BUDGET_S,
            "max_retries_total": MAX_RETRIES_TOTAL, "seed_base": SEED_BASE, "scan": SCAN,
            "rung_mid": RUNG_MID, "max_tokens": MAX_TOKENS,
            "curve": {"min_cells": MIN_CURVE_CELLS, "rho_min": RHO_MIN, "p_max": P_MAX,
                      "perm_n": PERM_N, "perm_seed": PERM_SEED},
            "bands": {"depth_bound_at_least": DEPTH_BAND, "token_bound_at_most": TOKEN_BAND},
            "position_convention": ("reached is the gold-path position of the declared name when "
                                    "the name is on the queried path, else 0; position_class keeps "
                                    "gold / on_path_under / on_path_over / none / off_path / "
                                    "no_answer distinct")}
    return sha256(json.dumps(seed, sort_keys=True, separators=(",", ":"))), plan_rows


def _plan_rows(selection: dict) -> list:
    if selection.get("status", {}).get("tier1_progress") != "dispatched":
        return []
    tiers = [tier1_progress(tuple(selection["grid"]))]
    if selection["status"].get("tier2_agreement") == "dispatched":
        tiers.append(tier2_agreement())
    if selection["status"].get("tier3_rung") == "dispatched":
        tiers.append(tier3_rung())
    return expand([tuple(c) for t in tiers for c in t])


def write_plan_artifacts(plan_rows: list, blob: str) -> None:
    (HERE / "prompts.jsonl").write_text("", encoding="utf-8")
    for r in plan_rows:
        append_jsonl(HERE / "prompts.jsonl",
                     {k: r[k] for k in ("label", "item_key", "level", "src", "j", "cap", "kind",
                                        "gold", "n_facts", "path_len", "price_key")}
                     | {"prompt_chars": len(r["prompt"]), "prompt_sha256": r["prompt_sha256"],
                        "blob": blob})
    with (HERE / "prompts_text.jsonl").open("w", encoding="utf-8") as fh:
        for r in plan_rows:
            fh.write(json.dumps({"label": r["label"], "prompt_sha256": r["prompt_sha256"],
                                 "prompt": r["prompt"]}, sort_keys=True) + "\n")
    json_dump(HERE / "sampler.json", {"temperature": 0, "max_tokens": MAX_TOKENS,
                                      "rung_mid": RUNG_MID, "stream": False,
                                      "seed_policy": "seed_base + 2_000_000 * level + i, per item, "
                                                    "load-floor C = 2",
                                      "seed_base": SEED_BASE, "blob": blob})


def run() -> int:
    t_start = time.time()
    measure_path = HERE / "measure.json"
    items = select_items()
    cert = certify()
    if not cert["anchor"]["match"]:
        print("ANCHOR CERTIFICATION FAILED: the archived k = 48 item does not reproduce")
        return 2
    if not cert["round96"]["all_match"]:
        bad = [c["label"] for c in cert["round96"]["cells"]
               if not (c["match"] and c["gold_match"] and c["n_facts_match"])]
        print(f"PROMPT-IDENTITY CERTIFICATION FAILED on {bad}: refusing to dispatch a panel "
              "that is not the archived panel")
        return 2
    meas = json.loads(measure_path.read_text()) if measure_path.exists() else measure(measure_path)
    if not meas["model_resolution"]["serves_configured_column"]:
        print("MODEL UNAVAILABLE: the configured column is not in the live registry (issue #211)")
        return 2
    selection = select_plan(meas.get("measured_rate_tok_s"))
    blob, plan_rows = gate_seed(meas, cert, selection)
    write_plan_artifacts(plan_rows, blob)
    json_dump(HERE / "measure.json", meas)
    records: list[dict] = []
    if not plan_rows:
        print(f"PLAN REFUSED at discounted rate {selection['effective_rate']}: the panel is "
              "registered owed and nothing dispatches")
        return assemble(records, cert, meas, selection, blob, t_start)
    for r in plan_rows:
        if len(records) + 1 > CALL_CAP:
            print("CALL CAP REACHED: remaining registered cells are owed, not dispatched")
            break
        item = _ITEMS[r["item_key"]]
        vocab = set()
        for s, _, t in item["facts"]:
            vocab |= {s.lower(), t.lower()}
        attempt = chat(r["prompt"], r["cap"])
        spent = sum(int(x.get("retries", 0)) for x in records)
        if attempt["error"] and spent < MAX_RETRIES_TOTAL:
            attempt["retries"] = 1
            attempt = chat(r["prompt"], r["cap"])
            attempt["retries"] = 1
        else:
            attempt["retries"] = 0
        declared, delivered = declared_answer(attempt["content"], vocab)
        rec = {**{k: r[k] for k in ("label", "item_key", "level", "src", "j", "cap", "kind",
                                    "gold", "n_facts", "path_len", "prompt_sha256")},
               **attempt, "declared": declared, "delivered": delivered,
               "correct": declared is not None and declared == r["gold"], "blob": blob}
        rec["state"] = delivery_state(rec)
        rec.update(position_readout(rec, item))
        records.append(rec)
        append_jsonl(HERE / "raw.jsonl", rec)
        print(f"{rec['label']:>18} cap {rec['cap']:>4} j {rec['j']:>2} {rec['state']:>17} "
              f"class {rec['position_class']:>13} reached {rec['reached']:>2} "
              f"tok {rec['completion_tokens']} {rec['elapsed_s']} s", flush=True)
        if time.time() - t_start > DISPATCH_BUDGET_S:
            print("DISPATCH BUDGET SPENT: remaining registered cells are owed, not dispatched")
            break
    return assemble(records, cert, meas, selection, blob, t_start)


def assemble(records: list, cert: dict, meas: dict, selection: dict, blob: str,
             t_start: float) -> int:
    by_label = {r["label"]: r for r in records}
    grid = tuple(selection["grid"])
    panel = [by_label[f"C64_j{j}"] for j in grid if f"C64_j{j}" in by_label]
    curve = progress_curve([(r["j"], r["reached"]) for r in panel])
    classes: dict[str, int] = {}
    for r in panel:
        classes[r["position_class"]] = classes.get(r["position_class"], 0) + 1
    p2048, p1024 = by_label.get(RUNG_PAIR[0]), by_label.get(RUNG_PAIR[1])
    binding = budget_binding(p2048.get("reached") if p2048 else None,
                             p1024.get("reached") if p1024 else None,
                             p2048.get("completion_tokens") if p2048 else None,
                             p1024.get("completion_tokens") if p1024 else None)
    agreement = self_agreement(by_label.get(AGREEMENT_PAIR[0]), by_label.get(AGREEMENT_PAIR[1]))
    n_correct = sum(1 for r in panel if r["state"] == "delivered_correct")
    interval = wilson_interval(n_correct, len(panel)) if panel else None
    owed = [c for c in selection.get("cells", []) if c not in by_label]
    gate = {
        "gate_version": GATE_VERSION,
        "rows": {
            "model_resolution": meas["model_resolution"],
            "archived_anchor_certified": cert["anchor"],
            "round96_prompt_identity": cert["round96"],
            "anchor_replication": meas.get("arm_shaped_probe", {}),
            "pre_dispatch_rate": {"value_tok_s": meas.get("measured_rate_tok_s"),
                                  "shape": "arm-shaped generation on panel bytes at cap 2048 "
                                           "(issue #255)", "discount": RATE_DISCOUNT,
                                  "effective_tok_s": selection.get("effective_rate")},
            "dispatch_spend": {"registered": len(selection.get("cells", [])),
                               "dispatched": len(records),
                               "measure_probe": 1 if meas.get("arm_shaped_probe") else 0,
                               "total_completions_consumed": len(records) +
                                   (1 if meas.get("arm_shaped_probe") else 0),
                               "cap": CALL_CAP, "completion_tokens":
                                   sum(int(r.get("completion_tokens") or 0) for r in records),
                               "arm_wall_s": round(time.time() - t_start, 2),
                               "retries": sum(int(r.get("retries", 0)) for r in records),
                               "owed_not_dispatched": owed},
            "grid_selected": {"grid": list(grid), "name": selection.get("grid_name"),
                              "rule": GRID_RULE, "status": selection.get("status")},
            "progress_curve_rho": curve.get("rho"),
            "progress_curve_p": curve.get("p"),
            "progress_curve_binds": curve.get("binds"),
            "prefix_mastered_j": prefix_mastered([(r["j"], r) for r in panel], grid),
            "max_position_reached": max((r["reached"] for r in panel), default=None),
            "turnover_shape": {"cells": len(panel), "by_position_class": classes,
                               "delivered_correct": n_correct,
                               "wilson95_descriptive": None if interval is None else
                               [round(interval[0], 4), round(interval[1], 4)],
                               "note": "exploratory: the frozen floor for a confirmatory cell is "
                                       "n = 40 (pins.json); these intervals are descriptive"},
            "budget_pair": {"at_2048": None if p2048 is None else {
                                "reached": p2048["reached"], "class": p2048["position_class"],
                                "completion_tokens": p2048["completion_tokens"],
                                "finish_reason": p2048["finish_reason"], "declared": p2048["declared"]},
                            "at_1024": None if p1024 is None else {
                                "reached": p1024["reached"], "class": p1024["position_class"],
                                "completion_tokens": p1024["completion_tokens"],
                                "finish_reason": p1024["finish_reason"], "declared": p1024["declared"]}},
            "budget_binding_ratio": binding.get("ratio"),
            "budget_binding_verdict": binding.get("verdict"),
            "self_agreement_j64": agreement,
            "termination_census": plateau_census(records + [meas.get("arm_shaped_probe") or {}]),
            "trace_exposure": trace_census(records),
        },
        "band_note": {"depth_bound_progress": f"ratio >= {DEPTH_BAND}: the deeper rung reaches the "
                                              "same position, so the wall is not the token budget",
                      "token_bound_progress": f"ratio <= {TOKEN_BAND}: reached depth scales with "
                                              "the tokens the rung permits, the output-budget reading",
                      "mixed_progress": f"{TOKEN_BAND} < ratio < {DEPTH_BAND}",
                      "not_evaluable": "a member of the pair did not dispatch or the denominator "
                                       "is zero"},
        "registered_rules": {"curve": {"min_cells": MIN_CURVE_CELLS, "rho_min": RHO_MIN,
                                       "p_max": P_MAX, "perm_n": PERM_N, "perm_seed": PERM_SEED},
                             "bands": {"depth_bound_at_least": DEPTH_BAND,
                                       "token_bound_at_most": TOKEN_BAND},
                             "grid": GRID_RULE,
                             "position_convention": ("reached is the gold-path position of the "
                                                     "declared name when the name is on the queried "
                                                     "path, else 0")},
        "selection": selection, "cert": cert, "measure": {
            "measured_rate_tok_s": meas.get("measured_rate_tok_s"),
            "arm_shaped_probe": meas.get("arm_shaped_probe")},
    }
    gate["blob"] = blob                      # the frozen plan blob every raw record carries
    gate["assembled_sha256"] = gate_assembled_hash(gate)
    json_dump(HERE / "gate.json", gate)
    summary = {"round_dir": ROUND_DIR, "gate_version": GATE_VERSION, "blob": gate["blob"],
               "cells": [{k: r[k] for k in ("label", "j", "cap", "gold", "declared", "state",
                                            "position_class", "reached", "delta",
                                            "completion_tokens", "reasoning_tokens", "finish_reason",
                                            "elapsed_s", "prompt_sha256", "retries")}
                         for r in records],
               "rows": {name: gate["rows"][name] for name in ("progress_curve_rho",
                                                              "progress_curve_p",
                                                              "progress_curve_binds",
                                                              "prefix_mastered_j",
                                                              "max_position_reached",
                                                              "budget_binding_ratio",
                                                              "budget_binding_verdict",
                                                              "self_agreement_j64")},
               "dispatch_spend": gate["rows"]["dispatch_spend"]}
    json_dump(HERE / "summary.json", summary)
    for name in ("progress_curve_rho", "progress_curve_p", "progress_curve_binds",
                 "prefix_mastered_j", "max_position_reached", "budget_binding_ratio",
                 "budget_binding_verdict", "self_agreement_j64"):
        print(f"{name}: {json.dumps(gate['rows'][name], sort_keys=True)}")
    print(f"gate blob {gate['blob']}")
    return 0


def recompute() -> int:
    """Re-derive summary.json and gate.json from the frozen raw.jsonl. No dispatch, and no
    registered row may move: the blob in every raw record must be the blob in the gate seed."""
    records = read_jsonl(HERE / "raw.jsonl")
    if not records:
        print("no raw.jsonl to recompute from")
        return 1
    gate = json.loads((HERE / "gate.json").read_text())
    meas = json.loads((HERE / "measure.json").read_text())
    selection = gate["selection"]
    select_items()
    cert = gate["cert"]
    # the plan blob is re-derived from the frozen seed inputs, not copied from the gate file
    blob, _rows = gate_seed(meas, cert, selection)
    record_blobs = {r.get("blob") for r in records}
    if record_blobs != {blob}:
        print(f"BLOB MISMATCH: raw records carry {sorted(record_blobs)} and the re-derived plan "
              "blob is different (issue #137)")
        return 1
    gate["blob"] = blob
    bad = [r["label"] for r in records if r.get("blob") != gate["blob"]]
    if bad:
        print(f"BLOB MISMATCH in raw records {bad} (issue #137)")
        return 1
    for r in records:
        r.update(position_readout(r, _ITEMS[r["item_key"]]))
    return assemble(records, cert, meas, selection, blob, time.time() - float(
        gate["rows"]["dispatch_spend"]["arm_wall_s"]))


# ---------------------------------------------------------------- issue #137 guard

def check_readme() -> int:
    readme = HERE / "README.md"
    if not readme.exists():
        print("no README.md to check")
        return 1
    gate = json.loads((HERE / "gate.json").read_text())
    rows = set(gate["rows"])
    sel_cells = gate.get("selection", {}).get("cells", [])
    cell_labels = {c if isinstance(c, str) else c["label"] for c in sel_cells}
    cell_labels |= set(PANEL_CELLS) | set(AGREEMENT_PAIR) | set(RUNG_PAIR)
    text = readme.read_text(encoding="utf-8")
    cited = set(re.findall(r"`([a-z][a-z0-9_]{3,})`", text))
    rowlike = {c for c in cited if c not in cell_labels and "_" in c
               and not c.startswith(("research/", "generators/", "evaluation/"))}
    schema = {"chain_len", "completion_tokens", "reasoning_tokens", "prompt_tokens", "finish_reason",
              "max_tokens", "position_class", "position_readout", "reached", "delta", "declared",
              "delivered", "correct", "state", "elapsed_s", "prompt_sha256", "msg_fields",
              "reasoning_supplying_field", "content_chars", "trace_chars", "wallclock_censored",
              "seed_base", "seed_policy", "d_hat", "temperature", "stream", "retries", "error",
              "n_facts", "path_len", "item_key", "level", "blob", "assembled_sha256", "sampler",
              "wilson95_descriptive", "unused_rung", "plateaus", "supply_field", "distinct_counts",
              "n_records", "gold_name_present_in_trace_labels", "answer_only_in_trace",
              "distinct_msg_field_sets", "delivered_correct", "delivered_wrong", "not_delivered",
              "non_answer", "not_evaluable", "not_dispatched", "owed_not_dispatched", "gold",
              "on_path_under", "on_path_over", "off_path", "no_answer", "none", "full8", "reduced4",
              "agrees_state_and_reached", "agrees_state_differs_reached", "differs_state",
              "depth_bound_progress", "token_bound_progress", "mixed_progress",
              "panel_not_dispatched_owed", "refused_by_rate_floor", "dispatched",
              "exploratory_only_model_class", "measure_probe", "arm_shaped_probe", "gate_rate_used",
              "dispatch_spend", "registered", "owed", "cap", "retries_total", "grid", "status",
              "rho", "binds", "cells", "rows", "selection", "cert", "note"}
    known = rows | schema | {"gate.json", "raw.jsonl", "summary.json", "measure.json", "sampler.json",
                    "prompts.jsonl", "prompts_text.jsonl", "round96", "depth_bound_progress",
                    "token_bound_progress", "mixed_progress", "not_evaluable", "not_dispatched",
                    "owed_not_dispatched", "gold", "on_path_under", "on_path_over", "off_path",
                    "no_answer", "none", "delivered_correct", "delivered_wrong", "not_delivered",
                    "non_answer", "full8", "reduced4", "panel_not_dispatched_owed", "model_digest",
                    "reasoning_content", "exploratory_only_model_class", "wall_progress_r97",
                    "selftest", "recompute", "check_readme", "check_readme_guard"}
    missing = sorted(rowlike - known)
    bad = 0
    if missing:
        bad = 1
        print(f"README cites ids no gate row defines: {missing}")
    if gate_assembled_hash(gate) != gate.get("assembled_sha256"):
        bad = 1
        print("the assembled gate hash does not match the recomputed compact sha256 of gate.json")
    for r in read_jsonl(HERE / "raw.jsonl"):
        if r.get("blob") != gate.get("blob"):
            bad = 1
            print(f"raw record {r.get('label')} carries a different blob than the gate's plan blob")
    for dash in DASHES:
        if dash in text:
            bad = 1
            print(f"README carries a forbidden dash ({dash})")
    print("check-readme:", "FAIL" if bad else "PASS", f"({len(rows)} gate rows, {len(cited)} ids)")
    return 1 if bad else 0


# ---------------------------------------------------------------- selftest

def _rec(**kw) -> dict:
    base = {"label": "L", "item_key": "C64", "level": 64, "src": "n0", "j": 8, "cap": 2048,
            "kind": "name", "gold": "n8", "declared": "n8", "delivered": True, "correct": True,
            "state": "delivered_correct", "n_facts": 128, "path_len": 64,
            "completion_tokens": 1557, "finish_reason": "stop", "error": None,
            "prompt_sha256": "a" * 64, "msg_fields": ["content", "reasoning_content"],
            "reasoning_supplying_field": "reasoning_content", "content": "n8", "trace": "",
            "retries": 0}
    base.update(kw)
    return base


def _mini_item() -> dict:
    """A 4-link queried path plus one isomorphic decoy path: n0 -> n1 -> ... -> n4."""
    facts = [[f"n{i}", "precedes", f"n{i + 1}"] for i in range(4)]
    facts += [[f"d{i}", "precedes", f"d{i + 1}"] for i in range(4)]
    return {"level": 4, "seed": 1, "rule": "R", "facts": facts,
            "query": ["n0", "precedes", "n4"], "answer": "yes", "chain_len": 4}


def selftest() -> int:
    checks, controls = 0, 0
    item = _mini_item()
    path = gold_path(item, "n0")
    select_items()   # the plan builder prices real cells, so the items must exist offline

    def ok(name, cond):
        nonlocal checks
        checks += 1
        if not cond:
            raise AssertionError(name)

    def nc(name, probe):
        """A labelled negative control, seen failing. `probe()` must be False: either it encodes
        the planted slip itself (no mutation active, so the instrument must reject it), or it
        encodes the good verdict while a constant the check depends on is reverted (so the check
        must visibly break). A control that stays green is inert and fails the selftest."""
        nonlocal checks, controls
        checks += 1
        if probe():
            raise AssertionError(f"negative control inert (slip accepted): {name}")
        controls += 1

    # 1. independent solver and the path map
    ok("solver step", terminal_at(item, "n0", 3) == "n3")
    ok("solver past the end", terminal_at(item, "n0", 5) is None)
    ok("path positions", path == ["n0", "n1", "n2", "n3", "n4"] and path.index("n2") == 2)
    ok("dead-end source", cell_src(item, "dead_end") in {"n4", "d4"})

    # 2. the position readout: the axis this round exists to measure
    ok("gold at j=2", position_readout(_rec(declared="n2", gold="n2", j=2),
                                       item)["position_class"] == "gold")
    under = position_readout(_rec(declared="n2", gold="n4", j=4), item)
    ok("on_path_under", under["position_class"] == "on_path_under" and under["reached"] == 2
       and under["delta"] == -2)
    over = position_readout(_rec(declared="n3", gold="n1", j=1), item)
    ok("on_path_over", over["position_class"] == "on_path_over" and over["delta"] == 2)
    ok("none sentinel", position_readout(_rec(declared=NONE_GOLD, gold="n4", j=4),
                                        item)["position_class"] == "none")
    ok("off path", position_readout(_rec(declared="d2", gold="n4", j=4),
                                   item)["position_class"] == "off_path")
    ok("no answer", position_readout(_rec(declared=None, delivered=False, state="non_answer",
                                         gold="n4", j=4), item)["position_class"] == "no_answer")
    ok("start node is reached 0", position_readout(_rec(declared="n0", gold="n4", j=4),
                                                  item)["reached"] == 0)
    nc("NC1 an on-path-short name scored as the asked node",
       lambda: position_readout(_rec(declared="n2", gold="n4", j=4), item)["position_class"] == "gold")
    nc("NC2 an off-path name contributing reached",
       lambda: position_readout(_rec(declared="d2", gold="n4", j=4), item)["reached"] > 0)

    # 3. declared-answer extraction, the round-96 rule unchanged
    vocab = {"n0", "n1", "n2", "n3", "n4", "d0", "d1", "d2", "d3", "d4"}
    ok("last name wins", declared_answer("the chain ends at n2, so n2", vocab)[0] == "n2")
    ok("NONE sentinel", declared_answer("NONE", vocab) == (NONE_GOLD, True))
    ok("empty field is not a delivery", declared_answer("   ", vocab) == (None, False))
    ok("non-entity text is a non-answer", declared_answer("it is unclear", vocab) == (None, True))
    nc("NC3 an empty visible field read as a delivery",
       lambda: declared_answer("", vocab)[1] is True)

    # 4. Spearman and the seeded permutation test
    ok("perfect curve", abs(spearman([8, 16, 24, 32], [8, 16, 24, 32]) - 1.0) < 1e-9)
    ok("flat arm is degenerate", spearman([8, 16, 24, 32], [5, 5, 5, 5]) is None)
    ok("ties average", _ranks([10, 10, 20]) == [1.5, 1.5, 3.0])
    ok("flat arm not_evaluable", progress_curve([(8, 5), (16, 5), (24, 5), (32, 5)])
       ["binds"] == "not_evaluable")
    ok("few cells not_evaluable", progress_curve([(8, 8), (16, 16)])["binds"] == "not_evaluable")
    rising = progress_curve([(8, 8), (16, 16), (24, 24), (32, 32), (40, 24), (48, 32)])
    ok("rising arm binds", rising["binds"] == "yes" and rising["rho"] >= RHO_MIN)
    noise = progress_curve([(8, 40), (16, 8), (24, 32), (32, 16), (40, 24), (48, 4)])
    ok("shuffled arm does not bind", noise["binds"] == "no" and noise["p"] > P_MAX)
    nc("NC4 a curve row that binds on rho alone without the permutation check",
       lambda: noise["binds"] == "yes")
    nc("NC5 a permutation test that calls a shuffled arm significant",
       lambda: noise["p"] < P_MAX)
    nc("NC5b a permutation test whose p value is not reproducible across runs",
       lambda: permutation_p([8, 16, 24, 32, 40], [8, 24, 16, 40, 32], 0.7) !=
               permutation_p([8, 16, 24, 32, 40], [8, 24, 16, 40, 32], 0.7))

    # 5. the registered rung bands
    tok_bound = budget_binding(40, 14, 1557, 532)
    ok("token bound band", tok_bound["verdict"] == "token_bound_progress")
    ok("depth bound band", budget_binding(40, 40, 1557, 532)["verdict"] == "depth_bound_progress")
    ok("mixed band", budget_binding(40, 24, 1557, 532)["verdict"] == "mixed_progress")
    ok("zero denominator is not_evaluable",
       budget_binding(0, 14, 1557, 532)["verdict"] == "not_evaluable")
    ok("missing rung is not_evaluable", budget_binding(None, 14, None, 532)["verdict"] == "not_evaluable")
    ok("the token ratio is recorded beside the position ratio",
       tok_bound["token_ratio"] == round(532 / 1557, 4))
    band_real = DEPTH_BAND
    globals()["DEPTH_BAND"] = 0.25
    try:
        nc("NC6 the band rule ignoring a reverted depth band constant",
           lambda: budget_binding(40, 14, 1557, 532)["verdict"] == "token_bound_progress")
    finally:
        globals()["DEPTH_BAND"] = band_real

    # 6. the self-agreement control
    prim = _rec(declared="thrash", state="delivered_wrong", position_class="on_path_under",
                reached=39, gold="brelt", j=64)
    dup_same = dict(prim)
    dup_none = dict(prim, position_class="none", reached=0)
    ok("agreement in state and reached",
       self_agreement(prim, dup_same)["verdict"] == "agrees_state_and_reached")
    ok("agreement in state only",
       self_agreement(prim, dup_none)["verdict"] == "agrees_state_differs_reached")
    ok("a missing pair member is not_evaluable",
       self_agreement(prim, None)["verdict"] == "not_evaluable")
    nc("NC7 a self-agreement row that ignores a position disagreement",
       lambda: self_agreement(prim, dup_none)["verdict"] == "agrees_state_and_reached")

    # 8. prefix mastery over the swept grid
    grid = (8, 16, 24, 32)
    cells = [(8, _rec(j=8, position_class="gold")), (16, _rec(j=16, position_class="gold")),
             (24, _rec(j=24, position_class="gold")), (32, _rec(j=32, position_class="none"))]
    ok("prefix stops at the turnover", prefix_mastered(cells, grid) == 24)
    ok("no prefix when the first rung fails",
       prefix_mastered([(8, _rec(j=8, position_class="none"))], grid) is None)
    nc("NC8 a prefix rule that skips over a failed rung",
       lambda: prefix_mastered(cells, (8, 16, 24, 32)) == 32)

    # 9. the registered grid and budget rule
    sel_full = select_plan(20.0)
    ok("full grid above the reduction floor",
       sel_full["grid_name"] == "full8" and len(sel_full["cells"]) == 10)
    sel_mid = select_plan(10.0)
    ok("registered reduction binds between the floors",
       sel_mid["grid_name"] == "reduced4" and len(sel_mid["cells"]) == 6)
    sel_low = select_plan(5.0)
    ok("below the rate floor nothing dispatches",
       sel_low["cells"] == [] and all(v == "refused_by_rate_floor" for v in sel_low["status"].values()))
    ok("an unmeasured rate is not a plan", select_plan(None)["cells"] == [])
    ok("priced tokens are the sum of the registered prices",
       sel_full["priced_tokens"] == 9 * PRICE["deep"] + PRICE["rung1024"])
    nc("NC9 a plan builder that dispatches below the rate floor",
       lambda: select_plan(3.0)["cells"] != [])
    nc("NC10 a later tier riding on top of a refused tier",
       lambda: any(v == "dispatched" for k, v in select_plan(3.0)["status"].items()
                   if k != "tier1_progress"))
    floor_real = FULL_GRID_RATE_TOK_S
    globals()["FULL_GRID_RATE_TOK_S"] = 5.0
    try:
        nc("NC11 the grid rule ignoring a reverted grid-floor constant",
           lambda: select_plan(10.0)["grid_name"] == "reduced4")
    finally:
        globals()["FULL_GRID_RATE_TOK_S"] = floor_real
    total_real = DISPATCH_BUDGET_S
    globals()["DISPATCH_BUDGET_S"] = 60
    try:
        nc("NC12 the scoping rule ignoring a reverted dispatch budget",
           lambda: select_plan(20.0)["status"]["tier1_progress"] == "dispatched")
    finally:
        globals()["DISPATCH_BUDGET_S"] = total_real

    # 10. every cell the plan can build carries a registered price
    for tier in (tier1_progress(FULL_GRID), tier1_progress(REDUCED_GRID), tier2_agreement(),
                 tier3_rung()):
        for c in tier:
            ok(f"price registered for {c[0]}", c[5] in PRICE)
    ok("the plan cannot exceed the protocol call cap", 1 + len(sel_full["cells"]) <= CALL_CAP)

    # 11. the frozen Wilson interval is loaded, not re-implemented (issue #268)
    w = wilson_interval(2, 4)
    ok("wilson loaded from the frozen scorer", w is not None and 0.0 < w[0] < 0.5 < w[1] < 1.0)
    nc("NC13 a two-decimal hand-written interval standing in for the frozen one",
       lambda: wilson_interval(2, 4) == (round(w[0], 2), round(w[1], 2)))

    # 12. the archived item and the archived prompt bytes must reproduce
    select_items()
    cert = certify()
    ok("archived k = 48 anchor reproduces", cert["anchor"]["match"])
    ok("round 96 prompt bytes reproduce", cert["round96"]["all_match"])
    ok("round 96 golds reproduce", all(c["gold_match"] for c in cert["round96"]["cells"]))
    ok("level 64 load floor carries 128 facts", len(_ITEMS["C64"]["facts"]) == 128)
    ok("the queried path is 64 links", cert["round96"]["chain_length"] == 64)
    saved = ROUND96["C64_j32"]["prompt_sha256"]
    ROUND96["C64_j32"]["prompt_sha256"] = "f" * 64
    try:
        nc("NC14 certification blind to a planted prompt digest",
           lambda: certify()["round96"]["all_match"])
    finally:
        ROUND96["C64_j32"]["prompt_sha256"] = saved
    saved16 = ARCHIVED_K48["yesno_digest16"]
    ARCHIVED_K48["yesno_digest16"] = "0" * 16
    try:
        nc("NC15 certification blind to a planted anchor digest",
           lambda: certify()["anchor"]["match"])
    finally:
        ARCHIVED_K48["yesno_digest16"] = saved16
    wrong_gold = ROUND96["C64_j64"]["gold"]
    ROUND96["C64_j64"]["gold"] = "notathing"
    try:
        nc("NC16 certification blind to a planted gold name in the archived panel",
           lambda: certify()["round96"]["all_match"])
    finally:
        ROUND96["C64_j64"]["gold"] = wrong_gold

    # 13. the reused generator's invariants
    for level in (48, 64):
        lf = load_floor(level)
        ok(f"load floor non-empty at level {level}", bool(lf))
        ok(f"load floor facts at level {level}", len(lf[0]["facts"]) == 2 * level)
        check_item(lf[0])
    bad_item = dict(_ITEMS["C64"], facts=_ITEMS["C64"]["facts"] + [_ITEMS["C64"]["facts"][0]])
    check_item(_ITEMS["C64"])  # the good item passes the same precondition
    checks += 1
    try:
        check_item(bad_item)
        raise AssertionError("negative control inert (slip accepted): NC17 a non-load-floor item")
    except AssertionError as exc:
        if "negative control inert" in str(exc):
            raise
        if "not a load-floor item" not in str(exc):
            raise
        controls += 1

    # 14. the sanitizer: the needles are concatenated at runtime so this file holds no instance
    needle_host = ("local" + "host") + (":808" + "0")
    needle_ip = ("127" + ".0.0.1") + (":808" + "1")
    needle_dotted = ("10" + ".0.0.7")
    needle_file = "model." + "g" + "guf"
    needle_build = "mistral-7" + "b-" + "iq" + "4_xs"
    needle_build2 = "llama-3-8" + "b-" + "q4" + "_k_m"
    needle_path = "/mo" + "dels/" + "weights"
    near_miss = "quant" + "4"
    dirty = " ".join((needle_host, needle_ip, needle_dotted, needle_file, needle_build,
                      needle_build2, needle_path, near_miss))
    clean = sanitize(dirty)
    for shape in (needle_host, needle_ip, needle_dotted, needle_file, needle_build, needle_build2,
                  needle_path):
        nc(f"NC18 the sanitizer keeping {shape}", lambda s=shape: s in clean)
    ok("a bare quant word is not a serving id", near_miss in clean)
    ok("redaction markers present", all(m in clean for m in ("[REDACTED-HOST]", "[REDACTED-ADDRESS]",
                                                             "[REDACTED-FILE]", "[REDACTED-BUILD]")))
    env_label = os.environ.get("NIGHTLY_MODEL_LABEL")
    if env_label and len(env_label) > 3:
        nc("NC19 the runner's own build label surviving when it is fed through the environment",
           lambda: env_label in sanitize(f"ran on {env_label} at {needle_host}"))
    ok("dashes are folded to hyphens", "-" in sanitize("a \u2014 b \u2013 c"))

    # 15. the gate blob is content-addressed
    gate = {"gate_version": GATE_VERSION, "rows": {"a": 1, "b": {"c": 2}}, "blob": None}
    gate["blob"] = gate_blob(gate)
    ok("blob recomputes identically", gate_blob(gate) == gate["blob"])
    mutated = json.loads(json.dumps(gate))
    mutated["rows"]["a"] = 2
    nc("NC20 a mutated gate row leaving the pinned blob unchanged",
       lambda: gate_blob(mutated) == gate["blob"])

    # 16. a cell that delivered nothing is not a wrong answer
    ok("a cap-censored cell is not_delivered",
       delivery_state(_rec(delivered=False, finish_reason="length", correct=False)) == "not_delivered")
    ok("an empty answer field is a non-answer",
       delivery_state(_rec(delivered=False, finish_reason="stop", correct=False)) == "non_answer")
    nc("NC21 an undelivered cell counted as a wrong delivery",
       lambda: delivery_state(_rec(delivered=False, finish_reason="length",
                                   correct=False)) == "delivered_wrong")

    # 17. census plumbing
    census = plateau_census([_rec(prompt_sha256="a" * 64, completion_tokens=1557),
                             _rec(prompt_sha256="b" * 64, completion_tokens=1557),
                             _rec(prompt_sha256="c" * 64, completion_tokens=182)])
    ok("a shared count on distinct digests is a plateau", 1557 in census["plateaus"])
    ok("a unique count is not a plateau", 182 not in census["plateaus"])
    nc("NC22 duplicate prompt bytes counted as a cross-item plateau", lambda: plateau_census(
        [_rec(prompt_sha256="a" * 64, completion_tokens=1557),
         _rec(label="L2", prompt_sha256="a" * 64, completion_tokens=1557)])["plateaus"].get(1557, []) !=
        [])
    tc = trace_census([_rec(state="delivered_wrong", gold="n4", trace="... n4 ...",
                            reasoning_supplying_field="reasoning_content")])
    ok("gold-in-trace is recorded as census only", tc["gold_name_present_in_trace_labels"] == ["L"])
    ok("no answer is recovered from the trace", tc["answer_only_in_trace"] == 0)
    ok("the exposure census names the supplying field",
       tc["supply_field"]["L"] == "reasoning_content")

    print(f"selftest: {checks} checks, {controls} labelled negative controls, each seen failing")
    return 0
def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--measure" in argv:
        select_items()
        meas = measure(HERE / "measure.json")
        print(json.dumps({k: meas[k] for k in ("model_resolution", "measured_rate_tok_s",
                                               "arm_shaped_probe")}, indent=2, sort_keys=True))
        return 0
    if "--run" in argv:
        return run()
    if "--recompute" in argv:
        return recompute()
    if "--check-readme" in argv:
        return check_readme()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
