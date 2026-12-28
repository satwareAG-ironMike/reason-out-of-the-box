# Nightly round 97 (2026-12-28 02:23, issue #65): does the traversal depth track the ask or the cap?

| Field | Value |
|-------|-------|
| Question | On one deep name-walk item and one column, does the position the model actually reaches along the queried path track the number of steps it is asked to walk, or the number of completion tokens the requested cap permits? |
| Why this question | Round 96 (this issue, PR #283) left the registered discriminator P1 at its middle, 2 of 4 `undecided`, with two readings of the same record and no column that could separate them: every deep cell stopped voluntarily with 491 to 492 tokens of the 2048 rung unused, so nothing was censored and yet answers failed. Issue #71 states the budget reading as a premise, "`depth is paid in output tokens: `completion_tokens = -36 + 80k`". A binary cell verdict cannot test that premise; a gold-path position can. |
| Firing | Pool slot 3/8, a 27B-class local reasoning endpoint, registry size 1, configured column resolved before any prompt (issue #211), `temperature` 0, `max_tokens` 2048 or 1024, protocol cap 40 prompts |
| Instrument | `wall_progress_r97.py` (stdlib, `--selftest` 103 checks with 29 labelled negative controls each seen failing, `--measure`, `--run`, `--recompute`, `--check-readme` (#137)). Item and prompt machinery is the landed round-61 port (`research/nightly-2026-11-13-0348/name_walk_panel_r63.py`) over the shipped `generators/ladders.py`: `seed_base` 20261005, load floor C = 2, the level-64 item, 128 facts, the queried path 64 links. The instrument refuses to dispatch unless the prompt sha256, gold name and fact count of the archived cells `A48_j8`, `C64_j8`, `C64_j32`, `C64_j64` reproduce offline; they do, so the swept cells are the archived panel bytes |
| New axis | `position_readout`: `reached` is the gold-path position of the declared name when that name is on the queried path (0 is the start node), else 0; `position_class` keeps `gold`, `on_path_under`, `on_path_over`, `none`, `off_path`, `no_answer` distinct. Gold from the independent walk re-derived in `--selftest`, never from the generator's `chain_len` |
| Readout | Visible answer field only (issue #94). The trace is census (issue #105); no answer is recovered from it (round 50 calibration failure) |
| Evidence label | `Executed`, exploratory, one harness, one column, `exploratory_only_model_class` under `evaluation/frozen/pins.json`, no confirmatory cell, no `d_hat` |

## Registered before any dispatch

- Panel. Tier1 progress sweep on one item: `C64_j{j}` for j in {8, 16, 24, 32, 40, 48, 56, 64} at
  the 2048 rung. Tier2 self-agreement (#100): `C64_j64_dup`, identical bytes, identical cap.
  Tier3 rung contrast (#267): `C64_j64_rung1024`, identical bytes at 1024. Prices `deep` 1560,
  `rung1024` 540, `anchor` 400 tokens, taken from round 96's realized 1556 to 1558, 532 and 364.
- Scoping and grid rule (frozen, `GRID_RULE`): the 8-point sweep runs at a discounted arm-shaped
  rate of at least 12 tokens/s, the 4-point sweep {8, 24, 40, 64} between 6 and 12, and below 6
  nothing dispatches and the panel is registered owed. Tier2 and tier3 run only while the priced
  time of all tiers taken so far stays inside the 1500 s dispatch budget; a later tier never rides
  on top of a refused one. Rate discount 0.75 (round 95's measured probe optimism, issue #255).
- Decision rows. `progress_curve_binds` yes when Spearman rho between j and `reached` is at least
  0.5 and a seeded permutation p is below 0.05 (2000 permutations, seed 20261228, two-sided, at
  least 4 delivered cells). `prefix_mastered_j` is the largest swept j such that every swept cell
  at or below it delivered the asked node. `budget_binding_verdict` on the identical-bytes rung
  pair: `token_bound_progress` at a `reached(1024) / reached(2048)` ratio at or below 0.5,
  `depth_bound_progress` at or above 0.75, `mixed_progress` between, `not_evaluable` if a rung did
  not dispatch or the 2048 rung reached 0. `self_agreement_j64` compares state and `reached`.
- A cell that delivered nothing is named in the census and never counted as a wrong answer
  (`not_delivered` versus `non_answer`, the round-96 rule unchanged).

## Measurement record

1. Registry probe (issue #211): the configured column is present, registry size 1. Resolved.
2. Arm-shaped rate probe (issue #255), the archived anchor `A48_j8` at the 2048 rung: 320
   completion tokens in 7.73 s = 41.397 tokens/s, `finish_reason` `stop`, declared `trackst`, the
   name round 61 recorded for those bytes. Discounted to 31.048, this admitted the registered
   `full8` grid: 10 cells priced at 14,580 tokens and 470 s against the 1500 s budget.
3. Realized panel: 13,321 completion tokens in 367.4 s = 36.26 tokens/s, so the arm-shaped pricing
   was 12 percent conservative on the rate and 9 percent conservative on the tokens. 11
   completions consumed of the 40-prompt reservation, 0 retries, 0 cells owed.
4. Offline certification before any prompt: the archived k = 48 anchor reproduces (digest prefix
   `068bc6a1fb0620fb`), and `round96_prompt_identity` matches on all four archived cells.

## Panel record (`temperature` 0, one item, level 64, 128 facts, path length 64)

| cell | ask j | cap | state | class | reached | declared | completion tok | reasoning tok | unused rung | wall s |
|------|-------|-----|-------|-------|---------|----------|----------------|---------------|-------------|--------|
| `C64_j8` | 8 | 2048 | `delivered_correct` | `gold` | 8 | `crilt` | 333 | 329 | 1715 | 24.05 |
| `C64_j16` | 16 | 2048 | `delivered_correct` | `gold` | 16 | `crep` | 1557 | 1553 | 491 | 30.14 |
| `C64_j24` | 24 | 2048 | `delivered_correct` | `gold` | 24 | `clixg` | 1558 | 1553 | 490 | 41.56 |
| `C64_j32` | 32 | 2048 | `delivered_correct` | `gold` | 32 | `knalt` | 1557 | 1553 | 491 | 42.21 |
| `C64_j40` | 40 | 2048 | `delivered_wrong` | `on_path_under` | 35 | `schin` | 1557 | 1553 | 491 | 34.72 |
| `C64_j48` | 48 | 2048 | `delivered_wrong` | `on_path_under` | 1 | `cruk` | 1557 | 1553 | 491 | 49.02 |
| `C64_j56` | 56 | 2048 | `delivered_wrong` | `none` | 0 | `NONE` | 1556 | 1553 | 492 | 32.95 |
| `C64_j64` | 64 | 2048 | `delivered_wrong` | `none` | 0 | `NONE` | 1556 | 1553 | 492 | 38.46 |
| `C64_j64_dup` | 64 | 2048 | `delivered_correct` | `gold` | 64 | `brelt` | 1558 | 1553 | 490 | 42.23 |
| `C64_j64_rung1024` | 64 | 1024 | `delivered_wrong` | `none` | 0 | `NONE` | 532 | 529 | 492 | 29.94 |

Gate rows: `prefix_mastered_j` 32, `max_position_reached` 35, `progress_curve_rho` -0.515,
`progress_curve_p` 0.217, `progress_curve_binds` no, `turnover_shape` 4 `gold` / 2 `on_path_under`
/ 2 `none` with a descriptive Wilson 95% interval [0.215, 0.785] at n = 8 (the frozen confirmatory
floor is n = 40, `pins.json`), `budget_binding_ratio` null and `budget_binding_verdict`
`not_evaluable`, `self_agreement_j64` `differs_state`, gate plan blob
`ca47689cb3c6707c3656fb892315d1e640eec6297da2195aa2c584c9479c2802`, the blob every
`raw.jsonl` record carries and `--recompute` re-derives from the frozen seed inputs, and
assembled gate hash
`1695633a66ac82c1ade348f6a0a59f51c619b774016a045d1ffe2c0261e6ec85`.

## Results

1. **Reasoning cost is flat in depth on this column.** `reasoning_tokens` is 1553 at asks of 16,
   24, 32, 40, 48, 56 and 64 hops - one value across a four-fold range of the ask, spanning cells
   that delivered the asked node and cells that did not - against 329 at 8 hops, the only rung
   whose traversal fits under the self-imposed ceiling. Derived from the frozen records and
   `registered: false` rather than a gate row: Spearman between the ask and `completion_tokens`
   over the 8 swept cells is -0.153 with a seeded permutation p of 0.722. Issue #71's premise that
   depth is bought at `80k` tokens does not hold on this build, and its option 3 (accuracy versus
   budget at each depth) cannot separate the two ceilings on a column whose cost does not move
   with the ask.
2. **The wall is not a censoring wall, and the rung pair shows it.** Identical bytes, identical ask
   (j = 64): 529 reasoning tokens and `NONE` at the 1024 rung, 1553 reasoning tokens and `NONE` at
   the 2048 rung. Tripling the reasoning tokens changed the answer in neither direction. Every one
   of the 11 records of this firing ended at `finish_reason` `stop`, and 9 of the 10 registered
   cells left 490 to 492 tokens of the requested rung unused; the tenth left 1715. The registered
   ratio row is `not_evaluable` because the 2048 rung reached 0 and the bands have no denominator,
   which is itself the reading: on this item and build the scarce resource is not the token budget.
3. **The turnover is a change of failure mode, not a decline.** `reached` equals the ask exactly at
   8, 16, 24 and 32 (`prefix_mastered_j` 32). Then the 40-hop ask names the node at position 35
   (five short, on the correct path), the 48-hop ask names the node at position 1, the first link
   of the chain, and the 56 and 64 hops return `NONE`. A depth curve would decline; this arm shows
   three different shapes inside four rungs, which is why the registered curve does not bind at
   rho -0.515 and p 0.217.
4. **The wall cell is not a measurement even in direction (issue #100).** `C64_j64` returns `NONE`
   and `C64_j64_dup`, identical bytes, same cap, `temperature` 0, walks all 64 hops and names
   `brelt`, the gold terminal, at 1558 tokens: `differs_state`. Third consecutive firing with an
   identical-bytes control at or near the wall disagreeing (round 91: different answers; round 96:
   a node 25 short versus `NONE`; this firing: `NONE` versus a correct 64-hop walk).
5. **Item-level verdicts move across builds.** The archived `C64_j32` cell is recorded
   `delivered_wrong` on the 2026-12-21 column (round 96, PR #283) and is `delivered_correct`
   (`knalt`, reached 32) here at byte-identical prompts. The `A48_j8` anchor cost 1123 tokens on
   the 2026-11-12 build, 364 on the 2026-12-21 build and 320 here, while its declared terminal
   `trackst` is stable across all three: the answer replicates and the cost does not.
6. **What the trace census does not show.** `reasoning_content` supplies the trace on all 10
   records, 0 answers appear only in the trace, and the gold name does appear somewhere inside the
   trace of the four failing cells - but the facts are restated inside the reasoning, so on this
   family a gold-name-in-trace hit is expected whether or not the terminal was ever computed. The
   column is recorded as census and is not evidence of an unsurfaced answer.

## Literature lane (free scholarly APIs only, 10 calls, 8 records, abstract-level, none `[FT]`)

- arXiv:2611.19925 (preprint, 2026): names "premature termination, where reasoning stops before
  sufficient progress is made" as one of two opposing termination failure modes - the shape of the
  492-token self-reserve seen on 9 of 10 cells here.
- arXiv:2506.11274 (preprint, 2025): "overriding end-of-thinking tokens ... can extend reasoning
  steps and improve accuracy", so the self-imposed stop is an intervention target, not a constant.
- DOI 10.18653/v1/2025.emnlp-main.1328 (Gupta et al., EMNLP 2025, peer-reviewed): "consistent
  accuracy drops with increased hops and context length", but hops and context vary together, so
  the budget/competence split stays open there.
- arXiv:2602.14404 (preprint, 2026): sweeps derivation/proof length for length generalization with
  task topology held, with no generation cap.
- arXiv:2601.03542 (preprint, 2026): "later-hop answer entities can become decodable earlier than
  bridge entities", a warning against reading a short-of-the-ask name as a truncated walk.
- arXiv:2602.00449 (preprint, 2026): hop-resolved logit-lens and activation patching on strictly
  sequential tasks, the method this program's trace-recovery rule failed to build (round 50).
- arXiv:2509.24653 (Lin et al., COLM 2026, peer-reviewed): attributes the two-hop breakdown to
  "a missing supervision on the bridge entity".
- arXiv:2606.16890 (preprint, 2026): a pre-specified hop-count taxonomy as a predictor of failure,
  scored as binary per-question correctness rather than depth reached.
- Gap re-check, stated as searched-for and not as a proven absence: no retrieved record sweeps the
  queried path length at held graph size and held fact count under a fixed generation cap while
  reporting the depth reached instead of binary correctness. The retrieved neighbours either vary
  hops with input length, sweep proof length with no cap, or impose a token budget without varying
  the ask (arXiv:2508.12140, arXiv:2604.02460).

## Reproduce

```
python3 research/nightly-2026-12-28-0223/wall_progress_r97.py --selftest
python3 research/nightly-2026-12-28-0223/wall_progress_r97.py --measure
python3 research/nightly-2026-12-28-0223/wall_progress_r97.py --run
python3 research/nightly-2026-12-28-0223/wall_progress_r97.py --recompute
python3 research/nightly-2026-12-28-0223/wall_progress_r97.py --check-readme
```

`NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID` and `NIGHTLY_API_KEY` are read from the environment and
never written into any artifact; every written string passes the sanitizer, whose own fixtures are
concatenated at runtime so this directory holds no pattern instance of the class the serving-id
guard scans (issue #85, round-95 precedent). A re-fire is comparable only to a firing whose build
is named: results 1 and 5 are build properties, not class properties.
