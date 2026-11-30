# Nightly round 90 (2026-11-30 04:00 firing): the delivery knee is between 256 and 1024, and the rate gate measured its own probe

Question: **is a zero-accuracy digit-matrix depth cell a competence measurement or a
delivery failure, and at which sampler budget does the visible answer channel open on a
build that has one?**

Selection rule: the 2026-11-30 02:30 firing (round 89) could not ask this - on its slot 36
of 36 arm-A records had an empty visible `content` channel at 256, 1024 and 2048 tokens, so
its identical-prompt agreement reading was vacuous (issue #100) and its next step 4 asked
for a re-fire on a build where the channel is reachable. This firing's slot exposes one, so
the round fires the frozen instrument unchanged and varies only `max_tokens`.

Evidence label: `Executed`, exploratory. **No registered arm dispatched** (row G2 refused
the plan). No confirmatory cell, no depth reading, no beyond-depth claim.

## Instrument

Frozen instrument reused verbatim, not re-implemented:

| Part | Source |
|------|--------|
| Items | `evaluation/frozen/verify.py::generate` -> `generators/digit_matrices.py`, levels 1-4 x 2 items, `seed_base` 20261130 from the run date (`seed_base + 1_000_000*level + i`) |
| Prompts | `evaluation/frozen/verify.py::build_prompt`, template `matrix_missing_cell_v1`, options A-H, "Answer with exactly one option letter" |
| Scoring | `evaluation/frozen/verify.py::score_record` with the frozen `DELIVERY_STATES` and the judge's own re-derived gold (`solve_digit_matrices`) |
| Not used | `harness/harness_run.py::grid_prompt` (the second builder of issue #253), so no finding here depends on which builder emitted the bytes |

Registered arms, identical prompt bytes, one variable (`max_tokens`), sampler `temperature
0.0`, `top_k 1`, zero-shot, no seed knob on the slot:

| Arm | Budget | Repeats | Dispatches |
|-----|--------|---------|------------|
| A | 256 (the budget `harness/config.json` arm A ships) | 1 | 8 |
| B | 1024 | 3 | 24 |
| C | 2048, only for items with zero delivered records in B | 1 | cap 3 |

Gate rows G1-G9 plus every offline baseline were frozen in `gate.json` before any dispatch,
blob `10478a0f8fcca3692220d32748831cc91da5d103bb174b422b86113a1158db03`.

## What ran

| Step | Result |
|------|--------|
| G1 model resolution (#211) | registry present, size 1, configured column resolves, `model_digest` `c62b81e96826354e` |
| G2 pre-dispatch rate | 0.171 tok/s on a 31-token calibration completion, floors full 5.0 / reduced 2.0 -> **plan `none`, no registered dispatch** |
| Registered arms A, B, C | not dispatched; `measure.json` and `gate.json` are the surviving failure record |
| Pre-plan reconnaissance (`recon.jsonl`, `registered: false`, 3 dispatches, 1 level-2 item) | visible channel reachable; delivery knee between 256 and 1024 |
| Post-window reprobe (`reprobe.jsonl`, `registered: false`, 6 dispatches, 78 s span) | the same probe's rate moved 1.045 to 8.033 tok/s on the same slot |

Spend: 10 of 40 prompts (4 in the firing window: 1 health probe, 2 reconnaissance grid calls,
1 gate calibration completion; plus 6 post-window reprobe calls). 30 unused. The panel's own 35
dispatches (8 + 24 + 3) fit inside the cap alongside them, so the re-run is affordable without a
new budget.

## Findings

**F1 - the shipped 256-token arm-A budget is a delivery failure on this build, and 1024
delivers the judged gold** (`recon.jsonl`, n = 1 item, identical prompt bytes, identical
sampler):

| Budget | `finish_reason` | completion tokens | visible content | judged state |
|--------|-----------------|-------------------|-----------------|--------------|
| 256 | `length` | 256 (all reasoning) | 0 characters | `not_delivered` |
| 1024 | `stop` | 532 (529 reasoning) | 1 character, the letter `G` | `delivered_correct` (gold `[9,7]`) |

Round 89's slot (`model_digest` `4075b5949b2b0487`) delivered nothing at 256, 1024 **or**
2048. This slot (digest `c62b81e96826354e`) delivers at 1024. The knee is therefore a
**build property**, and it must be measured per build before any depth arm fires: the #252
fix is a delivery-budget calibration, not a channel that cannot be read. n = 1 per budget,
so the knee is located between 256 and 1024, not pinned.

**F2 - the registered rate gate measured its own probe, not the host.** The gate call
measured 0.171 tok/s from a 31-token completion. The same slot, in the same firing, 35
minutes earlier, measured 19.1 tok/s on a 256-token completion and 30.0 tok/s on a
532-token completion. On a thinking deployment a completion-token-per-second figure from a
short probe is dominated by queue wait and first-token latency, so it reports the probe's
length and not the host's throughput, and a gate reading it refuses panels the host could
have served. This is the second consecutive firing refused by this gate (round 87 measured
2.91 tok/s and dispatched nothing); here the refusal contradicts measurements the same round
took on the same slot.

**F3 - at 2 items per level the grid is content-free at level 1** (G8, zero prompts,
deterministic arithmetic on the 8 dispatched items). Best constant-answer strategy (answer
one fixed option index for every item): **1.00 at level 1** - the two level-1 items share
their gold option index - and 0.50 at levels 2, 3 and 4. Best constant option triple: 0.50
at level 1, 0.50 at the rest. The pigeonhole argument round 87 raised at 3 items per level
(floor 1/3) is not a large-n caution at this grid size: it is an exact attained value at the
level the M2 `d* = 1` row leaned on.

**F4 - the depth axis is soft the same way** (G8, zero prompts). `generators/digit_matrices.py::_distractors`
builds every wrong option by changing exactly one component, so a solver that infers one
component rule and ignores the rest leaves this many of the 8 options open per item:

| Level | options left open per component | one-component solver, uniform tie-break | lowest-index tie-break | best component per item |
|-------|--------------------------------|------------------------------------------|------------------------|--------------------------|
| 1 | 1.0 | 1.00 | 1.00 | 1.00 |
| 2 | 3.5, 5.5 | 0.29, 0.18 | 0.00, 0.00 | 0.29 |
| 3 | 7.0, 5.0, 5.0 | 0.14, 0.21, 0.21 | 0.00, 0.00, 0.00 | 0.25 |
| 4 | 7.0, 5.5, 7.0, 5.5 | 0.14, 0.18, 0.15, 0.18 | 0.50 each | 0.18 |

The tie-break matters: the uniform figure is an accuracy, the "options left open" count is
not, and reporting the second as the first would read 0.875 as a floor where the accuracy is
0.14. These are the baselines a `d_hat` reading must beat and they are registered in the
frozen gate before any dispatch.

**F6 - the same probe measured 7.7x different rates on the same slot within 78 seconds**
(`reprobe.jsonl`, 6 calls, identical prompt text, `temperature 0.0`, budgets 32 and 64). Each
call returned `finish_reason: stop` at **31 completion tokens (28 of them reasoning)** at both
budgets, so the probe's numerator is fixed by the prompt and not by the budget, while its
elapsed time ranged 3.86 to 29.65 s and the derived rate ranged **1.045 to 8.033 tok/s**, a 7.7x
spread. The gate's 0.171 tok/s sits below even the slowest of these. Two consequences: a single
short-probe sample cannot support a plan decision at all, and the "measure on a fixed-length
completion" fix must use a completion whose length actually binds (a probe that stops
voluntarily at 31 tokens keeps the numerator tiny no matter what budget is set). Filed as
issue #255.

**F5 - trace exposure (#105).** Every probe record exposes `reasoning_content` (fields
`content`, `reasoning_content`, `role`); the visible answer on this family is a single
option letter, and 529 of 532 completion tokens at 1024 sit in the trace channel. Any
statement about this deployment's answer is a statement about a 1-character channel.

## How to reproduce

```bash
python3 research/nightly-2026-11-30-0400/delivery_curve_depth.py --selftest   # 117 checks, 13 negative controls
python3 research/nightly-2026-11-30-0400/delivery_curve_depth.py --measure    # G1 + G2, writes measure.json
python3 research/nightly-2026-11-30-0400/delivery_curve_depth.py --freeze     # writes gate.json, sampler.json, prompts.jsonl
python3 research/nightly-2026-11-30-0400/delivery_curve_depth.py --dispatch   # refuses while G2 selects plan none
```

`--dispatch` is expected to print `{"stopped": "rate_gate_refused_plan", ...}` on this
`measure.json`. The item set, the prompt digests, the baselines and every arm are in
`gate.json`, so the panel re-fires unchanged on a window whose measured throughput clears a
gate that measures throughput: the registered rule itself must be changed first (issue #255),
and a re-fire on the current rule with a different `measure.json` is a legitimate outcome, not
a workaround.

Earliest re-fire date: **2026-12-07**. The nightly runner reserves each round's full 40-prompt
request against an 80-prompt weekly cap, so the 2026-11-30 firings at 02:00 and 04:00 closed
the batch lane for 2026-W49 (48 prompts actually dispatched, counter reading 80 of 80), and
every nightly firing through Sunday is refused before it starts. Issue #257.

## Owed

1. A pre-dispatch rate measurement on a fixed-length completion (or streaming timing) with
   the probe length recorded beside the rate.
2. A two-point delivery-knee calibration (256 and 1024 on one item, 2 dispatches) written
   into `sampler.json` before any depth arm, per build.
3. A depth grid that reports the per-level constant-answer floor beside the mastery
   comparison; at 2 items per level that floor is 1.00 at level 1.

## Literature arm (free scholarly APIs only, abstract-level, 12 calls)

arXiv:2610.06439 (Sahoo & Shenk, AI for Law Workshop, ICML 2026, PMLR 356): accuracy
collapse 0.500 to 0.072 "driven entirely by the rate of properly formatted answers falling
from 0.900 to 0.109", conditional-on-committing accuracy 0.657, completions that "grow until
they fill that budget, and the required answer line is crowded out". arXiv:2511.04108
(Srivastava et al., preprint): recursive self-doubt loops that "exhaust token budgets without
producing an answer"; in-prompt token constraints ignored or costly. arXiv:2501.19393
(Muennighoff et al., s1, preprint): budget forcing as the operational intervention.
arXiv:2505.13438 (Qi et al., AnytimeReasoner, preprint): compel a delivered answer at every
truncation, the control that makes a low-budget cell mean something. arXiv:2611.31065 (Chen &
Li, preprint): "hard token budgets often interrupt LLM reasoning before an answer is
produced". arXiv:2408.04667 (Atil et al., preprint): the TARr@N / TARa@N raw-versus-parsed
agreement distinction. DOI 10.1016/0895-4356(93)90018-v (Byrt, Bishop & Carlin, J Clin
Epidemiol 1993): the prevalence paradox, the formal reason a single-dominant-category
agreement reading is vacuous and the reason F3/F4 floors must be reported. Not found: a
scoring-state contract that decomposes a cell into "not delivered" versus "wrong", and any
registered constant-answer baseline for multiple-choice LLM scoring. Two OpenAlex calls
failed with HTTP 400, so the test-retest-reliability angle is unfilled rather than searched
and empty.
