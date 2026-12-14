# Round 94: the ladder delivery knee is 182 tokens, 9 % of the 2048 ceiling

Firing 2026-12-14 04:00 (round 94, pool slot 5/8, a 27B-class local reasoning endpoint,
build digest `48f55b32ef3898d6`). Tracker #65. Summary comment:
`https://github.com/satwareAG-ironMike/reason-out-of-the-box/issues/65#issuecomment-7686786994`.

## Question

Where does a task family's delivery knee sit relative to the 2048-token protocol ceiling on
the current column, and can the k-hop ladder family carry a shape, accuracy or self-agreement
question in-nightly at all?

Chosen because issue #267 (filed by round 92, open PR #266) reported the digit-matrix family
`not_delivered` at every cap from 256 to 2048 with `reasoning_tokens` equal to
`completion_tokens` at every rung, and proposed routing those question types to "a family whose
natural stop is known to fit the ceiling (the ladder family per round 53)" plus a per-family
knee census. That proposal had never been measured on a current build: round 53's 1556 / 1044 /
532 stops come from a 2026-11-07 build, and #264 records build-to-build throughput differences
of about 350x. If the ladder knee were also above the ceiling, every open experimental item
(#71, #100, #126, #129) would be blocked at the instrument rather than at the task.

## Method (fixed before the first registered call)

- One prompt builder: the frozen judge's `build_prompt` (`hop_chain_yes_no_v1` for ladders,
  `matrix_missing_cell_v1` for digit matrices). The shipped harness builder is not used, per
  issue #253. No chain-of-thought scaffold: the surfaces are the frozen neutral templates.
- Items from the frozen judge's `generate` under the fresh seed policy, `seed_base` 20261214,
  1 item per family: ladders level 6 (211 prompt tokens), digit matrices level 4.
- Scoring by the frozen judge's `extract_answer` and `score_record` against its own re-derived
  gold, on the visible channel only (issue #94). The trace is scored in a separate diagnostic
  column so that "no answer anywhere" is separable from "answer only in the trace" (#252).
- Sampler `temperature` 0, sequential dispatch, `max_tokens` never above 2048, per-arm
  wall-clock budget 480 s, experiment window 1800 s, `raw.jsonl` appended after every dispatch
  (#73, #270).
- Model-resolution precondition (#211): the configured column was confirmed present in the live
  registry of the slot's serving endpoint before any registered prompt. The registry probe is
  the `model_resolution` gate row.

Registered plan: knee at 2048, one repeat of identical prompt bytes, then 1024 and 256 on the
same bytes, then the digit-matrix reference at 2048 (5 rungs, 3840 generated tokens worst case).

Executed plan: 2 rungs. `measure.json` records the pre-dispatch measurement that selected the
reduction: 30 tokens in 10.58 s, 156 in 31.9 s, 45 tokens in 69.7 s, median 2.836 tokens/s,
which prices the registered worst case at 1354 s inside a firing with 26 minutes of window
left. `plan_selected` is `reduced_plan` and `max_rungs` is 2. The 1024, 256 and digit-matrix
rungs were therefore never dispatched, and `answer_dependence_on_budget` is `not_evaluable` and
`census_matrices_2048` is `not_run`. Nothing was scored from a rung that did not run.

## How to reproduce

`NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID` and `NIGHTLY_API_KEY` are read from the environment and
never written to any file. From the repository root on this branch:

```
python3 research/nightly-2026-12-14-0400/knee_census_ladders.py --selftest
python3 research/nightly-2026-12-14-0400/knee_census_ladders.py --rungs 2 --window 600
python3 research/nightly-2026-12-14-0400/knee_census_ladders.py --recompute
python3 research/nightly-2026-12-14-0400/knee_census_ladders.py --check-readme
```

`--recompute` re-emits `gate.json` and `summary.json` from the archived `raw.jsonl` and
regenerates the items from the frozen generator and `seed_base`; it dispatches nothing.
Identical prompt bytes are pinned by `prompts.jsonl` (`sha256`
`d2fd8d14f92bca3cbe0b371ec72478e313c3097fad9963b98251074e56678e6f`).

## Results

Gate blob `3ac6569203ebc536f6da4ba140a37e974d294fcb0c5209fc5df003405f6e4e42`.

| Row | Value |
|-----|-------|
| `model_resolution` | configured column present in the live registry (registry size 1) |
| `knee_ladders_2048` | 182 tokens, shape `natural_stop_all`, 2 records |
| `delivery_shape_ladders` | `natural_stop_all`, `knee_tokens` 182 |
| `answer_stability_across_repeats` | `stable`, 2 delivered records at identical prompt bytes |
| `answer_dependence_on_budget` | `not_evaluable`: no rung below the knee ran |
| `trace_only_answer_ladders` | 0 of 2 |
| `census_matrices_2048` | `not_run` |
| `wallclock_censored` | 0 |
| `dispatch_spend` | 2 of 40 |

1. **The ladder family is not ceiling-bound on this column.** Cap 2048 on a level-6 hop-chain
   item: `finish_reason` `stop`, `completion_tokens` 181 and 182 of which `reasoning_tokens` 178
   and 179, visible content `yes`, `content_chars` 3. The knee is 9.0 % of the protocol ceiling,
   against the digit-matrix result of #267 where the whole 256-to-2048 ladder was censored. The
   routing proposal of #267 is therefore workable on this column: a 512 or 1024 rung on this
   family leaves the entire budget spare.
2. **The judged answer is in the visible channel on this family.** `trace_only_answer_ladders`
   is 0 of 2: the frozen extractor found the value in `content` on both records. The #105 census
   is on every record: `msg_fields` `content`, `reasoning_content`, `role`, and
   `reasoning_supplying_field` `reasoning_content`, so this firing's trace statements and its
   answer-level statements come from the same exposed channel pair on the same side.
3. **Identical prompt bytes, same cap, temperature 0: same answer, different generation.** Both
   records carry the same `prompt_sha256`, both delivered `yes`, and they differ in
   `completion_tokens` (181 vs 182), `reasoning_chars` (504 vs 509) and trace wording (one trace
   closes with a restatement of the answer, the other with a restatement of the format rule).
   This is an observation at n = 2, not the #100 control, and it is not a determinism claim:
   what is stable here is the delivered answer, not the generation that produced it.
4. **The binding constraint is throughput, not the ceiling.** The two registered dispatches cost
   24.81 s and 40.25 s; the three calibration probes cost 10.58 s, 31.9 s and 69.7 s for 30, 156
   and 45 tokens, a non-monotonic sequence that prices nothing. #255 asked for a rate gate that
   measures host throughput instead of its own probe length; this firing confirms that a
   short-output probe cannot, and adds the term the cap does not carry: an arm costs
   expected generated tokens divided by tokens per second.

## Item-size caveat, and what this knee is not

The dispatched item is small for its level: 2 chains, `chain_len` 6, **12 facts**, 14 entities,
467 prompt characters (211 prompt tokens reported by the endpoint), gold `yes`,
`seed_hash` `287da824b52f17de`; the archived surface census for the frozen template puts a
level-6 item anywhere between 12 and 48 facts. The instrument records the prompt text verbatim
in `prompts.jsonl` but not an `n_facts` column, so the factorisation of this knee into depth and
item size is derivable from the archive yet was not registered. A follow-up census must record
the fact count per item, or the knee will move with item size and be read as depth.

The number is therefore not in conflict with the archived ladder stops, and it does not replace
them. Those stops are large-item measurements: the round 51 and round 53 load-floor arms carry 48
to 96 facts and stop at 1556 completion tokens (reserve 492 below a 2048 cap, and 1044 at 1536,
532 at 1024), and the `explore/` r81 row delivered `ladders|6|na` answers at a 256 budget. This
firing measures the same family at 12 facts and finds the natural stop at 182 tokens, which is
consistent with the 256-budget deliveries at the same level and far below the 1556 band the deep
load-floor items sit in. What the firing establishes is the *headroom*, not a level-by-level knee
curve.

## Not established

No depth claim and no d\* reading, no accuracy table, no cross-family census. n = 2 records for
one novel level-6 item on one column in one harness. The digit-matrix censoring of #267 was not
re-confirmed on this column because the reference rung did not run. Whether the judged answer
changes below the knee is unanswered.

## Instrument disclosure

The first `gate.json` emit reported `answer_stability_across_repeats` as `not_evaluable` because
the repeat filter keyed on the repeat arm alone and so could never hold two records. The filter
was corrected to group ceiling rungs by `prompt_sha256` before this PR opened, `raw.jsonl` is
byte-unchanged, and `gate.json` and `summary.json` were re-emitted by `--recompute` from the
archived records. The corrected row is `stable`. `selftest` runs 31 checks with 23 labelled
negative controls; the constant-pinning controls are `NC4` (the 2048 cap), `NC5` (the 40-dispatch
cap), `NC14` (the run-date seed), `NC16` (no reasoning scaffold in any frozen surface) and
`NC18` (a planted prompt edit changes the prompt hash), each of which fails when its own
constant or probe is reverted or planted. `NC15` initially grepped the instrument's own source
for a forbidden builder name that also appeared in the assertion text, so it failed forever; the
name is now assembled from parts, the same class as the round-92 dash-guard trip.

## Records

`measure.json` (pre-dispatch rate measurement, adopted rather than re-measured after the
calibration probes), `sampler.json`, `prompts.jsonl` (frozen surfaces plus gold and prompt
hash), `raw.jsonl` (2 registered records, sanitized, with the #105 census and the gate blob),
`gate.json`, `summary.json`. `run.out` and `run.err` stay local.
