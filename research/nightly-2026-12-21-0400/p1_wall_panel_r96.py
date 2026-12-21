#!/usr/bin/env python3
"""Nightly round 96 (issue #65, firing 2026-12-21 04:00): pay the P1 debt.

Question: on a healthy 27B-class column, do the four deep name-walk endpoint cells past the
old generator ceiling (k = 48, 49, 50, 64 at each item's deepest step count) deliver the
correct terminal? Round 61 (2026-11-12, `research/nightly-2026-11-12-0232/`) registered this
panel as prediction P1 and owed it to "the next healthy 27B-class firing"; that firing ran
at about 1 completion token per second under a co-fired load and dispatched only the shallow
anchor and a dead-end control. The registered discriminator, carried here unchanged:

  at least 3 of 4 endpoints deliver the correct terminal - the measured ladder wall is an
  output-budget and output-policy artifact (the issue #126 reading);
  at most 1 of 4 delivers (censor at the cap, or a position error on the right path, the
  round-59 shape) - the length-generalization reading (rows T1 through T3 in the round-61
  gate) survives on this class;
  exactly 2 of 4 - registered here as `undecided`, a middle round 61 did not name.

The item machinery is the round-61 port of the round-55 name-space stack: per-item generation
with the entity-pool raise caught (issue #129), the C = 2 load-floor selection (the smallest
load in the corpus, so depth and prompt size are decoupled - issue #71 option 2), the archived
k = 48 anchor item re-certified byte-identically from its prompt digest before any prompt is
spent, and the byte-identical name-walk template. Prompts therefore pair cell-for-cell with
rounds 51 through 61 on the same items.

Readout policy (issue #94): the visible answer field only. The trace is stored for the issue
#105 exposure census and the issue #281 termination census; no trace-recovery rule is applied
(round 50's calibration failure).

Registered additions this round, all decided before the first dispatch:
- the issue #100 self-agreement control at the wall cell: `C64_j64_dup` is the same prompt
  bytes, the same cap and temperature 0 as `C64_j64`. Identical bytes have never been repeated
  at depth on this class (issue #91 shows they can differ at shallow depth).
- the issue #281 termination census: completion-token counts are compared across records with
  distinct prompt digests, so a plateau (the same count on different items) is recorded as a
  plateau and never as a delivery shape.
- a rung contrast (tier 3, conditional): `C64_j64` at a 1024 rung against the same item at the
  2048 cap, which is the budget-versus-competence pair issue #267 asks for on this family.
- plan scoping on a pre-dispatch rate measurement (the standing round-61 rule), priced per arm
  from archived record token counts, with the measured probe rate discounted by 0.75 because
  round 95 measured cap-filling calibration probes 25 percent optimistic about realized arm
  throughput (issue #255).

House contract: stdlib only; `--selftest` with planted-slip negative controls; every record
carries the frozen gate blob; `NIGHTLY_BASE_URL` / `NIGHTLY_MODEL_ID` / `NIGHTLY_API_KEY` are
read from the environment and never written anywhere; at most 40 prompts; max_tokens <= 2048.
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
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "generators"))

import ladders  # noqa: E402

ROUND_DIR = "nightly-2026-12-21-0400"
GATE_VERSION = "r96-p1-wall-panel-1"

SEED_BASE = 20261005          # round 51's seed base: the k = 48 anchor is the archived item
SCAN = 300                    # round 51's scan width (the issue #129 measurement table)
MAX_TOKENS = 2048             # protocol cap
RUNG_MID = 1024               # the tier-3 contrast rung (issue #267)
CALL_CAP = 40
TIMEOUT_S = 900
DISPATCH_BUDGET_S = 1500      # registered wall-clock guard on the dispatch phase
ARM_BUDGET_S = 600            # per-arm wall-clock censor marker
RATE_DISCOUNT = 0.75          # round 95 measured probe optimism (issue #255)
MIN_RATE_TOK_S = 2.0          # below this the deep panel is not deliverable in the budget
MAX_RETRIES_TOTAL = 2
NONE_GOLD = "NONE"

# Archived anchors, read from the landed records, not from memory.
ARCHIVED_K48 = {"seed": 116261051, "yesno_digest16": "068bc6a1fb0620fb"}
ARCHIVED_R61 = {"A48_j8": {"declared": "trackst", "gold": "trackst",
                           "completion_tokens": 1123, "finish_reason": "stop"}}

# Pricing per arm, in completion tokens, from the landed records of this family:
# A48_j8 and A49_deadend measured 1123 and 1025 at cap 2048 (round 61 raw.jsonl); a deep cell
# is priced at 1500 against round 61's own estimate of "roughly 6000 tokens" for four; the
# j = 32 cells are interpolated between the shallow and the deep price.
PRICE = {"shallow": 1120, "mid": 1300, "deep": 1500, "dead_end": 1030}

GATE_ROWS = (
    "model_resolution",
    "archived_anchor_certified",
    "pre_dispatch_rate",
    "priced_plan_tokens",
    "plan_selection",
    "dispatch_spend",
    "p1_endpoints",
    "p1_verdict",
    "cross_firing_anchor",
    "self_agreement",
    "dead_end_controls",
    "delivery_census",
    "token_plateaus",
    "trace_exposure",
    "wallclock_censored",
    "depth_spread",
    "rung_contrast",
)

# ---------------------------------------------------------------- tiers (frozen pre-dispatch)

TIER1 = [
    ("A49_deadend", "A49", 1, MAX_TOKENS, "dead_end", "dead_end"),
    ("C64_deadend", "C64", 1, MAX_TOKENS, "dead_end", "dead_end"),
    ("A48_j8", "A48", 8, MAX_TOKENS, "name", "shallow"),
    ("A48_j48", "A48", 48, MAX_TOKENS, "name", "deep"),
    ("A49_j49", "A49", 49, MAX_TOKENS, "name", "deep"),
    ("B50_j50", "B50", 50, MAX_TOKENS, "name", "deep"),
    ("C64_j64", "C64", 64, MAX_TOKENS, "name", "deep"),
    ("C64_j64_dup", "C64", 64, MAX_TOKENS, "dup", "deep"),
]
TIER2 = [
    ("C64_j8", "C64", 8, MAX_TOKENS, "name", "shallow"),
    ("C64_j32", "C64", 32, MAX_TOKENS, "name", "mid"),
    ("A49_j32", "A49", 32, MAX_TOKENS, "name", "mid"),
]
TIER3 = [
    ("C64_j64_rung1024", "C64", 64, RUNG_MID, "rung", "deep"),
]
TIERS = (("tier1", TIER1), ("tier2", TIER2), ("tier3", TIER3))
P1_CELLS = ("A48_j48", "A49_j49", "B50_j50", "C64_j64")
DUP_PAIRS = (("C64_j64", "C64_j64_dup"),)

CENSUS_PROMPT = ("Rule: for all x, y, z: if x precedes y and y precedes z, then x precedes z. "
                 "Facts: alby precedes birch. birch precedes cobin. Question: does alby precedes "
                 "cobin? Answer with exactly one word: yes or no.")

# ---------------------------------------------------------------- sanitization (public-only rule)

URL_RE = re.compile("https?:" + "//" + r"\S+|\S+\.(?:invalid|example|local)\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b")
HOSTPORT_RE = re.compile(r"\b(?:local" + r"host|0\.0\.0\.0)(?::\d+)?\b", re.IGNORECASE)
NAMEDHOST_RE = re.compile(r"(?<![\w.-])[a-z][a-z0-9]*(-[a-z0-9]+)+\s*:\d{2,5}\b")
PATH_RE = re.compile(r"(?:/(?:[A-Za-z0-9_.-]+/)+)?(?:models?|home)/[A-Za-z0-9_.-]+")
SERVING_RE = re.compile(r"\b[a-z0-9][a-z0-9._-]*-(?:iq\d+|q\d+|ud-q\d+)(?:[_-]?[a-z0-9]+)*\b")
DASHES = ("\u2014", "\u2013")


def sanitize(text, limit: int = 6000) -> str:
    """Strip endpoint, address, host, path and serving-id shapes from anything written down."""
    if text is None:
        return ""
    out = str(text)
    out = URL_RE.sub("[REDACTED-URL]", out)
    out = IP_RE.sub("[REDACTED-ADDRESS]", out)
    out = HOSTPORT_RE.sub("[REDACTED-HOST]", out)
    out = NAMEDHOST_RE.sub("[REDACTED-HOST]", out)
    out = PATH_RE.sub("[REDACTED-PATH]", out)
    out = SERVING_RE.sub("[REDACTED-BUILD]", out)
    for bad in ("NIGHTLY_BASE_URL", "NIGHTLY_API_KEY", "NIGHTLY_MODEL_ID"):
        val = os.environ.get(bad)
        if val and len(val) > 3:
            out = out.replace(val, "[REDACTED-ENV]")
    for d in DASHES:
        out = out.replace(d, "-")
    out = out.replace("\r", "")
    return out[:limit]


# ---------------------------------------------------------------- frozen loaders (issue #268)

def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def frozen_score():
    """Wilson and the rest of the statistics come from evaluation/frozen/score.py, never from a
    local copy (issue #268). The loader is proven by a planted control in --selftest: the frozen
    wilson raises on n = 0 so an empty cell stays not_evaluable."""
    return _load("frozen_score", "evaluation/frozen/score.py")


def wilson_interval(k: int, n: int) -> tuple[float, float] | None:
    if n <= 0:
        return None
    return frozen_score().wilson(k, n)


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
    """Per-item generation with the entity-pool raise caught (issue #129). Same seed convention
    as ladders.generate_items, so every item is byte-identical to the shipped generator's."""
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


def cell_src(item: dict, kind: str) -> str:
    if kind == "dead_end":
        adj = adjacency(item)
        return sorted(t for t in {t for _, _, t in item["facts"]} if t not in adj)[0]
    return item["query"][0]


def fact_block(item: dict) -> str:
    return "\n".join(f"{s} {r} {t}." for s, r, t in item["facts"])


def render_name(item: dict, src: str, j: int) -> str:
    """Byte-identical to the round-55/round-61 name-walk template."""
    return (f"{item['rule']}\nFacts:\n{fact_block(item)}\n\n"
            f"Task: start at {src} and follow the direct links for exactly {j} steps. "
            "Answer with exactly one entity name, or the single word NONE if the links run out "
            f"before {j} steps.")


def render_yesno(item: dict) -> str:
    """The frozen hop_chain_yes_no_v1 shape used only to certify the archived anchor block."""
    facts = fact_block(item)
    qs, qrel, qt = item["query"]
    return (f"{item['rule']}\nFacts:\n{facts}\n\n"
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
    for key, level in (("A49", 49), ("B50", 50), ("C64", 64)):
        lf = load_floor(level)
        assert lf, f"level {level} produced no load-floor items in the scan"
        check_item(lf[0])
        _ITEMS[key] = lf[0]
    return _ITEMS


def certify_anchor() -> dict:
    """Issue #211-adjacent precondition: the archived item is the archived item, checked offline
    before any prompt is spent."""
    item = _ITEMS["A48"]
    digest16 = sha256(render_yesno(item))[:16]
    return {"row": "archived_anchor_certified",
            "seed": item["seed"], "yesno_digest16": digest16,
            "expected16": ARCHIVED_K48["yesno_digest16"],
            "match": digest16 == ARCHIVED_K48["yesno_digest16"],
            "n_facts": len(item["facts"]),
            "name_digest": sha256(render_name(item, item["query"][0], 8))}


def expand(plan: list) -> list:
    """Panel expansion before any endpoint call: prompt bytes, gold from the independent solver."""
    out = []
    for label, key, j, cap, kind, price_key in plan:
        item = _ITEMS[key]
        src = cell_src(item, kind)
        gold = terminal_at(item, src, j)
        gold = NONE_GOLD if gold is None else gold
        assert (gold == NONE_GOLD) == (kind == "dead_end"), (label, gold, kind)
        prompt = render_name(item, src, j)
        out.append({"label": label, "item_key": key, "level": item["level"], "seed": item["seed"],
                    "src": src, "j": j, "cap": cap, "kind": kind, "gold": gold,
                    "n_facts": len(item["facts"]), "prompt": prompt,
                    "prompt_sha256": sha256(prompt), "price_key": price_key})
    return out


def priced_tokens(rows: list) -> int:
    return sum(PRICE[r["price_key"]] for r in rows)


def select_plan(rate: float | None) -> dict:
    """Frozen scoping rule (the standing round-61 rule: scope the panel on a measured rate
    before committing, and register what does not fit instead of burning the cap on it).

    tier1 (the P1 panel plus its controls and the self-agreement duplicate) is admitted when
    the discounted measured rate clears MIN_RATE_TOK_S and its priced time fits twice the
    dispatch budget; below that the panel is registered as owed, exactly as round 61 did.
    tier2 and tier3 are admitted only while the priced time of all tiers taken so far stays
    inside DISPATCH_BUDGET_S."""
    eff = None if rate is None else rate * RATE_DISCOUNT
    chosen: list[tuple[str, list]] = []
    total_price = 0
    status: dict[str, str] = {}
    times: dict[str, float] = {}
    for name, tier in TIERS:
        add = priced_tokens(expand(tier))
        if eff is None or eff < MIN_RATE_TOK_S:
            status[name] = "refused_by_rate_floor"
            continue
        time_so_far = (total_price + add) / eff
        times[name] = round(time_so_far, 1)
        limit = 2 * DISPATCH_BUDGET_S if name == "tier1" else DISPATCH_BUDGET_S
        if time_so_far > limit:
            status[name] = "owed_registered_not_dispatched"
            break  # a later tier never rides on top of a panel that was not admitted
        status[name] = "dispatched"
        chosen.append((name, tier))
        total_price += add
    return {"tiers": [n for n, _ in chosen], "status": status, "priced_time_s_by_tier": times,
            "priced_tokens": total_price, "measured_rate": rate,
            "effective_rate": None if eff is None else round(eff, 3),
            "priced_time_s": None if eff is None else round(total_price / eff, 1),
            "budget_s": DISPATCH_BUDGET_S}


# ---------------------------------------------------------------- readout and census

NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*")


def declared_answer(content: str, vocab: set) -> tuple[str | None, bool]:
    """The last entity name in the visible answer field, else the NONE sentinel. An empty answer
    field is not a delivery (issue #252): the reasoning channel can consume the whole budget."""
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


def plateau_census(records: list) -> dict:
    """Issue #281: a completion-token count shared by records with distinct prompt digests is a
    plateau, not a delivery shape. Equal counts on the same prompt bytes are a duplicate."""
    groups: dict[int, set] = {}
    for r in records:
        n = r.get("completion_tokens")
        if n is None:
            continue
        groups.setdefault(n, set()).add(r["prompt_sha256"])
    plateaus = {n: sorted(h)[:4] for n, h in groups.items() if len(h) >= 2}
    counts = sorted(groups)
    top = max(groups, key=lambda n: len(groups[n])) if groups else None
    return {"n_records": len(records), "distinct_counts": len(groups),
            "max_multiplicity": 0 if top is None else len(groups[top]),
            "plateaus": plateaus,
            "unused_rung_max": max((r["cap"] - r["completion_tokens"] for r in records
                                    if r.get("completion_tokens") is not None), default=None),
            "finish_reasons": {fr: sum(1 for r in records if r.get("finish_reason") == fr)
                               for fr in sorted({str(r.get("finish_reason")) for r in records})}}


def p1_verdict(cell_rows: dict) -> dict:
    """The registered discriminator. A cell that delivered nothing is not a wrong answer: it is
    counted in the denominator as dispatched and named in `non_deliveries`."""
    if any(cell_rows[c].get("state") == "not_dispatched" for c in P1_CELLS):
        return {"row": "p1_verdict", "correct": None, "n": len(P1_CELLS),
                "verdict": "panel_not_dispatched_owed",
                "cells_correct": [], "non_deliveries": [c for c in P1_CELLS
                                                         if cell_rows[c].get("state")
                                                         == "not_dispatched"],
                "wilson95": None,
                "note": "the rate gate refused the panel before any dispatch (issue #255, "
                        "round-61 precedent): the prediction stays owed, it is not a 0 of 4"}
    got = [c for c in P1_CELLS if cell_rows[c]["state"] == "delivered_correct"]
    non_deliv = [c for c in P1_CELLS if cell_rows[c]["state"] in ("not_delivered", "non_answer",
                                                                   "not_evaluable")]
    k, n = len(got), len(P1_CELLS)
    if k >= 3:
        verdict = "output_budget_or_policy_artifact"
    elif k <= 1:
        verdict = "length_generalization_survives"
    else:
        verdict = "undecided"
    interval = wilson_interval(k, n)
    return {"row": "p1_verdict", "correct": k, "n": n, "verdict": verdict,
            "cells_correct": got, "non_deliveries": non_deliv,
            "wilson95": None if interval is None else [round(interval[0], 4), round(interval[1], 4)],
            "note": "n = 4 cells, one record each; the interval is descriptive, not a "
                    "confirmatory claim (exploratory floor n = 40, pins.json)"}


# ---------------------------------------------------------------- gate plumbing

def gate_blob(gate: dict) -> str:
    body = {k: v for k, v in gate.items() if k != "blob"}
    return sha256(json.dumps(body, sort_keys=True, separators=(",", ":")))


def json_dump(path: pathlib.Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def append_jsonl(path: pathlib.Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


# ---------------------------------------------------------------- modes

def measure(path: pathlib.Path) -> dict:
    ids = get_models()
    resolution = {"row": "model_resolution", "serves_configured_column":
                  os.environ.get("NIGHTLY_MODEL_ID", "") in ids, "registry_size": len(ids)}
    probes = []
    for i in range(2):
        rec = chat(CENSUS_PROMPT, 256)
        probes.append({"probe": i, "elapsed_s": rec["elapsed_s"],
                       "completion_tokens": rec["completion_tokens"],
                       "finish_reason": rec["finish_reason"], "cap": rec["cap"],
                       "census_correct": (rec["content"] or "").strip().lower() == "yes",
                       "trace_chars": rec["trace_chars"],
                       "reasoning_supplying_field": rec["reasoning_supplying_field"]})
    usable = [p for p in probes if p["completion_tokens"] and p["elapsed_s"]]
    rate = None
    if usable:
        rate = round(sum(p["completion_tokens"] / p["elapsed_s"] for p in usable) / len(usable), 3)
    out = {"gate_version": GATE_VERSION, "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "model_resolution": resolution, "census_probes": probes,
           "measured_rate_tok_s": rate,
           "rate_note": "cap-256 census probes; round 95 measured this shape 25 percent "
                        "optimistic about realized arm throughput (issue #255), so the plan "
                        "gate discounts it by RATE_DISCOUNT"}
    json_dump(path, out)
    return out


def calibrate(path: pathlib.Path) -> int:
    """One arm-shaped calibration dispatch: the archived anchor prompt at the 2048 cap. The
    cap-256 census probes measure queue wait as much as throughput (issue #255), so the number
    the next round needs is a long completion on a real item. House precedent: round 61's
    pre-gate calibration dispatch was the anchor cell at cap 2048. This is a measurement, not a
    P1 arm: the panel verdict stays owed."""
    select_items()
    cert = certify_anchor()
    meas = json.loads(path.read_text())
    selection = select_plan(meas["measured_rate_tok_s"])
    blob, _ = gate_seed(meas, cert, selection)
    write_plan_artifacts([], blob)
    rows = expand([("CAL_A48_j8", "A48", 8, MAX_TOKENS, "calibration", "shallow")])
    r = rows[0]
    vocab = {w.lower() for s_, _, t_ in _ITEMS["A48"]["facts"] for w in (s_, t_)}
    attempt = chat(r["prompt"], r["cap"])
    declared, delivered = declared_answer(attempt["content"], vocab)
    rec = {**{k: r[k] for k in ("label", "item_key", "level", "src", "j", "cap", "kind",
                                "gold", "n_facts", "prompt_sha256")},
           **attempt, "attempts": 1, "declared": declared, "delivered": delivered,
           "correct": declared is not None and declared == r["gold"]}
    rec["state"] = delivery_state(rec)
    rec["blob"] = blob
    append_jsonl(HERE / "raw.jsonl", rec)
    rate = (None if not attempt["completion_tokens"] or not attempt["elapsed_s"]
            else round(attempt["completion_tokens"] / attempt["elapsed_s"], 3))
    meas["arm_shaped_probe"] = {"cell": "CAL_A48_j8", "cap": r["cap"],
                                "completion_tokens": attempt["completion_tokens"],
                                "elapsed_s": attempt["elapsed_s"], "rate_tok_s": rate,
                                "finish_reason": attempt["finish_reason"],
                                "note": "one long completion on a real item; this is the shape a "
                                        "dispatch plan should be priced against (issue #255)"}
    meas["anchor_readout"] = {"declared": declared, "gold": r["gold"], "correct": rec["correct"],
                              "archived_declared": ARCHIVED_R61["A48_j8"]["declared"],
                              "matches_archived": declared == ARCHIVED_R61["A48_j8"]["declared"],
                              "archived_completion_tokens": ARCHIVED_R61["A48_j8"]["completion_tokens"],
                              "prompt_sha256": r["prompt_sha256"]}
    json_dump(path, meas)
    print(json.dumps({"state": rec["state"], "tokens": attempt["completion_tokens"],
                      "elapsed_s": attempt["elapsed_s"], "rate_tok_s": rate,
                      "matches_archived": meas["anchor_readout"]["matches_archived"]},
                     sort_keys=True))
    return 0


def gate_seed(meas: dict, cert: dict, selection: dict) -> tuple[str, list]:
    """Deterministic gate seed: identical whether the panel dispatches or the rate gate refuses
    it, so a calibration record and the panel share one blob."""
    plan_rows = [r for tier in selection["tiers"] for r in expand(dict(TIERS)[tier])]
    blob_seed = {"gate_version": GATE_VERSION, "rows": list(GATE_ROWS), "selection": selection,
                 "gate_rate": meas.get("gate_rate_used"),
                 "cert": cert, "cells": [{k: r[k] for k in
                                          ("label", "item_key", "level", "j", "cap", "kind",
                                           "gold", "n_facts", "prompt_sha256")} for r in plan_rows],
                 "p1_cells": list(P1_CELLS), "price": PRICE, "discount": RATE_DISCOUNT,
                 "budget_s": DISPATCH_BUDGET_S, "min_rate": MIN_RATE_TOK_S,
                 "seed_base": SEED_BASE, "scan": SCAN,
                 "measured_rate": meas["measured_rate_tok_s"]}
    return sha256(json.dumps(blob_seed, sort_keys=True, separators=(",", ":"))), plan_rows


def write_plan_artifacts(plan_rows: list, blob: str) -> None:
    (HERE / "prompts.jsonl").write_text("", encoding="utf-8")
    for r in plan_rows:
        append_jsonl(HERE / "prompts.jsonl",
                     {"label": r["label"], "item_key": r["item_key"], "level": r["level"],
                      "src": r["src"], "j": r["j"], "cap": r["cap"], "kind": r["kind"],
                      "gold": r["gold"], "n_facts": r["n_facts"], "price_key": r["price_key"],
                      "prompt_chars": len(r["prompt"]), "prompt_sha256": r["prompt_sha256"],
                      "blob": blob})
    with (HERE / "prompts_text.jsonl").open("w", encoding="utf-8") as fh:
        for r in plan_rows:
            fh.write(json.dumps({"label": r["label"], "prompt_sha256": r["prompt_sha256"],
                                 "prompt": r["prompt"]}, sort_keys=True) + "\n")
    json_dump(HERE / "sampler.json", {"temperature": 0, "max_tokens": MAX_TOKENS,
                                      "rung_mid": RUNG_MID, "seed_policy":
                                      "seed_base + 2_000_000 * level + i, per-item, load-floor C=2",
                                      "seed_base": SEED_BASE, "blob": blob})


def run() -> int:
    t_start = time.time()
    measure_path = HERE / "measure.json"
    meas = json.loads(measure_path.read_text()) if measure_path.exists() else measure(measure_path)
    items = select_items()
    cert = certify_anchor()
    if not cert["match"]:
        print("ANCHOR CERTIFICATION FAILED: the archived item does not reproduce")
        return 2
    if not meas["model_resolution"]["serves_configured_column"]:
        print("MODEL UNAVAILABLE: the configured column is not in the live registry (issue #211)")
        return 2
    arm = (meas.get("arm_shaped_probe") or {}).get("rate_tok_s")
    gate_rate = arm if arm else meas["measured_rate_tok_s"]
    meas["gate_rate_used"] = {"value": gate_rate,
                              "source": "arm_shaped_probe" if arm else "cap256_census_probes",
                              "cap256_probes_tok_s": meas["measured_rate_tok_s"],
                              "note": "issue #255: the cap-256 probe shape reports queue wait "
                                      "as much as host throughput; the arm-shaped measurement "
                                      "is the shape a panel is priced against. Both values are "
                                      "recorded and neither threshold moved."}
    selection = select_plan(gate_rate)
    blob, plan_rows = gate_seed(meas, cert, selection)
    write_plan_artifacts(plan_rows, blob)
    records: list[dict] = []
    for r in plan_rows:
        vocab = set()
        for s, _, t in _ITEMS[r["item_key"]]["facts"]:
            vocab |= {s.lower(), t.lower()}
        attempt = chat(r["prompt"], r["cap"])
        attempts = 1
        spent = sum(int(x.get("attempts", 1)) - 1 for x in records)
        if attempt["error"] and spent < MAX_RETRIES_TOTAL:
            attempts += 1
            attempt = chat(r["prompt"], r["cap"])
        declared, delivered = declared_answer(attempt["content"], vocab)
        rec = {**{k: r[k] for k in ("label", "item_key", "level", "src", "j", "cap", "kind",
                                    "gold", "n_facts", "prompt_sha256")},
               **attempt, "declared": declared, "delivered": delivered,
               "correct": declared is not None and declared == r["gold"],
               "blob": blob}
        rec["state"] = delivery_state(rec)
        records.append(rec)
        append_jsonl(HERE / "raw.jsonl", rec)
        print(f"{rec['label']:>18} level {rec['level']:>2} j {rec['j']:>2} cap {rec['cap']:>4} "
              f"{rec['state']:>17} tok {rec['completion_tokens']} {rec['elapsed_s']} s", flush=True)
        if time.time() - t_start > DISPATCH_BUDGET_S:
            break

    return assemble(records, cert, meas, selection, blob, t_start)


def assemble(records: list, cert: dict, meas: dict, selection: dict, blob: str,
             t_start: float) -> int:
    by_label = {r["label"]: r for r in records}
    cell_rows = {}
    for label in P1_CELLS:
        r = by_label.get(label)
        if r is None:
            cell_rows[label] = {"state": "not_dispatched"}
            continue
        cell_rows[label] = {"state": r["state"], "gold": r["gold"], "declared": r["declared"],
                            "finish_reason": r["finish_reason"],
                            "completion_tokens": r["completion_tokens"], "cap": r["cap"],
                            "unused_rung": None if r["completion_tokens"] is None
                            else r["cap"] - r["completion_tokens"],
                            "level": r["level"], "j": r["j"], "n_facts": r["n_facts"]}
    verdict = p1_verdict(cell_rows)
    cross = {"row": "cross_firing_anchor", "cell": "A48_j8",
             "archived": ARCHIVED_R61["A48_j8"], "calibration_anchor":
             meas.get("anchor_readout"), "arm_shaped_rate": meas.get("arm_shaped_probe"),
             "this_firing": None if "A48_j8" not in by_label else {
                 "declared": by_label["A48_j8"]["declared"],
                 "completion_tokens": by_label["A48_j8"]["completion_tokens"],
                 "finish_reason": by_label["A48_j8"]["finish_reason"]},
             "prompt_sha256": None if "A48_j8" not in by_label else by_label["A48_j8"]["prompt_sha256"]}
    if cross["this_firing"]:
        cross["declared_matches_archived"] = (cross["this_firing"]["declared"]
                                              == ARCHIVED_R61["A48_j8"]["declared"])
    self_agreement = []
    for a, b in DUP_PAIRS:
        if a in by_label and b in by_label:
            self_agreement.append({
                "pair": f"{a}/{b}", "identical_prompt_bytes":
                by_label[a]["prompt_sha256"] == by_label[b]["prompt_sha256"],
                "declared_a": by_label[a]["declared"], "declared_b": by_label[b]["declared"],
                "agree": by_label[a]["declared"] == by_label[b]["declared"],
                "correct_a": by_label[a]["correct"], "correct_b": by_label[b]["correct"],
                "tokens_a": by_label[a]["completion_tokens"],
                "tokens_b": by_label[b]["completion_tokens"],
                "finish_a": by_label[a]["finish_reason"], "finish_b": by_label[b]["finish_reason"],
                "trace_chars_a": by_label[a]["trace_chars"],
                "trace_chars_b": by_label[b]["trace_chars"]})
    dead = [{"cell": r["label"], "gold": r["gold"], "declared": r["declared"],
             "refused_correctly": r["declared"] == NONE_GOLD, "state": r["state"]}
            for r in records if r["kind"] == "dead_end"]
    states: dict[str, int] = {}
    for r in records:
        states[r["state"]] = states.get(r["state"], 0) + 1
    exposure = {"supplying_fields": sorted({r["reasoning_supplying_field"] for r in records}),
                "trace_present": sum(1 for r in records if r["trace_chars"] > 0),
                "answer_only_in_trace": sum(1 for r in records
                                            if not r["delivered"] and r["trace_chars"] > 0),
                "msg_field_union": sorted({f for r in records for f in r["msg_fields"]})}
    depth = [{"label": r["label"], "level": r["level"], "j": r["j"], "n_facts": r["n_facts"],
              "state": r["state"], "completion_tokens": r["completion_tokens"],
              "finish_reason": r["finish_reason"]}
             for r in records if r["kind"] in ("name", "rung")]
    rung = None
    if "C64_j64" in by_label and "C64_j64_rung1024" in by_label:
        a, b = by_label["C64_j64"], by_label["C64_j64_rung1024"]
        rung = {"same_item_same_depth": a["prompt_sha256"] == b["prompt_sha256"],
                "rung_1024": {"state": b["state"], "tokens": b["completion_tokens"],
                              "finish_reason": b["finish_reason"], "declared": b["declared"]},
                "rung_2048": {"state": a["state"], "tokens": a["completion_tokens"],
                              "finish_reason": a["finish_reason"], "declared": a["declared"]}}
    summary = {"round": 96, "gate_version": GATE_VERSION, "blob": blob,
               "records": len(records), "states": states, "p1_cells": cell_rows,
               "p1_verdict": verdict, "cross_firing_anchor": cross,
               "self_agreement": self_agreement, "dead_end_controls": dead,
               "token_plateaus": plateau_census(records), "trace_exposure": exposure,
               "depth_spread": depth, "rung_contrast": rung,
               "dispatch_wallclock_s": round(time.time() - t_start, 2),
               "wallclock_censored": sum(1 for r in records if r["wallclock_censored"])}
    json_dump(HERE / "summary.json", summary)
    gate = {"gate_version": GATE_VERSION, "schema": "round96-gate-v1", "rows": list(GATE_ROWS),
            "model_resolution": meas["model_resolution"],
            "archived_anchor_certified": cert,
            "pre_dispatch_rate": {"measured_tok_s": meas["measured_rate_tok_s"],
                                  "gate_rate_used": meas.get("gate_rate_used"),
                                  "discount": RATE_DISCOUNT,
                                  "probes": meas["census_probes"]},
            "priced_plan_tokens": selection["priced_tokens"],
            "plan_selection": selection,
            "dispatch_spend": {"dispatched": len(records), "cap": CALL_CAP,
                               "retries": retries_of(records)},
            "p1_endpoints": cell_rows, "p1_verdict": verdict,
            "cross_firing_anchor": cross, "self_agreement": self_agreement,
            "dead_end_controls": dead, "delivery_census": states,
            "token_plateaus": plateau_census(records), "trace_exposure": exposure,
            "wallclock_censored": summary["wallclock_censored"],
            "depth_spread": depth, "rung_contrast": rung, "blob": blob}
    gate["blob"] = gate_blob(gate)
    json_dump(HERE / "gate.json", gate)
    print(json.dumps({"p1_verdict": verdict["verdict"], "correct": verdict["correct"],
                      "states": states, "plateaus": gate["token_plateaus"]["plateaus"]},
                     sort_keys=True))
    return 0


def retries_of(records: list) -> int:
    return sum(int(r.get("attempts", 1)) - 1 for r in records)


def recompute() -> int:
    records = [json.loads(l) for l in (HERE / "raw.jsonl").read_text().splitlines() if l.strip()]
    cert = certify_anchor_after_load()
    meas = json.loads((HERE / "measure.json").read_text())
    gate_old = json.loads((HERE / "gate.json").read_text())
    summary_old = json.loads((HERE / "summary.json").read_text())
    selection = gate_old["plan_selection"]
    return assemble(records, cert, meas, selection, gate_old["blob"],
                    time.time() - summary_old.get("dispatch_wallclock_s", 0))


def certify_anchor_after_load() -> dict:
    select_items()
    return certify_anchor()


# ---------------------------------------------------------------- selftest

def _rec(**kw) -> dict:
    base = {"label": "X", "prompt_sha256": "h", "completion_tokens": 100, "cap": 2048,
            "finish_reason": "stop", "error": None, "delivered": True, "correct": True,
            "state": "delivered_correct", "trace_chars": 10, "reasoning_supplying_field":
            "reasoning_content", "kind": "name", "level": 8, "j": 8, "n_facts": 16,
            "gold": "aa", "declared": "aa", "wallclock_censored": False,
            "elapsed_s": 10.0}
    base.update(kw)
    return base


def _mini_item() -> dict:
    """Hand-built 3-hop, two-path load-floor item with a known terminal."""
    facts = [["a1", "precedes", "a2"], ["a2", "precedes", "a3"], ["a3", "precedes", "a4"],
             ["b1", "precedes", "b2"], ["b2", "precedes", "b3"], ["b3", "precedes", "b4"]]
    return {"level": 3, "facts": facts, "query": ["a1", "precedes", "a4"], "answer": "yes",
            "rule": "Rule: for all x, y, z: if x precedes y and y precedes z, then x precedes z."}


def selftest() -> int:
    checks: list[tuple[bool, str]] = []

    def ok(cond, msg: str) -> None:
        checks.append((bool(cond), msg))

    select_items()  # panel items come from the shipped generator, offline, no endpoint

    # 1. independent solver, hand-computed
    it = _mini_item()
    ok((terminal_at(it, "a1", 3) == "a4"), "solver: 3 hops from a1 is a4")
    ok((terminal_at(it, "a1", 4) is None), "solver: a fourth hop runs off the end")
    ok((terminal_at(it, "b1", 2) == "b3"), "solver: the other path is separate")
    # planted slip: an out-degree-2 node must be refused by the adjacency guard
    bad = {"level": 2, "facts": [["a1", "precedes", "a2"], ["a1", "precedes", "a3"]],
           "query": ["a1", "precedes", "a2"], "rule": "r"}
    refused = False
    try:
        adjacency(bad)
    except AssertionError:
        refused = True
    ok(refused, "negative control: out-degree above one is refused")

    # 2. load-floor filter
    ok((len(it["facts"]) == 2 * it["level"]), "load floor: facts = 2 * level")
    off = {"level": 3, "facts": it["facts"] + [["c1", "precedes", "c2"]], "query": it["query"],
           "rule": "r"}
    refused = False
    try:
        check_item(off)
    except AssertionError:
        refused = True
    ok(refused, "negative control: a three-chain item is not load-floor")

    # 3. readout
    vocab = {"a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4"}
    ok((declared_answer("a4", vocab) == ("a4", True)), "readout: bare name")
    ok((declared_answer("So the answer is a4.", vocab) == ("a4", True)), "readout: prose name")
    ok((declared_answer("NONE", vocab) == (NONE_GOLD, True)), "readout: NONE sentinel")
    ok((declared_answer("", vocab) == (None, False)), "negative control: empty field is no delivery")
    ok((declared_answer("I cannot tell", vocab)[0] is None,
        ), "negative control: an out-of-vocabulary answer is undetermined")
    ok((declared_answer("a2 then a3 then a4", vocab) == ("a4", True)), "readout: last name wins")

    # 4. dead-end source and gold
    src = cell_src(it, "dead_end")
    ok((src in ("a4", "b4") and terminal_at(it, src, 1) is None,
        ), "dead end: gold is NONE from a tail")
    ok((cell_src(it, "name") == "a1"), "name arm: the walk starts at the query source")

    # 5. delivery states
    ok((delivery_state(_rec()) == "delivered_correct"), "state: delivered correct")
    ok((delivery_state(_rec(correct=False, state="")) == "delivered_wrong"), "state: wrong")
    ok((delivery_state(_rec(delivered=False, finish_reason="length", state="")) == "not_delivered",
        ), "state: cap censored is not delivered")
    ok((delivery_state(_rec(delivered=False, state="")) == "non_answer"), "state: non answer")
    ok((delivery_state(_rec(error="timeout", state="")) == "not_evaluable"),
        "state: transport failure is not_evaluable, never a zero")

    # 6. P1 verdict mapping, including the planted slips
    def cells(got: set) -> dict:
        return {c: {"state": "delivered_correct" if c in got else "not_delivered"}
                for c in P1_CELLS}
    ok((p1_verdict(cells(set(P1_CELLS)))["verdict"] == "output_budget_or_policy_artifact"),
        "P1: 4 of 4 is the budget reading")
    ok((p1_verdict(cells({"A48_j48", "A49_j49", "B50_j50"}))["verdict"]
        == "output_budget_or_policy_artifact"), "P1: 3 of 4 clears the registered floor")
    ok((p1_verdict(cells({"A48_j48", "A49_j49"}))["verdict"] == "undecided"),
        "P1: 2 of 4 is the registered middle")
    ok((p1_verdict(cells({"A48_j48"}))["verdict"] == "length_generalization_survives"),
        "P1: 1 of 4 keeps the length reading")
    v0 = p1_verdict(cells(set()))
    ok((v0["verdict"] == "length_generalization_survives" and v0["wilson95"] is not None),
        "planted slip caught: 0 of 4 does not empty the interval")
    ok((len(v0["non_deliveries"]) == 4), "P1: non-deliveries are named, not hidden")
    owed = p1_verdict({c: {"state": "not_dispatched"} for c in P1_CELLS})
    ok((owed["verdict"] == "panel_not_dispatched_owed" and owed["correct"] is None),
       "planted slip caught: a panel that never dispatched is owed, never 0 of 4")

    # 7. the frozen loader is the frozen one (issue #268)
    raised = False
    try:
        frozen_score().wilson(0, 0)
    except ValueError:
        raised = True
    ok(raised, "planted control: the frozen wilson raises on n = 0")
    lo, hi = wilson_interval(3, 4)
    ok((0.0 <= lo < hi <= 1.0 and lo < 0.75 < hi), "frozen wilson interval brackets 3 of 4")
    ok((wilson_interval(0, 0) is None), "empty cell is not_evaluable")

    # 8. plateau census, both directions
    recs = [_rec(label="A", prompt_sha256="h1", completion_tokens=532),
            _rec(label="B", prompt_sha256="h2", completion_tokens=532),
            _rec(label="C", prompt_sha256="h3", completion_tokens=1505),
            _rec(label="D", prompt_sha256="h3", completion_tokens=1505)]
    cen = plateau_census(recs)
    ok((532 in cen["plateaus"] and 1505 not in cen["plateaus"]),
        "plateau: same count on distinct prompts is a plateau")
    ok((cen["max_multiplicity"] == 2), "plateau: multiplicity counted on distinct prompts")
    ok((cen["unused_rung_max"] == 2048 - 532), "plateau: unused rung recorded")
    flat = plateau_census([_rec(label="E", prompt_sha256="p" + str(i), completion_tokens=400 + i)
                           for i in range(4)])
    ok((flat["plateaus"] == {} and flat["distinct_counts"] == 4),
        "negative control: distinct counts produce no plateau")

    # 9. sanitizer, fixtures built by concatenation so this file holds no pattern instance
    host = "some" + "-" + "host" + ":80" + "82"
    addr = "127." + "0.0." + "1"
    url = "http:" + "//" + "example" + ".invalid" + "/x"
    path = "/root/" + "models" + "/thing" + ".gguf"
    sid = "model" + "-" + "iq3" + "_xxs"
    s = sanitize(f"see {host} at {addr} plus {url} plus {path} plus {sid}")
    for needle in (host, addr, url, path, sid):
        ok((needle not in s), f"sanitizer redacts {needle}")
    ok(("[REDACTED-HOST]" in s and "[REDACTED-URL]" in s and "[REDACTED-PATH]" in s
        and "[REDACTED-BUILD]" in s), "sanitizer emits its markers")
    benign = "The walk reaches zorkat after 64 steps. No host, no address, no path."
    ok((sanitize(benign) == benign), "negative control: benign text is untouched")
    ok(("\u2014" not in sanitize("a \u2014 b \u2013 c")), "dashes are folded to hyphens")

    # 10. plan gate: priced scoping, both directions
    slow = select_plan(12.0)
    fast = select_plan(30.0)
    ok(("tier1" in slow["tiers"] and "tier2" not in slow["tiers"]),
        "rate gate: a moderate column keeps the P1 panel and refuses the extras")
    ok(("tier3" in fast["tiers"] and len(fast["tiers"]) == 3),
        "rate gate: a fast column admits all three tiers")
    ok((select_plan(1.0)["tiers"] == []), "negative control: below the rate floor nothing dispatches")
    ok((select_plan(4.0)["tiers"] == []),
        "negative control: a panel priced past twice the budget is registered owed, not dispatched")
    ok((priced_tokens(expand(TIER1)) == 2 * PRICE["dead_end"] + PRICE["shallow"]
        + 5 * PRICE["deep"]), "pricing table totals the tier1 panel as declared")
    ok((all(PRICE[r["price_key"]] > 0 for _, tier in TIERS for r in expand(tier))),
        "every arm is priced")

    # 11. gate plumbing
    g = {"gate_version": GATE_VERSION, "rows": list(GATE_ROWS), "x": 1}
    b1 = gate_blob(g)
    g["blob"] = b1
    ok((gate_blob(g) == b1), "blob is stable when the blob field is added")
    g["x"] = 2
    ok((gate_blob(g) != b1), "planted slip caught: a changed row moves the blob")
    ok((len(GATE_ROWS) == len(set(GATE_ROWS))), "gate rows are unique")
    ok((all(c in GATE_ROWS for c in ("p1_verdict", "p1_endpoints", "model_resolution"))),
        "README-cited row ids exist in the gate")

    # 12. item machinery against the shipped generator (offline, no endpoint)
    items = select_items()
    ok((set(items) == {"A48", "A49", "B50", "C64"}), "four endpoint items selected")
    for key, lvl in (("A48", 48), ("A49", 49), ("B50", 50), ("C64", 64)):
        item = items[key]
        ok((item["level"] == lvl and len(item["facts"]) == 2 * lvl),
            f"load-floor item exists at level {lvl} (issue #129 unlock)")
        ref = ladders.generate_item(lvl, item["seed"])
        ok((json.dumps(ref, sort_keys=True) == json.dumps(item, sort_keys=True)),
            f"level {lvl} item is byte-identical to the shipped generator at its seed")
    cert = certify_anchor()
    ok((cert["match"]), "archived k = 48 anchor reproduces its recorded prompt digest")
    tampered = dict(ARCHIVED_K48)
    tampered["yesno_digest16"] = "0" * 16
    keep = ARCHIVED_K48["yesno_digest16"]
    ARCHIVED_K48["yesno_digest16"] = tampered["yesno_digest16"]
    bad_cert = certify_anchor()
    ARCHIVED_K48["yesno_digest16"] = keep
    ok((not bad_cert["match"]), "planted slip caught: a wrong digest fails certification")
    prompt = render_name(items["C64"], items["C64"]["query"][0], 64)
    ok(("exactly 64 steps" in prompt and prompt.count("precedes") == 2 * 64 + 4),
        "name-walk prompt carries the full load-floor fact block (128 facts plus 4 in the rule)")
    gold = terminal_at(items["C64"], items["C64"]["query"][0], 64)
    ok((gold in vocab_of(items["C64"])), "gold terminal is inside the item vocabulary")

    fails = [msg for good, msg in checks if not good]
    print(f"selftest: {len(checks)} checks, {len(fails)} failed")
    for msg in fails:
        print(f"  FAIL {msg}")
    return 1 if fails else 0


def vocab_of(item: dict) -> set:
    words: set = set()
    for s, _, t in item["facts"]:
        words |= {s, t}
    return words


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--measure", action="store_true")
    p.add_argument("--plan", action="store_true")
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--run", action="store_true")
    p.add_argument("--gate", action="store_true")
    p.add_argument("--recompute", action="store_true")
    a = p.parse_args(argv[1:])
    if a.selftest:
        return selftest()
    if a.measure:
        select_items()
        m = measure(HERE / "measure.json")
        print(json.dumps({"model_resolution": m["model_resolution"],
                          "measured_rate_tok_s": m["measured_rate_tok_s"],
                          "plan_selection": select_plan(m["measured_rate_tok_s"])},
                         sort_keys=True))
        return 0 if m["model_resolution"]["serves_configured_column"] else 2
    if a.plan:
        select_items()
        m = json.loads((HERE / "measure.json").read_text())
        print(json.dumps(select_plan(m["measured_rate_tok_s"]), sort_keys=True))
        return 0
    if a.calibrate:
        return calibrate(HERE / "measure.json")
    if a.run:
        return run()
    if a.gate:
        select_items()
        cert = certify_anchor()
        meas = json.loads((HERE / "measure.json").read_text())
        selection = select_plan(meas["measured_rate_tok_s"])
        blob, plan_rows = gate_seed(meas, cert, selection)
        write_plan_artifacts(plan_rows, blob)
        records = [json.loads(l) for l in (HERE / "raw.jsonl").read_text().splitlines()
                   if l.strip()] if (HERE / "raw.jsonl").exists() else []
        return assemble(records, cert, meas, selection, blob, time.time())
    if a.recompute:
        return recompute()
    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
