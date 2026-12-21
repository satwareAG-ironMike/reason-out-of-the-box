# Round 95: is the ladder knee depth-bound or item-size-bound?

Firing 2026-12-21 02:08 (round 95, pool slot 5/8, a 27B-class local reasoning endpoint,
build digest `5e059453f0e55762db57a41b918fb965fb8929b7c9700216e863c2c1fca68428`). Tracker
#65.

## Question

At a held fact count, does the completion-token cost of a k-hop ladder item move with the
hop count k? At a held hop count, does it move with the fact count?

Round 94 measured the ladder delivery knee at 182 completion tokens on a level-6 item and
named the gap this round exists to close: the item carried **12 facts**, while the frozen
template's archived surface census puts a level-6 item anywhere between 12 and 48 facts, and
the instrument recorded no fact count. The generator makes the confound automatic:
`n_chains = rng.randint(2, level + 2)` in `generators/ladders.py`, so a level-8 item averages
48 facts and a level-4 item averages 16. Any knee measured across levels while the fact count
slides with them moves with both terms at once. That is the reading behind issue #71 (the
depth ceiling d* cannot be placed from accuracy) and issue #129 (the generator ceiling is an
item-size artifact), and it is what would make a "depth" number a size number in disguise.

What would make this round worthless: cells whose fact counts are not actually held, so the
two axes slide together again and the verdict reads whatever the generator sampled. The
selection rule is therefore fixed before dispatch and observable without dispatching, and the
instrument asserts the held count per item in its selftest.

## Method (fixed before the first registered call)

- Items from the frozen judge's own grid: `evaluation/frozen/verify.py` `generate("ladders",
  k, 60, seed_base)` under the fresh-seed policy, `seed_base` 20261221, judge seed policy
  `seed_base + 2_000_000 * k + i`.
- Registered selection rule: scan the grid in seed order and take the first 3 items at each
  level whose fact count equals `k * n_chains_target`. Cells (level k, chains, facts):
  A (4, 2, 8), B (4, 6, 24), C (6, 2, 12), D (6, 4, 24), E (8, 3, 24), F (8, 2, 16),
  G (8, 6, 48). 21 registered dispatches, under the 40-prompt cap.
  Axes: depth at held size = B, D, E (24 facts at k = 4, 6, 8); size at held depth = F, E, G
  (16, 24, 48 facts at k = 8) and A, B (8, 24 facts at k = 4). Cell E carries both axes.
- One prompt builder: the frozen judge's `build_prompt` (`hop_chain_yes_no_v1`), per issue
  #253 the shipped harness builder is not used. No chain-of-thought scaffold; the neutral
  template only.
- Scoring by the frozen judge's `extract_answer` and `score_record` against its own
  re-derived gold (independent BFS), on the visible channel only (issue #94). The trace is
  scored in a separate diagnostic column so that "no answer anywhere" is separable from
  "answer only in the trace" (issue #252).
- Sampler `temperature` 0, one rung cap of 1024 tokens (protocol ceiling 2048), sequential
  dispatch, per-arm wall-clock budget 300 s, experiment window 1500 s, `raw.jsonl` appended
  and fsynced after every dispatch (issues #73, #270).
- Model-resolution precondition (issue #211): the configured column was confirmed present in
  the live registry of the slot's serving endpoint before any registered prompt; that probe
  is the `model_resolution` gate row.
- Dispatch plan priced on a pre-dispatch rate measurement (standing round-61 rule): two
  long-output calibration probes (150 and 400 requested list items) price an arm as expected
  generated tokens over tokens per second, not as a probe length (issue #255). Registered
  pricing constants `PRICE_TOKENS_PER_FACT` 16 and `PRICE_TOKENS_PER_LEVEL` 8, from round 94's
  181 tokens at 12 facts. Cells are admitted in registered cost order (A, C, F, B, D, E, G)
  while the priced total fits `(window - reserve) x median rate`; a live window guard rechecks
  before every dispatch. Anything not admitted is recorded `not_run`, never scored.
- Registered decision rule for `knee_factorisation`, frozen in the instrument before the
  first dispatch: an axis binds when its OLS slope is at least 8.0 tokens per unit, its
  Spearman rho is at least 0.5, and a seeded permutation test of that rho (2000 permutations,
  seed 20261221, exact two-sided) clears alpha 0.05. An axis with fewer than 6 delivered
  records is `not_evaluable` and makes the verdict `not_evaluable`, naming the axis. Both
  binding is `both_bound`, size only `size_bound`, depth only `depth_bound`, neither
  `flat_in_tested_range`.
- Evidence label `Executed` per `docs/agent-execution.md`. Every cell is at n = 3, below the
  frozen judge's exploratory floor of n = 40 (`evaluation/frozen/rule.json`), so no number
  here is a scorable cell and nothing in this round is a confirmatory claim; the local class
  is `exploratory_only_model_class` (`evaluation/frozen/pins.json`).

## How to reproduce

`NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID` and `NIGHTLY_API_KEY` are read from the environment and
never written to any file. From the repository root on this branch:

```
python3 research/nightly-2026-12-21-0208/knee_size_depth_ladders.py --selftest
python3 research/nightly-2026-12-21-0208/knee_size_depth_ladders.py --select-only
python3 research/nightly-2026-12-21-0208/knee_size_depth_ladders.py --run
python3 research/nightly-2026-12-21-0208/knee_size_depth_ladders.py --recompute
python3 research/nightly-2026-12-21-0208/knee_size_depth_ladders.py --check-readme
```

`--recompute` re-emits `gate.json` and `summary.json` from the archived `raw.jsonl` and
regenerates every item from the frozen generator and `seed_base`; it dispatches nothing.
Identical prompt bytes are pinned in `prompts.jsonl`. The selftest carries planted-slip
negative controls: an unreachable fact target that must surface as a selection shortfall,
planted record sets that must read `size_bound`, `depth_bound`, `both_bound`,
`flat_in_tested_range` and `not_evaluable`, a budget-bound cell that must not report a knee, a
changed gate row that must change the blob, a cited row id that `gate.json` does not define,
a wrong pinned blob, and sanitizer fixtures on RFC 5737 documentation addresses, an
`.invalid` domain, a named host with a port and a quantization-shaped serving id.

## Results

Gate blob `563c32db75cbf3e45ac886d1cf456e3c77afa617be001eb23db55091178152c8`. The registered
plan ran whole: 21 of the 40 reserved prompts, 21 delivered, 0 censored at the 1024 rung, 0
wall-clock censored, every arm `finish_reason` `stop`.

Instrument disclosure (same-firing resume rule): `raw.jsonl` was written by the dispatch and is
byte-unchanged. After the last dispatch the instrument's accuracy interval was switched from a local
copy to `evaluation/frozen/score.py` `wilson`, the ruling issue #268 records, and `gate.json` and
`summary.json` were re-emitted from the archived raw records by `--recompute`. No dispatched record,
no registered row and no registered threshold moved; the accuracy rows gained an
`interval_source` field and the n = 0 case became `not_evaluable` instead of `(0.0, 0.0)`.

Gate rows: `model_resolution` resolved (registry size 1), `pre_dispatch_rate` 18.038 tokens/s,
`dispatch_spend` 21 of 40, `delivery_shape_ladders` `natural_stop_all` with `knee_tokens` 532,
`censored_arms` 0, `depth_axis_held_size`, `size_axis_held_depth`, `knee_factorisation`,
`accuracy_by_level_held_size`, `trace_only_answer_ladders` 0 of 21, `trace_exposure`,
`wallclock_censored` 0.

| Cell | k | facts | completion tokens (3 records) | median | shape |
|------|---|-------|-------------------------------|--------|-------|
| A | 4 | 8 | 180, 131, 213 | 180 | natural stop |
| C | 6 | 12 | 271, 154, 262 | 262 | natural stop |
| F | 8 | 16 | 198, 264, 205 | 205 | natural stop |
| B | 4 | 24 | 389, 245, 381 | 381 | natural stop |
| D | 6 | 24 | 386, 308, 265 | 308 | natural stop |
| E | 8 | 24 | 364, 341, 532 | 364 | natural stop |
| G | 8 | 48 | 532, 532, 532 | 532 | natural stop, plateaued (see 4) |

1. **`knee_factorisation` = `size_bound`.** At a held hop count (k = 8, facts 16, 24, 48) the
   cost moves with the fact count: slope 8.595 tokens per fact, Spearman rho 0.908, permutation
   p 0.007 (2000 permutations, seed 20261221). At a held fact count (24 facts, k = 4, 6, 8) it
   does not move with the hop count: slope 18.5 tokens per level unit but rho 0.158 and p 0.7226,
   so the registered binding test fails on both the correlation and the permutation term. The
   cell medians at 24 facts are 381, 308 and 364 for k = 4, 6, 8: not monotone in depth.
   Descriptively over all 21 records, rho(tokens, facts) = 0.856 (p 0.0005) against
   rho(tokens, level) = 0.392 (p 0.0745), and the single-predictor OLS gives 9.09 tokens per fact.
   The second size axis (k = 4, 8 to 24 facts) agrees in direction (slope 10.229, rho 0.878) but
   misses alpha at n = 6 across two fact levels (p 0.0885): it is a corroborating direction, not
   a second binding reading.
2. **Round 94's 182 tokens was one point on this curve, not the family's knee.** That item was a
   12-fact level-6 item; this round's 12-fact level-6 cell (C) spans 154 to 271 with median 262.
   182 sits inside that band. The family has no single delivery knee: at the sizes tested here the
   cost runs 131 to 532 tokens, and every rung delivered below the 1024 rung, 26 % of the 2048
   protocol ceiling at the top. Issue #267's routing proposal (send shape, accuracy and
   self-agreement questions to a family whose natural stop fits the ceiling) holds on this column.
3. **The fact count must be recorded, and it must be held.** Held counts are verifiable per record
   in `raw.jsonl` (`n_facts` and `n_chains` on every record; 21 distinct `seed_hash` values, 21
   distinct prompt bytes). The generator's own variance is the reason this is not free: at level 8
   it samples `n_chains` in 2..10, so an unheld ladder census at k = 4, 6, 8 slides the fact count
   from an average 16 to an average 48 while it slides the hop count, and reads a size curve as a
   depth curve. The reading this round refuses is exactly that: on this column, "depth cost" on the
   ladder family is item-size cost.
4. **A plateau at 532 tokens is a self-imposed budget, not a task-shaped stop.** Four of the 21
   records stop at exactly 532 completion tokens: all three 48-fact items (cell G) and one 24-fact
   k = 8 item (cell E). Their `reasoning_chars` differ (1505, 1530, 1638, 1549) while their token
   counts are identical, and the traces close on the same self-terminating sentence, "I have
   thought about this long enough; time to give my answer". `finish_reason` is `stop` in all four,
   and 492 tokens of the 1024 rung were unused, so the delivery census records them as natural
   stops. They are better read as the model abandoning its own search at a fixed budget. Consequence
   for the slope in finding 1: the top of the size curve is clipped, which biases the measured size
   slope down (8.595 tokens per fact over the clipped range against 10.229 on the unclipped k = 4
   pair). Filed as an instrument gap on the delivery census.
5. **Trace and channel census (issue #105).** Every one of the 21 records carries
   `content`, `reasoning_content` and `role`, with `reasoning_supplying_field`
   `reasoning_content` on all 21, so this round's trace statements and its answer-level statements
   come from the same exposed channel pair on the same side. `trace_only_answer_ladders` is 0 of
   21: the frozen extractor found the judged value in the visible channel every time (visible
   content is 3 characters, `yes` or `no`).
6. **Accuracy is not usable here, and the reason is in the archive already.** 21 of 21 records are
   `delivered_correct`, and the held-size cells give 3/3 at k = 4, 3/3 at k = 6 and 3/3 at k = 8
   (`wilson95` 0.4385 to 1.0 each, intervals loaded from `evaluation/frozen/score.py` per issue
   #268). Three independent reasons this is not a depth reading: n = 3 per cell against the frozen
   exploratory floor of 40; degenerate gold balance in two of the seven cells (cell E is
   no/no/no and cell F is yes/yes/yes, where a constant answer scores 3/3, the attained
   constant-answer floor issue #90 records at the grid sizes this program actually dispatches); and
   the undirected component-membership feature, which reproduces the ladder gold label at 1.0000 on
   the shipped corpus and is outside the audited leak class until issue #77 lands. Correct answers
   on this family are not evidence of directed traversal.

## What this round does not show

No cell is a scorable cell (n = 3 against the frozen exploratory floor n = 40) and the class is
`exploratory_only_model_class`, so nothing here is a confirmatory claim, and no `d_hat` is measured
because no calibration arm ran. The depth verdict is a *negative within the tested range*: 24 facts
held across k = 4, 6, 8 is not enough spread to exclude a depth term, only to fail the registered
binding test. The size verdict is bounded by the plateau in finding 4 in the same direction: the
true size slope above 48 facts is not measured, and 48 facts is the top of this generator's grid.

## Pricing check (issue #255 follow-up)

The pre-dispatch measurement was two long-output probes that both filled their caps (512 tokens in
60.57 s, 1024 tokens in 56.77 s), median 18.038 tokens/s, which priced the whole registered plan at
473.7 s inside a 1500 s window. The 21 registered arms then cost 494.88 s of wall clock for 6685
generated tokens, 13.5 tokens/s realized, 4 % off the priced figure. Pricing an arm as expected
generated tokens over a measured rate priced this round correctly; the probes themselves were the
optimistic part (the realized arm rate was 25 % below the probe median, and one arm sat 121.88 s for
245 tokens against 6.30 s for 341 tokens later in the same run, which is the queue-wait behavior
#255 names).
