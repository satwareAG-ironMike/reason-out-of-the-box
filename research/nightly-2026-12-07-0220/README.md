# Nightly round 91 (2026-12-07 02:20, tracker #65, pool slot 1/8)

Question: **how much of a cell on the frozen digit-matrix panel is measurement and how much is
decoding?** The firing re-fires the round-90 panel (`research/nightly-2026-11-30-0400`, PR #256) on
identical prompt bytes and adds the identical-prompt self-agreement control issue #100 owes, behind
the pre-dispatch throughput measurement issue #255 asks for.

Why this question: round 90's own lane correction on #65 puts the panel re-fire at earliest
2026-12-07, and every cell verdict in this program so far comes from a single run (#100). The
confirmatory track is blocked anyway (issue #196), so the useful work this window is the control the
decision table is missing.

Evidence label: **Executed** (one harness, one build, exploratory). The served class is
`exploratory_only_model_class` under `evaluation/frozen/pins.json`: no confirmatory cell, no depth
certification. Small n per level (2 items, 3 repeats) is exploratory and says so.

## Instrument

Frozen, reused, not re-implemented:

| Part | Source |
|---|---|
| items and gold | `evaluation/frozen/verify.py::generate` and `::gold_of` (the judge's own re-solver) |
| prompt | `evaluation/frozen/verify.py::build_prompt`, template `matrix_missing_cell_v1` |
| scoring and delivery states | `evaluation/frozen/verify.py::score_record`, `DELIVERY_STATES` (#145) |
| not used | `harness/harness_run.py::grid_prompt` (the second builder, issue #253) |
| gate rows | the round-90 arm shape, with G2 replaced by the #255 measurement |

Item set: `seed_base` 20261130 via `verify.py::seed_base_for_run('2026-11-30')`, levels 1-4 x 2
items. The script raises before any dispatch unless all eight built prompts hash to the digests
frozen in round 90's gate, so this is a re-fire on identical bytes (`prompts.jsonl`, `gate.json`
`items`).

Sampler: temperature 0.0, top_k 1, stream false, zero-shot, no seed knob (the slot exposes none, so
determinism is tested by repeats). Budgets: arm A 256 (what `harness/config.json` arm A ships),
arm B 1024, arm C 2048, rate measurement 512.

## Pre-registered selection rules

G2 rate gate (replaces round 90's fixed probe, issue #255): a generation counts as a throughput
measurement only when `finish_reason == length` AND `completion_tokens == max_tokens`, i.e. the host
and not the prompt set the length. The plan is the largest of a fixed table whose predicted
generation time (sum of `max_tokens` over planned calls divided by the median measured rate) fits
the 1500 s dispatch window: `full` = 8 at 256 + 24 at 1024, `reduced` = 8 at 256 + 16 at 1024,
`census` = 8 at 256 + 8 at 1024, else no registered dispatch.

Agreement control (G5): per item over the arm-B repeats, `raw_agreement` = fraction of delivered
pairs with identical completion bytes, `answer_agreement` = fraction with identical judged answer.
A reading needs at least two delivered members; a 1.000 answer agreement over a delivered set that
shows one answer category carries a `single_answer_category` prevalence flag. These are the TARr@N /
TARa@N pair of arXiv:2408.04667 (abstract-level: "total agreement rate at N runs over raw output"
and "of parsed-out answers").

G7 escalation: an item with zero delivered arm-B records gets one dispatch at 2048, level then seed
order, while the window allows.

## Run

```
python3 research/nightly-2026-12-07-0220/selfagreement_refire.py --selftest   # 40 checks, 18 NCs
python3 research/nightly-2026-12-07-0220/selfagreement_refire.py --measure    # G1 + G2 inputs
python3 research/nightly-2026-12-07-0220/selfagreement_refire.py --freeze     # gate.json, sampler.json
python3 research/nightly-2026-12-07-0220/selfagreement_refire.py --dispatch   # 32 registered calls
python3 research/nightly-2026-12-07-0220/selfagreement_refire.py --score      # summary.json
python3 research/nightly-2026-12-07-0220/selfagreement_refire.py --check-readme
```

Transport reads `NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID`, `NIGHTLY_API_KEY` from the environment and
writes none of them; every completion string is sanitized before it is written. Model column
identity is recorded only as `model_digest` `c62b81e96826354e` and the public class "a 27B-class
local reasoning endpoint".

Gate: `gate.json`, gate blob `2afe5db15528ef9a012d94492bc268ff556576ff996e066b78736236f819b7c6`.
`G1_model_resolution` resolved (registry size 1), `G2_rate_gate` selected plan `full` at 3 repeats
from 60.094 tok/s (3 of 3 length-binding generations at 512 tokens, 8.33 to 9.17 s, range 55.834 to
61.465), predicted 443 s, actual 532.3 s for 32 dispatches. Round 90's gate carried 0.171 tok/s from
a 31-token probe that stopped by itself: the same slot class measures about 350x faster once the
generation is forced to bind (#255 confirmed).

Spend: 37 of the 40-prompt cap. 1 model-resolution probe (31 tokens, `content` "ready",
`finish_reason: stop`), 3 rate measurements, 1 completion lost to the instrument defect disclosed
below, 32 registered dispatches, 0 escalations, 3 unused.

## Results

Arm A, shipped 256-token budget (`G3_shipped_budget_census`): 8 dispatched, **8 `not_delivered`**, 0
delivered. Each record: 256 completion tokens, all 256 reasoning tokens, 0 visible content
characters, `finish_reason: length`, 4.40 to 5.41 s. Accuracy on dispatched n 0.0 (Wilson 95% 0.0 to
0.3244). Cell state `no_delivery_case`: not a competence reading. Third consecutive build with this
result (rounds 89, 90, 91), which is what moves issue #252 from one deployment to a class.

Arm B, 1024 tokens, 3 identical dispatches per item (`G4_panel`): 24 dispatched, 24 delivered, 14
correct, accuracy on dispatched n 0.5833 (Wilson 95% 0.3883 to 0.7553).

| Level | Dispatched | Delivered | Correct | Accuracy (dispatched n) | Wilson 95% | Constant-option floor |
|---|---|---|---|---|---|---|
| 1 | 6 | 6 | 1 | 0.1667 | 0.0301 to 0.5635 | 1.000 |
| 2 | 6 | 6 | 3 | 0.5000 | 0.1876 to 0.8124 | 0.500 |
| 3 | 6 | 6 | 4 | 0.6667 | 0.3000 to 0.9032 | 0.500 |
| 4 | 6 | 6 | 6 | 1.0000 | 0.6097 to 1.0000 | 0.500 |

The ordering rises with level, opposite to the depth-ceiling expectation. At level 1 the content-free
constant-option floor is 1.000 because both level-1 golds sit on the same option index on this seed,
and the arm scored 0.1667 there, below the floor. n = 2 items per level: this is a warning against
reading "accuracy falls with level" as the default, not a depth result. Arm C never triggered (every
item delivered at 1024), so the budget-versus-collapse split could not be tested.

Self-agreement (`G5_agreement_control`), the round's primary output:

| Item | Level | Delivered pairs | Raw agreement | Answer agreement | Distinct answers | States |
|---|---|---|---|---|---|---|
| `d4fde166` | 1 | 3 | 1.000 | 1.000 (prevalence flag) | 1 | 3 wrong, same wrong option |
| `38c38843` | 1 | 3 | 0.3333 | 0.3333 | 2 | 1 correct, 2 wrong |
| `96302f58` | 2 | 3 | 1.000 | 1.000 (prevalence flag) | 1 | 3 correct |
| `c8b59342` | 2 | 3 | 1.000 | 1.000 (prevalence flag) | 1 | 3 wrong, same wrong option |
| `130e31f7` | 3 | 3 | 1.000 | 1.000 (prevalence flag) | 1 | 3 correct |
| `2112ad92` | 3 | 3 | **0.0000** | **0.0000** | 3 | 1 correct, 2 wrong, three distinct options |
| `b8f63139` | 4 | 3 | 1.000 | 1.000 (prevalence flag) | 1 | 3 correct |
| `34d64d1d` | 4 | 3 | 1.000 | 1.000 (prevalence flag) | 1 | 3 correct |

Pooled identical-prompt answer agreement over the 8 items: 0.792. Temperature 0 and top_k 1 do not
make this deployment repeatable: 2 of 8 items are non-deterministic on identical bytes, and the
level-3 item `2112ad92` produced three different options, one correct, in three dispatches. A single
run's cell score on that item is a coin flip, which is exactly the event issue #100 says can move a
cell across a trichotomy floor.

Cross-firing (`G6_cross_firing`): round 90's reconnaissance record on prompt `96302f58` at 1024
tokens judged `delivered_correct` with gold `[9,7]`; this round judged the same bytes
`delivered_correct` `[9,7]` 3 of 3 (agreement 1.000). The pair landed on the item that is also
internally stable, so it bounds nothing about the unstable items.

Build identity (`G1_model_resolution`): this firing and round 90 record the identical `model_digest`
`c62b81e96826354e` while their measured throughput differs by about 350x and this round's own arm-B
wall times for identical-length generations range 8.97 to 76.01 s. The digest pins the model column,
not the build. Filed as an issue (`build_fingerprint` acceptance criteria).

Output shape: all 24 arm-B records carry exactly 532 completion tokens, 529 reasoning tokens and 1
visible content character, while reasoning character counts range 1070 to 1572. Round 90's single
1024-token record on the same model column has the same shape (532 / 529 / 1). The trivial
model-resolution probe does emit visible content at 31 tokens, so the arm-A failure is the answer
arriving after a trace longer than the budget, not an absent channel. Which of a deployment-side
thinking budget or a constant reasoning length produced it is unresolved here; the discriminating
probe is a `max_tokens` sweep (400 / 532 / 600 / 2048) on one frozen item.

Trace exposure (`G8_trace_exposure`, issue #105): all 32 records carry message fields
`content, reasoning_content, role` with non-empty `reasoning_content`. Every answer claim above is
an answer-level claim against a trace-exposed deployment; nothing here is a claim about the
computation behind the trace.

## Disclosures

- One completion was consumed before the arms by a defect in this round's own instrument: the arm
  loop passed a gate item row instead of a generated item into the frozen scorer, which raised on a
  missing grid field after the transport had returned and before the record was written. Spent, no
  raw artifact, count in the spend line above. Fixed in the shipped script; the selftest now feeds
  generated items to the scorer (NC1 to NC3).
- The experiment phase overran its 30 minute soft cap (dispatch 532.3 s plus planning), inside the
  90 minute round cap. No arm timed out and no arm is reported without its records.
- `gate.json`, `raw.jsonl` and `summary.json` are frozen from the moment this PR opens.

## Next steps carried to #65

1. Lift the agreement pair (implemented here) into the harness and the frozen gate input, #100
   criterion 1.
2. Settle the fixed-output-shape question with a budget sweep on one frozen item before any further
   arm-A depth claim (#252, #241, #249).
3. Gate on a build fingerprint, not `model_digest` alone, before any further "re-fired unchanged"
   claim (#73, #200).
