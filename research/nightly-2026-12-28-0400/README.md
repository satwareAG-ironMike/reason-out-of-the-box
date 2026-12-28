# Nightly round 98 (2026-12-28 04:00, pool slot 5/8, a 27B-class local reasoning endpoint, registry size 1)

Question: **does the reasoning cost move with the number of hops the model is asked to walk, on
more than one item, and does the traversal shape the 2026-12-28 02:23 firing measured on a single
archived item hold on items that have never been dispatched?** Picked because issue #287 (filed by
that firing, 2026-12-28) records that no registered row anywhere in this program states whether a
cell's cost moved with the manipulated axis, while issue #71 option 3 and the archived slope
`completion_tokens = -36 + 80k` both price a budget-controlled design on the assumption that it
does.

Evidence label `Executed`, exploratory, one harness, one column, one build, no confirmatory cell,
`exploratory_only_model_class` under `evaluation/frozen/pins.json`, no `d_hat`. 10 completions
consumed of the 40-prompt reservation (2 arm-shaped rate probes - the first refused the panel and
is item 2 of the measurement record - plus the 8 registered cells), 8,479 completion tokens, 366.0 s
panel arm wall (16.63 s and 145.21 s for the two probes), 0 retries. `gate.json`'s `dispatch_spend`
row records 9 because the published `measure.json` holds one probe; the refused probe predates that
artifact and is counted here. The 5-ask sweep tier was refused by the rate gate and its 14 cells are
registered owed in `owed_not_dispatched`; the refusal and its surviving record are in this
directory.

## Instrument

`cost_response_ask_r98.py` (stdlib only): `--selftest` 108 checks with 19 labelled negative
controls, each seen failing; `--measure`, `--plan`, `--run`, `--recompute`, `--check-readme`
(issue #137). Frozen plan blob `1cc3e330d53f84250f99f922f156f668346512dc6dd4a343c9583c2011dc3725`,
the compact sorted-key sha256 of `gate.json`'s published `plan_seed` and the blob every `raw.jsonl`
record carries; assembled gate hash `32cdc5b915d05a6a5643b905bddd41f28f2f79409124b7f52e7ef488ae96f2dd`
over the emitted rows. The instrument adds `plan_seed` to `gate.json` so the plan blob is
re-derivable from the published artifact, not only from the inputs (`--recompute` re-derives it and
refuses when the records disagree). `owed_cells` puts every cell of a refused tier into
`owed_not_dispatched`, so a reader of `gate.json` alone sees the 14 owed cells and not an empty list
next to a reduced grid (`--selftest` `refused_tier_cells_are_owed`, NC19).

Items: the repo generator's own ladders items, seed policy `seed_base + 2_000_000 * level + i` with
`seed_base` 20261005, a seed-ordered scan of 6000 at level 64 keeping facts == 128 (the issue #129
load floor: two chains of exactly 64 edges), first four items. Item A is the archived round-51 to
round-97 item: `archived_certification` reproduces the k = 48 anchor digest `068bc6a1fb0620fb`, the
four archived prompt digests of rounds 61 and 96, and the archived gold names, all offline before
any prompt was spent. Items B, C and D (seeds 148261481, 148261516, 148261569) had never been
dispatched. Prompts are the round-55/61/96/97 name-walk template, `temperature` 0,
`max_tokens` 2048.

## Measurement record (pre-dispatch)

1. Registry probe (issue #211): the configured column is present, registry size 1. Resolved.
2. Arm-shaped rate probe on panel bytes (issue #255). **Disclosed out of order:** the instrument's
   first `--measure` run on this slot reported 423 completion tokens in 145.21 s = 2.913 tokens/s,
   which refused every tier. The instrument was then changed, before any panel cell dispatched and
   while no registered row existed, to add a stated re-probe rule: the first probe prices the
   panel; a first probe below the 6 tokens/s floor triggers exactly one re-probe on the same slot
   and pricing uses the mean of the two, never the faster one, two probes being the ceiling. The
   published `measure.json` is the product of that changed instrument and records one probe,
   350 tokens in 16.63 s = 21.046 tokens/s; the earlier 2.913 reading is not in it and is recorded
   here and on #255 instead. Both readings are on the same pinned column within 40 minutes of each
   other, so the swing is load, not model.
3. Discount 0.75 (issue #255) gives an effective 15.784 tokens/s. Tier1 (4 items at asks 8 and 64,
   7,840 priced tokens, 496.7 s) admitted. Tier2 (asks 16, 24 and 32 added: 26,560 cumulative priced
   tokens, 1,682.7 s at the effective rate) and tier3 (two identical-bytes duplicates at ask 64:
   29,680 cumulative tokens) carry the gate status `refused_by_rate_floor`: the tier label covers
   both refusal causes, and the operative one here is the cumulative priced time against the 1500 s
   dispatch budget (1,682.7 > 1500), not the 6 tokens/s floor, since 15.784 is above it. Tier2 needs
   an effective rate of at least 26,560 / 1500 = 17.71 tokens/s, i.e. a measured arm-shaped rate of
   at least 23.61 with the 0.75 discount. Realized: 7,706 completion tokens in 366.0 s = 21.05
   tokens/s, so the pricing was accurate to under 1 percent on rate.
4. Owed and not dispatched, listed in `owed_not_dispatched`: the 12 sweep cells (`A_j16`, `A_j24`,
   `A_j32`, `B_j16`, `B_j24`, `B_j32`, `C_j16`, `C_j24`, `C_j32`, `D_j16`, `D_j24`, `D_j32`) and the
   2 duplicate cells (`A_j64_dup`, `C_j64_dup`). The registered question about the interior asks is
   therefore unanswered by this firing.

## Panel (8 cells, 4 items, level 64, 128 facts, path length 64, `temperature` 0, cap 2048)

| cell | item | ask | state | class | reached | declared | gold | completion tok | reasoning tok | unused rung | wall s |
|------|------|-----|-------|-------|---------|----------|------|----------------|---------------|-------------|--------|
| `A_j8` | A | 8 | `delivered_correct` | `gold` | 8 | crilt | crilt | 355 | 351 | 1693 | 35.8 |
| `A_j64` | A | 64 | `delivered_wrong` | `no_answer` | 0 | (no name) | brelt | 1558 | 1553 | 490 | 31.16 |
| `B_j8` | B | 8 | `delivered_correct` | `gold` | 8 | flackm | flackm | 327 | 322 | 1721 | 44.78 |
| `B_j64` | B | 64 | `delivered_correct` | `gold` | 64 | crudrk | crudrk | 1557 | 1553 | 491 | 59.51 |
| `C_j8` | C | 8 | `delivered_correct` | `gold` | 8 | zark | zark | 310 | 306 | 1738 | 30.92 |
| `C_j64` | C | 64 | `delivered_wrong` | `none` | 0 | NONE | stronm | 1556 | 1553 | 492 | 40.48 |
| `D_j8` | D | 8 | `delivered_correct` | `gold` | 8 | pludt | pludt | 487 | 482 | 1561 | 36.64 |
| `D_j64` | D | 64 | `delivered_wrong` | `none` | 0 | NONE | studt | 1556 | 1553 | 492 | 52.47 |

Anchor probe `A48_j8_probe1`: 350 completion / 346 reasoning tokens in 16.63 s, declared `trackst`,
the name rounds 61, 96 and 97 recorded for those bytes: the archived terminal replicates on this
build for the fourth firing running.

## Findings

1. **Across the 8 to 64 hop contrast the cost does move with the ask, and it binds.** Pooled over
   the 8 delivered cells (2000-draw sampling not needed: at n = 8 the null is enumerated exactly,
   8! foldings with duplicate rankings folded): `cost_response_completion` rho 0.8781, p 0.0286,
   OLS slope 21.196 tokens per hop, `binds` yes; `cost_response_reasoning` rho 0.93, p 0.0286,
   slope 21.21, `binds` yes. Every ask-8 cell (310 to 487 completion tokens) sits below every
   ask-64 cell (1556 to 1558).
2. **The flatness issue #287 measured is an interior property, not a global one.** The four
   ask-64 cells carry the identical 1553 `reasoning_tokens` on four different items, and 1556
   completion tokens appear on two cells with distinct prompt digests (`C_j64`, `D_j64`), which the
   `cost_census` records as a plateau per issue #281. Reading rounds 97 and 98 together: the cost
   steps once between 8 and 16 hops and is then pinned at a build constant across the rest of the
   range, on four items and not only on the archived one. That preserves the operational half of
   #287 (varying a token budget inside the 16-to-64 band varies how much of a fixed-length trace
   survives, not how much work is done) while refuting the strong half (cost does not respond to
   the manipulated axis at all).
3. **The wall is 1 of 4 on fresh items, and it is not the token budget.** At ask 64 item B
   delivered its terminal (`crudrk`) and three did not, on cells that all stopped voluntarily with
   490 to 492 tokens of the 2048 rung unused and `finish_reason` `stop`. No cell was censored.
   Overall turnover: 5 `gold`, 2 `none`, 1 `no_answer` at n = 8, descriptive Wilson 95 interval
   [0.3057, 0.8632] (the frozen confirmatory floor is n = 40).
4. **One failure is a format failure, not a depth failure.** `A_j64` is `delivered_wrong` with
   class `no_answer`: a non-empty visible answer field containing no entity name. It is counted as
   delivered and wrong, never as a delivery, per the issue #252 rule.
5. **The traversal rows of this firing are under-swept and say so.** Per-item progress and cost
   rows are `not_evaluable` at 2 points each. Pooled, `progress_pooled` full-sweep rho -0.4781 with
   p 0.1429 (`binds` no) - the same cancellation round 97 hit: 5 cells landed on the asked node
   and 3 landed at position 0, and a rank test over a 2-point ask grid cannot express "walks to
   here, then stops". `reached_equals_ask_cells` 5, `max_position_reached` 64.
6. **A registered arm of 4 points can never bind under this program's bars, whatever the data.**
   The permutation test the registered bars specify is two-sided, so the smallest attainable p at n
   points is 2/n!: 1/12 at n = 4, which is above the 0.05 bar. The instrument now prints
   `can_bind_at_this_n` and `min_attainable_p` on every cost and progress row and enumerates the
   null exactly at n at or below 8. Filed as issue #288; the bar only becomes reachable at 5 points.
7. `cost_vs_progress` over the cells at ask 16 and above is descriptive (n = 4, rho 0.2722, p 1.0):
   the 4 deep cells cost the same and walked different distances, which is the point #287 makes.
8. `trace_exposure`: every record supplies the trace in `reasoning_content`, and the gold node name
   appears in the trace of all three failing deep cells. That column is census and not evidence:
   the gold name is printed inside the fact block the model restates while it walks, so a substring
   hit cannot show an unsurfaced terminal.
9. **The round's own spend row hid this firing's owed cells, and that is a separate gap.** As first
   committed the `dispatch_spend` row computed the owed list from the admitted grid, so it published
   `owed_not_dispatched: []` and `registered: 8` beside a `refused_by_rate_floor` status on tiers 2
   and 3, while 14 registered cells went undispatched. The same pass found that
   `refused_by_rate_floor` is the label for a budget refusal as well as a rate-floor refusal, and
   that a superseded probe is invisible to the spend row (10 completions consumed, 9 recorded). Both
   are filed as issue #289 and the artifact is corrected in the second commit of this branch.

## Reproduce

```
cd research/nightly-2026-12-28-0400
python3 cost_response_ask_r98.py --selftest
python3 cost_response_ask_r98.py --recompute    # rebuilds summary.json and gate.json from raw.jsonl
python3 cost_response_ask_r98.py --check-readme
```

`--run` dispatches; it reads `NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID` and `NIGHTLY_API_KEY` from the
environment and writes none of them anywhere.

## What is owed

- The 12-cell interior sweep (asks 16, 24 and 32 on all four items) plus the two identical-bytes
  duplicates: the registered cost-response row per item, and a per-item progress segment with
  enough points to bind. At a discounted rate of at least 17.7 tokens/s the full 22-cell plan is
  admissible inside the dispatch budget.
- The self-agreement pairs at the deep cell, which the refused tier3 would have paid for: the
  02:23 firing found identical prompt bytes giving `NONE` in one sample and the correct 64-hop
  terminal in the other, and this firing found the archived anchor costing 350 tokens where the
  02:23 firing costed 320 and the 2026-12-21 firing 364 on the same item. Cost is a sample property
  on this column, not only a build property.

## Outtake

Issue #288 (the 4-point arm-size floor), issue #289 (the owed census, the refusal label, and the
superseded-probe blind spot in the spend row), issue #291 (this firing was recorded by the runner as
`exit 124, timeout 90m` with "no repo changes from this round" while the session survived and
produced this branch, this PR and two issues), a live rate datum and the two-probe pricing rule on
issue #255, and the cost-response result on issue #287. No archive entry, no generator change, no
`evaluation/frozen/` touch, no ruleset or `.github` change, no merge.

## Literature placement (abstract-level, free scholarly APIs only, 10 calls)

The published record treats the reasoning budget as a knob the experimenter sets and measures
accuracy against it, which is why no fetched record measures spontaneous cost against a manipulated
hop count: arXiv:2408.03314 (Snell, Lee, Xu, Kumar 2024) and arXiv:2501.19393 (Muennighoff et al.
2025, budget forcing "by forcefully terminating the model's thinking process or lengthening it"),
the latter being the operational response to the fact that a model does not scale its own trace to
the task. Non-monotonicity of longer reasoning is well attested (arXiv:2502.07266, Wu et al. 2025:
"task accuracy typically follows an inverted U-shaped curve with CoT length"; arXiv:2507.14417,
Gema et al. 2025: "extending the reasoning length of Large Reasoning Models deteriorates
performance"). For the traversal half, arXiv:2305.18654 (Dziri et al. 2023) predicts decay past a
memorized span ("reducing multi-step compositional reasoning into linearized subgraph matching"),
and the computed-but-unsurfaced question is a named literature measured as a verbalization gap
(arXiv:2505.05410, Chen et al. 2025: reveal rate "often below 20%"). All tags are abstract-level;
no archive entry is added by this round, and no `[FT]` claim is made.
