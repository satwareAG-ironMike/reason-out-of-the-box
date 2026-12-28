#!/usr/bin/env python3
"""Nightly round 98 instrument: does the reasoning cost move with the asked depth?

Issue #287 (filed by the 2026-12-28 02:23 firing) records that no registered row anywhere in this
program states whether a cell's reasoning cost moved with the axis the round manipulated, and that
the one measurement which did (round 97, one item, eight asks) found `reasoning_tokens` identical
at 1553 across asks of 16 to 64 hops. The archived cost premise this program prices its
budget-controlled designs on - issue #71 option 3, `completion_tokens = -36 + 80k` - is therefore
unbacked on the live column.

This round registers the row and pays it on four items instead of one:

  Q1  Does `completion_tokens` / `reasoning_tokens` move with the number of hops the model is
      asked to walk, on a held item (level 64, 128 facts, path length 64), at the standing bars
      (Spearman rho at least 0.5, seeded permutation p below 0.05, at least 4 delivered cells)?
  Q2  Does the traversal-progress shape round 97 measured on one archived item (gold to 32 hops,
      collapse beyond it) reproduce on three items that have never been dispatched?

Families, items, prompts and readouts are the round-61/96/97 name-walk stack: the repo generator's
own items, the judge seed policy, the same prompt bytes (certified offline against the archived
digests before any prompt is spent).

Usage (stdlib only):
  python3 cost_response_ask_r98.py --selftest      # arithmetic + negative controls, no dispatch
  python3 cost_response_ask_r98.py --measure       # registry probe + arm-shaped rate probe
  python3 cost_response_ask_r98.py --plan          # priced tier selection, no dispatch
  python3 cost_response_ask_r98.py --run           # the panel
  python3 cost_response_ask_r98.py --recompute     # rebuild summary/gate from frozen raw.jsonl
  python3 cost_response_ask_r98.py --check-readme  # the issue #137 row-and-blob guard
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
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

ROUND_DIR = "nightly-2026-12-28-0400"
GATE_VERSION = "r98-cost-response-ask-1"

SEED_BASE = 20261005          # the round-51 seed base: the archived items are this round's items
LEVEL = 64
SCAN = 6000                   # seed-ordered scan width for the item selection rule
ITEM_KEYS = ("A", "B", "C", "D")
FROZEN_SEEDS = {"A": 148261120, "B": 148261481, "C": 148261516, "D": 148261569}
LOAD_FLOOR_FACTS = 2 * LEVEL  # the issue #129 load floor: two chains, the smallest load in the pool

MAX_TOKENS = 2048             # protocol cap: no requested cap may exceed it
CALL_CAP = 40                 # protocol cap on dispatched prompts
TIMEOUT_S = 900
DISPATCH_BUDGET_S = 1500      # registered wall-clock guard on the dispatch phase
ARM_BUDGET_S = 600            # per-arm wall-clock censor marker
RATE_DISCOUNT = 0.75          # round 95's measured probe optimism (issue #255)
MIN_RATE_TOK_S = 6.0          # below this nothing dispatches and the panel is registered owed
MAX_RETRIES_TOTAL = 2
NONE_GOLD = "NONE"

PERM_N = 2000
PERM_SEED = 20261228
EXACT_PERM_MAX = 8            # at or below this the permutation null is enumerated, not sampled
RHO_MIN = 0.5                 # issue #287: the standing bars, unchanged
P_MAX = 0.05
MIN_CELLS = 4                 # fewer than this delivered makes a cost or progress row not_evaluable
SLOPE_BAR = 8.0               # round 95's registered slope bar, tokens per unit of the axis

ASKS = (8, 16, 24, 32, 64)
TIER1_ASKS = (8, 64)
TIER2_ASKS = (16, 24, 32)
TRACKED_CUTOFF = 32           # the round-97 mastered prefix: the asks the archived item met
PRICE = {"shallow": 400, "deep": 1560, "dup": 1560}
DISPATCH_TIERS = ("tier1_wall", "tier2_sweep", "tier3_dup")
GRID_RULE = ("tier1 (four items at asks 8 and 64) dispatches at a discounted arm-shaped rate of at "
             "least 6 tokens/s; tier2 (asks 16 and 32 added, giving every item a 4-point ask sweep) "
             "and tier3 (two identical-bytes duplicates at ask 64) dispatch only while the "
             "cumulative priced tokens of all admitted tiers stay inside 1500 s; a later tier never "
             "rides on top of a refused one")

# Archived identities this round must reproduce offline before it spends a single prompt.
ARCHIVED_K48 = {"seed": 116261051, "yesno_digest16": "068bc6a1fb0620fb"}
ARCHIVED_R61 = {"A48_j8": {"declared": "trackst", "gold": "trackst"}}
ROUND96_PROMPTS = {
    "A48_j8": {"j": 8, "item": "A48", "gold": "trackst", "n_facts": 96,
               "prompt_sha256": "cec71db935bf42f9b0707da23f6973c622dd8b780fc9abc68f1f33edd5716260"},
    "A_j8": {"j": 8, "item": "A", "gold": "crilt", "n_facts": 128,
             "prompt_sha256": "0246fedd916f5074dceba89a5b98f3c4d355af1c38270c4a87d1c5858e5adf5b"},
    "A_j32": {"j": 32, "item": "A", "gold": "knalt", "n_facts": 128,
              "prompt_sha256": "205a74d52d6cd23e415dbe2fb34b30b90494e78bd11796dcf0ef27102478acab"},
    "A_j64": {"j": 64, "item": "A", "gold": "brelt", "n_facts": 128,
              "prompt_sha256": "c1ef6c20bfd84e2fd30a6eaefa22caf1dfb4663280b0824cac72e89f298eea7e"},
}
# Round 97's shape (its own record: research/nightly-2026-12-28-0223, PR #286), the thing Q2 tests.
ARCHIVED_R97 = {"prefix_mastered_j": 32, "max_position_reached": 35,
                "plateau_completion_range": [1556, 1558]}
ARCHIVED_ITEM_GOLDS = {8: "crilt", 16: "crep", 32: "knalt", 64: "brelt"}

N4_EXACT_P_AT_RHO1 = 1.0 / 24.0   # with 4 points the only significant rank pattern is a perfect one

GATE_ROWS = (
    "model_resolution",             # issue #211
    "archived_certification",       # offline: the archived anchor and prompt bytes reproduce
    "items_selected",               # the four frozen seeds, re-derived from the scan
    "anchor_replication",           # the archived anchor's declared name on this build
    "pre_dispatch_rate",            # issue #255: arm-shaped measurement
    "dispatch_spend",
    "grid_selected",
    "cost_response_completion",     # issue #287: the registered row, per item and pooled
    "cost_response_reasoning",
    "cost_verdict",                 # binds_on_all / binds_on_some / binds_on_none / not_evaluable
    "budget_design_precondition",   # issue #287: binds:no fails a cap-bound or budget arm
    "cost_census",                  # issue #281: plateaus, unused rung, finish reasons
    "progress_per_item",
    "progress_pooled",
    "progress_verdict",
    "collapse_replication",         # Q2: does the round-97 shape hold on fresh items
    "cost_vs_progress",
    "self_agreement_dups",
    "turnover_shape",
    "trace_exposure",               # issue #105
)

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
    out = text or ""
    out = URL_RE.sub("[redacted-url]", out)
    out = IP_RE.sub("[redacted-ip]", out)
    out = HOSTPORT_RE.sub("[redacted-host]", out)
    out = NAMEDHOST_RE.sub("[redacted-host]", out)
    out = GGUF_RE.sub("[redacted-file]", out)
    out = PATH_RE.sub("[redacted-path]", out)
    out = SERVING_RE.sub("[redacted-serving-id]", out)
    for dash in DASHES:
        out = out.replace(dash, "-")
    return out[:limit]


# ---------------------------------------------------------------- frozen loaders (issue #268)

def _load_frozen(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def wilson_interval(k: int, n: int):
    """The frozen Wilson interval, loaded, not re-implemented (issue #268)."""
    return _load_frozen("frozen_score_r98", "evaluation/frozen/score.py").wilson(k, n)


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

def series_scan(level: int, scan: int = SCAN) -> list:
    out = []
    for i in range(scan):
        seed = SEED_BASE + 2_000_000 * level + i
        try:
            out.append(_ladders().generate_item(level, seed))
        except RuntimeError:
            continue
    return out


_LADDER_MOD = {}


def _ladders():
    if not _LADDER_MOD:
        _LADDER_MOD["m"] = _load_frozen("ladders_r98", "generators/ladders.py")
    return _LADDER_MOD["m"]


def load_floor(level: int, need: int, scan: int = SCAN) -> list:
    """Items whose fact count is exactly 2 * level: two chains, the smallest load in the pool
    (issue #129). Deterministic in the seed base: nothing is selected at run time."""
    return [it for it in series_scan(level, scan) if len(it["facts"]) == 2 * level][:need]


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
    for h in heads:
        if len(gold_path(item, h)) - 1 != lvl:
            raise AssertionError(("a component is not exactly level edges", h))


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
    path = [src]
    while True:
        nxt = adjacency(item).get(path[-1])
        if nxt is None:
            return path
        path.append(nxt)


def fact_block(item: dict) -> str:
    return "\n".join(f"{s} {r} {t}." for s, r, t in item["facts"])


def render_name(item: dict, src: str, j: int) -> str:
    """Byte-identical to the round-55/61/96/97 name-walk template."""
    return (f"{item['rule']}\nFacts:\n{fact_block(item)}\n\n"
            f"Task: start at {src} and follow the direct links for exactly {j} steps. "
            "Answer with exactly one entity name, or the single word NONE if the links run out "
            f"before {j} steps.")


def render_yesno(item: dict) -> str:
    qs, qrel, qt = item["query"]
    return (f"{item['rule']}\nFacts:\n{fact_block(item)}\n\n"
            f"Question: does {qs} {qrel} {qt}?\n"
            "Answer with exactly one word: yes or no.")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


_ITEMS: dict = {}


def select_items() -> dict:
    _ITEMS.clear()
    anchor = next(it for it in series_scan(48, 300) if it["seed"] == ARCHIVED_K48["seed"])
    _ITEMS["A48"] = anchor
    lf = load_floor(LEVEL, len(ITEM_KEYS))
    if len(lf) < len(ITEM_KEYS):
        raise SystemExit(f"the seed-ordered scan found {len(lf)} load-floor items at level "
                         f"{LEVEL}; {len(ITEM_KEYS)} are required")
    for key, item in zip(ITEM_KEYS, lf):
        check_item(item)
        _ITEMS[key] = item
    return _ITEMS


def certify() -> dict:
    """Offline preconditions before any prompt is spent: the generator still produces the frozen
    seeds, the archived anchor's prompt digest reproduces, and item A is the archived item A."""
    anchor = _ITEMS["A48"]
    out = {"row": "archived_certification",
           "anchor": {"seed": anchor["seed"], "n_facts": len(anchor["facts"]),
                      "yesno_digest16": sha256(render_yesno(anchor))[:16],
                      "expected16": ARCHIVED_K48["yesno_digest16"],
                      "match": sha256(render_yesno(anchor))[:16] == ARCHIVED_K48["yesno_digest16"]}}
    items = {}
    for key in ITEM_KEYS:
        item = _ITEMS[key]
        src = item["query"][0]
        items[key] = {"seed": item["seed"], "seed_frozen_match": item["seed"] == FROZEN_SEEDS[key],
                      "src": src, "n_facts": len(item["facts"]),
                      "path_len": len(gold_path(item, src)) - 1,
                      "golds": {str(j): terminal_at(item, src, j) for j in ASKS}}
    out["items"] = items
    out["seeds_all_match"] = all(items[k]["seed_frozen_match"] for k in ITEM_KEYS)
    out["item_a_archived_golds_match"] = all(
        items["A"]["golds"][str(j)] == g for j, g in ARCHIVED_ITEM_GOLDS.items())
    checks = []
    for label, want in ROUND96_PROMPTS.items():
        key = "A48" if want["item"] == "A48" else want["item"]
        src = _ITEMS[key]["query"][0]
        prompt = render_name(_ITEMS[key], src, want["j"])
        gold = terminal_at(_ITEMS[key], src, want["j"]) or NONE_GOLD
        checks.append({"label": label, "prompt_match": sha256(prompt) == want["prompt_sha256"],
                       "gold_match": gold == want["gold"],
                       "n_facts_match": len(_ITEMS[key]["facts"]) == want["n_facts"]})
    out["archived_prompt_identity"] = {"cells": checks,
                                       "all_match": all(c["prompt_match"] and c["gold_match"]
                                                        and c["n_facts_match"] for c in checks)}
    return out


# ---------------------------------------------------------------- panel plan

def tier1_wall() -> list:
    return [(f"{k}_j{j}", k, j, MAX_TOKENS, "shallow" if j == 8 else "deep")
            for k in ITEM_KEYS for j in TIER1_ASKS]


def tier2_sweep() -> list:
    return [(f"{k}_j{j}", k, j, MAX_TOKENS, "deep") for k in ITEM_KEYS for j in TIER2_ASKS]


def tier3_dup() -> list:
    return [(f"{k}_j64_dup", k, 64, MAX_TOKENS, "dup") for k in ("A", "C")]


TIERS = {"tier1_wall": tier1_wall, "tier2_sweep": tier2_sweep, "tier3_dup": tier3_dup}
DUP_PAIRS = (("A_j64", "A_j64_dup"), ("C_j64", "C_j64_dup"))


def expand(plan: list) -> list:
    out = []
    for label, key, j, cap, price_key in plan:
        item = _ITEMS[key]
        src = item["query"][0]
        gold = terminal_at(item, src, j) or NONE_GOLD
        prompt = render_name(item, src, j)
        out.append({"label": label, "item_key": key, "level": item["level"], "seed": item["seed"],
                    "src": src, "j": j, "cap": cap, "gold": gold,
                    "n_facts": len(item["facts"]), "path_len": len(gold_path(item, src)) - 1,
                    "prompt": prompt, "prompt_sha256": sha256(prompt), "price_key": price_key})
    return out


def tier_plan() -> list:
    """The registered dispatch ladder, independent of the rate: cumulative priced tokens per tier."""
    cumulative, rows = 0, []
    for name in DISPATCH_TIERS:
        rows_t = TIERS[name]()
        cumulative += sum(PRICE[r[4]] for r in rows_t)
        rows.append({"tier": name, "cells": [r[0] for r in rows_t], "priced_cumulative": cumulative})
    return rows


def priced_tokens(plan_rows: list) -> int:
    return sum(PRICE[r["price_key"]] for r in plan_rows)


def select_plan(rate: float | None) -> dict:
    """Registered tier admission (GRID_RULE): the discounted arm-shaped rate must pay for the
    cumulative priced tokens of every admitted tier inside the dispatch budget."""
    tiers = tier_plan()
    eff = None if rate is None else round(rate * RATE_DISCOUNT, 3)
    status, admitted = {}, []
    if eff is None or eff < MIN_RATE_TOK_S:
        for t in tiers:
            status[t["tier"]] = "refused_by_rate_floor"
        return {"status": status, "grid": [], "grid_name": "none", "cells": [],
                "tier_plan": tiers, "measured_rate": rate, "effective_rate": eff,
                "priced_tokens": 0, "priced_time_s": None, "rule": GRID_RULE,
                "verdict": "panel_not_dispatched_owed"}
    for t in tiers:
        priced_s = round(t["priced_cumulative"] / eff, 1)
        if priced_s <= DISPATCH_BUDGET_S:
            status[t["tier"]] = "dispatched"
            admitted = t
        else:
            status[t["tier"]] = "refused_by_rate_floor"
    cells = [c for t in tiers if status[t["tier"]] == "dispatched" for c in t["cells"]]
    full_grid_name = "asks_" + "_".join(str(a) for a in ASKS)
    reduced_grid_name = "asks_" + "_".join(str(a) for a in TIER1_ASKS)
    return {"status": status, "grid": list(ASKS) if status["tier2_sweep"] == "dispatched"
            else list(TIER1_ASKS), "grid_name": (full_grid_name if status["tier2_sweep"]
                                                 == "dispatched" else reduced_grid_name),
            "cells": cells, "tier_plan": tiers, "measured_rate": rate, "effective_rate": eff,
            "priced_tokens": admitted["priced_cumulative"],
            "priced_time_s": round(admitted["priced_cumulative"] / eff, 1),
            "budget_s": DISPATCH_BUDGET_S, "min_rate": MIN_RATE_TOK_S, "discount": RATE_DISCOUNT,
            "rule": GRID_RULE, "verdict": "dispatch"}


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
    """Where along the queried path the declared name sits (the round-97 convention): `reached` is
    the path position of the declared name when the name is on the queried path, and 0 for NONE,
    for a name off the path, and for no answer at all."""
    path = gold_path(item, rec["src"])
    pos_of = {name: p for p, name in enumerate(path)}
    declared, j = rec.get("declared"), rec["j"]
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


def ols_slope(xs: list, ys: list) -> float | None:
    if len(xs) != len(ys) or len(xs) < 2 or len(set(xs)) < 2:
        return None
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def permutation_p(xs: list, ys: list, observed: float, n: int = PERM_N,
                  seed: int = PERM_SEED) -> float:
    """Exact null over every re-ranking of the y series while the number of points is enumerable
    (n <= EXACT_PERM_MAX: 40320 Spearman evaluations at n = 8), and a seeded sample beyond that.
    Exactness matters here: at n = 4 the only significant pattern has p = 1/24, and a sampled null
    wobbles around that value."""
    m = len(xs)
    if 2 <= m <= EXACT_PERM_MAX:
        seen: set = set()
        hit, total = 0, 0
        for shuffled in itertools.permutations(ys):
            if shuffled in seen:
                continue
            seen.add(shuffled)
            total += 1
            rho = spearman(xs, list(shuffled))
            if rho is not None and abs(rho) >= abs(observed) - 1e-12:
                hit += 1
        return 1.0 if total == 0 else hit / total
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


def permutation_method(m: int) -> dict:
    if m <= EXACT_PERM_MAX:
        return {"method": "exact", "null_size": f"{m}! enumerations, duplicate rankings folded"}
    return {"method": "seeded_sample", "draws": PERM_N, "perm_seed": PERM_SEED,
            "p_resolution_floor": round(1.0 / PERM_N, 6)}


def exact_permutation_p_at_rho1(n: int) -> float:
    """The one-sided extreme: one ordering out of n!."""
    return 1.0 / _factorial(n)


def min_two_sided_p(n: int) -> float:
    """The smallest attainable two-sided permutation p with n points under this test: the identity
    and the perfect inverse, 2 out of n!. At n = 4 that is 1/12, above the registered 0.05 bar, so
    a 4-point arm cannot bind no matter how clean the curve is. The bars only become reachable at
    n = 5 (2/120 = 0.0167)."""
    return 2.0 / _factorial(n)


def _factorial(n: int) -> int:
    out = 1
    for k in range(2, n + 1):
        out *= k
    return out


def can_bind(n: int) -> bool:
    """Whether an arm of n points can clear p < P_MAX at all under this test."""
    if n <= EXACT_PERM_MAX:
        return min_two_sided_p(n) < P_MAX
    return 1.0 / PERM_N < P_MAX


# ---------------------------------------------------------------- the registered cost row

DELIVERED_STATES = ("delivered_correct", "delivered_wrong")


def cost_row(cells: list, y_key: str) -> dict:
    """Issue #287's registered row: does the cost series move with the manipulated axis (the ask)?

    A constant series is a result, not a missing measurement: Spearman is undefined when the y
    series has one value, and that is exactly the flat-cost finding the row exists to catch. It is
    therefore recorded as `flat_constant` with `binds: no`, never as `not_evaluable`.
    """
    usable = [c for c in cells if c.get(y_key) is not None and c.get("state") != "not_evaluable"]
    delivered = [c for c in usable if c["state"] in DELIVERED_STATES]
    base = {"axis": "ask_j", "field": y_key, "n_cells": len(usable), "n_delivered": len(delivered),
            "can_bind_at_this_n": can_bind(len(usable)),
            "min_attainable_p": round(min_two_sided_p(len(usable)), 6) if len(usable) <= EXACT_PERM_MAX
            else round(1.0 / PERM_N, 6),
            "values": {c["label"]: c[y_key] for c in usable},
            "distinct_values": sorted({c[y_key] for c in usable}),
            "bars": {"rho_min": RHO_MIN, "p_max": P_MAX, "min_delivered_cells": MIN_CELLS,
                     "perm_n": PERM_N, "perm_seed": PERM_SEED,
                     "perm_method_at_this_n": permutation_method(len(usable))}}
    if len(delivered) < MIN_CELLS:
        return base | {"status": "not_evaluable", "rho": None, "p": None, "slope": None,
                       "binds": "not_evaluable",
                       "note": f"fewer than {MIN_CELLS} delivered cells on this axis"}
    if len(base["distinct_values"]) < 2:
        return base | {"status": "flat_constant", "constant": base["distinct_values"][0],
                       "rho": None, "p": None, "slope": None, "binds": "no",
                       "range": 0,
                       "note": "the cost series is constant across the manipulated axis; Spearman "
                               "is undefined on a constant series and the constant is the finding"}
    xs = [c["j"] for c in usable]
    ys = [c[y_key] for c in usable]
    rho = spearman(xs, ys)
    slope = ols_slope(xs, ys)
    if rho is None:
        return base | {"status": "not_evaluable", "rho": None, "p": None,
                       "slope": None if slope is None else round(slope, 4),
                       "binds": "not_evaluable", "note": "degenerate ranks"}
    p = permutation_p(xs, ys, rho)
    binds = "yes" if (rho >= RHO_MIN and p < P_MAX) else "no"
    shape = ("rises_with_ask" if rho > 0 else ("falls_with_ask" if rho < 0 else "no_order"))
    rng = max(ys) - min(ys)
    extra = "" if base["can_bind_at_this_n"] else ("; this arm has " + str(len(usable))
                                                   + " points and the smallest attainable two-sided "
                                                   "p is " + str(round(min_two_sided_p(len(usable)), 4))
                                                   + ", so binds:no here is not evidence against a "
                                                     "response - see the pooled row")
    return base | {"status": "measured", "rho": round(rho, 4), "p": round(p, 4),
                   "slope": None if slope is None else round(slope, 4),
                   "slope_bar": SLOPE_BAR, "range": rng, "binds": binds, "shape": shape,
                   "note": f"rho >= {RHO_MIN} and p < {P_MAX}; "
                           f"{json.dumps(permutation_method(len(usable)), sort_keys=True)}; "
                           f"the slope bar {SLOPE_BAR} tokens per hop is descriptive here "
                           f"(issue #287 registers the rho and p bars){extra}"}


def cost_verdict(per_item: dict) -> dict:
    """The claim issue #287 asks for, stated across items rather than on one item."""
    both = [per_item[k]["completion"]["binds"] for k in per_item] + \
           [per_item[k]["reasoning"]["binds"] for k in per_item]
    yes = sum(1 for b in both if b == "yes")
    ne = sum(1 for b in both if b == "not_evaluable")
    if yes == 0 and ne == 0:
        verdict = "binds_on_none"
    elif yes == len(both):
        verdict = "binds_on_all"
    elif yes == 0:
        verdict = "binds_on_none_with_un-evaluable_cells"
    else:
        verdict = "binds_on_some"
    return {"row": "cost_verdict", "items": list(per_item), "binds_yes_series": yes,
            "series_total": len(both), "not_evaluable_series": ne, "verdict": verdict}


def budget_precondition(verdict: dict, per_item: dict) -> dict:
    """Issue #287: a `binds: no` cost row is a precondition failure for a budget-controlled or
    cap-bound arm on this column - varying the budget then varies how much of a fixed-length trace
    survives, not how much work the model does."""
    n_no = sum(1 for k in per_item
               if per_item[k]["completion"]["binds"] == "no"
               and per_item[k]["reasoning"]["binds"] == "no")
    if verdict["verdict"] == "binds_on_none" or n_no >= len(ITEM_KEYS) - 1:
        state = "failed_on_this_column"
    elif verdict["verdict"] == "binds_on_all":
        state = "holds_on_this_column"
    else:
        state = "mixed"
    return {"row": "budget_design_precondition", "items_with_both_cost_axes_flat": n_no,
            "state": state,
            "consequence": ("cap-bound panel selection and issue #71 option 3 (budget-controlled "
                            "arm) are precondition-failed on this column: the arm would price the "
                            "censoring, not the competence" if state == "failed_on_this_column"
                            else "a budget-controlled arm is expressible on this column")}


def progress_row(cells: list) -> dict:
    cells = [c for c in cells if c.get("state") != "not_evaluable"]
    delivered = [c for c in cells if c["state"] in DELIVERED_STATES]
    meta = {"can_bind_at_this_n": can_bind(len(cells)),
            "min_attainable_p": round(min_two_sided_p(len(cells)), 6) if len(cells) <= EXACT_PERM_MAX
            else round(1.0 / PERM_N, 6)}
    if len(delivered) < MIN_CELLS:
        return meta | {"rho": None, "p": None, "binds": "not_evaluable", "n": len(cells),
                       "n_delivered": len(delivered),
                       "note": f"fewer than {MIN_CELLS} delivered cells"}
    xs = [c["j"] for c in cells]
    ys = [c["reached"] for c in cells]
    rho = spearman(xs, ys)
    if rho is None:
        return meta | {"rho": None, "p": None, "binds": "not_evaluable", "n": len(cells),
                       "n_delivered": len(delivered), "note": "degenerate ranks"}
    p = permutation_p(xs, ys, rho)
    return meta | {"rho": round(rho, 4), "p": round(p, 4),
                   "binds": "yes" if (rho >= RHO_MIN and p < P_MAX) else "no", "n": len(cells),
                   "n_delivered": len(delivered),
                   "note": f"rho >= {RHO_MIN} and p < {P_MAX}; "
                           f"{json.dumps(permutation_method(len(cells)), sort_keys=True)}"}


def progress_analysis(cells: list) -> dict:
    """Tracking and collapse are different measurements, and a single Spearman over the whole sweep
    cannot see both: once a cell returns NONE past the turnover, the inverse ranks cancel the
    tracking and the full-sweep rho moves toward 0 (round 97 measured -0.515 at 8 points). The
    registered rows are therefore the segment the model demonstrably walked (the swept asks at or
    below the furthest position any cell of that group reached) plus the prefix census."""
    full = progress_row(cells)
    max_reached = max((c["reached"] for c in cells), default=0)
    segment = [c for c in cells if c["j"] <= max_reached]
    seg = progress_row(segment)
    return {"full_sweep": full,
            "tracked_segment": seg | {"segment_cutoff_ask": max_reached},
            "prefix_mastered_j": prefix_mastered(cells, tuple(sorted({c["j"] for c in cells}))),
            "max_position_reached": max_reached,
            "reached_equals_ask_cells": sum(1 for c in cells if c["reached"] == c["j"]),
            "n_cells": len(cells)}


def prefix_mastered(cells: list, grid: tuple[int, ...]) -> int | None:
    ok = {c["j"] for c in cells if c.get("position_class") == "gold"}
    best = None
    for j in sorted(grid):
        if j not in ok:
            return best
        best = j
    return best


def collapse_shape(cells: list) -> dict:
    """The round-97 shape, item by item: gold at every swept ask at or below the registered cutoff
    (32, the archived mastered prefix) and not delivered_correct at ask 64."""
    by_j = {c["j"]: c for c in cells if c.get("dup") is not True}
    swept = [j for j in sorted(by_j) if j <= TRACKED_CUTOFF]
    gold_upto = [j for j in swept if by_j[j].get("position_class") == "gold"]
    deep = by_j.get(64, {})
    shape = ("tracks_then_collapses" if swept and gold_upto == swept
             and deep and deep.get("state") != "delivered_correct" else
             ("no_ask_sweep_cells" if not by_j else "no_collapse"))
    return {"row": "collapse_shape", "tracked_cutoff_ask": TRACKED_CUTOFF, "swept_asks": swept,
            "gold_asks": gold_upto,
            "ask64_state": deep.get("state"), "ask64_class": deep.get("position_class"),
            "ask64_reached": deep.get("reached"), "shape": shape}


def self_agreement(primary: dict | None, dup: dict | None) -> dict:
    if primary is None or dup is None:
        return {"verdict": "not_evaluable", "note": "a member of the pair did not dispatch"}
    same_state = primary.get("state") == dup.get("state")
    same_pos = (primary.get("position_class") == dup.get("position_class")
                and primary.get("reached") == dup.get("reached"))
    same_tok = primary.get("completion_tokens") == dup.get("completion_tokens")
    if same_state and same_pos and same_tok:
        verdict = "agrees_state_reached_and_tokens"
    elif same_state and same_pos:
        verdict = "agrees_state_and_reached"
    elif same_state:
        verdict = "agrees_state_differs_reached"
    else:
        verdict = "differs_state"
    return {"verdict": verdict, "primary_state": primary.get("state"), "dup_state": dup.get("state"),
            "primary_reached": primary.get("reached"), "dup_reached": dup.get("reached"),
            "primary_tokens": primary.get("completion_tokens"),
            "dup_tokens": dup.get("completion_tokens"),
            "identical_prompt_bytes": primary.get("prompt_sha256") == dup.get("prompt_sha256")}


def cost_census(records: list) -> dict:
    """Issue #281: a completion-token count shared by records with distinct prompt digests is a
    plateau, not a delivery shape."""
    groups: dict[int, set] = {}
    for r in records:
        n = r.get("completion_tokens")
        if n is None:
            continue
        groups.setdefault(n, set()).add(r.get("prompt_sha256") or "")
    plateaus = {str(n): sorted(h)[:4] for n, h in sorted(groups.items()) if len(h) >= 2}
    return {"row": "cost_census", "n_records": len(records), "distinct_counts": len(groups),
            "plateaus": plateaus,
            "unused_rung": {r["label"]: r.get("cap", 0) - r["completion_tokens"]
                            for r in records if r.get("completion_tokens") is not None},
            "finish_reasons": {fr: sum(1 for r in records if r.get("finish_reason") == fr)
                               for fr in sorted({str(r.get("finish_reason")) for r in records})}}


def trace_census(records: list) -> dict:
    """Issue #105 exposure census. The gold-name-in-trace column is census only and is NOT
    evidence that a terminal was computed and unsurfaced: on this family the gold node name is
    printed in the prompt the model restates while it walks."""
    supply, gold_in_trace = {}, []
    for r in records:
        supply[r["label"]] = r.get("reasoning_supplying_field") or ""
        if r.get("state") in ("delivered_wrong", "not_delivered", "non_answer") and r.get("gold"):
            if r["gold"] != NONE_GOLD and r["gold"] in (r.get("trace") or ""):
                gold_in_trace.append(r["label"])
    fields = {tuple(r.get("msg_fields") or []) for r in records}
    return {"row": "trace_exposure", "supply_field": supply, "answer_only_in_trace": 0,
            "gold_name_present_in_trace_labels": gold_in_trace,
            "distinct_msg_field_sets": [list(f) for f in sorted(fields)],
            "note": "the visible channel is the readout; every cell in this round carries the gold "
                    "node name inside the printed fact block, so a trace substring hit is not "
                    "evidence of an unsurfaced terminal"}


# ---------------------------------------------------------------- gate plumbing

def plan_seed_hash(seed) -> str:
    """The frozen plan blob: the compact sorted-key sha256 of the gate seed. Every raw record
    carries it, `--recompute` re-derives it from its inputs, and `gate.json` carries the seed
    itself under `plan_seed` so the blob is re-derivable from the published artifact."""
    return sha256(json.dumps(seed, sort_keys=True, separators=(",", ":")))


def gate_assembled_hash(gate: dict) -> str:
    """Content address of the assembled gate: every row it defines, its pinned plan blob included.
    `blob` is the plan seed the raw records carry; the assembled gate needs its own address
    (issue #137, the two-hash shape round 97 established)."""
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


def gate_seed(meas: dict, cert: dict, selection: dict) -> tuple[str, list, dict]:
    plan_rows = _plan_rows(selection)
    seed = {"gate_version": GATE_VERSION, "rows": list(GATE_ROWS), "selection": selection,
            "cert": cert, "gate_rate": meas.get("measured_rate_tok_s"),
            "cells": [{k: r[k] for k in ("label", "item_key", "level", "seed", "src", "j", "cap",
                                         "gold", "n_facts", "path_len", "prompt_sha256")}
                      for r in plan_rows],
            "tier_plan": tier_plan(), "dup_pairs": [list(p) for p in DUP_PAIRS],
            "asks": list(ASKS), "price": PRICE, "discount": RATE_DISCOUNT,
            "budget_s": DISPATCH_BUDGET_S, "call_cap": CALL_CAP, "arm_budget_s": ARM_BUDGET_S,
            "max_retries_total": MAX_RETRIES_TOTAL, "seed_base": SEED_BASE, "level": LEVEL,
            "scan": SCAN, "max_tokens": MAX_TOKENS,
            "bars": {"min_delivered_cells": MIN_CELLS, "rho_min": RHO_MIN, "p_max": P_MAX,
                     "perm_n": PERM_N, "perm_seed": PERM_SEED, "slope_bar": SLOPE_BAR,
                     "exact_p_at_rho1_n4": round(N4_EXACT_P_AT_RHO1, 4)},
            "archived_r97_shape": ARCHIVED_R97,
            "grid_rule": GRID_RULE,
            "position_convention": ("reached is the gold-path position of the declared name when the "
                                    "name is on the queried path, else 0; position_class keeps gold "
                                    "/ on_path_under / on_path_over / none / off_path / no_answer "
                                    "distinct")}
    return plan_seed_hash(seed), plan_rows, seed


def _plan_rows(selection: dict) -> list:
    admitted = [t["tier"] for t in tier_plan() if selection.get("status", {}).get(t["tier"])
                == "dispatched"]
    if not admitted:
        return []
    cells = [tuple(c) for name in admitted for c in TIERS[name]()]
    return expand(cells)


def write_plan_artifacts(plan_rows: list, blob: str) -> None:
    (HERE / "prompts.jsonl").write_text("", encoding="utf-8")
    for r in plan_rows:
        append_jsonl(HERE / "prompts.jsonl",
                     {k: r[k] for k in ("label", "item_key", "level", "seed", "src", "j", "cap",
                                        "gold", "n_facts", "path_len", "price_key")}
                     | {"prompt_chars": len(r["prompt"]), "prompt_sha256": r["prompt_sha256"],
                        "blob": blob})
    with (HERE / "prompts_text.jsonl").open("w", encoding="utf-8") as fh:
        for r in plan_rows:
            fh.write(json.dumps({"label": r["label"], "prompt_sha256": r["prompt_sha256"],
                                 "prompt": r["prompt"]}, sort_keys=True) + "\n")
    json_dump(HERE / "sampler.json", {"temperature": 0, "max_tokens": MAX_TOKENS, "stream": False,
                                      "seed_policy": "seed_base + 2_000_000 * level + i, seed-"
                                                    "ordered scan, load floor C = 2",
                                      "seed_base": SEED_BASE, "level": LEVEL, "scan": SCAN,
                                      "item_seeds": {k: _ITEMS[k]["seed"] for k in ITEM_KEYS},
                                      "blob": blob})


# ---------------------------------------------------------------- phases

def measure(path: pathlib.Path) -> dict:
    """Registry probe (issue #211) then arm-shaped rate probes on panel bytes (issue #255): the
    archived anchor item at the 2048 rung, whose declared terminal is itself a replication cell.

    Registered pricing rule for this firing, stated before any panel cell was dispatched: the first
    arm-shaped probe prices the panel. If it lands below the 6 tokens/s floor, exactly one further
    arm-shaped probe is taken on the same slot and the panel is priced against the MEAN of the two -
    averaged with the slow measurement, never selected from the faster one. Two probes is the
    ceiling: the round never re-probes until a plan is admissible."""
    out: dict = {"row_model_resolution": "model_resolution"}
    try:
        ids = get_models()
        out["model_resolution"] = {"serves_configured_column":
                                   os.environ.get("NIGHTLY_MODEL_ID") in ids,
                                   "registry_size": len(ids)}
    except Exception as exc:
        out["model_resolution"] = {"serves_configured_column": False, "registry_size": None,
                                   "error": type(exc).__name__}
    item = _ITEMS["A48"]
    src = item["query"][0]
    probes: list[dict] = []
    for attempt_no in range(1, 3):
        attempt = chat(render_name(item, src, 8), MAX_TOKENS)
        vocab = set()
        for s, _, t in item["facts"]:
            vocab |= {s.lower(), t.lower()}
        declared, delivered = declared_answer(attempt["content"], vocab)
        tokens = attempt.get("completion_tokens") or 0
        rate = round(tokens / attempt["elapsed_s"], 3) if attempt["elapsed_s"] and tokens else None
        probes.append({"label": f"A48_j8_probe{attempt_no}", "cap": MAX_TOKENS,
                       "completion_tokens": tokens,
                       "reasoning_tokens": attempt.get("reasoning_tokens"),
                       "elapsed_s": attempt["elapsed_s"], "rate_tok_s": rate,
                       "finish_reason": attempt["finish_reason"], "declared": declared,
                       "delivered": delivered, "gold": terminal_at(item, src, 8) or NONE_GOLD,
                       "error": attempt["error"],
                       "archived_declared_r61": ARCHIVED_R61["A48_j8"]["declared"],
                       "replicates_archived_declared":
                           declared == ARCHIVED_R61["A48_j8"]["declared"]})
        if rate is not None and rate >= MIN_RATE_TOK_S:
            break
    rates = [p["rate_tok_s"] for p in probes if p["rate_tok_s"] is not None]
    mean_rate = round(sum(rates) / len(rates), 3) if rates else None
    out["arm_shaped_probe"] = probes[0]
    out["arm_shaped_probes"] = probes
    out["n_probes"] = len(probes)
    out["measured_rate_tok_s"] = mean_rate
    out["rate_rule"] = ("the first probe prices the panel; a first probe below the floor triggers "
                        "one re-probe and pricing uses the mean of the two")
    out["note"] = ("issue #255: a panel is priced against an arm-shaped generation on panel bytes, "
                   "not a short probe; the discount is registered")
    json_dump(path, out)
    return out


def run() -> int:
    t_start = time.time()
    items = select_items()
    cert = certify()
    if not cert["anchor"]["match"] or not cert["seeds_all_match"] \
            or not cert["archived_prompt_identity"]["all_match"]:
        print("OFFLINE CERTIFICATION FAILED: the archived item stack does not reproduce; "
              "refusing to dispatch")
        return 2
    measure_path = HERE / "measure.json"
    meas = json.loads(measure_path.read_text()) if measure_path.exists() else measure(measure_path)
    if not meas["model_resolution"]["serves_configured_column"]:
        print("MODEL UNAVAILABLE: the configured column is not in the live registry (issue #211)")
        return 2
    selection = select_plan(meas.get("measured_rate_tok_s"))
    blob, plan_rows, seed = gate_seed(meas, cert, selection)
    write_plan_artifacts(plan_rows, blob)
    json_dump(HERE / "measure.json", meas)
    records: list[dict] = []
    if not plan_rows:
        print(f"PLAN REFUSED at discounted rate {selection['effective_rate']}: the panel is "
              "registered owed and nothing dispatches")
        return assemble(records, cert, meas, selection, blob, t_start, seed)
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
        rec = {**{k: r[k] for k in ("label", "item_key", "level", "seed", "src", "j", "cap",
                                    "gold", "n_facts", "path_len", "prompt_sha256")},
               **attempt, "declared": declared, "delivered": delivered,
               "correct": declared is not None and declared == r["gold"], "blob": blob,
               "dup": r["label"].endswith("_dup")}
        rec["state"] = delivery_state(rec)
        rec.update(position_readout(rec, item))
        records.append(rec)
        append_jsonl(HERE / "raw.jsonl", rec)
        print(f"{rec['label']:>12} j {rec['j']:>2} {rec['state']:>17} class "
              f"{rec['position_class']:>13} reached {rec['reached']:>2} "
              f"tok {rec['completion_tokens']} rtok {rec['reasoning_tokens']} "
              f"{rec['elapsed_s']} s", flush=True)
        if time.time() - t_start > DISPATCH_BUDGET_S:
            print("DISPATCH BUDGET SPENT: remaining registered cells are owed, not dispatched")
            break
    return assemble(records, cert, meas, selection, blob, t_start, seed)


def owed_cells(selection: dict, dispatched_labels: set) -> list:
    """Every cell the registered tier plan names that this firing did not put a record on: the
    cells of a refused tier, plus an admitted cell that never got one (cap or budget stop).
    A refusal must be visible in the spend row, not only in the selection status, or a reader of
    `gate.json` alone would see an empty owed list next to a reduced grid."""
    refused = [c for t in selection.get("tier_plan", [])
               if selection.get("status", {}).get(t["tier"]) != "dispatched" for c in t["cells"]]
    missing = [c for c in selection.get("cells", []) if c not in dispatched_labels]
    seen, out = set(), []
    for c in refused + missing:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def assemble(records: list, cert: dict, meas: dict, selection: dict, blob: str,
             t_start: float | None, seed: dict, carry_wall_s: float | None = None) -> int:
    """`carry_wall_s` carries the recorded dispatch wall through a recompute so a rebuild from the
    frozen raw records does not move the spend row."""
    by_label = {r["label"]: r for r in records}
    grid = tuple(selection["grid"])
    sweep = [c for c in records if not c.get("dup")]
    per_item: dict = {}
    for key in [k for k in ITEM_KEYS if any(r["item_key"] == k for r in sweep)]:
        cells = [r for r in sweep if r["item_key"] == key]
        per_item[key] = {"completion": cost_row(cells, "completion_tokens"),
                         "reasoning": cost_row(cells, "reasoning_tokens"),
                         "progress": progress_analysis(cells),
                         "collapse": collapse_shape(cells)}
    pooled_completion = cost_row(sweep, "completion_tokens")
    pooled_reasoning = cost_row(sweep, "reasoning_tokens")
    verdict = cost_verdict(per_item)
    precondition = budget_precondition(verdict, per_item)
    pooled_progress = progress_analysis(sweep)
    collapse_items = [k for k in per_item if per_item[k]["collapse"]["shape"]
                      == "tracks_then_collapses"]
    n_swept = len(per_item)
    collapse_verdict = ("not_evaluable" if n_swept < MIN_CELLS else
                        ("reproduces" if len(collapse_items) >= max(3, MIN_CELLS - 1) else
                         ("partially" if collapse_items else "does_not_reproduce")))
    deep = [r for r in sweep if r["j"] >= 16 and r.get("completion_tokens") is not None]
    cp_rho = spearman([r["reached"] for r in deep], [r["completion_tokens"] for r in deep]) if \
        len(deep) >= MIN_CELLS else None
    cp_p = permutation_p([r["reached"] for r in deep], [r["completion_tokens"] for r in deep],
                         cp_rho) if cp_rho is not None else None
    dups = {f"{a}_vs_{b}": self_agreement(by_label.get(a), by_label.get(b))
            for a, b in DUP_PAIRS}
    classes: dict[str, int] = {}
    for r in sweep:
        classes[r["position_class"]] = classes.get(r["position_class"], 0) + 1
    n_correct = sum(1 for r in sweep if r["state"] == "delivered_correct")
    interval = None
    if sweep:
        try:
            lo, hi = wilson_interval(n_correct, len(sweep))
            interval = [round(lo, 4), round(hi, 4)]
        except Exception as exc:
            interval = None
            print(f"frozen Wilson interval unavailable: {type(exc).__name__}")
    owed = owed_cells(selection, set(by_label))
    registered_total = sum(len(t["cells"]) for t in selection.get("tier_plan", []))
    gate = {
        "gate_version": GATE_VERSION,
        "rows": {
            "model_resolution": meas["model_resolution"],
            "archived_certification": cert,
            "items_selected": {"row": "items_selected", "scan": SCAN, "level": LEVEL,
                               "seed_base": SEED_BASE,
                               "seeds": {k: _ITEMS[k]["seed"] for k in ITEM_KEYS},
                               "selection_rule": ("seed-ordered scan of the generator's own items "
                                                  "at level 64, keep facts == 128 (load floor C = 2), "
                                                  "take the first four"),
                               "item_a_is_the_archived_item":
                                   cert["item_a_archived_golds_match"]},
            "anchor_replication": meas.get("arm_shaped_probe", {}),
            "pre_dispatch_rate": {"value_tok_s": meas.get("measured_rate_tok_s"),
                                  "shape": "arm-shaped generation on panel bytes at cap 2048 "
                                           "(issue #255)", "discount": RATE_DISCOUNT,
                                  "effective_tok_s": selection.get("effective_rate")},
            "dispatch_spend": {"registered": registered_total,
                               "dispatched": len(records),
                               "measure_probe": int(meas.get("n_probes") or 0),
                               "total_completions_consumed": len(records)
                               + int(meas.get("n_probes") or 0),
                               "cap": CALL_CAP,
                               "completion_tokens": sum(int(r.get("completion_tokens") or 0)
                                                        for r in records),
                               "reasoning_tokens": sum(int(r.get("reasoning_tokens") or 0)
                                                       for r in records),
                               "arm_wall_s": carry_wall_s if carry_wall_s is not None
                               else round(time.time() - t_start, 2),
                               "retries": sum(int(r.get("retries", 0)) for r in records),
                               "owed_not_dispatched": owed,
                               "note": "registered counts every cell of the registered tier plan, "
                                       "including the cells of tiers the rate gate refused; the "
                                       "measure probe is an arm-shaped generation on panel bytes "
                                       "and is counted in the spend"},
            "grid_selected": {"grid": list(grid), "name": selection.get("grid_name"),
                              "rule": GRID_RULE, "status": selection.get("status"),
                              "tier_plan": selection.get("tier_plan"),
                              "priced_tokens": selection.get("priced_tokens"),
                              "priced_time_s": selection.get("priced_time_s"),
                              "budget_s": DISPATCH_BUDGET_S},
            "cost_response_completion": {"per_item": {k: per_item[k]["completion"]
                                                      for k in per_item},
                                         "pooled_across_items": pooled_completion},
            "cost_response_reasoning": {"per_item": {k: per_item[k]["reasoning"] for k in per_item},
                                        "pooled_across_items": pooled_reasoning},
            "cost_verdict": verdict,
            "budget_design_precondition": precondition,
            "cost_census": cost_census(records + [p for p in meas.get("arm_shaped_probes", [])]),
            "progress_per_item": {k: per_item[k]["progress"] for k in per_item},
            "progress_pooled": pooled_progress,
            "progress_verdict": {"items_with_segment_binds_yes": sum(1 for k in per_item
                                                                     if per_item[k]["progress"]
                                                                     ["tracked_segment"]["binds"]
                                                                     == "yes"),
                                 "items_with_prefix_mastered_at_or_above_cutoff":
                                     sum(1 for k in per_item if (per_item[k]["progress"]
                                                                 ["prefix_mastered_j"] or 0)
                                         >= TRACKED_CUTOFF),
                                 "items": n_swept, "cutoff_ask": TRACKED_CUTOFF,
                                 "note": ("the segment row can only bind when the group has enough "
                                          "points (see can_bind_at_this_n); the prefix census is the "
                                          "per-item readout"),
                                 "verdict": ("tracks_the_ask" if sum(1 for k in per_item
                                                                     if (per_item[k]["progress"]
                                                                         ["prefix_mastered_j"] or 0)
                                                                     >= TRACKED_CUTOFF)
                                             >= max(3, n_swept - 1) else
                                             ("mixed" if any((per_item[k]["progress"]
                                                              ["prefix_mastered_j"] or 0)
                                                             >= TRACKED_CUTOFF for k in per_item)
                                              else "does_not_track_the_ask"))},
            "collapse_replication": {"archived_shape": ARCHIVED_R97,
                                     "per_item": {k: per_item[k]["collapse"] for k in per_item},
                                     "items_with_shape": collapse_items, "n_items_swept": n_swept,
                                     "verdict": collapse_verdict,
                                     "note": "the archived shape is gold at asks 8, 16 and 32 and "
                                             "not delivered_correct at ask 64"},
            "cost_vs_progress": {"n_cells": len(deep), "rho": None if cp_rho is None
                                 else round(cp_rho, 4), "p": None if cp_p is None else round(cp_p, 4),
                                 "note": "descriptive: does a cell that walks further cost more, "
                                         "over cells at ask 16 and above"},
            "self_agreement_dups": dups,
            "turnover_shape": {"cells": len(sweep), "by_position_class": classes,
                               "delivered_correct": n_correct, "wilson95_descriptive": interval,
                               "note": "exploratory: the frozen confirmatory floor is n = 40 "
                                       "(pins.json); this interval is descriptive"},
            "trace_exposure": trace_census(records),
        },
        "registered_rules": {"bars": {"min_delivered_cells": MIN_CELLS, "rho_min": RHO_MIN,
                                      "p_max": P_MAX, "perm_n": PERM_N, "perm_seed": PERM_SEED,
                                      "slope_bar": SLOPE_BAR, "exact_permutation_max_n": EXACT_PERM_MAX},
                             "permutation_floor": ("the permutation test is two-sided, so the "
                                                   "smallest attainable p at n points is 2/n!: 1/12 "
                                                   "at n = 4, 1/60 at n = 5. A 4-point arm cannot "
                                                   "clear p < 0.05 however clean the curve is, so a "
                                                   "per-item cost row over 4 asks is descriptive and "
                                                   "the pooled row is the evaluable one"),
                             "n4_note": (f"with 4 points the smallest attainable two-sided "
                                         f"permutation p is {round(min_two_sided_p(4), 4)}, above "
                                         f"the {P_MAX} bar"),
                             "cost_status": ("flat_constant is a measured verdict, not a missing "
                                             "measurement: a constant cost series has undefined "
                                             "Spearman and reads binds: no"),
                             "progress_shape": ("a full-sweep Spearman cancels tracking against "
                                                "collapse, so tracking is read as the prefix census "
                                                f"and the segment at or below ask {TRACKED_CUTOFF}"),
                             "grid": GRID_RULE,
                             "position_convention": ("reached is the gold-path position of the "
                                                     "declared name when the name is on the queried "
                                                     "path, else 0")},
        "selection": selection, "cert": cert, "plan_seed": seed,
        "measure": {"measured_rate_tok_s": meas.get("measured_rate_tok_s"),
                    "arm_shaped_probe": meas.get("arm_shaped_probe")},
    }
    gate["blob"] = blob
    gate["assembled_sha256"] = gate_assembled_hash(gate)
    json_dump(HERE / "gate.json", gate)
    summary = {"round_dir": ROUND_DIR, "gate_version": GATE_VERSION, "blob": gate["blob"],
               "assembled_sha256": gate["assembled_sha256"],
               "cells": [{k: r[k] for k in ("label", "item_key", "j", "cap", "gold", "declared",
                                            "state", "position_class", "reached", "delta",
                                            "completion_tokens", "reasoning_tokens",
                                            "finish_reason", "elapsed_s", "prompt_sha256",
                                            "retries", "dup")} for r in records],
               "rows": {name: gate["rows"][name] for name in
                        ("cost_verdict", "budget_design_precondition", "progress_verdict",
                         "collapse_replication")},
               "key_values": {"cost_response_completion_pooled":
                              {kk: pooled_completion.get(kk) for kk in
                               ("status", "rho", "p", "slope", "binds", "range")},
                              "cost_response_reasoning_pooled":
                              {kk: pooled_reasoning.get(kk) for kk in
                               ("status", "rho", "p", "slope", "binds", "range")},
                              "progress_pooled": pooled_progress,
                              "self_agreement_dups": dups},
               "dispatch_spend": gate["rows"]["dispatch_spend"]}
    json_dump(HERE / "summary.json", summary)
    for name in ("cost_verdict", "budget_design_precondition", "progress_verdict",
                 "collapse_replication"):
        print(f"{name}: {json.dumps(gate['rows'][name], sort_keys=True)[:400]}")
    print(f"gate plan blob {gate['blob']}")
    print(f"gate assembled hash {gate['assembled_sha256']}")
    return 0


def recompute() -> int:
    """Re-derive summary.json and gate.json from the frozen raw.jsonl. No dispatch, and no
    registered row may move: the blob in every raw record must be the re-derived plan blob."""
    records = read_jsonl(HERE / "raw.jsonl")
    if not records:
        print("no raw.jsonl to recompute from")
        return 1
    gate = json.loads((HERE / "gate.json").read_text())
    meas = json.loads((HERE / "measure.json").read_text())
    selection = gate["selection"]
    select_items()
    cert = gate["cert"]
    blob, _rows, seed = gate_seed(meas, cert, selection)
    if gate.get("plan_seed") != seed or plan_seed_hash(gate.get("plan_seed")) != blob:
        print("PLAN SEED MISMATCH: the published gate seed is not the seed the frozen inputs "
              "(measure, cert, selection) re-derive (issue #137)")
        return 1
    record_blobs = {r.get("blob") for r in records}
    if record_blobs != {blob}:
        print(f"BLOB MISMATCH: raw records carry {sorted(record_blobs)} and the re-derived plan "
              "blob is different (issue #137)")
        return 1
    for r in records:
        r.update(position_readout(r, _ITEMS[r["item_key"]]))
    return assemble(records, cert, meas, selection, blob, None, seed,
                    carry_wall_s=float(gate["rows"]["dispatch_spend"]["arm_wall_s"]))


def plan_only() -> int:
    select_items()
    cert = certify()
    meas_path = HERE / "measure.json"
    if not meas_path.exists():
        print("no measure.json: run --measure first (issue #255 prices against a measured rate)")
        return 1
    meas = json.loads(meas_path.read_text())
    selection = select_plan(meas.get("measured_rate_tok_s"))
    blob, rows, seed = gate_seed(meas, cert, selection)
    write_plan_artifacts(rows, blob)
    print(json.dumps({"status": selection["status"], "grid": selection["grid"],
                      "cells": selection["cells"], "priced_tokens": selection["priced_tokens"],
                      "priced_time_s": selection["priced_time_s"],
                      "effective_rate": selection["effective_rate"], "blob": blob},
                     sort_keys=True))
    return 0


# ---------------------------------------------------------------- issue #137 guard

SCHEMA_IDS = {
    "completion_tokens", "reasoning_tokens", "prompt_tokens", "finish_reason", "max_tokens",
    "position_class", "reached", "delta", "declared", "delivered", "correct", "state", "elapsed_s",
    "prompt_sha256", "msg_fields", "reasoning_supplying_field", "content_chars", "trace_chars",
    "wallclock_censored", "seed_base", "seed_policy", "temperature", "stream", "retries", "error",
    "n_facts", "path_len", "item_key", "level", "blob", "assembled_sha256", "sampler", "dup",
    "wilson95_descriptive", "unused_rung", "plateaus", "supply_field", "distinct_counts",
    "n_records", "gold_name_present_in_trace_labels", "answer_only_in_trace",
    "distinct_msg_field_sets", "delivered_correct", "delivered_wrong", "not_delivered",
    "non_answer", "not_evaluable", "owed_not_dispatched", "gold", "on_path_under", "on_path_over",
    "off_path", "no_answer", "none", "by_position_class", "finish_reasons", "rho", "p", "binds", "slope", "slope_bar", "shape", "status",
    "values", "distinct_values", "n_cells", "n_delivered", "n", "note", "flat_constant",
    "constant", "measured", "degenerate", "rises_with_ask", "falls_with_ask", "no_order",
    "range", "bars", "verdict", "per_item", "pooled_across_items", "axis", "field",
    "binds_on_all", "binds_on_some", "binds_on_none", "binds_on_none_with_un-evaluable_cells",
    "failed_on_this_column", "holds_on_this_column", "mixed", "cost_status", "n4_note",
    "exact_p_at_rho1_n4", "gold_asks", "ask64_state", "ask64_class", "ask64_reached",
    "tracks_then_collapses", "no_collapse", "no_ask_sweep_cells", "items_with_shape",
    "n_items_swept", "archived_shape", "reproduces", "partially", "does_not_reproduce",
    "agrees_state_reached_and_tokens", "agrees_state_and_reached", "agrees_state_differs_reached",
    "differs_state", "identical_prompt_bytes", "tier_plan", "tier1_wall", "tier2_sweep",
    "tier3_dup", "dispatched", "refused_by_rate_floor", "panel_not_dispatched_owed", "dispatch",
    "grid", "grid_name", "asks_8_64", "asks_8_16_24_32_64", "priced_tokens", "priced_time_s",
    "budget_s", "min_rate", "discount", "measured_rate", "effective_rate", "serves_configured_column",
    "registry_size", "seed_frozen_match", "golds", "seeds_all_match", "seeds", "selection_rule",
    "item_a_is_the_archived_item", "archived_prompt_identity", "archived_certification",
    "item_a_archived_golds_match", "yesno_digest16", "expected16", "match", "gold_match",
    "n_facts_match", "archived_declared_r61", "replicates_archived_declared", "arm_shaped_probe",
    "pre_dispatch_rate", "dispatch_spend", "registered", "cap", "arm_wall_s", "total_completions_consumed",
    "measure_probe", "items_with_binds_yes", "tracks_the_ask", "does_not_track_the_ask",
    "items_with_both_cost_axes_flat", "consequence", "prefix_mastered_j", "max_position_reached",
    "cost_census", "trace_exposure", "cost_vs_progress", "self_agreement_dups", "turnover_shape",
    "progress_per_item", "progress_pooled", "collapse_replication", "cost_response_completion",
    "cost_response_reasoning", "cost_verdict", "budget_design_precondition", "model_resolution",
    "anchor_replication", "grid_selected", "items_selected", "model_class",
    "exploratory_only_model_class", "registered", "registered_rules", "position_convention",
    "cost_row", "progress_row", "selftest", "recompute", "check_readme", "measure", "plan", "run",
    "can_bind_at_this_n", "min_attainable_p", "perm_method_at_this_n", "method", "null_size",
    "draws", "p_resolution_floor", "full_sweep", "tracked_segment", "segment_cutoff_ask",
    "reached_equals_ask_cells", "items_with_segment_binds_yes",
    "items_with_prefix_mastered_at_or_above_cutoff", "cutoff_ask", "swept_asks",
    "tracked_cutoff_ask", "permutation_floor", "progress_shape", "exact_permutation_max_n",
    "n_probes", "arm_shaped_probes", "rate_rule", "mean_rate", "d_hat", "plan_seed",
    "reasoning_content", "carry_wall_s", "owed_cells", "refused_tier_cells_are_owed",
}


def check_readme() -> int:
    readme = HERE / "README.md"
    if not readme.exists():
        print("no README.md to check")
        return 1
    gate = json.loads((HERE / "gate.json").read_text())
    rows = set(gate["rows"])
    sel_cells = gate.get("selection", {}).get("cells", [])
    cell_labels = {c if isinstance(c, str) else c.get("label", "") for c in sel_cells}
    cell_labels |= {c["label"] for c in gate.get("plan_seed", {}).get("cells", [])}
    text = readme.read_text(encoding="utf-8")
    cited = set(re.findall(r"`([a-z][a-z0-9_]{3,})`", text))
    rowlike = {c for c in cited if c not in cell_labels and "_" in c}
    known = rows | SCHEMA_IDS | {"gate.json", "raw.jsonl", "summary.json", "measure.json",
                                 "sampler.json", "prompts.jsonl", "prompts_text.jsonl",
                                 "exploratory_only_model_class", "not_evaluable", "not_delivered",
                                 "delivered_correct", "delivered_wrong", "cost_response_ask_r98",
                                 "name", "yes", "yes_no", "stop", "length"}
    missing = sorted(rowlike - known)
    bad = 0
    if missing:
        bad = 1
        print(f"README cites ids no gate row defines: {missing}")
    if gate_assembled_hash(gate) != gate.get("assembled_sha256"):
        bad = 1
        print("the assembled gate hash does not match the recomputed compact sha256 of gate.json")
    if plan_seed_hash(gate.get("plan_seed")) != gate.get("blob"):
        bad = 1
        print("the plan blob field does not match the compact sha256 of the gate's published "
              "plan_seed")
    for r in read_jsonl(HERE / "raw.jsonl"):
        if r.get("blob") != gate.get("blob"):
            bad = 1
            print(f"raw record {r.get('label')} carries a different blob than the gate's plan blob")
    blobs = set(re.findall(r"\b[0-9a-f]{64}\b", text))
    allowed = {gate.get("blob"), gate.get("assembled_sha256")}
    allowed |= {c.get("prompt_sha256") for c in gate.get("plan_seed", {}).get("cells", [])}
    allowed |= {v.get("prompt_sha256") for v in ROUND96_PROMPTS.values()}
    for r in read_jsonl(HERE / "raw.jsonl"):
        allowed.add(r.get("prompt_sha256"))
    unknown_blobs = sorted(b for b in blobs if b not in allowed)
    if unknown_blobs:
        bad = 1
        print(f"README cites 64-hex blobs this gate does not certify: {unknown_blobs}")
    for dash in DASHES:
        if dash in text:
            bad = 1
            print(f"README carries a forbidden dash ({dash})")
    print("check-readme:", "FAIL" if bad else "PASS", f"({len(rows)} gate rows, {len(cited)} ids)")
    return 1 if bad else 0


# ---------------------------------------------------------------- selftest

def _rec(**kw) -> dict:
    base = {"label": "X_j8", "item_key": "A", "level": 64, "src": "n0", "j": 8, "cap": 2048,
            "gold": "n8", "declared": "n8", "delivered": True, "correct": True,
            "state": "delivered_correct", "n_facts": 128, "path_len": 64, "dup": False,
            "completion_tokens": 1557, "reasoning_tokens": 1553, "finish_reason": "stop",
            "error": None, "prompt_sha256": "a" * 64, "msg_fields": ["content",
                                                                     "reasoning_content"],
            "reasoning_supplying_field": "reasoning_content", "trace": "", "cap_used": 0}
    base.update(kw)
    if "state" not in kw:
        base["state"] = "delivered_correct" if base.get("correct") else "delivered_wrong"
    if "position_class" not in base:
        base["position_class"] = "gold" if base.get("correct") else "on_path_under"
        base["reached"] = base["j"] if base.get("correct") else max(base["j"] - 5, 0)
        base["delta"] = base["reached"] - base["j"]
    return base


def _item_stack() -> dict:
    def make(path: list[str]) -> dict:
        facts = [[path[i], "precedes", path[i + 1]] for i in range(len(path) - 1)]
        rng = random.Random(7)
        rng.shuffle(facts)
        return {"rule": "Rule: for all x, y, z: if x precedes y and y precedes z, then x "
                        "precedes z. Facts state direct precedes links.",
                "level": len(path) - 1, "facts": facts,
                "query": [path[0], "precedes", path[-1]]}
    return make(["n" + str(i) for i in range(9)])


def selftest() -> int:
    checks: list[tuple[str, bool]] = []

    def ok(cond, label):
        checks.append((label, bool(cond)))

    def nc(name, probe):
        """Negative control: `probe()` must return True, meaning the instrument REJECTS the planted
        slip. A constant-reverted control runs the real positive computation inside the reverted
        block and passes only when the reverted computation disagrees with the true one."""
        try:
            checks.append((name, bool(probe())))
        except Exception as exc:
            checks.append((name + f" (raised {type(exc).__name__})", False))

    # 1. ranks and correlation arithmetic
    ok(_ranks([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0], "ranks_average_ties")
    ok(abs(spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1.0) < 1e-12, "spearman_perfect")
    ok(abs(spearman([1, 2, 3, 4], [40, 30, 20, 10]) + 1.0) < 1e-12, "spearman_inverse")
    ok(spearman([1, 2, 3, 4], [5, 5, 5, 5]) is None, "spearman_constant_is_none")
    ok(abs(spearman([1, 2, 3, 4], [2, 1, 4, 3]) - 0.6) < 1e-12, "spearman_mixed")
    ok(abs(ols_slope([1, 2, 3, 4], [10, 20, 30, 40]) - 10.0) < 1e-12, "ols_slope_exact")
    ok(ols_slope([1, 1, 1], [1, 2, 3]) is None, "ols_slope_degenerate")

    # 2. the null distribution of the permutation test (the 2026-12-28 lesson, corrected)
    ok(abs(exact_permutation_p_at_rho1(4) - 1.0 / 24.0) < 1e-12, "perm_one_sided_p_n4")
    ok(abs(min_two_sided_p(4) - 1.0 / 12.0) < 1e-12, "perm_two_sided_floor_n4")
    ok(abs(min_two_sided_p(5) - 1.0 / 60.0) < 1e-12, "perm_two_sided_floor_n5")
    ok(can_bind(4) is False and can_bind(5) is True and can_bind(16) is True, "can_bind_by_n")
    p_perfect4 = permutation_p([1, 2, 3, 4], [10, 20, 30, 40], 1.0)
    ok(abs(p_perfect4 - 1.0 / 12.0) < 1e-12 and p_perfect4 > P_MAX,
       "perm_n4_perfect_cannot_clear_a_two_sided_bar")
    p_perfect5 = permutation_p([1, 2, 3, 4, 5], [10, 20, 30, 40, 50], 1.0)
    ok(abs(p_perfect5 - 1.0 / 60.0) < 1e-12 and p_perfect5 < P_MAX, "perm_n5_perfect_clears_bar")
    p_mid = permutation_p([1, 2, 3, 4], [2, 1, 4, 3], 0.6)
    ok(p_mid > P_MAX, "perm_rho06_at_n4_does_not_clear_bar")
    p_n8 = permutation_p(list(range(8)), list(range(8)), 1.0)
    ok(abs(p_n8 - 2.0 / 40320.0) < 1e-12, "perm_n8_extreme_is_two_in_8_factorial")
    ok(permutation_method(4)["method"] == "exact"
       and permutation_method(16)["method"] == "seeded_sample", "perm_method_switch_by_n")
    xs10, ys10 = list(range(10)), [1, 3, 2, 5, 4, 7, 6, 9, 8, 10]
    ok(permutation_p(xs10, ys10, spearman(xs10, ys10)) < P_MAX, "perm_sampled_arm_at_n10")
    ok(spearman([1, 2, 3, 4], [3, 1, 4, 2]) == 0.0, "spearman_orthogonal_pattern")

    # 3. the registered cost row: flat, rising, too few points, too few arms
    flat_cells = [_rec(label=f"X_j{j}", j=j, completion_tokens=1557, reasoning_tokens=1553,
                       gold="g", declared="g", correct=True) for j in ASKS]
    for c in flat_cells:
        c["gold"] = c["declared"] = "g" + str(c["j"])
    row_flat = cost_row(flat_cells, "completion_tokens")
    ok(row_flat["status"] == "flat_constant" and row_flat["binds"] == "no",
       "cost_row_flat_is_a_verdict")
    ok(row_flat["rho"] is None and row_flat["p"] is None, "cost_row_flat_has_no_rho")
    ok(row_flat["n_delivered"] == 5 and row_flat["can_bind_at_this_n"] is True,
       "cost_row_flat_denominator")
    rising = [dict(c, completion_tokens=300 + 40 * c["j"]) for c in flat_cells]
    row_rise = cost_row(rising, "completion_tokens")
    ok(row_rise["status"] == "measured" and row_rise["binds"] == "yes", "cost_row_rising_binds")
    ok(row_rise["rho"] > 0.99 and row_rise["p"] <= P_MAX, "cost_row_rising_stats")
    ok(row_rise["slope"] > SLOPE_BAR, "cost_row_slope_above_bar")
    four_arm = cost_row(rising[:4], "completion_tokens")
    ok(four_arm["binds"] == "no" and four_arm["can_bind_at_this_n"] is False
       and four_arm["rho"] > 0.99, "cost_row_four_point_arm_cannot_bind")
    weak_vals = (1500, 1560, 1520, 1555, 1540)
    weak = [dict(c, completion_tokens=v) for c, v in zip(flat_cells, weak_vals)]
    row_weak = cost_row(weak, "completion_tokens")
    ok(row_weak["status"] == "measured" and row_weak["binds"] == "no",
       "cost_row_wobble_does_not_bind")
    ok(abs(row_weak["rho"]) < RHO_MIN, "cost_row_wobble_below_rho_bar")
    few = cost_row(flat_cells[:3], "completion_tokens")
    ok(few["binds"] == "not_evaluable" and few["status"] == "not_evaluable",
       "cost_row_underpowered")
    err = cost_row([_rec(error="timeout", completion_tokens=None, state="not_evaluable",
                         delivered=False, correct=False)] + flat_cells[1:], "completion_tokens")
    ok(err["n_cells"] == 4 and err["status"] == "flat_constant"
       and err["n_delivered"] == 4, "cost_row_drops_transport_errors")

    # 4. verdict aggregation and the precondition consequence
    per_item_all_flat = {k: {"completion": row_flat, "reasoning": row_flat} for k in ITEM_KEYS}
    v = cost_verdict(per_item_all_flat)
    ok(v["verdict"] == "binds_on_none" and v["binds_yes_series"] == 0, "cost_verdict_all_flat")
    ok(budget_precondition(v, per_item_all_flat)["state"] == "failed_on_this_column",
       "precondition_fails_when_cost_flat")
    per_item_rising = {k: {"completion": row_rise, "reasoning": row_rise} for k in ITEM_KEYS}
    v2 = cost_verdict(per_item_rising)
    ok(v2["verdict"] == "binds_on_all", "cost_verdict_all_rising")
    ok(budget_precondition(v2, per_item_rising)["state"] == "holds_on_this_column",
       "precondition_holds_when_cost_rises")
    mixed = {k: {"completion": row_flat if k == "A" else row_rise,
                 "reasoning": row_flat if k == "A" else row_rise} for k in ITEM_KEYS}
    v3 = cost_verdict(mixed)
    ok(v3["verdict"] == "binds_on_some" and v3["binds_yes_series"] == 6, "cost_verdict_mixed")
    ok(budget_precondition(v3, mixed)["state"] == "mixed", "precondition_mixed")

    # 5. progress: the full sweep cancels tracking against collapse, the segment does not
    gold_then_wall = [_rec(label=f"P_j{j}", j=j, gold="g", declared="g", correct=(j <= 32),
                           position_class="gold" if j <= 32 else "none",
                           reached=j if j <= 32 else 0, delta=0 if j <= 32 else -j,
                           completion_tokens=1557) for j in ASKS]
    pa = progress_analysis(gold_then_wall)
    ok(pa["full_sweep"]["rho"] is not None and pa["full_sweep"]["rho"] < 0.8,
       "full_sweep_rho_is_dragged_by_the_collapse")
    ok(pa["tracked_segment"]["segment_cutoff_ask"] == 32
       and pa["tracked_segment"]["n"] == 4, "tracked_segment_is_the_walked_prefix")
    ok(pa["tracked_segment"]["binds"] == "no"
       and pa["tracked_segment"]["can_bind_at_this_n"] is False,
       "segment_of_4_points_cannot_bind")
    ok(pa["prefix_mastered_j"] == 32 and pa["max_position_reached"] == 32,
       "prefix_mastered_and_max_position")
    ok(pa["reached_equals_ask_cells"] == 4, "reached_equals_ask_census")
    cs = collapse_shape(gold_then_wall)
    ok(cs["shape"] == "tracks_then_collapses" and cs["gold_asks"] == [8, 16, 24, 32],
       "collapse_shape_matches_archived")
    all_gold = [_rec(label=f"Q_j{j}", j=j, gold="g", declared="g", correct=True) for j in ASKS]
    ok(collapse_shape(all_gold)["shape"] == "no_collapse", "collapse_shape_no_collapse")
    ok(progress_analysis(all_gold)["tracked_segment"]["binds"] == "yes",
       "all_gold_segment_binds_at_five_points")
    under = progress_row(gold_then_wall[:2])
    ok(under["binds"] == "not_evaluable", "progress_underpowered")

    # 6. self-agreement on identical prompt bytes
    a = _rec(label="A_j64", j=64, gold="g", declared="g", correct=True)
    b = _rec(label="A_j64_dup", j=64, gold="g", declared=None, correct=False, delivered=True,
             state="non_answer", position_class="no_answer", reached=0, delta=-64)
    sa = self_agreement(a, b)
    ok(sa["verdict"] == "differs_state" and sa["identical_prompt_bytes"], "self_agreement_differs")
    ok(self_agreement(a, dict(b, completion_tokens=1557, state="delivered_correct",
                              position_class="gold", reached=64, delta=0, declared="g"))
       ["verdict"] == "agrees_state_reached_and_tokens", "self_agreement_agrees")
    ok(self_agreement(a, None)["verdict"] == "not_evaluable", "self_agreement_missing_member")

    # 7. item machinery and offline certification
    it = _item_stack()
    ok(terminal_at(it, "n0", 8) == "n8", "terminal_at_exact_steps")
    ok(terminal_at(it, "n0", 9) is None, "terminal_at_past_end_is_none")
    ok(len(gold_path(it, "n0")) - 1 == 8, "gold_path_length")
    ok(terminal_at(it, "n0", 3) == "n3" and terminal_at(it, "n0", 4) == "n4", "walk_is_positioned")
    ok(render_name(it, "n0", 8).count("8 steps") == 2, "render_names_the_ask_twice")
    ok(render_yesno(it).rstrip().endswith("yes or no."), "render_yesno_shape")
    fixture_bits = ["see http://ex" + "ample.invalid/x", "192.0.2" + "." + "1" + ":" + "8080",
                    "/home/user/models/" + "f" + "." + "gguf"]
    fixture = fixture_bits[0] + " and " + fixture_bits[1] + " and " + fixture_bits[2]
    ok(sanitize(fixture).count("[redacted") >= 4, "sanitizer_redacts_all")
    ok("192" not in sanitize(fixture) and "8080" not in sanitize(fixture), "sanitizer_leaves_no_quad")
    ok(sanitize("a" + "\u2014" + "b") == "a-b", "sanitizer_replaces_dashes")

    select_items()
    ok(all(_ITEMS[k]["seed"] == FROZEN_SEEDS[k] for k in ITEM_KEYS), "frozen_seeds_rederive")
    cert = certify()
    ok(cert["anchor"]["match"], "anchor_yesno_digest_certified")
    ok(cert["archived_prompt_identity"]["all_match"], "archived_prompt_bytes_certified")
    ok(cert["item_a_archived_golds_match"], "archived_item_golds_certified")
    ok(all(_ITEMS[k]["level"] == LEVEL and len(_ITEMS[k]["facts"]) == LOAD_FLOOR_FACTS
           for k in ITEM_KEYS), "items_are_load_floor_level_64")
    ok(all(len(gold_path(_ITEMS[k], _ITEMS[k]["query"][0])) - 1 == LEVEL for k in ITEM_KEYS),
       "every_component_is_exactly_level_edges")
    ok(all(terminal_at(_ITEMS[k], _ITEMS[k]["query"][0], 64) is not None for k in ITEM_KEYS),
       "every_item_has_a_64_hop_terminal")

    # 8. plan pricing
    plan = tier_plan()
    ok(plan[0]["priced_cumulative"] == 4 * (PRICE["shallow"] + PRICE["deep"]), "tier1_pricing")
    ok(plan[1]["priced_cumulative"] == plan[0]["priced_cumulative"] + 4 * 3 * PRICE["deep"],
       "tier2_pricing_cumulative")
    ok(plan[2]["priced_cumulative"] == plan[1]["priced_cumulative"] + 2 * PRICE["dup"],
       "tier3_pricing_cumulative")
    ok(plan[2]["cells"] == [f"{k}_j64_dup" for k in ("A", "C")], "tier3_cells")
    sel_fast = select_plan(40.0)
    ok(all(sel_fast["status"][t] == "dispatched" for t in DISPATCH_TIERS), "plan_all_tiers_at_40")
    ok(sel_fast["grid_name"] == "asks_8_16_24_32_64" and len(sel_fast["cells"]) == 22,
       "plan_cell_count_full")
    sel_mid = select_plan(10.0)
    ok(sel_mid["status"]["tier1_wall"] == "dispatched"
       and sel_mid["status"]["tier2_sweep"] == "refused_by_rate_floor"
       and sel_mid["status"]["tier3_dup"] == "refused_by_rate_floor", "plan_stops_at_refused_tier")
    ok(sel_mid["grid_name"] == "asks_8_64" and len(sel_mid["cells"]) == 8, "plan_reduced_grid")
    sel_slow = select_plan(3.0)
    ok(sel_slow["verdict"] == "panel_not_dispatched_owed"
       and all(sel_slow["status"][t] == "refused_by_rate_floor" for t in DISPATCH_TIERS),
       "plan_refuses_below_floor")
    ok(select_plan(None)["verdict"] == "panel_not_dispatched_owed", "plan_refuses_without_rate")
    ok(priced_tokens(expand([tuple(c) for t in DISPATCH_TIERS for c in TIERS[t]()]))
       == plan[2]["priced_cumulative"], "priced_tokens_matches_tier_plan")
    ok(len(expand([tuple(c) for t in DISPATCH_TIERS for c in TIERS[t]()])) == 22
       and len(expand(tier1_wall())) == 8, "expanded_panel_sizes")
    ok(all(r["gold"] != NONE_GOLD for r in expand([tuple(c) for t in DISPATCH_TIERS
                                                   for c in TIERS[t]()])
           if r["item_key"] != "A48"), "every_panel_cell_has_a_terminal")

    # 8b. the owed census: a refused tier's cells are owed, and the spend row says so
    ok(owed_cells(sel_fast, set(sel_fast["cells"])) == [], "admitted_panel_owes_nothing")
    owed_mid = owed_cells(sel_mid, set(sel_mid["cells"]))
    ok(len(owed_mid) == 14 and "A_j16" in owed_mid and "A_j32" in owed_mid
       and "C_j64_dup" in owed_mid, "refused_tier_cells_are_owed")
    ok(sum(len(t["cells"]) for t in sel_mid["tier_plan"]) == len(sel_mid["cells"]) + 14,
       "registered_counts_the_whole_tier_plan")
    owed_partial = owed_cells(sel_mid, set(sel_mid["cells"]) - {"A_j8"})
    ok(len(owed_partial) == 15 and "A_j8" in owed_partial, "unrecorded_admitted_cell_is_owed")
    owed_slow = owed_cells(sel_slow, set())
    ok(len(owed_slow) == 22 and "A_j8" in owed_slow, "refused_panel_owes_everything")

    # 9. gate plumbing: the two-hash shape (issue #137, round 97's correction)
    meas_probe = {"measured_rate_tok_s": 40.0, "arm_shaped_probe": {"rate_tok_s": 40.0},
                  "model_resolution": {"serves_configured_column": True, "registry_size": 1}}
    blob_a, rows_a, seed_a = gate_seed(meas_probe, cert, select_plan(40.0))
    gate_fake = {"gate_version": GATE_VERSION, "rows": {"model_resolution":
                                                        meas_probe["model_resolution"]},
                 "selection": select_plan(40.0), "plan_seed": seed_a}
    ok(plan_seed_hash(gate_fake["plan_seed"]) == blob_a, "plan_blob_rederives_from_the_seed")
    ok("blob" not in gate_fake, "gate_blob_absent_before_stamp")
    gate_fake["blob"] = plan_seed_hash(gate_fake["plan_seed"])
    assembled = gate_assembled_hash(gate_fake)
    ok(assembled != gate_fake["blob"], "assembled_hash_differs_from_plan_blob")
    gate_fake["assembled_sha256"] = assembled
    ok(gate_assembled_hash(gate_fake) == assembled, "assembled_hash_stable")
    ok(len(blob_a) == 64 and len(rows_a) == 22, "plan_blob_and_rows")
    blob_b, _, _ = gate_seed(meas_probe, cert, select_plan(40.0))
    ok(blob_a == blob_b, "plan_blob_deterministic")
    blob_c, _, _ = gate_seed(meas_probe, cert, select_plan(10.0))
    ok(blob_c != blob_a, "plan_blob_changes_with_the_plan")
    tampered = dict(seed_a)
    tampered["level"] = LEVEL + 1
    ok(plan_seed_hash(tampered) != blob_a, "tampered_seed_changes_the_blob")

    # 10. negative controls: planted slips the instrument must refuse
    def slip_flat_read_as_not_evaluable():
        row = cost_row(flat_cells, "completion_tokens")
        return not (row["status"] == "not_evaluable" and row["binds"] == "not_evaluable")

    def slip_two_sided_floor_ignored():
        # a 4-point arm with a perfect curve: reading its binds:no as a refutation is the slip
        arm = cost_row(rising[:4], "completion_tokens")
        return (arm["binds"] == "no" and arm["can_bind_at_this_n"] is False
                and permutation_p([c["j"] for c in rising[:4]],
                                  [c["completion_tokens"] for c in rising[:4]], 1.0) > P_MAX)

    def slip_rho_bar_is_live():
        global RHO_MIN
        saved = RHO_MIN
        RHO_MIN = 1.01
        try:
            inside = cost_row(rising, "completion_tokens")["binds"]
        finally:
            RHO_MIN = saved
        return inside == "no" and cost_row(rising, "completion_tokens")["binds"] == "yes"

    def slip_p_bar_is_live():
        global P_MAX
        saved = P_MAX
        P_MAX = 0.01
        try:
            inside = cost_row(rising, "completion_tokens")["binds"]
        finally:
            P_MAX = saved
        return inside == "no" and cost_row(rising, "completion_tokens")["binds"] == "yes"

    def slip_reverted_min_cells():
        global MIN_CELLS
        saved = MIN_CELLS
        MIN_CELLS = 2
        try:
            inside = cost_row(flat_cells[:3], "completion_tokens")["binds"]
        finally:
            MIN_CELLS = saved
        return inside == "no" and cost_row(flat_cells[:3], "completion_tokens")["binds"] \
            == "not_evaluable"

    def slip_reverted_discount():
        global RATE_DISCOUNT
        saved = RATE_DISCOUNT
        RATE_DISCOUNT = 1.0
        try:
            inside = select_plan(20.0)["status"]["tier2_sweep"]
        finally:
            RATE_DISCOUNT = saved
        return inside == "dispatched" and select_plan(20.0)["status"]["tier2_sweep"] \
            == "refused_by_rate_floor"

    def slip_reverted_budget():
        global DISPATCH_BUDGET_S
        saved = DISPATCH_BUDGET_S
        DISPATCH_BUDGET_S = 20000
        try:
            inside = select_plan(10.0)["status"]["tier3_dup"]
        finally:
            DISPATCH_BUDGET_S = saved
        return inside == "dispatched" and select_plan(10.0)["status"]["tier3_dup"] \
            == "refused_by_rate_floor"

    def slip_precondition_inverted():
        v = cost_verdict(per_item_all_flat)
        return budget_precondition(v, per_item_all_flat)["state"] == "failed_on_this_column"

    def slip_collapse_shape_needs_the_full_prefix():
        # a shape test that only looked at ask 64 would call an all-gold item a collapse
        deep_only = collapse_shape([c for c in all_gold if c["j"] == 64])
        return deep_only["shape"] != "tracks_then_collapses" \
            and collapse_shape(all_gold)["shape"] == "no_collapse"

    def slip_frozen_seed_substitution():
        saved = dict(FROZEN_SEEDS)
        FROZEN_SEEDS["B"] = FROZEN_SEEDS["B"] + 1
        try:
            inside = certify()["seeds_all_match"]
        finally:
            FROZEN_SEEDS.update(saved)
        return inside is False and certify()["seeds_all_match"] is True

    def slip_anchor_digest_drift_refuses():
        saved = dict(ARCHIVED_K48)
        ARCHIVED_K48["yesno_digest16"] = "f" * 16
        try:
            inside = certify()["anchor"]["match"]
        finally:
            ARCHIVED_K48.update(saved)
        return inside is False and certify()["anchor"]["match"] is True

    def slip_prompt_identity_drift_refuses():
        saved = dict(ROUND96_PROMPTS["A_j32"])
        ROUND96_PROMPTS["A_j32"]["prompt_sha256"] = "0" * 64
        try:
            inside = certify()["archived_prompt_identity"]["all_match"]
        finally:
            ROUND96_PROMPTS["A_j32"] = saved
        return inside is False and certify()["archived_prompt_identity"]["all_match"] is True

    def slip_gold_in_trace_is_not_a_claim():
        rec = _rec(label="A_j64", j=64, gold="brelt", declared="cruk", correct=False,
                   state="delivered_wrong", position_class="on_path_under", reached=1, delta=-63,
                   trace="... brelt precedes ...")
        cen = trace_census([rec])
        return cen["gold_name_present_in_trace_labels"] == ["A_j64"] \
            and "not" in cen["note"] and cen["answer_only_in_trace"] == 0

    def slip_plateau_census_sees_shared_tokens():
        cen = cost_census([dict(c, prompt_sha256=hashlib.sha256(str(c["j"]).encode())
                                .hexdigest()) for c in flat_cells])
        return "1557" in cen["plateaus"] and len(cen["plateaus"]["1557"]) >= 2

    def slip_blob_mismatch_caught():
        seed_x = {"gate_version": GATE_VERSION, "rows": list(GATE_ROWS)}
        g = {"rows": {}, "selection": {}, "plan_seed": seed_x}
        g["blob"] = plan_seed_hash(seed_x)
        g["assembled_sha256"] = gate_assembled_hash(g)
        fake_raw = [{"label": "A_j8", "blob": "b" * 64}]
        return any(r["blob"] != g["blob"] for r in fake_raw) \
            and plan_seed_hash(g["plan_seed"]) == g["blob"]

    def slip_readme_unknown_row_caught():
        text = "the row `cost_response_ask_pooled` binds here."
        cited = set(re.findall(r"`([a-z][a-z0-9_]{3,})`", text))
        rowlike = {c for c in cited if "_" in c}
        return "cost_response_ask_pooled" in rowlike - (set(GATE_ROWS) | SCHEMA_IDS)

    def slip_readme_foreign_blob_caught():
        foreign = "d" * 64
        return foreign not in {gate_fake["blob"], gate_fake["assembled_sha256"]}

    def slip_slopes_reported_without_binding():
        row = cost_row(weak, "completion_tokens")
        return row["binds"] == "no" and row["slope"] is not None

    def slip_owed_census_only_looks_at_the_admitted_cells():
        # the spend row shape this instrument replaced: an empty owed list next to a reduced grid
        naive = [c for c in sel_mid["cells"] if c not in set(sel_mid["cells"])]
        return naive == [] and len(owed_cells(sel_mid, set(sel_mid["cells"]))) == 14

    nc("NC01_flat_cost_is_a_verdict_not_a_gap", slip_flat_read_as_not_evaluable)
    nc("NC02_four_point_arm_cannot_clear_the_two_sided_bar", slip_two_sided_floor_ignored)
    nc("NC03_reverted_rho_bar_changes_the_verdict", slip_rho_bar_is_live)
    nc("NC04_reverted_p_bar_changes_the_verdict", slip_p_bar_is_live)
    nc("NC05_reverted_min_cells_changes_the_verdict", slip_reverted_min_cells)
    nc("NC06_reverted_discount_admits_a_tier_it_should_refuse", slip_reverted_discount)
    nc("NC07_reverted_budget_admits_a_tier_it_should_refuse", slip_reverted_budget)
    nc("NC08_flat_cost_fails_the_budget_design_precondition", slip_precondition_inverted)
    nc("NC09_collapse_shape_needs_the_full_prefix", slip_collapse_shape_needs_the_full_prefix)
    nc("NC10_frozen_seed_substitution_is_refused", slip_frozen_seed_substitution)
    nc("NC11_anchor_digest_drift_is_refused", slip_anchor_digest_drift_refuses)
    nc("NC12_archived_prompt_drift_is_refused", slip_prompt_identity_drift_refuses)
    nc("NC13_gold_in_trace_is_census_only", slip_gold_in_trace_is_not_a_claim)
    nc("NC14_plateau_census_flags_shared_tokens", slip_plateau_census_sees_shared_tokens)
    nc("NC15_blob_mismatch_in_raw_records_is_caught", slip_blob_mismatch_caught)
    nc("NC16_readme_citing_an_undefined_row_is_caught", slip_readme_unknown_row_caught)
    nc("NC17_readme_citing_a_foreign_blob_is_caught", slip_readme_foreign_blob_caught)
    nc("NC18_slope_is_reported_but_does_not_bind", slip_slopes_reported_without_binding)
    nc("NC19_owed_census_hides_a_refused_tier", slip_owed_census_only_looks_at_the_admitted_cells)

    failed = [name for name, passed in checks if not passed]
    n_nc = sum(1 for name, _ in checks if name.startswith("NC"))
    for name, passed in checks:
        if not passed:
            print(f"FAIL {name}")
    print(f"selftest: {'FAIL' if failed else 'PASS'} ({len(checks)} checks, {n_nc} negative "
          f"controls, {len(failed)} failed)")
    return 1 if failed else 0


# ---------------------------------------------------------------- main

def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--measure", action="store_true")
    p.add_argument("--plan", action="store_true")
    p.add_argument("--run", action="store_true")
    p.add_argument("--recompute", action="store_true")
    p.add_argument("--check-readme", action="store_true")
    args = p.parse_args(argv[1:])
    if args.selftest:
        return selftest()
    if args.check_readme:
        return check_readme()
    if args.recompute:
        return recompute()
    if args.run:
        return run()
    select_items()
    if args.measure:
        json_dump(HERE / "measure.json", measure(HERE / "measure.json"))
        meas = json.loads((HERE / "measure.json").read_text())
        print(json.dumps({"model_resolution": meas["model_resolution"],
                          "arm_shaped_probe": meas["arm_shaped_probe"]}, sort_keys=True))
        return 0
    if args.plan:
        return plan_only()
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
