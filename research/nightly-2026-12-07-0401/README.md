# Round 92 (2026-12-07 04:01, pool slot 2/8, a local reasoning endpoint, model column `model_digest` `4075b5949b2b0487`): every rung of a 256-to-2048 cap ladder is cut off mid-reasoning with no answer at all, while a trivial prompt at the same cap leaves 2018 tokens unspent - so on this column the delivery knee is above the protocol ceiling and the reserve is task-side

Artifacts: `budget_ladder_delivery.py` (`--selftest` 43 checks, 14 labelled negative
controls, each seen failing on a reverted constant), frozen `gate.json` (blob `4bfa2db5ea514efe76a2a6fb42d2cdfebe4af8a9cfac1d6f966c2bcd556b42f6`),
`sampler.json`, `measure.json`, `prompts.jsonl`, `raw.jsonl` (14 records: dispatched
14 registered plus 3 rate calls plus 1 registry probe, outside the registered set disclosed measurement calls), `summary.json`. The dispatch log is deliberately not committed (the agent-artifact rule refuses `*.log` in tracked files). Evidence label `Executed`; exploratory, one harness, one model column, no
confirmatory cell, `exploratory_only_model_class` under `evaluation/frozen/pins.json`. No depth
certification, no milestone claim. Weekly nightly lane for 2026-W50 is at the reservation ceiling
(80 of 80 across the two firings of this date, read from the runner state file, not counted here).

## Question

**For one frozen panel item at temperature 0, does the requested output budget change the length
the generation stops at, and does it change the judged answer the item gets?**

Two archived readings of the same number disagree, and only a cap ladder can settle them.

- `research/nightly-2026-11-07-0400` (round 53, on main) measured on a ladder family that the stop
  sat exactly 492 tokens **below** the requested cap: 1556 at cap 2048, 1044 at 1536, 532 at 1024,
  while the listing control bound **at** its cap (reserve 0), the enumerate arms left 333 and 335,
  and one gold-yes record left 843. Those are the values recomputed from that archive's `raw.jsonl`
  in this session.
- The firing of 2026-12-07 02:20 (open PR #263, **not landed**) measured 532 completion tokens at
  cap 1024 on this panel family and read it as "a fixed output shape on this build". 532 is also
  `1024 - 492`. That firing ran one cap, so "a constant length" and "cap minus a constant reserve"
  were not separable in it, and it ran a different model column than round 53.

This matters beyond the two firings: every ceiling, cost slope and zero-accuracy cell in this
program was measured at one requested budget. If the observed stop is a function of that budget, a
delivery failure is a budget artifact and cannot carry a competence reading (the shape issue #145
and #252 are about), and the answer itself may move with a harness constant rather than with the
model.

## Method

Fixed before the first registered call, frozen in `gate.json` (blob above).

- Items, prompts, gold and scoring come from `evaluation/frozen/verify.py` (the frozen judge).
  `harness/harness_run.py::grid_prompt` is not used (#253). The scorer is called only with items
  from `generate()`, never with a gate row: the 2026-12-07 02:20 firing spent one completion on
  exactly that defect, and NC6 keeps it from returning.
- The panel is the round-90 item set (seed_base 20261130, levels 1-4 x 2). The eight prompt digests
  are vendored in the script and asserted before any prompt is spent, so "identical prompt bytes"
  is a checkable claim. Provenance: open PR #256 as re-asserted on open PR #263; neither is on
  `main`, so the constants, not a branch, carry the identity here.
- Ladder: item index 5 (level 3, prompt `2112ad92…`, the item that was internally unstable on the
  2026-12-07 02:20 firing) at requested caps 256 / 512 / 768 / 1024 / 1536 / 2048.
- Within-budget control: the same item three times at 2048, so a budget effect is never confounded
  with ordinary decoding instability (#100).
- Task variance: one item per level (indices 0, 2, 4, 6) at 2048, to separate "the shape is the
  task's" from "the shape is the deployment's".
- Controls at 2048: a trivial one-word prompt (natural stop, no traversal) and a listing prompt
  whose natural length exceeds the cap (must bind if nothing reserves tokens below the cap).
- Sampler: temperature 0.0, top_k 1, stream false, zero-shot, `max_tokens` per rung, limit 2048.
  Serial dispatch, one fsync'd `raw.jsonl` record per call.
- Rate measured only from generations whose length binds (`finish_reason = length` **and**
  `completion_tokens = cap`), the instrument issue #255 asked for.

Decision table, registered in the gate: `cap_relative_reserve` (at least 4 of 6 rungs over at least
3 distinct caps share one reserve within 5 tokens, that reserve in [200, 900]) / `fixed_output_shape`
(at least 4 rungs over at least 3 distinct caps within 8 tokens of one length) /
`budget_bound_all` (every rung cut off at its cap) / `item_determined_stop` (the first three fail,
the rungs whose cap reached the longest observed stop agree within 8 tokens, and the four
task-variance items spread by more than 8) / `unresolved_shape`. The answer tier needs at least 3
delivered rungs; a censored rung is counted separately and never scored as a disagreement (#145).

## Rate and endpoint facts

- Rate: 23.188 tok/s median over 3 budget-bound calls at cap 512, range
  21.504-47.94 tok/s (ladder item at cap 512).
- Fingerprint (#264 fields): model column digest `4075b5949b2b0487`, reported context length
  262144, message fields content, reasoning_content, role, trace channel `reasoning_content` on
  14 of 14 records. This column digest differs from the
  `c62b81e96826354e` of the 2026-12-07 02:20 firing and from round 53's, so nothing here is a
  reproduction: it is a shape measurement on the column this firing was given.
- Census before the freeze: a trivial prompt self-stopped at 33 completion tokens at both cap 64
  and cap 256, and an open-ended prose prompt self-stopped at 162 at cap 512, so on this column a
  256-token budget is not zero-delivery by construction, which is a different starting point than
  the one the 2026-12-07 02:20 firing reported.

## Ladder result

| Requested cap | Completion tokens | Reserve (cap - tokens) | finish | Content chars | Judged state |
|---|---|---|---|---|---|
| 256 | 256 | none (cut off at its own cap) | `length` | 0 | `not_delivered` |
| 512 | 512 | none (cut off at its own cap) | `length` | 0 | `not_delivered` |
| 768 | 768 | none (cut off at its own cap) | `length` | 0 | `not_delivered` |
| 1024 | 1024 | none (cut off at its own cap) | `length` | 0 | `not_delivered` |
| 1536 | 1536 | none (cut off at its own cap) | `length` | 0 | `not_delivered` |
| 2048 | 2048 | none (cut off at its own cap) | `length` | 0 | `not_delivered` |

Shape: **`budget_bound_all`**. Delivery knee: **none_at_or_below_2048** (0 of 6 rungs delivered,
6 censored).

## Registered gate rows and what each returned

The rows are the frozen predictions in `gate.json` (blob above); the outcome column is computed from `raw.jsonl` and `summary.json`.

- `R1_cap_relative_reserve` - at least 4 of the 6 ladder rungs stop over at least 3 distinct caps with one shared reserve within 5 tokens, that reserve inside [200, 900]
  -> not selected - no rung stopped, so no reserve exists to agree on
- `R2_fixed_output_shape` - at least 4 of the 6 ladder rungs stop over at least 3 distinct caps within 8 tokens of one length
  -> not selected - no rung stopped, so no length exists to cluster
- `R3_budget_bound_all` - every ladder rung is cut off at its cap (finish_reason length)
  -> **selected** - 6 of 6 rungs cut off at their own cap with zero visible characters
- `R4_item_determined_stop` - R1, R2 and R3 all fail, the rungs whose cap reached the longest observed stop agree within 8 tokens, and the four task-variance items at 2048 spread by more than 8 tokens
  -> not selected - the first three conditions must fail (they did not) and the four task-variance items share one stop length (the cap)
- `R5_answer_budget_dependence` - over ladder rungs that delivered a scored answer, judged-answer agreement with its prevalence flag; at least 3 delivered rungs are needed for a tier, censored rungs are counted separately and never scored as disagreement
  -> `not_evaluable_delivery` - 0 delivered rungs, so no answer comparison exists across budgets
- `R6_within_budget_control` - the 3 dispatches of the ladder item at 2048 give the within-budget answer agreement; a budget effect is attributable only if this is 1.000
  -> `not_evaluable` (fewer than two delivered members) on the answer tier, while the three raw outputs are byte-identical
- `R7_delivery_census` - the smallest cap that delivered a scored answer, beside the per-rung delivered and censored counts; no accuracy sentence is placed without that census
  -> knee `none_at_or_below_2048`: 0 delivered of 6 rungs, 6 censored
- `R8_chance_floor` - the best constant option index over the dispatched golds is reported beside any accuracy figure on this panel
  -> `best_constant_accuracy` 0.0 on n = 0 delivered, reported next to the zero it belongs to
- `R9_reserve_controls` - the trivial control and the listing control both run at 2048: a control that leaves a large reserve moves the reserve from task-side to stack-side, a control that binds at its cap bounds the reserve by the task
  -> trivial control reserve 2018, listing control reserve 66, both at cap 2048 - no constant reserve held back by this host
## Findings

**F1 - the delivery knee on this column sits above 2048 tokens, so the shape question is undecidable inside the protocol ceiling, and that is this round's answer.** All six ladder rungs, requested caps 256 through 2048, were cut off **at their own cap** with `finish_reason = length` and **zero visible content characters**: 256, 512, 768, 1024, 1536, 2048 completion tokens, nothing to parse. Registered shape: `budget_bound_all` (the only registered cell consistent with six-of-six bound rungs). The trace fills whatever budget it is handed - 564 characters at cap 256, 1270 characters at cap 512, 1855 characters at cap 768, 2441 characters at cap 1024, 3363 characters at cap 1536, 4572 characters at cap 2048 - at a near-constant 2.19-2.48 characters per token, and `completion_tokens_details.reasoning_tokens` equals `completion_tokens` on all six rungs, so on this task family the entire completion is reasoning. Round 53's "reserve 492" and round 91's "fixed output shape" therefore stay unreconciled, but the bound moved: on this column this panel item needs **more** than 2048 tokens before an answer exists at all, and the protocol's `max_tokens <= 2048` puts the natural stop outside the measurable range.

**F2 - #252's empty delivery is not about the number 256, and it is not a dead content channel either.** On a third model column the same prompt bytes deliver nothing at the shipped 256 **and** at 512, 768, 1024, 1536 and 2048, so the offending constant is not the arm-A budget but the absence of any per-family budget census. And the controls localise the mechanism: the listing control finished `stop` at 1982 completion tokens, leaving a reserve of 66 and 1891 visible characters (336 trace characters); the trivial one-word control finished `stop` at 30 completion tokens, leaving a reserve of 2018 and 5 visible characters (121 trace characters). The visible channel works on this build when the trace stays short; on the matrix family the trace occupies the whole budget. A zero-accuracy cell here is a `no_delivery_case` (#241) at every budget this protocol allows and cannot carry a depth or competence reading.

**F3 - temperature 0 reproduces the non-answer byte-for-byte, which makes the #100 control `not_evaluable` rather than "stable".** The three dispatches of the ladder item at cap 2048 (the rung plus the two planned repeats) came back with identical `completion_tokens` (2048), identical trace length (4572 characters) and **one single `trace_sha256`** (1 distinct digest across the three): byte-identical output, and every byte of it reasoning. The within-budget control reads `not_evaluable` (fewer than two delivered members) and the cross-budget answer tier `not_evaluable_delivery`, because nothing delivered. Agreement over an empty delivered set bounds nothing, so this round reports it as unmeasured instead of quoting a vacuous 1.000. That is the mirror image of the 2026-12-07 02:20 firing, which found three different answers on three identical dispatches at a budget that *did* deliver: determinism and answerability have to be measured at a budget where the answer channel exists.

**F4 - the controls put any reserve on the task side, not on the stack side, for this host.** A host that leaves 2018 tokens unspent on a trivial prompt at cap 2048, and 66 on a listing prompt that ran to 1982, is not holding a constant number of tokens back per call. That does not prove round 53's 492 was task-side (different column, different family), but it removes the simplest stack-side account as a *general* one, and it says a reserve must be measured per family on the column in use - which is what a ladder does and a single-cap firing cannot.

**F5 - no accuracy is quoted, because there is nothing to quote it on.** Task variance at 2048 over one item per level: L1 `length` at 2048 tokens, state `not_delivered`; L2 `length` at 2048 tokens, state `not_delivered`; L3 `length` at 2048 tokens, state `not_delivered`; L4 `length` at 2048 tokens, state `not_delivered` (1 distinct stop length, all of them the cap). Delivered ladder rungs 0 of 6, censored 6. `summary.json` reports the chance floor next to a delivered count of zero, which is its only honest use here.

**F6 - what the archive does contain is a reproducibility fact about the trace.** One trace digest across the 3 dispatches of the same item at the same cap means the non-answer is not a sampling artifact of one call: it is the same 4572-character stream, three times. A future round can test the prefix question - is the 1536 trace a prefix of the 2048 trace, i.e. one deterministic stream whose answer sits past the cap - only if some trace text is archived. The public-only rule bars endpoint identifiers, not model output, so a bounded trace head plus tail is a policy option worth an explicit owner decision.


## Literature (free APIs only: 9 sequential calls by the delegated scan + 1 verification call by this session; no metered provider)

- arXiv:2608.04160v1, "Mind the Cap: Output-Budget Regimes Change the Measured Multilingual
  Reasoning Gap" (Ankit Goyal et al., 2026-08), abstract-level, id verified by this session through
  the export API `id_list`. States the validity claim this round measures the mechanism of: accuracy
  read at a single output-token cap, the cap as a hidden experiment variable.
- arXiv:2611.06095v1, "Reasoning-Trace Overflow in Code Generation: An Empirical Study of Explicit
  Reasoning Models" (Lukas Twist et al., 2026-11), abstract-level, id verified as above: a model
  spends so much of its output budget reasoning that the deliverable never appears, which is the
  arm-A failure mode #252 records.
- arXiv:2609.38699v1, "Budget Boundary Effects in Test-Time Mathematical Reasoning" (Guilin Zhang
  et al., 2026-09), abstract-level, id verified as above: a cap can fall inside a derivation, and
  stopping behavior at the boundary is the question.
- Occupied, abstract-level, from the delegated scan (ids not independently re-verified here):
  arXiv:2607.24268 (failure states under matched output budgets), arXiv:2612.02436 (budget forcing:
  forced extensions versus the token cap, plus run-to-run noise at fixed caps), arXiv:2501.19393
  (the origin of budget forcing), arXiv:2610.13570 (termination-versus-accuracy frontiers),
  arXiv:2606.02835 and arXiv:2606.17890 (reasoning continues after the answer has emerged),
  arXiv:2610.25768 (evaluating a truncated trace as a decision), arXiv:2611.12127 (decode numerics
  change observed thinking length), arXiv:2602.08354 and arXiv:2603.12529 (implicit stop signals),
  arXiv:2502.14829 and arXiv:2605.11746 (the trace is an imperfect oversight channel).
- The gap this round aims at: the scan found **no record that measures a stop sitting at a constant
  number of tokens below `max_tokens`**. The closest is arXiv:2609.38699, which studies stopping at
  the cap boundary rather than a fixed gap under it. No `[FT]` claims: no full text was read.

## Next steps

1. **The shape question needs a ceiling above the family's natural length, which this protocol's `max_tokens <= 2048` forbids.** On this column the whole panel is censored at 2048, so "constant length" versus "cap minus a constant" cannot be separated here at all. Two owner-side routes, recorded rather than chosen in-firing: raise the ceiling for this family on rounds that ask a shape question, or move the shape question to the ladder family, where round 53's stops (1556 / 1044 / 532) sit inside the range. The second is cheaper and keeps the protocol intact.
2. **#252: the harness arm budget must come from a binding census, not from a constant.** This firing adds a third column and shows the failure at every budget up to 2048, not only at the shipped 256. Commented on #252.
3. **#264: the fingerprint works and two acceptance criteria are missing** (a refusal must name the field and values it compared; the fingerprint must be re-checked after the last call, not only before the first). Commented on #264.
4. **#100: state the self-agreement control as `not_evaluable` when nothing delivered, never as a stable 1.000.** This round's `answer_agreement` is a string, not a number, and `summary.json` says why in `reason`.
5. **Cross-column delivery divergence on identical bytes is the result worth pursuing**: the same prompt bytes that this firing could not deliver at 2048 delivered at 532 tokens on the 2026-12-07 02:20 column. A paired firing that holds the prompt bytes fixed and varies only the column, at one cap above both natural lengths, is the clean test of the "the cap is a hidden experiment variable" claim from the literature, and it is the test this program can run with no metered provider.


## Disclosures

- Trace exposure (#105): all 14 records return message fields [content, reasoning_content, role] with a non-empty `reasoning_content`, and `reasoning_tokens` equals `completion_tokens` on every ladder rung, so this is a trace-exposed deployment and the delivery statement below is about the visible channel only Every answer statement here is an answer-level claim
  against a trace-exposed deployment, and no claim is made about the computation behind the trace.
- Full trace text is not archived: `raw.jsonl` carries true `trace_chars` (measured before
  sanitizing, so it is not a sanitizer cap artifact, #84) plus a `trace_sha256`, which is enough for
  a later round to test trace identity without shipping trace content. Visible-output identity is
  therefore reported as `visible_agreement` over `content_sha256`, never as trace identity.
- The prompt digests of the panel are vendored constants; the two firings this round confronts are
  on `main` (round 53) and on open PR #263 (the 2026-12-07 02:20 firing) respectively, and the
  wording above follows that distinction.
- Round 53's reserve figures and the 2026-12-07 02:20 firing's 532-token observation were each recomputed from their own archive in this session before being quoted. The listing control's 1891 visible characters are the positive control that the content channel itself is alive on this column. Literature: 9 free-API calls by the delegated scan plus 1 `id_list` verification here, inside the 12-call round cap.
