# Changelog

All notable changes to this project are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### 2026-12-28 (nightly round 97, issue #65): the traversal tracks the ask to 32 hops at a reasoning cost that does not move with depth

- New artifact: `research/nightly-2026-12-28-0223/` (`wall_progress_r97.py`, `--selftest` 103
  checks with 29 labelled negative controls each seen failing, `--check-readme`, frozen
  `gate.json` plan blob `ca47689cb3c6707c3656fb892315d1e640eec6297da2195aa2c584c9479c2802` and
  assembled hash `1695633a66ac82c1ade348f6a0a59f51c619b774016a045d1ffe2c0261e6ec85`, `measure.json`,
  `sampler.json`, `prompts.jsonl`, `prompts_text.jsonl`, `raw.jsonl` 10 records, `summary.json`).
  10 registered dispatches plus 1 arm-shaped rate probe of the 40-prompt reservation, 13,641
  completion tokens, 367 s arm wall time, 0 retries, 0 cells owed, 2026-W53 lane 40 of 80 reserved.
  Evidence label `Executed`, exploratory, `exploratory_only_model_class` under
  `evaluation/frozen/pins.json`, no confirmatory cell.
- New measurement axis for the ladder family: the gold-path position of the declared name
  (`reached`, `position_class`), scored against an independent walk on the archived level-64
  load-floor item, so a name 5 hops short, a `NONE` and a correct terminal are three measurements
  instead of one bit. The instrument refuses to dispatch unless the archived prompt digests, gold
  names and fact counts reproduce (`round96_prompt_identity`).
- Findings on one column, one build, `temperature` 0: `prefix_mastered_j` 32 with `reached` equal
  to the ask at 8, 16, 24 and 32 hops, then position 35 at the 40-hop ask, position 1 at the
  48-hop ask and `NONE` at 56 and 64; `reasoning_tokens` is the identical 1553 at asks of 16, 24,
  32, 40, 48, 56 and 64 hops, so depth is not bought with tokens on this build, which contradicts
  the `completion_tokens = -36 + 80k` premise `docs/next-investigations.md` and issue #71 carry for
  a budget-controlled arm. All 11 records ended at `finish_reason` `stop` with 490 to 492 tokens of
  the rung unused on 9 of 10.
- The identical-bytes rung pair (ask 64): 529 reasoning tokens and `NONE` at 1024, 1553 reasoning
  tokens and `NONE` at 2048, so the registered `budget_binding_verdict` resolves `not_evaluable`
  with no denominator and the record reads "the token budget is not the scarce resource here".
  The identical-bytes duplicate at the same cell gave `NONE` in one sample and the correct 64-hop
  terminal in the other (`self_agreement_j64` `differs_state`, issue #100's third consecutive
  disagreeing wall control), and the archived `C64_j32` cell flipped from `delivered_wrong` on the
  2026-12-21 column to `delivered_correct` here at byte-identical prompts.
- Instrument note: `gate.json` now pins two hashes, the frozen plan blob every `raw.jsonl` record
  carries and the assembled gate hash recomputed from every row, so the issue #137 guard can check
  both the plan and the emitted rows; `--recompute` re-derives the plan blob from the seed inputs
  instead of copying it from the file.

### 2026-12-27 (doc collection, issue #83): queue through round 96, cap through 2026-W52

- Collected window: the 14 days to 2026-12-27 on `origin/main`. One commit in the window:
  `fb03a15` (2026-12-13), the squash landing of PR #272, so `main` has not moved since the last
  collection and the merged record still ends at nightly round 87 (`1e21037`). Archive counts
  re-measured from a clean worktree of `origin/main` with `scripts/check_archive.py --report`:
  141 entries in 19 rounds, 66 `[FT]`, 0 errors.
- README.md: the queue names rounds 94, 95 and 96 (the 2026-12-14 and 2026-12-21 firings) as
  open PRs #273, #280 and #283 next to rounds 89 to 92, and records the 2026-12-14 02:04 firing
  as charged 40 prompts of that week by the round-94 record while carrying no round record of its
  own (issue #239); the cap line carries the 2026-W51 and 2026-W52 admissions, both closed at 80
  of 80 reserved prompts on their first firing day, and the 2026-W53 window opening 2026-12-28
  (issue #257); the layout table gains `docs/activation-patching-protocol.md` and
  `docs/pre-submission-checklist.md`, and the `docs/next-investigations.md` row names the
  2026-11-24 issue #126 panel re-freeze (issue #279 criteria 1 to 3); the M1 as-of date moved to
  2026-12-27 (board re-verified: M1 open on the IRB path #7, M2 open with 0 open issues, M3 open
  on #9 due 2026-12-31, M4 open on #13 and #14, M5 open on #12).
- AGENTS.md (root): the local-hooks bullet names the pre-commit checkout-integrity probe (issue
  #205) that `hooks/pre-commit` has run since `ca05f1b` (2026-11-24) - the one fix of PR #247
  that neither `main` nor the 2026-12-06 re-derivation carries; the `docs/` index row names the
  two documents `main` referenced only from CHANGELOG.md.
- archive/INDEX.md with its round-3 entry: 2604.25800 moves from "arXiv preprint" to COLM 2026
  on the strength of the record's own comment field ("Accepted at COLM 2026", v2 2026-08-09, read
  2026-12-27); both cells keep the archive-time status so the change is forward-only. COLM counts
  as peer-reviewed here, so the weight of the sharpest theory barrier in the archive changes.
  The T1-T3 venue and paraphrase defects in `docs/counterarguments.md` and
  `docs/next-investigations.md` stay with issue #282.
- Queue state measured at this round: 9 open PRs, no landing since 2026-12-13. The previous
  collection PR #276 is still unmerged at head `e7b449f` and carries the round-94 queue line, the
  past-tense reset line, the 2026-12-20 M1 as-of date and this round's checkout-integrity clause;
  this branch re-derives all four from current `main` and adds rounds 95 and 96, the 2026-W52
  cap state and the issue #279 rows. The 2026-12-27 maintenance record states that the
  checkout-integrity clause is absent from `origin/docs/collect-2026-12-20`; at that head
  `git grep -n checkout-integrity -- AGENTS.md` returns matches at lines 142-143, so the claim
  holds for `main` only.
- Left unchanged, with reason: archive/AGENTS.md - the 141 entries / 19 rounds its Purpose states
  match the checker and no archive round landed in the window; `explore/LEDGER.md` and the dated
  round records - dated records take a forward-only erratum under issue #120, tracked as #262.

### 2026-12-13 (doc collection, issue #83): intro pages synced with the queue and the cap state

- Collected window: the 14 days to 2026-12-13 on `origin/main`. Nothing merged in the window:
  `origin/main` head is still `f40fbb8` (2026-11-28), so the merged record still ends at
  nightly round 87 (`1e21037`). Rounds 89 to 92 (the 2026-11-30 and 2026-12-07 firings) are
  open as PRs #254, #256, #263 and #266, and the two earlier collection PRs #247 and #261 are
  still unmerged. Archive counts re-measured from a clean worktree of `origin/main` with
  `scripts/check_archive.py --report`: 141 entries in 19 rounds, 66 `[FT]`, 0 errors.
- README.md: rounds 91 and 92 named as queue entries next to 89 and 90; the cap line carries
  the admitted firings per ISO week the runner records (2026-W48 seven, 2026-W49 two,
  2026-W50 two, the latter two weeks reaching 80 of 80 reserved prompts on their first firing
  day) plus the 2026-12-14 batch-class reset (issue #257); #267 added to the open experimental
  problems; the M1 as-of date moved to 2026-12-13; three half-wrapped lines rewrapped.
- CHANGELOG.md: the 2026-11-24 round-84 section header was fused onto the previous entry's
  last line and is split back out (issue #251).
- Left unchanged, with reason: root AGENTS.md, archive/INDEX.md and archive/AGENTS.md. The
  root AGENTS drift of the previous window (retired secret-scan name, PR-review cadence,
  generators index row, `items/` and `harness/` rows) is carried by the open PR #261, and this
  round stacks on that head instead of re-cutting the same five commits. No archive round
  landed in the window, and the 141 entries / 19 rounds those two archive pages state match the
  checker. `explore/LEDGER.md` and `research/nightly-2026-11-25-0227/README.md` still call the
  confirmatory track blocked at the closed issue #196: both are dated records, so they take a
  forward-only erratum under issue #120, now tracked as issue #262.

### 2026-12-06 (doc collection, issue #83): intro pages synced to the record through round 87

- Collected window: the 14 days to 2026-12-06. `origin/main` head is unchanged since the
  2026-11-28 alignment (`f40fbb8`), so the merged record still ends at nightly round 87
  (`1e21037`); the 2026-11-30 firings (rounds 89 and 90) and the 2026-11-29 collection PR
  are open in the PR queue, not in the record. Archive counts re-measured with
  `scripts/check_archive.py --report`: 141 entries in 19 rounds, 66 `[FT]`, 0 errors.
- README.md: rounds recorded to 87 with the four newest firings in tree named; the
  cap-refused 2026-11-26 to 11-29 firings (issue #239) and the per-round reservation
  mechanics that closed the 2026-W48 and 2026-W49 nightly lanes (issue #257); the confirmatory
  pin and the determinism gate in place of the closed issue #196 wording; #237 in the
  open-problem list in place of the closed #126; the M2 row against the closed work packages
  #4-#6/#8; layout rows for `items/`, `harness/` and `evaluation/frozen/`.
- AGENTS.md (root): the full-history secret scan is betterleaks; the serving-id guard's
  PR commit-list scan, the three guard jobs and the verdict-at-head merge gate are named; the
  daily PR-review cadence is 21:30 against the live timer unit (issue #240); the generators
  index row names the shipped ARC arm and the contamination audit; `items/` and `harness/`
  rows added.
- generators/AGENTS.md: local contracts and verification lines for `arc_grid.py`,
  `contamination_audit.py` and `digit_matrices_canary.py` (issues #3 and #4, shipped in #232
  and #233), recording the embedding arm as a deviation that does not fire.
- CHANGELOG.md: the split header and the fused 2026-11-24 entries repaired (issue #251).
- Left unchanged: archive/INDEX.md and archive/AGENTS.md - no archive round landed in the
  window and the 141 entries / 19 rounds they state match the checker. `explore/LEDGER.md`
  and `research/nightly-2026-11-25-0227/README.md` still call the confirmatory track blocked
  at issue #196; as dated records they take a forward-only erratum under issue #120 rather
  than an edit, and the README wording is scoped to what the record carries so the pair no
  longer reads as a contradiction.

### 2026-11-28 (doc collection: M2/d* status alignment, issue #83): the README M2 milestone
row and the d* refutation row are synced with the 2026-11-24 exit-gate row (#234) and round 87
(#236, #65); the M1 as-of date moves from 2026-11-22 to 2026-11-28.

### 2026-11-26 (M2 exit-gate sidecar, issue #234): verdict and raw d* grid for the p8-pilot run
- `runs/p8-pilot-2026-11-24-olmo32b-pythia28b/dstar-verdict.md`: the M2
  exit-gate verdict as a dated sidecar record - all three gate criteria MET
  (audit recall calibrated: canary recall 1.0 on a real Dolma v1.6 slice;
  harness reproducible: determinism gate PASSES on both checkpoints; d*
  established: d* = 1 for digit matrices on OLMo 2 32B). M2 GO-able; the M3
  commitment is conditional on the single Pile corpus-access blocker.
- `runs/p8-pilot-2026-11-24-olmo32b-pythia28b/dstar3-grid-raw.jsonl`: the
  12 raw dispatches behind the d* grid (levels 1-4 x 3 items, arm A greedy,
  #5 harness, config hash a7392930ac3330b6): 1/3 correct at level 1, 0/3 at
  levels 2-4, all 12 deliveries parsed (`finish_reason: stop`), one
  out-of-range option index at each of levels 2, 3, 4 (9, 9, 8 on an
  8-option item).

### 2026-11-25 (nightly round 87, issue #65): the chance floor under the M2 depth ceiling
- `research/nightly-2026-11-25-0227/`: frozen gate (blob `c70231ac4cd8ffba`, re-emitted with
  the 2026-11-26 review corrections, registered rows byte-identical), script with
  19 selftest checks and 9 negative controls, health and rate records. No dispatch arm ran:
  the registered G8 rate gate measured 2.91 tok/s against a 5.0 tok/s floor and refused the
  32-dispatch panel.
- Record audit of the landed #8 pilot archive: all 12 records are `finish_reason: length`,
  6 carry no parsed answer, 2 carry an option index of 47 on an 8-option item, and the one
  `correct: true` record is a truncated echo - `rule.json` calls that a delivery failure, not
  a competence floor. `harness/harness_run.py:103` has no delivery state: nothing parsed
  leaves `correct = None` (unscored) and an out-of-range index is scored wrong rather than
  `non_answer`.
- Arithmetic: at 3 items per level with 8 options the best constant-answer strategy always
  scores >= 1/3, so the grid's only non-zero cell (1/3) sits at the content-free floor; the
  delivered M2 d\* grid meets `rule.json` `trained_depth`'s `no_mastery_case` (d_hat = 0 at
  n = 3, where the rule defines the calibration arm at n = 40), while the censored pilot
  archive is `not_evaluable` under `no_delivery_case`.
- Generator-side measurement: `_distractors` changes exactly one component per wrong option,
  so at level 2 about 4.5 of 8 options carry the gold digit at any single component and a
  one-component solver reaches 0.267 with no second-rule competence.

### 2026-11-24 (M2 work packages shipped: #3 audit pipeline, #4 ARC generator, #5 harness, #6 patching protocol)
- `generators/contamination_audit.py`: the full #3 contamination-audit
  pipeline (exact-prompt n-gram + rule-signature + bounded k-gram arms,
  per-item hit report). Calibrated on a real Dolma v1.6 slice (1,194 MiB of
  OLMo training data): contamination report 0/10 pilot items hit; canary
  calibration 10/10 planted items recovered, recall 1.0. The Pythia/Pile
  side is a recorded corpus-access blocker (the-eye.eu down, HF mirrors
  gated).
- `generators/arc_grid.py`: the #4 ARC-style grid-transform family
  (seed-hashed, deterministic, unique gold; the self-contained stand-in for
  the ARC-GEN reference infrastructure the study names).
- `harness/config.json` + `harness/harness_run.py`: the #5 inference
  harness - config as the single source of decoding/seed policy (arms A/B/S,
  config-hash in the manifest), the documented raw-output archive format,
  and the retry rule.
- `docs/activation-patching-protocol.md`: the #6 Nanda-style protocol for
  OLMo 2 7B/13B - the depth-scaling causal signature with the required
  random-control negative arm, and the public-only output contract.
- Pile-slice deviation recorded under the #8 pilot run
  (runs/p8-pilot-2026-11-24-olmo32b-pythia28b/canary-gate.md).


### 2026-11-24 (digit-matrix contamination-audit canary primitive, issue #3 first deliverable)
- `generators/digit_matrices_canary.py`: the recall-calibration half of the #3
  contamination audit for the digit-matrix family - exact-prompt n-gram and
  rule-signature matchers with a planted-canary selftest (planted recall 2/2,
  negative control 0/2) and a per-item hit report over any corpus slice.
  The #8 pilot's canary-recovery gate runs on it: 0/10 recovered against the
  only locally-available slice (the repo's own public text, 222 KB). The
  real-corpus sweep over Dolma/Pile remains the named blocker on #3.


### 2026-11-24 (backfill: the 2026-11-20 cascade part 2, issue #192 - seven merged PRs with no entry)
- `scripts/check_serving_ids.py` gained the home-path rule and the commit-range
  (`--commits`) and PR-text (`--text`) scan modes (PR #163, squash `1545d59`): the
  guard now scans the push-range commit messages and the PR title plus body, the
  two additional sources a squash landing message composes from.
- New CI job plus `scripts/check_pr_reviewer_verdict.py` (PR #171, squash
  `05bbc52`): a `[pr-reviewer]` verdict at the exact head SHA is required before
  merge; the merge gate is the fourth source of the house merge contract.
- New CI job plus `scripts/check_workflow_syntax.py` (PR #172, squash `6a6f7d5`):
  an unparsable `.github/workflows` YAML fails the required check, fail-loud on
  workflow drift.
- New CI job plus `scripts/check_no_agent_artifacts.py` and `.gitignore` rules
  (PR #173, squash `f039756`): agent helper artifacts (`*.log`, merge scripts)
  are refused in tracked files and the check runs as a CI job, not only as a hook
  step.
- `docs/counterarguments.md` gained the related-work rows and the Chollet and
  Kambhampati counterarguments; `docs/next-investigations.md` the matching
  consequences (PR #174, squash `be520c6`).
- `docs/version-lock-manifest.md` Section 4c: OLMo 2 / Pythia model-card
  metadata pinned via the HF Hub API (PR #188, squash `c85fdfe`).
- `GATES-M1.md`: the owner ruling that accepts G5-G7 as goal-met at the #11
  close (PR #190, squash `92b38f0`) - the later, stronger decision behind the
  parked #189 note.


### 2026-11-24 (#8 pilot arm: first confirmatory-track dispatch on digit matrices L3, issue #8)
- `runs/p8-pilot-2026-11-24-olmo32b-pythia28b/`: the #8 go/no-go pilot arm, first
  confirmatory-track dispatch (12 prompts: 3 digit-matrix level-3 items x arms A/B x
  pythia-2.8b-deduped and OLMo-2-0325-32B-Q4_K_M). Pythia arm A 1/3, arm B (CoT
  approximation, deviation registered in the manifest) 0/3 in-range. The OLMo slot is
  serving up (liveness, exact-id, generation all pass) but generates degenerate text on
  trivial probes - the confirmatory pin is not usable until the iGPU serving is fixed;
  the OLMo half: the original dispatches ran under host contention (co-resident pythia + an oom-kill) and are a serving-contention failure record, superseded by the sidecar olmo-rerun.jsonl after a clean restart (arm A 1/3, arm B 0/3).

### 2026-11-24 (panel re-freeze: issue #126, owner go executed in W48)
- `research/nightly-2026-11-24-refreeze/`: the round-49 battery re-fired against a live
  flash-class build (36 dispatches + 1 health, `max_tokens` 2048, the round-49 instrument
  byte-identical). The #126 "2048 wall collapsed to zero / cap-bound premise void" finding
  (round 49: 0/11 truncated) is re-verified and FALSE on the current build: mode A truncates
  8/11, C 7/11, D 8/11. The wall is a property of the serving build (#126's own root cause)
  and is back. The cap-bound panel is not empty and re-derives to the 5 dispatches that
  actually hit 2048 on the serving build: S4-X (k = 8), S5-F and S5-X (k = 12), S6-F and
  S6-X (k = 16). The panel re-anchors to these under the 2048 cap with a current-build
  baseline; the archived 11-item panel is retired, not amended. `docs/next-investigations.md`
  panel-rule consequence line updated; `explore/LEDGER.md` carries the re-freeze row.


### 2026-11-24 (merge-lane and gate-authority contracts from the PR #217-#222 sweep, issues #193, #205, #206)
- Root AGENTS.md: the merge bullet records the strict up-to-date policy on the
  required checks, the head-pinned verdict requirement (`[pr-reviewer] verdict
  at head <sha>: MERGED`, issue #193), and the head-pinned merge-API landing
  with explicit commit_title/commit_message: a squash landing message composes
  from the subject and body of every squashed commit, the third source the
  serving-id guard scans (issue #206; the exception `76b2807` stands
  forward-only). The local-parity bullet names `origin/main` as the gate
  authority for checker copies.
- `research/AGENTS.md`: identity contract - dispatch lanes name model cells
  with the registry's exact key; a scorer records a label mismatch instead of
  silently down-classifying, and cause text cites the cause recorded on the
  pin record (issue #73, frozen rule addendum 1).

### 2026-11-24 (frozen judge addendum 1: exploratory reports name the recorded cause, issue #207 review F3 on PR #217)
- `evaluation/frozen/rule.json` gains numbered addendum 1 (per `amendment_path`):
  `novelty.not_evaluable_case` lists every cause of a missing corpus backend
  (corpus not public, checkpoint label outside the confirmatory pin set, no
  configured slice). `score.py` cites the cause recorded on the pin record when a
  label is outside the pin set instead of the corpus-not-public boilerplate. The
  R82 record on PR #217 exposed the gap: a registered public-corpus pin was
  short-circuited by a dispatch-label mismatch and the report misattributed the
  cause. No threshold, arithmetic, cell-gate or eligibility change; forward-only,
  already-scored runs keep their reports. Recorded re-freeze: rule.json
  `325f8897...` to `35ad25b7...`, score.py `c5473e06...` to `ca7efe1c...`.
  Merging this instrument change is the owner's act (`owner-go` label,
  `check_frozen_owner_go.py`); agents prepare only.
### 2026-11-24 (serving-id guard: named device host plus port becomes a leak class, issue #207)
- `scripts/check_serving_ids.py`: the `NAMEDHOST` pattern catches a
  letter-initial, lowercase, hyphenated hostname followed by a port (space
  before the colon allowed), the class HOSTPORT alone missed and that carried
  a named host into the public record on PR #217. Clean fixtures pin
  digit-initial tokens (times, date-times), public domains and `localhost`
  out of the class; the selftest plants both leak and clean shapes.
### 2026-11-24 (nightly round 85: the instruction arms at the wall - the verdict moves with the wall, not with the instruction, issue #65)
- `research/nightly-2026-11-24-0401/`: `wall_trace_probe_r85.py` (stdlib, `--selftest`,
  `--freeze-gate`, `--measure`, `--dispatch`, `--summarize`, `--check-readme`),
  frozen `gate.json` (blob `d7d0ce0c31d36546afd102054372d8ac71d46ccd12958b541ec5a4a0af89cf52`),
  `measure.json`, `raw.jsonl` (22 records), `summary.json`, `README.md`,
  `literature-scan.md`.
- Wall census on a flash-class local build (build pin `c62b81e96826354e`): delivered
  correctly at k = 32, wrongly at k = 48, mixed at k = 64. The panel runs the four
  instruction arms (baseline, ban, negated ban, permission) on 5 load-capped items at
  k = 64, 22 prompts under the 40-prompt cap, 2,048-token budget, temperature 0.0.
- At the wall the ban does not rescue: one eligible item, below the pre-registered
  minimum of 3 (inconclusive_budget, not a competence claim, issue #145). The ban arm
  flips one solvable item (L64_i322) from the correct verdict to the wrong one at the
  same 1,556-band stop; the permission arm lengthens (median 2,024 vs 1,556 tokens,
  one censored record) and is the only arm outside the build's self-stop band.
- C4 reading at this build's wall: the verdict is decided by the computation at
  depth; the trace and the instruction are epiphenomena on top of it (exploratory,
  Executed, one build, no confirmatory cell, issue #196).
- Weekly compute cap (issue #195): the true 2026-W48 nightly-lane ledger is 56 of 80
  including this round's 22 and round 84's open PR #219 (34). The cap audit's static
  open-PR registry does not yet carry #219, so its recorded W48 total is 22; the
  registry gap is noted in the round README and owed to the next maintenance round.

### 2026-11-24 (nightly round 84: the process-suppression probe - a ban throttles the reasoning trace, it does not switch it off, issue #65)
- `research/nightly-2026-11-24-0226/`: `suppression_trace_probe_r84.py` (stdlib, `--selftest`
  with negative controls, `--freeze-gate`/`--measure`/`--dispatch`/`--summarize`/`--check-readme`)
  and its record (`gate.json`, `measure.json`, `raw.jsonl` 32 records, `summary.json`,
  `literature-scan.md`). Eight `ladders` items on the frozen grid at levels 4 and 8 (fresh seed base
  20261124) under four instruction arms that differ only in what they say about reasoning, task
  surface byte-identical: the frozen judge template, an imperative ban, the same ban in negated form,
  and a permission to reason after the answer. 32 prompts at `max_tokens` 1024, `temperature` 0.0.
  Findings: the trace is present on 32 of 32 records in every arm, so **the ban does not switch the
  trace off** and the negated ban does not backfire either; the instruction is a **throttle on trace
  length** (median completion tokens 336.5 ban / 406.0 negated / 439.0 baseline / 846.5 permission,
  paired ban/baseline median-of-ratios 0.894); censoring tracks the instruction-driven length (2
  truncations baseline, 2 permission, 0 and 0 under the two bans), including one level-4 item that
  the ban arm delivers in 156 tokens and the permission arm truncates; and **no verdict moves**
  (28 delivered, 28 correct, 6 of 6 comparable items invariant). Against #108 the ban is a
  delivery-surface lever, not a budget lever: its completion ratio sits far above the 0.50 re-claim
  ceiling. Exploratory `Executed`, n = 4 per level per arm, one build; the discriminating run is at
  or past the measured wall. Census consequence reported on #105: on one build the trace channel is
  decided by the API surface (chat serves `reasoning_content`, completions inlines the trace with no
  reasoning field), so the #105 merge rule reads the same build as trace-exposed and as zero-trace;
  instruction-arm dependence reported on #126 and the recurring `core.bare` checkout fault on #205.
  No archive entry, no verdict change.

### 2026-11-23 (conflict-marker guard: the diff3 seven-pipe base-marker line is now rejected, issue #213)
- `scripts/check_conflict_markers.py`: the marker regex gains the seven-pipe
  line class (`|{7,}` at start of line), the diff3-style base marker
  (`||||||| parent of <sha>`) that PR #204's head 6991d94 left in
  CHANGELOG.md and the guard passed. The selftest fixture for the diff3
  shape fails on the previous regex (negative control).

### 2026-11-22 (README status alignment through round 81 and the spent 2026-W47 cap, refs #83, #192, #195)
- The weekly doc collection measured its README Status block against the `main` tip at
  collection start and landed behind eight later merges, so the intro page understated the
  record on arrival: it named round 77 as the high-water mark and rounds 78 and 79 for the
  exploratory loop, while `main` already held the 2026-11-21 04:40 firing landed as the round
  79 record (`research/nightly-2026-11-21-0440`, PR #204), the r80 and r81 rows of
  `explore/LEDGER.md`, and the 2026-W47 cap audit. README Status now names rounds to 81, the
  cap closed over budget on both lanes in 2026-W47 (157 of 80 nightly and 545 of 400
  exploratory dispatches), the round-81 zero-prompt kill report and the next dispatch window
  2026-W48. No archive entry, no verdict change. Entry added here to honour the standing
  CHANGELOG rule for merged substance (issue #192).

### 2026-11-22 (nightly round 81: the weekly compute cap is spent in 2026-W47, zero-prompt kill report, issue #195)
- `research/nightly-2026-11-22-0409/`: the weekly compute-cap audit instrument
  (`cap_audit.py`, stdlib, `--selftest` with 17 arithmetic and negative-control
  checks, `--audit`) and its 2026-W47 record (`cap_audit.json`): the nightly lane
  dispatched 157 of 80 prompts (117 in tree, 40 in open PR #204, plus PR #201's
  0-of-40 record) and the exploratory lane 545 of 400 (57 in tree, 8 in open PR
  #203, 480 in open PR #210), so the kill rule stops both lanes for the rest of
  2026-W47 and this round dispatched zero prompts. Registers the round 81
  single-round 480-prompt dispatch against the 40-prompt round cap for owner
  adjudication (issues #195/#194: the judge's 40-items-per-arm exploratory
  minimum and the 40-prompt round cap do not compose), and the 2026-11-22 02:00
  zero-dispatch firing (a stale pool model column, runner-side; issue #211).
  Next dispatch window: 2026-W48.

- Selftests at the draft head: verify 473 of 473, novelty 33 of 33, baselines 129 of 129,
  score 119 of 119, integrity gate 13 of 13, owner-go gate 10 of 10.
### 2026-11-21 (frozen judge: the instrument that decides the claim, issue #194)
- `evaluation/frozen/`: the decision instrument, drafted for the owner to merge. `rule.json`
  (`frozen-judge-rule-v1`) holds every threshold in machine-readable form (alpha 0.05, min gap 0.10,
  min n 300 confirmatory / 40 exploratory, mastery 0.80 for trained depth, calibration n 40 at seed
  base 20260101, novel-band offsets 1-4, 13-gram novelty with a per-cell clean-rate floor of 0.95,
  a 0.25 cap on the share of a cell's prompts that may carry the gold, delivery census states,
  pooled Holm-Bonferroni, and the POSITIVE / NEGATIVE / OPEN gates with their numbers).
  `pins.json` (`frozen-judge-pins-v1`) names the only confirmatory models: OLMo 2 7B/13B/32B and
  Pythia 1B/2.8B/6.9B/12B base pins with hub revisions, `instruct`/`rl`/`reasoning_prompt` false,
  each with its pinned smaller same-family partner; everything else, including the locally served
  Qwen-class builds, is `exploratory_only_model_class`.
- `verify.py` (per-family verifier, independent re-solver, frozen prompt builder, trap gold-leak
  guard, `--generate`), `novelty.py` (`local_scan` Aho-Corasick plus inert `infinigram` /
  `olmotrace` adapters), `baselines.py` (B1 corpus nearest-neighbour on the identical surface, B2
  recombination off the audited public gold pool at `RECOMB_SEED_BASE` 20260202, B3 the pinned
  smaller checkpoint), `score.py` (Wilson, exact two-sided McNemar, pooled Holm; `--score` writes a
  checkpoint report, `--claim` is the only place a verdict exists and it recomputes every gate).
- Unmeasurable is not evidence: a NEGATIVE branch fires only over cells it can measure, and an
  unconfigured corpus backend or a missing partner arm is reported as a blocker
  (`verdicts.NEGATIVE.measurability_rule`, `verdicts.unmeasurable_rule`).
- `MANIFEST.json` records the sha256 of every instrument file; `scripts/check_frozen_integrity.py`
  recomputes it and fails on a changed file, a missing file, an unregistered file, a malformed
  digest or a non-canonical manifest; `--freeze` refuses a silent refresh and needs `--confirm`
  with a printed hash diff. `scripts/check_frozen_owner_go.py` is the owner-go gate: a PR that
  changes `evaluation/frozen/` must carry the `owner-go` label (label created; the CI job that
  enforces it is an owner wiring act, the job and script are carried in the draft PR body).
- Pre-freeze review fixes (owner instruction 2026-11-21): an unmeasured novelty verdict now
  carries the same key set as a measured one (`basis` + `ngram_words` on the no-backend path,
  the `KeyError` the exploratory scoring path hit in round 81); a calibration arm that
  delivered no answer at any level is a delivery failure, not a d_hat = 0 competence floor
  (`trained_depth.no_delivery_case` in rule.json, `depth_measured` in the frozen pre-Holm
  checks; a fully censored run reads OPEN with the blocker named, never NEGATIVE).
  Re-frozen manifest (recorded act, `--confirm`): rule `325f8897...`, pins unchanged
  `74b1719c...`, score `c5473e06...`, novelty `d8f7c830...`.
- Selftests at the draft head: verify 473 of 473, novelty 33 of 33, baselines 129 of 129,
  score 119 of 119, integrity gate 13 of 13, owner-go gate 10 of 10.
### 2026-11-21 (exploratory loop: explore/ layout and the weekly compute cap, issue #195)
- `explore/AGENTS.md` and `explore/LEDGER.md`: the open loop. One round directory per
  hypothesis, non-reasoning prompts only, pinned model + seed + sampler + build recorded per
  round, scored by the frozen judge (`evaluation/frozen/`, issue #194), one ledger row per
  round. The kill rule is 10 consecutive no-gain rounds or the weekly compute cap.
- `research/AGENTS.md`: the weekly compute cap is now explicit - 80 prompts a week for the
  nightly lane, 400 prompts a week for `explore/`, self-hosted endpoints only, no metered
  keys. A confirmatory or PROMOTE run is owner-scoped and not part of the cap.
- `explore/2026-11-21-r78-cross-ask/` and `explore/2026-11-21-r79-cross-ask/`: rounds 78
  and 79 moved from `research/nightly-2026-11-21-0200` and `-0400` by owner objective
  2026-11-21 (they fire in the exploratory lane, not the nightly lane). The instrument hash
  in `docs/version-lock-manifest.md` Section 4a is unchanged (same file, new path).
- Root AGENTS.md Child DOX Index: `explore/` row added, `research/` row now names the
  weekly cap.
### 2026-11-21 (nightly round: the first `d_hat` calibration attempt on a pool endpoint, refs #65)
- `research/nightly-2026-11-21-0440/`: the nightly firing of 2026-11-21 04:40 runs the frozen
  judge's trained-depth calibration (`rule.json` `trained_depth`: `calibration_n` 40,
  `calibration_seed_base` 20260101, mastery 0.80) on the `ladders` family against one
  self-hosted flash-class endpoint - the first calibration record attempted for any build the
  nightly pool actually serves (issue #196: it serves none of the pinned checkpoints). Scored
  by the pinned frozen judge (`verify.py` at `634d7fa`, sha256-pinned by the runner; the judge
  is not on `main` yet, so the round points `FROZEN_JUDGE_DIR` at a checkout of it instead of
  copying it into the repository). Stdlib runner: 26-check `--selftest` (independent-solver
  negative control, planted censoring and refusal records, Wilson arithmetic), a pre-dispatch
  #67 leak-gate run on exactly the calibration pool, and `--rescore` that never re-dispatches.
- Why the loop needed it: every "beyond depth" sentence the loop has written is defined
  relative to a measured `d_hat`, and no such measurement exists for a pool build. The result
  is that the frozen calibration cannot be read on a deployment that emits a native reasoning
  channel until its sampler budget is frozen per family - see the round README and the #65
  comment.

### 2026-11-21 (round 78 dead-firing record, refs #65, #73, #200)

- `research/nightly-2026-11-21-0230/README.md`: the round-78 firing record for a firing that
  dispatched nothing. The 2026-11-21 02:00 slot 1/6 firing (a flash-class endpoint) exported
  `NIGHTLY_BASE_URL` with `NIGHTLY_MODEL_ID`, `NIGHTLY_MODEL_LABEL` and `NIGHTLY_PROVIDER_MODEL`
  all empty, and its endpoint did not answer `/v1/models` at all. The staged round-78
  instrument therefore aborted its dispatch pass at the frozen build pin (exit 3, gate output
  quoted in the README, 0 of 40 prompts used): the pin is sha256 of the model id, so an empty
  id hashes to `e3b0c44298fc1c14` and the guard prints "the serving build moved after the
  freeze" for a firing that never had a build identity. No research result; the flash
  token-matched cross-ask cell (round 77 Next item 1, issue #152) is still owed.
- Two root causes filed: comment on #73 (a slot that exports no identity must be fatal at
  runner level, before the agent window burns, and an empty identity deserves its own
  pre-flight class instead of reading as a gate breach) and issue #200 (both staged gates for
  the 2026-11-21 firings pin `26df9af5972ff312` and carry the predecessor's `firing` and
  `slot`, so a build frozen a day ahead of a rotating pool refuses by construction on five of
  six slots; freeze decision rows in advance and fill the build pin in-firing).

### 2026-11-20 (record erratum: the round-70 verdict as cited by rounds 72 and 73, refs #169, #151, #178)
- Forward-only erratum (issue #120) over the merged round records `research/nightly-2026-11-17-0401/`
  (round 72) and `research/nightly-2026-11-18-0423/` (round 73): both describe round 70 as a firing
  whose registered `X2` fired on every recovery and whose verdict shipped
  `readout_gated_downgraded_to_tail_copy`. Accurate as dispatched (2026-11-17 and 2026-11-18),
  superseded by issue #151 and PR #178: round 70 on `main` reads `X2` = `selection_beyond_tail`
  (0 of 5 arm-A recoveries equal the draft's last vocabulary name) and verdict `readout_gated`,
  undowngraded. Each round gets an Erratum section plus an inline marker at the affected rows; the
  superseded sentences stay in place, and no `gate.json`, `raw.jsonl` or `summary.json` of any
  round is touched. The corrected reading sharpens rather than removes the reason the cross-ask
  arm was owed: a terminal ask cannot discriminate a tail copy at any accuracy, which is a property
  of the ask, not of round 70's measurement.
- Checked and clean, no erratum owed: `research/nightly-2026-11-19-0401/` (round 75) and
  `research/nightly-2026-11-20-0400/` (round 77) cite round 70 only as the origin of the owed arm
  C and as the build whose deep cells censored at the cap; neither states the round-70 downgrade
  verdict (grep over both READMEs for the round-70 references: three lines, none verdict-bearing).
- `CHANGELOG.md`: erratum annotation appended to the stale round-70 entry under "2026-11-16
  (second entry)"; the corrected entry under "2026-11-16" is the live one.
- Reproducibility proof: `readout_recovery_r70.py --selftest` 96/96 and `--rescore` at `main`
  regenerate `summary.json` byte-identically (sha256 `362e1ca521faa65168c2cddbfb3de2fc9f62b1e77511a56a0bb5c667a7e92573`
  before and after; `gate.json` `14a51bf4` and `raw.jsonl` `b30493b7` not rewritten); posted on
  #178.


### 2026-11-20 (TRAP-style corpus arm, issue #77)
- `generators/trap.py`: the #77 TRAP-style surface-perturbation arm (Addendum 1 item 3
  T7 triangulation). Multi-step arithmetic word problems at depth d = operation steps;
  each item carries a base surface and a surprising TRAP-perturbed surface with one
  shared gold answer (the arithmetic structure is invariant), so the base-vs-trap
  accuracy gap at matched depth discriminates surface-pattern reliance from actual
  computation. Gold is computed arithmetically at generation time (solvability by
  construction). The selftest plants a #77 leaky hop_chain item and asserts the
  family rejects it (Addendum 1 item 3: the leaky hop_chain items stay OUT; the TRAP
  arm is the distinct T7 arm). Selftest green, generation deterministic.

### 2026-11-20 (round-79 cross-ask instrument: #139/#94/#145 trigger fixes, refs #65)
- `research/nightly-2026-11-21-0400/cross_ask_r79.py`: the next cross-ask-family
  instrument lands three trigger fixes in one gate.json, each with a planted-slip
  selftest fixture:
  - #145 censored_not_a_miss: censored arm cells (finish_reason length, no delivery
    inside the budget) are excluded from the contrast denominator and reported as
    censored_at_cap, not counted as misses; the competence verdict no longer inherits
    the output budget.
  - #139 control_own_budget: the NONE-gold control (over_end) carries its own
    CONTROL_MAX_TOKENS = 512 budget, not the deep cells' max_tokens; a control
    exhausted at its own budget ships not_delivered, not a censored-miss.
  - #94 fallback_provenance: the reasoning-fallback token's first-occurrence position
    in the trace is recorded and classified own-channel vs donor-block; a token
    sourced from the restored donor block is not the model's own reasoning provenance.
- Selftest 158/158 green (151 base + 7 new planted-slip fixtures).

### 2026-11-20 (M1 pre-registration prep, issue #11)
- `docs/version-lock-manifest.md`: re-captured the analysis-plan hash after Addendum 1
  (now 54a6d0f2...); pinned the round-78 instrument SHA-256 (Section 4a) and the
  Addendum 1 literature pins (Section 4b, four arXiv IDs verified live via the arXiv
  export API 2026-11-20). `GATES-M1.md`: the unlazy gate ledger for the M1 steps; the
  OSF/AsPredicted submission remains owner-gated (G5-G7 pending owner).

### 2026-11-20 (TRAP-style corpus arm, issue #77)
- `generators/trap.py`: the #77 TRAP-style surface-perturbation arm (Addendum 1 item 3
  T7 triangulation). Multi-step arithmetic word problems at depth d = operation steps;
  each item carries a base surface and a surprising TRAP-perturbed surface with one
  shared gold answer (the arithmetic structure is invariant), so the base-vs-trap
  accuracy gap at matched depth discriminates surface-pattern reliance from actual
  computation. Gold is computed arithmetically at generation time (solvability by
  construction). The selftest plants a #77 leaky hop_chain item and asserts the
  family rejects it (Addendum 1 item 3: the leaky hop_chain items stay OUT; the TRAP
  arm is distinct). Selftest green, generation deterministic.

### 2026-11-20 (round-78 instrument: aligned tail_copy_downgrade trigger, refs #166)
- Round-78 cross-ask instrument `research/nightly-2026-11-21-0200/cross_ask_r78.py`
  lands the #166 fix: the `tail_copy_downgrade` trigger is registered at
  `n_X >= 2 AND every delivered arm-X record emitted the draft's last vocabulary
  name` (aligned to the code, which downgrades only in the `cross_ask_gated` case),
  and the `n_X == 0` case is documented as `no_recovery` by definition. The
  instrument's gate.json registers the same aligned string. Selftest 151/151 green.

### 2026-11-20 (local git hooks: betterleaks + quality gates)
- Added `hooks/` (pre-commit, pre-push, install.sh) wired via `core.hooksPath=hooks`:
  pre-commit runs a betterleaks secret scan on staged files then the house quality
  checks (conflict markers, workflow syntax, agent artifacts, archive, links,
  serving-id, em/en dash scan); pre-push runs the full-history betterleaks scan
  plus the full quality suite with selftests. Install with `bash hooks/install.sh`.
  CI still uses the pinned gitleaks v8.30.1 full-history scan; the hooks are the
  local early gate so a commit or push is blocked before it reaches CI.

### 2026-11-20 (analysis-plan amendment)
- Adopted the literature-driven analysis-plan amendment from issue #177 (refs #169, #174):
  `docs/analysis-plan.md` carries Addendum 1 - confirmatory scope narrowed to OLMo/Pythia
  base (Qwen-class exploratory, per Spurious Rewards arXiv:2506.10947), a pre-registered
  pass@k arm scoring chain and answer correctness separately (Yue et al. arXiv:2504.13837),
  and the #77 leaky hop_chain items excluded from all arms with GSM-Symbolic T7 triangulation
  kept distinct. Decision-table order, T1 margin, retention threshold, patching specification,
  and asymmetry rule are unchanged.

### 2026-11-20
- Records sync for the 2026-09-14 two-track human-baseline decision (issue #147; refs #7, #12, #13):
  `docs/agent-execution.md` section 10 item 1 now records the decision instead of presenting the
  option set as open, and the issue bodies of #12 (M5: repository-based public record, no venue
  submission assumed, per the 2026-09-11 re-scope) and #13 (M4 collection conditional on a partner
  institution materializing; published baselines are the anchor meanwhile) carry dated scope
  updates with the original text preserved as superseded. No research change; the decision itself
  and `docs/irb-protocol.md` are unchanged.

### 2026-11-20 (second entry)

#### Added

- Nightly research round 77 (issue #65; serves #152, #71, #94, #105, #100, #145, #139,
  #126; refs #73, #141, #137): `research/nightly-2026-11-20-0400/` pays the P1 debt
  round 75 registered - match the arms on the endpoint's measured `prompt_tokens` with
  a tokenization-aware filler/donor budget - on the 27B build that produced round 75's
  downgraded context-length claim (fifth public firing on its serving id string), on the
  three M4 pins whose turn-1 prompts are byte-identical to the round-63/69/70/72/73/75
  dispatches. Instrument `cross_ask_tk_r77.py` (stdlib, `--selftest` 151 checks: the
  per-donor-pair gold-leak assertion, planted-outcome tests of the F tuner - in-band
  keep, the rescale step, the non-positive-increment fallback, the missing-measurement
  keep, the rescale floor - and probe records kept out of every scored row and census),
  gate `round77-gate-v1` (blob `c42a9f657da9bf52`) frozen before dispatch; arm C carries
  the donor draft whole (prompt-token parity by construction, no whitespace cut), arm F
  is tuned by at most two registered cap-1 probes that read the endpoint's own measured
  `prompt_tokens` into the P1 band of arm X, per-cell dispatch order X, C, B, F. 31
  prompts of the 40 cap, 0 transport errors, dispatch wall 343.1 s. Result:
  **`P1_prompt_tokens_parity` holds on all four armed cells** (measured X/C/F spreads of
  11, 10, 10 and 13 tokens against the 400 band; the round-75 whitespace match spread
  1,107 to 1,281), so the context-length claim ships without the
  `context_length_unmatched` downgrade; under that licensed reading
  **`C2_foreign_draft` ships `own_content_selects`** - the item's own draft recovers the
  interior step-40 name in 3 of 3 (269, 333 and 782 tokens) against the whole foreign
  draft in 1 of 3 (1,622 tokens) and the tuned filler in 0 of 3, with the margin thinned
  from round 75's 3-0 and the removal arm at 2 of 3 (1,898 and 1,966 tokens); the one
  foreign recovery is a recomputation, not a readout of the donor's content (the
  per-donor-pair gold-leak precondition holds: the asked gold is absent from the donor
  item's vocabulary and the delivered foreign block's census is gold-free), so the
  readout claim narrows to a route claim - the own prior output is the fast route, the
  foreign draft and the removal arm share the slow, near-cap recompute route; `R2`
  ships `cross_ask_gated` on the token-matched filler (3 of 3 against 0 of 3); the wall
  is cap-bound, `L3_cap_bound` fitting 13 of 21 scored records at a reserve of 0, a
  fifth public firing on that side of the round-59/69 split; the NONE control
  re-presents a sixth time, truncating (its arm X declares `NONE` at 1,571 tokens this
  firing), and no arm manufactures a name (0 false names in 16 arm dispatches);
  `H1_answer_stability` empty again (`n_held = 0`, the band-build side stays owed).
  Evidence label **Executed** (one endpoint, one build, one firing, single-digit n,
  exploratory; the four arms of one turn-1 record are a matched paired design, not
  replicates); trace exposure `reasoning` on 29 of 29 dispatched records (issue #105),
  no verdict taken from a trace (issue #94).

### 2026-11-08

#### Added

- Nightly research round 54 (issue #65; serves #71, #100, #105; refs #94, #126, #73):
  `research/nightly-2026-11-08-0221/` re-dispatches round 53's cap-ladder design byte-identically
  on a 27B-class local endpoint (the two round-51 gold-no items, the gold-yes natural-stop
  control, one duplicate re-dispatch as the issue #100 control, the enumerate pair and the
  non-ladder listing control at two caps): 15 of the 40-call cap (the 14 scored experiment
  records plus one census health probe; the wall and token totals are over the scored records),
  `max_tokens` 2048,
  `temperature 0.0`, 237.36 s dispatch wall, 11,283 prompt and 20,044 completion tokens, no call
  dropped. Gate `435e1939` (schema `round54-gate-v1`) frozen and pinned before dispatch; 152
  selftest checks with planted controls. Result (tier `absolute_pin`, flag
  `same_class_pair_exposed`): every ladder rung below the 1,556 pin is cap-bound (1,536, 1,024
  and 512 stop at the cap with `finish_reason` `length`, no marker, no answer; C2 6 of 6), so the
  flash class's 492-token reserve region (round 53) does not travel to the 27B class (stop-offset
  shape flag `no_reserve_cap_bound`, the round-52 27B-class shape); the self-termination marker is
  absent from all 14 records; the 27B-class answer state reproduces round 52's archived k = 48
  state on all three items (X1 3 of 3, answer-level by the exposure rule), forming with round 52
  a same-class pair with the reasoning channel open on both sides (the class already carries one
  such pair on main, rounds 46 and 48); the gold-yes natural stop
  is 838 (round 52: 840, flash class: 1,310); the issue #100 duplicate control fails (the twin
  was censored at 2,048, the duplicate stopped at 1,798 and declared the correct gold label).

#### Added

- `docs/pre-submission-checklist.md` (issue #11 prep, refs #83): one-page owner-facing
  ready-to-submit state: what is registrable now, what a freeze cannot cover before M2 locks its
  prompt/manifest values, the five open owner decisions, and the freeze-moment step order.
  Nothing is submitted; OSF/AsPredicted stays owner-gated.

#### Fixed

- Version-lock manifest and `docs/preregistration.md` record the 2026-11-20 pre-submission
  re-capture (issue #11 prep): both frozen-document hashes and all eleven Hub revisions are
  unchanged from the 2026-09-14 capture (public API, access date 2026-11-20); the final
  immediately-before-submission re-capture remains owed by the freeze semantics.


### 2026-11-20 (third entry)

#### Changed

- Trailer rule and `GATES.md` read against the public-only rule (issue #149, owner ruling
  2026-11-19): the `Model:` commit trailer is now the public model name only - no provider or
  model-id parenthetical and no quantization-tagged deployment label, because squash merges replay
  trailer text onto `main` and the serving-id guard treats those label shapes as leaks in tracked
  files; the five absolute maintainer-home paths in `GATES.md` (one `CHECK` command path and four
  `EVIDENCE` `cwd=` fields) are redacted to `<unlazy-skill>` and `<repo-checkout>` placeholders.
  No CI job changed - the guard-extension alternative stays optional; merged trailers on `main` are
  not rewritten (linear history), the rule is forward-only.


### 2026-11-19

#### Fixed

- Errata for the merged round-51 record (issue #135; refs #129, #126, #120): two prose figures in
  `research/nightly-2026-11-06-0433/README.md` corrected against that round's own archived bytes, with
  an Errata section added and the sentences marked in place. (1) The level-49 name budget named
  `C = 50` for 2,550 names; the gate draws `C` uniform in `2..level+2`, so the largest draw at level 49
  is `C = 51` and 51 x 50 = 2,550, while `C = 50` is 2,500 - the number `gate.json` records as
  `max_names` and the README quotes for the largest item that did generate. (2) The gold-no trace
  range in Finding 3 read 4201..4940; the eight records' `trace_chars` are 3902, 4119, 4335, 4500,
  4525, 4530, 4538 and 4614, so the range is 3902..4614 - 4201 is the `k = 48` arm mean and 4940
  appears nowhere in the directory. No re-dispatch, no gate change, no scored row moved;
  `raw.jsonl`, `summary.json` and `gate.json` are byte-identical. Both statements had been named as
  blocking on PR #130 on 2026-11-07 and reached `main` unchanged on 2026-11-08.


### 2026-11-19 (second entry)

#### Added

- Nightly research round 75 (issue #65; serves #152, #71, #94, #105, #100, #145, #139,
  #126; refs #73, #141, #137): `research/nightly-2026-11-19-0401/` runs the round-70
  owed arm C - a same-length draft from a DIFFERENT item, frozen before dispatch - on
  the 27B build that produced round 72's interior-ask result, on the three M4 pins
  whose turn-1 prompts are byte-identical to the round-63/69/70/72/73 dispatches.
  Instrument `cross_ask_c_r75.py` (stdlib, `--selftest` 140 checks: per-donor-pair
  gold-leak assertion - the item vocabularies are NOT pairwise disjoint, so the
  asserted property is the narrower one that the asked interior gold is absent from
  the donor's vocabulary; the arms dispatch from the full turn-1 prompt, the fix the
  2026-11-18 pr-review record owed this instrument family; the C2/R2/X2/P1 decision
  rules on planted outcomes), gate `round75-gate-v1` (blob `94b56078aea92c82`) frozen
  before dispatch, 23 prompts of the 40 cap, 0 transport errors, dispatch wall
  470.2 s. Result: **`C2_foreign_draft` ships `own_content_selects`** - the item's
  own draft recovers the interior step-40 name in 3 of 3 (267 to 692 tokens, all
  stopping well short of the cap) against a different item's draft cut to the same
  whitespace-token budget in 0 of 3 and a budget-matched filler in 0 of 3 (all three
  X-vs-C discordant pairs X-only, exact two-sided binomial 3-0 = 0.25, arithmetic
  not significance), so the recovery is specific to the model's own prior output for
  that item and the name-scaffold hypothesis is not supported on this build; `X2`
  is `selection_beyond_tail` on a second firing on this id string (emitted names
  `knudnd`, `clog`, `frixm` against terminal golds `spog`, `prish`, `brelt`); the
  removal arm is not a null arm, it recomputes the interior name once (`C64_j64_B`
  at 1,965 tokens, first public firing of the family in which arm B delivers); the
  wall is cap-bound, `L3_cap_bound` fitting 16 of 21 records, a fourth public
  firing on that side of the round-59/69 split; the NONE control re-presents on a
  fifth public firing, truncating under all four arms; no false name in any arm
  (0 of 4 control arms, 0 of 3 on each name cell); `H1_answer_stability` empty
  (n_held = 0, the band-build side stays owed); `P1_prompt_tokens_parity` fails on
  all four armed cells (notes-arm prompt-token spread 1,107 to 1,281 against the
  400 band: whitespace-token parity does not imply model-token parity, arm X adds
  a constant 2,057 measured prompt tokens over arm B on all three name cells), so
  the context-length claim ships downgraded to `context_length_unmatched`.
  Evidence label **Executed** (one endpoint, one build, one firing, single-digit n,
  exploratory); trace exposure `reasoning` on 21 of 21 records (issue #105), no
  verdict taken from a trace (issue #94).


### 2026-11-19 (second entry)

#### Added

- Stranded nightly round 56 landed (issue #150; serves #71, #129, #94, #100, #105; refs #65):
  `research/nightly-2026-11-09-0417/` is the 2026-11-09 04:17 firing that dispatched and scored but
  never got a branch or a #65 summary - the first `k = 64` load-floor name-space panel, 19 records,
  tier `name_space_ceiling_below_64`, flags `delivery_bound_loss` and `trace_provenance_refused`,
  deep band 0 of 4 with 0 false names, 2 of 2 duplicate name agreement, trace exposed on all 19
  records (`reasoning_content`). Landed as `Executed` and exploratory (4 cells per band), with a
  landing note recording that `summary.json` here is the deterministic `--rescore` derivative from
  the 2026-11-19 verification and that the shipped summary bytes were lost during that
  verification. Instrument `name_depth_probe_r56.py` byte-unchanged, `--selftest` 49 checks green
  at landing; `run.log` stays local.


### 2026-11-19 (second entry)

#### Added

- Stranded nightly round 58 landed (issue #150; serves #71, #126, #129, #94, #100, #105; refs #65,
  #149): `research/nightly-2026-11-10-0401/` is the 2026-11-10 04:01 re-fire of the round-54 build -
  the 27B-class step boundary sits at 40, not 32; the flash-class input-load and product laws are
  refuted on this build; the (64, 24) and (96, 32) censored pockets split the class builds; the
  trace-provenance row refuses itself for the third time in the name-arm family. 25 records, tier
  `step40_wall`, flags `control_censored_reported_not_gated` and `trace_provenance_refused`, C8
  census 25 of 25 on the `reasoning` channel. Landed `Executed` and exploratory with a landing note
  disclosing three things: the `summary.json` here is the deterministic `--rescore` derivative from
  the 2026-11-19 verification and the shipped bytes (same size, different sha256) were already
  non-reproducible at field level; a duplicated `## Limits` block with a stale pending marker is
  as-shipped from the session restart; and the instrument's sanitizer selftest fixture was retarget
  to a documentation-range address and a non-model path, because the serving-id guard scans tracked
  files and this tree had never met it. Fixture-only, 128 `--selftest` checks green, gate blob
  `ff1df364dc84a2be`; `run.log` stays local.


### 2026-11-19 (second entry)

#### Added

- Void firing 2026-11-10 02:23 preserved (issue #150; refs #65, #149):
  `research/nightly-2026-11-10-0223/` holds the one file that firing left, its probe instrument, plus
  a README stating that it is void - no gate, no records, and `--selftest` fails on the script's own
  registered-discriminator-set assertion, so the firing never reached its gate freeze. Preservation
  with a keep-or-delete decision attached, not a result. The sanitizer selftest fixture was retarget
  to a documentation-range address and a non-model path so the tracked-file guard passes; fixture
  only, and the failure above predates it.


### 2026-11-18

#### Added

- Nightly research round 73 (issue #65; serves #152, #71, #94, #100, #105, #126, #139, #145, #137):
  `research/nightly-2026-11-18-0423/` runs issue #152's confound-breaking cross-ask arm on the
  flash-next-class build where round 70 found the tail-copy confound (serving build pinned by model
  digest `4075b5949b2b0487`, open PR #151), the fourth cell of the {terminal,interior} x
  {flash,27B} square. Byte-identical port of round 72's instrument (open PR #153) except the gate
  schema, question, round identity and theory-row verification strings; `--selftest` 119 checks
  green before any prompt, three turn-1 prompt digests pinned to the round-63/69/70 values (row
  `M4`) so "same items, same prompts, different build" is machine-checked. Gate `round73-gate-v1`
  blob `91ba8535` frozen before dispatch (re-frozen to `94372064` to correct one unscored theory-row
  verification channel to OpenAlex; the only gate diff is the `theory_rows` key, scored rows and
  pins byte-identical). 19 of 40 prompts (2 pre-gate + 17 dispatched), 0 retries, 696.5 s wall.
  Result: `R2` arm X recovers the interior step 40 in **3 of 3** against arm F (budget-matched
  filler) **0 of 3** and arm B (removal) **0 of 3**, verdict `cross_ask_gated`; `X2` all three
  arm-X recoveries are not the draft's last name, verdict `selection_beyond_tail`, so the tail-copy
  confound round 70 could not escape on this build was a terminal-equals-tail coincidence and the
  flash build selects an interior position of its own draft on the same side as the 27B build
  (round 72, 2 of 2 beyond tail), confirming the transfer across class rather than localising it;
  `H1` is the first non-empty firing in the family (`A48_j48` answered its terminal at turn 1, and
  arm X kept the interior 1 of 1 while arms F and B each lost it, 0 of 1); `C1` false names 0/0/0;
  the past-the-tail control truncated instead of refusing (`V2` fail, issue #139 re-presents, this
  build truncating). `L3_cap_bound` fits 4 records, the round-59/69 self-stop band and the round-53
  reserve-of-492 fit none, and `A48_j48` (prompt digest `baabc346`) delivered at 2,006 tokens where
  round 70 ran the same prompt to the cap on this digest, so the wall is a (build, firing) property
  (issue #126). Evidence label **Executed**; trace `reasoning_content` on 17 of 17 (issue #105), no
  verdict from a trace (issue #94). The interior ask breaks the tail-copy confound but not
  retrieval-versus-recomputation: the round-70 owed arm C (a same-length draft from a different
  item, frozen before dispatch) stays owed.


### 2026-11-17

#### Added

- Nightly research round 72 (issue #65; serves #71, #94, #100, #105, #126, #129, #139,
  #145, #152, refs #73, #141): `research/nightly-2026-11-17-0401/` runs the issue #152
  cross-ask replay - restore the draft produced for the terminal and ask for an **interior**
  step, so the correct answer sits inside the restored text and a copy rule must fail - plus
  the issue #152 item-2 budget-matched filler control, on the three M4 items whose turn-1
  prompts are byte-identical to the round-63, round-69 and round-70 dispatches. 19 of 40
  prompts (5 turn-1 cells, the `C64_over` past-the-tail control and the `j = 8` anchor
  included, and 12 two-turn arms, 9 of 12 asking interior step 40 and 3
  (the past-the-tail control cell, which keeps its own `j = 72`) asking 72),
  0 transport retries, 290.1 s
  dispatch wall; instrument `cross_ask_r72.py` (stdlib, `--selftest` 119 checks: the interior
  ask asserted strictly inside the walk and the interior gold asserted distinct from the tail
  and the start, the X2 detector pinned to the treatment side, three turn-1 prompt digests
  asserted against the round-63/69/70 pins) with gate `round72-gate-v1` (blob
  `2b3139d790011ce3`) frozen before dispatch, the S1/W2/M4 row definitions
  registered as the data keys `delivery_states`, `wall_laws` and
  `matched_pair` (the row ids are named in the instrument, not in the
  frozen gate),
  closing issue #152 item 4. Result on the build pinned as `26df9af5972ff312` (a 27B-class
  local endpoint; first public firing on this build): **row R2 ships `cross_ask_gated` -
  arm X 2 of 3 against arm F 0 of 3 and arm B 0 of 3, both discordant pairs X-only**
  (exact two-sided binomial on 2-0 is 0.5, reported as arithmetic at n = 2), and the
  registered X2 downgrade does not fire: in 2 of 2 delivered arm-X records the emitted name
  is not the last vocabulary name of the restored draft, so the recovery is selection beyond
  the draft's tail; the 890, 941 and 767 filler-token arm buys no name in 0 of 3, so the
  recovery tracks the draft's content, not its budget. The wall on this build is cap-bound,
  a third firing on that side of the split (`L3_cap_bound` fits 7 of 17 records; the
  1,556 to 1,558 self-stop band and the 492 reserve fit nothing; the M4 cells that round 69
  stopped at 1,556 to 1,558 run to the cap here again), issue #139 re-presents on a fourth
  digest, truncation direction (0 of 1 past-the-tail control declares `NONE` at turn 1, the
  control's own arm F declares `NONE` at 2,032), zero false names in any arm, and the anchor
  prompt self-agrees at 266 tokens across two dispatches (issue #100). Whole-panel census:
  6 `censored_at_cap`, 6 `declared_none_on_name_gold`, 3 `delivered_correct`, 2
  `declared_none` (issue #145, third censored-panel instance).


### 2026-11-16

#### Added

- Nightly research round 70 (issue #65; serves #71, #94, #100, #105, #126, #129, #137, #139, #145,
  refs #73, #141, #150): `research/nightly-2026-11-16-0412/` asks whether a name the record contains
  and the answer field omits is **accessible for report**, with a paired context manipulation on the
  name-walk ladder: 6 deep cells (terminals at j = 48/50/64 plus mid-path j = 40/42/56 on three
  load-floor items), 2 past-the-tail `NONE` controls and the `j = 8` anchor, every non-anchor cell
  replayed as a two-turn conversation where arm A keeps the turn-1 non-report channel and arm B keeps
  only the turn-1 answer field, both scored against the generator's own solver so the trace is never
  a scorer (issue #94). 27 of 40 prompts, 0 transport errors, 845.0 s dispatch wall as recorded in
  `raw_meta.json` (the 25 dispatched records sum to 844.987 s; an earlier entry and README quoted
  416.2 s, a figure no subset of the 27 dispatches reproduces, corrected per issue #151); instrument
  `readout_recovery_r70.py` (stdlib, `--selftest` 96 checks, three prompt digests asserted against
  the round-63 pins so the build is the only variable) with gate `round70-gate-v1` (blob `41369020`)
  frozen before dispatch. Result on the build pinned as `4075b5949b2b0487`: **6 of 6 deep turn-1
  cells censor at 2,048 with reserve 0 and `gold_in_trace` true**, so `n_eligible = 0` and the panel
  is `inconclusive_budget` under issue #145; the wall on this build is cap-bound (`L3` fits 11
  records, the 1,556 to 1,558 self-stop band and the 492 reserve fit none), so the wall's mode is
  build-tied in the opposite direction from rounds 59 and 69 on the byte-identical M4 cells; and
  **arm A recovers the correct terminal in 5 of 6 against arm B 0 of 6**, 5 of 5 discordant pairs
  A-only (exact two-sided binomial 0.0625, exploratory), zero false names in any arm. The registered
  downgrade does **not** fire: re-measured from the unchanged `raw.jsonl` against the notes the arms
  receive (the gate's registered test), 0 of 5 arm-A recoveries equals the restored draft's last
  vocabulary name and the draft's tail misses the asked node in 6 of 6 cells, so X2 reads
  `selection_beyond_tail` and the verdict ships as `readout_gated`, undowngraded. Corrected
  2026-11-19 after the PR review (issue #151): the shipped column had compared each arm's answer to
  the tail of its *own* response channel, not the draft it receives, and the entry and README had
  reported the downgrade as firing on that mis-measurement; `summary.json` was regenerated by
  `--rescore` from the frozen gate and the unchanged `raw.jsonl` (both byte-identical), moving exactly
  the X2 column, the X2 verdict and the R1 verdict. Both arms shared a 900-character sanitize-truncated
  copy of the turn-1 prompt (arm B `prompt_tokens` 449/453/466 against turn-1 932/958/1234), an
  undisclosed deviation in the shipped record, now disclosed per issue #151 without a re-run; the next
  instrument must build the arms from the reconstructed prompt or an explicitly declared cap. Issue #139
  re-presents on a third digest (0 of 2 controls refuse, both truncate); `H1_answer_stability` is
  empty at `n_held = 0`; the anchor prompt self-agrees at 1,096 tokens across two dispatches
  (issue #100). Rows `V0` to `V3`, `X2`, `H1`, `S1`, `W2`, `M4` are named in the instrument, not in
  the frozen gate, and no `--check-readme` guard ran this round (issue #137).


### 2026-11-16 (second entry)

#### Added

- Nightly research round 70 (issue #65; serves #71, #94, #100, #105, #126, #129, #137, #139, #145,
  refs #73, #141, #150): `research/nightly-2026-11-16-0412/` asks whether a name the record contains
  and the answer field omits is **accessible for report**, with a paired context manipulation on the
  name-walk ladder: 6 deep cells (terminals at j = 48/50/64 plus mid-path j = 40/42/56 on three
  load-floor items), 2 past-the-tail `NONE` controls and the `j = 8` anchor, every non-anchor cell
  replayed as a two-turn conversation where arm A keeps the turn-1 non-report channel and arm B keeps
  only the turn-1 answer field, both scored against the generator's own solver so the trace is never
  a scorer (issue #94). 27 of 40 prompts, 0 transport errors, 416.2 s dispatch wall; instrument
  `readout_recovery_r70.py` (stdlib, `--selftest` 92 checks, three prompt digests asserted against
  the round-63 pins so the build is the only variable) with gate `round70-gate-v1` (blob `41369020`)
  frozen before dispatch. Result on the build pinned as `4075b5949b2b0487`: **6 of 6 deep turn-1
  cells censor at 2,048 with reserve 0 and `gold_in_trace` true**, so `n_eligible = 0` and the panel
  is `inconclusive_budget` under issue #145; the wall on this build is cap-bound (`L3` fits 11
  records, the 1,556 to 1,558 self-stop band and the 492 reserve fit none), so the wall's mode is
  build-tied in the opposite direction from rounds 59 and 69 on the byte-identical M4 cells; and
  **arm A recovers the correct terminal in 5 of 6 against arm B 0 of 6**, 5 of 5 discordant pairs
  A-only (exact two-sided binomial 0.0625, exploratory), zero false names in any arm. The registered
  downgrade fires and the verdict ships as `readout_gated_downgraded_to_tail_copy`: in 5 of 5
  recoveries the emitted name is the last vocabulary name of the restored draft, and because the
  draft always stops at the asked step, this design cannot separate readout from copying. Issue #139
  re-presents on a third digest (0 of 2 controls refuse, both truncate); `H1_answer_stability` is
  empty at `n_held = 0`; the anchor prompt self-agrees at 1,096 tokens across two dispatches
  (issue #100). Rows `V0` to `V3`, `X2`, `H1`, `S1`, `W2`, `M4` are named in the instrument, not in
  the frozen gate, and no `--check-readme` guard ran this round (issue #137).
  - Erratum 2026-11-20 (forward-only, issue #120; refs #151, #178, #169): this entry carries the
    shipped 2026-11-16 wording and is superseded by the corrected round-70 entry under "###
    2026-11-16" above it. The shipped X2 predicate read each arm's own fresh channel instead of
    the draft the arm receives (issue #151); PR #178 restored the round-70 record on `main`,
    where `X2_tail_shortcut.verdict` is `selection_beyond_tail` (0 of 5 arm-A recoveries equal
    the restored draft's last vocabulary name) and the verdict is `readout_gated` with no
    downgrade. That round's `gate.json` and `raw.jsonl` were never modified; the restored
    `summary.json` (sha256 `362e1ca5`) reproduces byte-identically from them under `--rescore`,
    proof posted on #178 on 2026-11-20. The design-level sentence stays true: on a terminal ask a
    tail copy and a correct report are the same observable, so that ask cannot separate readout
    from copying at any accuracy.


### 2026-11-16 (second entry)

#### Added

- Nightly research round 69 (issue #65; serves #129, #126, #145, #100, #105, #94, #139, #73,
  #141, #137; opens #150): `research/nightly-2026-11-16-0219/` re-fires the k > 48 name-walk panel
  that the round-61 gate registered as row P1 **as a byte-identical matched pair** on the other
  side of the identity split - the eight cells (`A49_deadend`, `C64_deadend`, `A48_j48`,
  `A49_j49`, `B50_j50`, `C64_j64`, `B50_j50_dup`, `A48_j8`) that round 63 dispatched on a
  27B-class build, now dispatched on the flash-next-class build whose serving digest is pinned as
  `c62b81e96826354e`, the round-59 build and the only build in this record that has named wrong
  terminals: items, seeds (116261051, 118261016, 120261132, 148261120), golds, caps, template and
  order frozen, all eight prompt digests asserted against the round-63 pins in `--selftest`, the
  archived k = 48 anchor re-certified at yes/no digest `068bc6a1fb0620fb`, so the build is the
  only variable. Instrument `name_walk_panel_r69.py` (stdlib, `--selftest` 125 checks: planted
  non-load-floor and out-degree-two items refused, the seven delivery states, the three wall laws
  at both boundaries, all four P1 branches plus the `inconclusive_budget` naming, all three X1
  measures plus its not-evaluable branch, a named dead-end control must uncertify the panel, an
  undispatched panel must stay owed, a mid-word censor, a stopped record with no answer field, an
  answer field carrying a non-entity token, the trace-merge rule, and six planted README-guard
  negatives; `init_items()` fails closed on pin drift); sequential dispatch (`workers = 1`,
  issue #73 adopted here for the first time, one record flushed per cell, 900 s per-call guard,
  4 attempts, 3,000 s dispatch budget, 120 s cell floor); gate `round69-gate-v1` (blob
  `7d574b8e`) frozen on the measured rate 17.744 tok/s from 2 census calls at cap 256 plus one
  full-cap calibration, which selected the full eight-cell panel before any panel call. Result
  (tier `panel_delivered`, 8 of 8 dispatched, 12 of 40 prompts, 260.3 s panel wall, 0 errors, 0
  retries, controls valid): **row P1 lands on 1 of 4 on this build as it did on the 27B build
  (`A48_j48` correct, `A49_j49` a wrong name, `B50_j50` a refusal, `C64_j64` an answer field
  carrying `cruuk`, a token that is not one of the 128 entities of its own item), so the registered
  count does not move with the build**, while row S1 (issue #145, run for the first time) reports
  `n_eligible = 4` and `delivery_backed`, and retro-scanning round 63's records under the same
  census rule classifies four of its eight as `censored_at_cap` at `n_eligible = 1`, i.e. the same
  registered 1-of-4 is behavior-carried here and budget-carried there, where it would take the name
  `inconclusive_budget`. Row W2: 5 of 8 records in the 1,556 to 1,558 self-stop band at finish
  `stop` (reserves 490 to 492, two of them also fitting the 492 law) and **no cell cap-bound**, so
  the round-59 wall mode re-presents on its own digest and the band is flat from j = 48 to j = 64,
  while the identical prompts on the round-63 build put four records at exactly 2,048 reserves 0 -
  wall shape stays build-tied, now on a matched pair. Row X1 (the prediction round 64 registered
  about this build) is **refuted** on its position measure: `A49_j49` emitted node 47 of the 49-link
  path, its name is the last generator-vocab name of its own trace and it truncated itself (491
  tokens of reserve), but the furthest position its trace names along that path is 49; n = 1 record,
  and the row's vocabulary-bound definition cannot see `C64_j64` at all while the trace tail measure
  also fails in the correct cell (`blixt` named last, `spog` emitted). Census finding, unscored and
  trace-text-free: in 4 of 4 endpoint cells the trace names every node of the asked path including
  the terminal at the asked position, and only 1 of 4 answer fields carries it, so at these depths
  on this build the loss sits between a name the record already contains and the word the answer
  field carries. Instrument records: per-cell rates 30.026 to 56.088 tok/s against a 0.548 tok/s
  first census call (a ~19 to 30 s per-request floor dominates small requests), so the pre-gate
  calibration rate predicted neither; the B50 duplicate pair is byte-identical in count and verdict
  (1,556 / 1,556, NONE / NONE) where round 63's diverged; the identical anchor prompt costs 334,
  359, 306, 1,113 and 1,123 tokens across five dispatches on three builds and is correct in all
  five; erratum disclosed - the frozen gate counts 11 prompts and the firing spent 12 because
  `--run` also makes the trace-exposure call. Also filed as #150: walking the remote's
  `research/nightly-*` heads against the runner's working copy found complete round records for
  rounds 56 and 58, a script-only firing for 57, and three firings that left an empty local head,
  i.e. six scheduled firings contributed nothing to the public record and the round's exit status
  is not a landing test.


### 2026-11-13

#### Added

- Nightly research round 63 (issue #65; serves #129, #71, #126, #100, #105):
  `research/nightly-2026-11-13-0348/` dispatches the k > 48 name-walk panel that the
  round-61 gate registered as owed (issue #129) on a healthy 27B-class local endpoint:
  8 planned cells (two dead-end NONE controls, the four registered endpoint cells at
  k = 48/49/50/64 and each item's deepest step, one byte-identical re-dispatch pair, one
  anchor liveness cell), `max_tokens` 2048, `temperature` 0.0, zero retries, 0
  not_dispatched, 11 calls of the 40-call cap. The plan was selected by the frozen
  pre-dispatch rate measurement (123.4 tok/s against the 10 tok/s threshold, the
  standing round-61 rule), and the k = 48 anchor item was re-certified byte-identical
  against the archived yes/no digest `068bc6a1fb0620fb` before any prompt was spent
  (N3). Result (tier `panel_delivered`): **1 of 4 endpoint cells delivered the correct
  terminal** (the k = 50 item at j = 50, 1,956 tokens), the other three censored at
  the 2,048 cap with empty answer channels, so the registered discriminator resolves at
  the 1-of-4 branch: the length-generalization reading (T1-T3) survives on the 27B
  class and the output-budget artifact reading (the issue #126 reading, which needed
  3 of 4) is not supported on this class at these depths. The byte-identical
  re-dispatch of the delivered cell was itself censored at the cap (issue #100:
  self-agreement on delivery fails when the completion length sits near the budget,
  while the declared answer agrees whenever both sides deliver), the same anchor
  prompt measured 1,113 / 306 completion tokens across two dispatches of one firing
  (completion-token counts at temperature 0 are run properties on this
  multi-token-prediction serving stack), and this firing's trace channel is the
  `reasoning` field against `reasoning_content` on the round-61 27B-class firing
  (issue #105: the exposure setting is a deployment property; every raw record
  carries the census). Instrument `name_walk_panel_r63.py` (stdlib, `--selftest`
  87 checks after the PR 143 review fix removed 15 vacuous re-asserts and a dead helper,
  102 certified at dispatch, `--measure` / `--freeze` / `--run` / `--rescore` /
  `--check-readme`);
  gate `round63-gate-v1` (blob `8ae5029d`) frozen before dispatch. Evidence label
  `Executed`, small-n exploratory.

#### Changed

- Round 64 post-review record (issue #65; refs #71, #100): the `D3` row is recorded as the
  recall-only census it computes - the frozen `gate.json` criterion (`gate.json` L399-403) also
  names the recognition pick kinds, but the instrument's `sig_counts` (L830-832 at the corrected
  head) counts `arm == "R"` records only and the recognition classifier had no call site; the
  frozen gate is not rewritten. The instrument shed dead code and vacuous selftest checks only:
  the never-called `pick_kind`, the lone-occurrence `DEEP_J`/`SHALLOW_J` constants, and 105 of the
  177 checks that recomputed the construction that produced the compared value (selftest now
  reports 72). No dispatch or scoring line changed; `gate.json`, `raw.jsonl` and `summary.json`
  are byte-identical and `--check-scores` is identical.


### 2026-11-13 (second entry)

#### Added

- Nightly research round 64 (issue #65; serves #71, #94, #100, #105, #126, #129, #139, #141;
  refs #73): `research/nightly-2026-11-13-0441/` runs the first non-recall answer channel in this
  program, a forced-choice recognition arm over the same name-walk item and the same asked step as
  the free-response recall arm, five options (the gold, three in-item distractors at adjacent step
  positions, and `NONE`), so a deep failure can be read as a lost readout rather than a missing
  walk. 23 cells on a flash-next-class endpoint at `max_tokens` 2048 and `temperature` 0.0, 28 calls
  inside the 40-call cap, 0 retries; the recall arm reproduces four archived prompts byte-wise, and
  controls use the one-step path-tail shape the issue #139 fix prescribes. Instrument
  `recall_recognition_probe_r64.py` (stdlib, `--selftest` 72 checks after the post-review trim
  recorded under 2026-11-20: planted off-options answer, planted wrong-step and other-component
  signatures, binomial
  arithmetic
  on both sides of alpha, plan selection against every frozen threshold, a planted controls failure,
  the rescore wall basis, and the issue #137 guard against a README with four planted defects); gate
  `round64-gate-v1` (blob `298e21f4`) frozen before dispatch. Result (tier
  `representation_failure`, n 5, m 1, exact binomial 0.6723, flag `cap_truncation_present`):
  **12 delivered records, 12 correct, 0 wrong names, and 11 records censored at exactly 2,048
  tokens with an empty answer channel**, so the tier is produced by censoring rather than by
  evidence about representation, since on 4 of the 5 recall-missed cells the recognition arm
  censored too and never expressed a choice; the two cells where both channels could answer split
  one way each (the `k = 64` item at `j = 48` censors in recall and delivers the correct terminal
  in recognition at 1,602 tokens, the `k = 40` item at `j = 40` delivers in recall at 1,779 tokens
  and censors in recognition), so the channels are not ordered by difficulty and the wall crossing
  point sits in the completion length and not in the asked step. Also on the record: the issue #139
  shallow control shape certified a deep-ladder firing for the first time (`F1` and `F2` both 4/4
  where rounds 55, 59 and 60 scored `controls_invalid`, controls costing 145 to 1,016 tokens instead
  of the whole cap); the issue #126 premise is contradicted on this firing (the 2,048 wall is 11 of
  23 records, so its presence is a per-firing endpoint property); the issue #105 census is
  `reasoning_content` on 23 of 23, a fourth same-class firing with the channel exposed; the issue
  #100 duplicate pair agrees only vacuously (both sides censored); and the wrong-step signature
  round 59 recorded does not re-present on this build, which ties the wall *mode* to the serving
  identity rather than to the class.


### 2026-11-12

#### Added

- Nightly research round 61 (issue #65; serves #129, #126, #105, #71; refs #65, #105, #126, #129):
  `research/nightly-2026-11-12-0232/` places the measured ladder wall where the theory places it:
  a literature-first round on a rate-limited 27B-class endpoint (about 1 completion token per second
  under a co-fired load, measured pre-gate) records the shallow anchor cell (the archived k = 48 anchor
  item at j = 8: correct, 1123 tokens, 843.0 s) and the one-step dead-end NONE control (k = 49:
  correctly refused, 1025 tokens), and registers the now-generatable k > 48 core panel (issue #129) as
  the single remaining discriminator - at least 3 of 4 endpoint cells delivering the correct terminal
  makes the wall an output-budget and output-policy artifact (the issue #126 reading), at most 1 of 4
  (censor at the cap or a position error on the right path, the round-59 shape) keeps the
  length-generalization reading alive on the 27B class. The four theory rows (TC-level barrier
  arXiv:2604.25800, C-RASP characterization arXiv:2608.13433, encoding-specific remedies
  arXiv:2608.31067, in-repo NC-class task complexity) are re-verified at work-record level against one
  OpenAlex call (with arXiv:2211.15661 as context). Instrument `name_walk_probe_r61.py` (stdlib,
  `--selftest` 113 checks at dispatch, 68 after the PR #142 dead-code and vacuous-check
  cleanup); gate `round61-gate-v1` (blob `d29e33cf`) frozen before dispatch; 6 calls of
  the 40-call cap, `max_tokens` 2048, temperature 0.0, 0 retries; tier
  `literature_synthesis_rate_limited_record`, flags `endpoint_rate_limited` and
  `dead_end_control_refused` (informational); label `Executed`, small-n exploratory (2 dispatched
  cells, n = 1 each).


### 2026-11-11

#### Added

- Nightly research round 60 (issue #65; serves #71, #94, #100, #105, #126; refs #73, #67):
  `research/nightly-2026-11-11-0440/` withdraws the permission to write the chain and asks what is
  left - 36 cells on a flash-next-class endpoint (18 per arm), the arms a minimal pair (round 55's
  name template against the same bytes plus an 81-character clause banning written intermediate
  names, pair asserted byte-wise), pinned load-floor items with the `k = 48` fact block certified
  against archived digest `068bc6a1fb0620fb`, 10 NONE-gold controls, 2 byte-identical re-dispatch
  pairs, `max_tokens` 2048, `temperature` 0, zero retries, dispatch wall 633.0 s. Instrument
  `internalized_traversal_probe.py` (stdlib, `--selftest` 82 checks, 83 with `NIGHTLY_MODEL_ID` set
  because its serving-id sanitizer negative is env-guarded: planted wrong gold, planted
  name-on-NONE, planted inputs for all six tiers, sanitizer, census merge rule, exact slope
  arithmetic); gate `round60-gate-v1` (blob `8aeb5ec6`) frozen before dispatch and stamped on every
  record. Result (tier `controls_invalid`: 7 of 10 NONE controls declared NONE, 0 named an entity,
  3 were non-deliveries at exactly 2,048 tokens): **the visible answer channel is already
  answer-only in both arms** (mean 4.31 characters free against 4.69 under the ban, `content` and
  `reasoning_content` present on 36 of 36), so an output-permission knob is bolted to a channel
  that spends nothing; 21 of 21 delivered names correct with 0 wrong names and 3 undelivered cells
  all at the cap; **one matched deep pair flips from truncation to a correct name under the ban**
  (`j = 32` on the 96-fact item: free truncated at 2,048, ban delivered correct at 1,080 tokens)
  and the byte-identical re-dispatch reproduces it at the same 1,080 tokens and 2,860 trace
  characters; the ban buys no cheaper traversal (cost slope +36.64 tokens/hop ban against +30.49
  free, both inflated by cap-censored cells); the deep off-end controls die at the cap while the
  path-tail dead-end control on the same item refuses at 1,002 and 130 tokens, which is the
  controls-design gap that invalidated the gate; and the trace provenance row refuses itself with
  the mechanism on the record (gold 3/3 and matched pseudo-gold 3/3 in the undelivered traces, gap
  0.00). Consequence for #71: no ceiling on this family can be priced in visible-output tokens on
  this build, and the `d*` procedure must name the channel it prices.


### 2026-11-11 (second entry)

#### Added

- Nightly research round 59 (issue #65; serves #71, #94, #100, #105, #129; refs #73, #83, #137):
  `research/nightly-2026-11-11-0318/` asks which single wall law explains the flash class on the
  load-floor ladder family - 17 name cells over four items at 32, 64, 96 and 128 facts, `j` from 8 to
  32 on every item and out to 40 at 96 facts and 48 at 128 facts, 6 `NONE` controls fired first, one
  256-token rung and 2 byte-identical re-dispatches: 26 dispatches of the 40-call cap plus a health
  and a calibration call, `max_tokens` 2048, `temperature` 0.0, 0 retries. Instrument
  `wall_transfer_probe_r59.py` (stdlib, `--selftest` 120 checks), gate `round59-gate-v1` (blob
  `f9a2c845`) frozen before the first dispatch, and the issue #137 row-and-blob guard implemented
  round-side as `--check-readme` with five planted negatives. Result (tier `controls_invalid`, flag
  `self_agreement_split`): **the registered wall is absent on this build.** All 17 name cells and 5
  of 6 controls produced an answer field at `finish_reason = stop`, the largest completion anywhere
  under the 2,048 cap is 1,558, 16 of 26 records sit in a 1,556 to 1,558 band and zero cells are
  cap-bound, so the cap never binds and what the grid measures is round 49's self-imposed 1,557 token
  stop. The four frozen laws fit 6, 11, 11 and 14 of the 17 name cells and only `step40_wall` reaches
  the registered line, and its three disagreements are exactly the three cells where the answer is
  wrong. Accuracy turns over instead of delivery: 14 of 14 correct at `j <= 32`, 0 of 3 at `j >= 40`,
  and every failure is a node of the asked path at a different index (`trudsh` sits at step 38 against
  an asked 40, `cruk` at step 1 against an asked 48, `spog` is the 48-step endpoint and is named at an
  asked 40 and again at `j = 49` where the links have run out) plus one name that is not in the item's
  130-name vocabulary at all (`cruuk`). Both duplicate pairs split at `temperature` 0.0 (`NONE` 1,556
  against `spog` 1,557; `trudsh` 1,558 against `NONE` 1,556), so the failing regime is not
  reproducible and one dispatch at `j >= 40` is not a measurement. The `C2` control gate broke on two
  control failures (`L48_offend` named the path endpoint, `L64_offend` named the fabricated name), so
  `C3`'s met criterion is reported rather than promoted, and the issue #94 order-based readout got no
  data at all (`n = 0`: every name cell produced an answer, so nothing was withheld under the
  surface). Cross-build readouts: 8 of 9 shared coordinates agree with the round-55 flash grid
  (open as PR #136 at this firing; `L48_j32` is an extension, censored at 2,048 there and `stop`
  with the correct name here) and 12
  of 16 with the killed round-58 27B firing, which is disclosed as uncommitted provenance and gates
  nothing.


### 2026-11-09

#### Added

- Nightly research round 55 (issue #65; serves #71, #94, #100, #105; refs #129, #77, #73):
  `research/nightly-2026-11-09-0301/` moves the ladder from a two-way answer space to a
  one-of-many name space on a flash-next-class endpoint, holding the prompt bytes fixed and moving
  only the step count `j` inside a single load-floor item (issue #129's `facts = 2k` family), so
  depth is isolated from input load by construction rather than by round 50's cross-item band
  matching - 29 of the 40-call cap: `k = 8` seed 36261005 at `j` in 1, 2, 4, 8; `k = 16` seed
  52261033 at `j` in 2, 8, 16; `k = 32` seeds 84261011 and 84261050; `k = 48` seed 116261051 (the
  item archived round 51 dispatched byte-identically (rounds 53 and 54 are same-family firings
  pending merge in PRs #131 and #133), re-certified before dispatch against the archived yes/no
  digest `068bc6a1fb0620fb`) at `j` in 2, 8, 16, 32, 48; seven NONE controls (five
  at `j = k + 1`, two at a dead-end source), one budget rung (`j = 48` at `max_tokens` 256) and two
  re-dispatches (#100), plus the census call; `temperature` 0.0, `max_tokens` at most 2048, zero
  retries, 504.4 s dispatch wall on the resumed dispatch: the first 8 cells were written by a dispatch
  process killed mid-round, `--run` resumed by label, and all 29 records are in `raw.jsonl`. Instrument `name_depth_probe.py` (stdlib, `--selftest` 34 checks:
  an off-by-one gold must score wrong, a censored record must be a non-delivery rather than a wrong
  answer, an empty pseudo-gold must not read as present, and the tier rule must land on each of its
  four tiers under planted record sets). Tier `controls_invalid`, flags
  `delivery_bound_loss` and `trace_provenance_refused`: 18 of 18 delivered name cells correct with
  zero wrong names anywhere (`j = 16` at 529 tokens, `j = 24` at 1,285, `j = 32` at 951 and 1,515),
  four non-deliveries all `finish_reason` `length` at the cap, and both C2 misses non-deliveries
  rather than false names - 5 of 5 controls that answered refused correctly, so the registered
  6-of-7 rule lets a delivery failure invalidate a capability claim it does not bear on. Delivery
  1.00 at `j <= 8` against 0.50 at `j >= 24`; `j = 32` delivers at 64 facts and is censored at 96,
  so the surface is load times depth and the cheapest deeper curve is fewer facts per item, not a
  bigger cap. The matched-name provenance control refuses the trace readout (gold-in-trace 0.6667
  against pseudo-gold 0.6667 on 3 undelivered records): a long traversal enumerates both tails, so
  containment is not a provenance test in the name format either (#94). Self-agreement 2 of 2, one
  pair degenerate (both censored at 2,048). Evidence level `Executed`, exploratory, n = 1 per cell.


### 2026-11-08

#### Added

- Nightly research round 54 (issue #65; serves #71, #100, #105; refs #94, #126, #73):
  `research/nightly-2026-11-08-0221/` re-dispatches round 53's cap-ladder design byte-identically
  on a 27B-class local endpoint (the two round-51 gold-no items, the gold-yes natural-stop
  control, one duplicate re-dispatch as the issue #100 control, the enumerate pair and the
  non-ladder listing control at two caps): 15 of the 40-call cap (the 14 scored experiment
  records plus one census health probe; the wall and token totals are over the scored records),
  `max_tokens` 2048,
  `temperature 0.0`, 237.36 s dispatch wall, 11,283 prompt and 20,044 completion tokens, no call
  dropped. Gate `435e1939` (schema `round54-gate-v1`) frozen and pinned before dispatch; 152
  selftest checks with planted controls. Result (tier `absolute_pin`, flag
  `same_class_pair_exposed`): every ladder rung below the 1,556 pin is cap-bound (1,536, 1,024
  and 512 stop at the cap with `finish_reason` `length`, no marker, no answer; C2 6 of 6), so the
  flash class's 492-token reserve region (round 53) does not travel to the 27B class (stop-offset
  shape flag `no_reserve_cap_bound`, the round-52 27B-class shape); the self-termination marker is
  absent from all 14 records; the 27B-class answer state reproduces round 52's archived k = 48
  state on all three items (X1 3 of 3, answer-level by the exposure rule), forming with round 52
  a same-class pair with the reasoning channel open on both sides (the class already carries one
  such pair on main, rounds 46 and 48); the gold-yes natural stop
  is 838 (round 52: 840, flash class: 1,310); the issue #100 duplicate control fails (the twin
  was censored at 2,048, the duplicate stopped at 1,798 and declared the correct gold label).

### 2026-11-07

#### Added

- Nightly research round 53 (issue #65; serves #100, #105; refs #94, #73, #125, #127, #128, #130):
  `research/nightly-2026-11-07-0400/` is the cap-move test of the 1,556 stop - the round-51 `k = 48`
  load-floor prompts (96 facts, 98 entities, two disjoint 48-edge paths) re-dispatched with the
  prompt bytes held fixed while the requested cap moves 2048 / 1536 / 1024 / 512, on the two gold-no
  items round 51 delivered wrong (116261051, 116261076), their duplicate re-dispatch, the gold-yes
  control 116261338 (archived natural stop 1310), an enumerate arm (list the reachable set before
  answering) and a non-ladder listing control (`count 1 to 4000`, caps 2048 and 1024); 15 planned
  calls of the 40-call cap (14 records plus the 256-token census health call), `temperature 0.0`,
  305.729 s wall, 11,283 prompt and 16,549 completion tokens, no dropped call and no timed-out arm.
  Gate `1f78366a` (schema `round53-gate-v1`) frozen and re-pinned from the placeholder before any
  dispatch, item digests certified against the archived rows first (`068bc6a1fb0620fb`,
  `ffc75c928f37f0d9`, `87e36020f5c31c93`, byte-identical to round 51). Result (tier
  `no_serving_budget`, flag `marker_not_locked_to_predicted_hook`): the pin is neither proportional
  nor cap-absolute - the ladder stopped at 1044 at cap 1536 (predicted 1167) and at 532 at cap 1024
  (predicted 778), C1 0 of 6 and C2 2 of 6, the listing control was never cut at the predicted hook
  (C5 0 of 2); the marker appears in 11 of 14 records including both listing controls and both
  enumerate records (159 and 157 tokens above the hook) and is absent in the two hard-truncated
  cap-512 records (`length`, no answer line) and in the gold-yes control that stopped naturally at
  1205. Every one of the seven pinned ladder
  records stopped 492 tokens below its requested cap; that reserve is reported as an explicitly
  post-hoc column (`summary.json.stop_offsets`, `registered: false`, added after the tier rule was
  frozen, gate blob and `gate.json` byte-unchanged by it, selftest controls planted for it) and no
  verdict of the round rests on it. Two registered failures are filed as findings of their own: the
  duplicate re-dispatch of a byte-identical prompt diverged (same 1,556 tokens, same `stop`, same
  marker count, traces sharing only a 108-character prefix, answers `no` then `yes`; C7 0 of 1,
  issue #100), and both enumerate arms listed exactly the 49 BFS-reachable entities with the query
  target absent and still answered `yes` against gold `no` (C6 0 of 2). Same-prompt cross-firing
  against round 51 reproduces the finish state on both items and the verdict on one (C8 1 of 2,
  serving-id digest identical). The runner's abnormal-end record for this firing (exit 124 at the
  90-minute window) post-dates a completed dispatch and is stated in the round README.

- Nightly research round 52 (issue #65; serves #71, #100, #105; refs #126, #129, #94, #73):
  `research/nightly-2026-11-07-0319/` re-dispatches the round-51 load-floor items byte-identically
  (22 pinned prompt digests certified fail-closed before dispatch, plus 4 same-construction anchors
  at k = 16) on a 27B-class local endpoint: cells k = 16..48 (4 items each), the two unselected
  k = 48 floor items (both gold-no) at stage extra, and two k = 48 duplicate re-dispatches as the
  issue #100 control; 25 of the 40-call cap, `max_tokens` 2048, `temperature 0.0`, concurrency 2,
  zero transport errors, 16,672 prompt and 27,673 completion tokens. Gate `0b0e8d77`
  (schema `round52-gate-v1`) frozen and pinned before dispatch. Result (tier
  `cross_path_cliff_class_invariant`, flags `wall_is_label_split`,
  `self_agreement_holds_at_temperature_0`): the k = 48 cross-path boundary is class-shared (1 of 4
  correct here versus 0 of 2 on the reference firing) but the wall's mode is class-split (three of
  four censored at the 2,048 cap here against two delivered-wrong there); the 1,556-token pin is
  not reproduced (7 distinct delivered negative stops, none at 1,556); the issue #126
  zero-truncation claim does not transfer to the ladder family on this class (6 of 7 gold-no
  records at k = 40/48 censored, 5 of 6 distinct items, positive arm 10 of 10 delivered); self-agreement at temperature 0 holds 2 of
  2 including the censored pair; the single cross-class discordance (McNemar b = 0, c = 1, p = 1.0
  over 12 delivered pairs) is the item the small class answered wrong. 73 selftest checks; the
  instrument's own summary-write crash post-dispatch is disclosed and rescored offline at zero
  prompt cost.

#### Changed

- `research/AGENTS.md` states the same-firing resume boundary that this round had to operate in:
  immutability of `raw.jsonl`, `summary.json` and `gate.json` binds when the round's PR opens; a
  resume in the same firing may rebuild `summary.json` and re-emit `gate.json` only with `raw.jsonl`
  and the gate blob byte-unchanged, the instrument change disclosed in the README, and a
  `registered: false` marker plus planted-slip controls on any column added after the dispatch. No
  registered row or tier may move in a resume (refs #65).

### 2026-11-06

#### Added

- Nightly research round 50 (issue #65; serves #71, #94, #126, #100, #105; refs #73):
  `research/nightly-2026-11-06-0259/` separates depth from input load, and computation from
  surfacing, on the k-hop ladder family - 7 cells on a flash-next-class endpoint: the four
  archived round-6 k = 8 anchor items (seeds asserted, round-6 `raw.jsonl` blob `21987bdf`
  pinned fail-closed), a matched-load depth ladder k = 8/16/24/32 selected inside a 64-72
  fact band so the prompt size is held constant while depth grows 4x and the chain count
  falls 8 to 2, a 3x-load arm at k = 16 and k = 32 (192 facts), 3 duplicate re-dispatches
  (#100) and 1 census call: 32 of the 40-call cap, `max_tokens` 2048, `temperature` 0.0,
  zero retries. Instrument `depth_load_probe.py` (stdlib, `--selftest` 157 checks: planted
  capability-bound and surfacing-bound firings must receive different tiers, a zero-trace
  deployment must refuse the trace rows, a planted wrong-verdict trace must score as
  capability, a planted `DUP-`-label pair must join); gate `round50-gate-v1` (blob
  `a805acd9`) frozen before dispatch and pinned in the instrument. Result (tier
  `ambiguous`, 6 of 6 scored rows pass): **23 delivered records, 23 correct, 0 delivered
  wrong, 5 non-deliveries all `finish_reason = length` at 2048**, so this firing's accuracy
  loss is entirely a delivery loss and `d*` stays unplaced (the accuracy curve never turns
  over, only the delivery curve); at matched load accuracy is 4/4 at k = 8 and 16 and 3/4 at
  k = 24 and 32, tripling the input at k = 16 costs nothing (H16 4/4) while tripling it at
  k = 32 costs three of four verdicts (H32 1/4 delivered, mean 1,719.8 tokens), so load and
  depth interact on delivery, not correctness; round 6's 80-token-per-hop law does not
  transfer to constant load (20.9 estimated verdict-position slope against the registered
  [55, 110] band, 31.3 completion tokens per hop), so a depth curve that does not pin the
  fact count measures depth and load together. The decisive row refused itself as
  pre-registered: the trace-verdict recovery rule calibrated at 0.5652 (13/23) against
  delivered answers, under the 0.75 floor, and the capture mechanism is identified - in 10
  of 10 disagreements the last standalone yes/no of the trace is the `no` inside the model's
  own instruction-to-self tail (`Need final exactly one word: yes. Ensure no extra.`, on 16
  of 23 traces), which is issue #94's unprovenanced-fallback defect on a new design and puts
  the rounds 42-49 trace-derived measures under the same doubt; post-hoc and unscored, a
  cue-anchored rule agrees on 20/23 but recovers no verdict from any of the five truncated
  traces (5,069-6,796 characters, cut mid-enumeration), so "computed it, never surfaced it"
  is not supported here either. Controls: census open via `reasoning_content` on 31/31;
  self-agreement 3/3 byte-identical and 3/3 token-identical. Instrument defect disclosed and
  fixed in the same firing: the #100 join had keyed on the cell label while duplicates are
  labelled `DUP-`, so the first aggregation paired 0 records; re-keyed to seed plus prompt
  digest and re-aggregated with `--rescore` from byte-identical raw data (`raw.jsonl` blob
  `e2a9d47e` before and after, zero new endpoint calls, `gate.json` untouched).


### 2026-11-06 (second entry)

#### Added

- Nightly research round 51 (issue #65; serves #71, #126, #94, #100, #105; refs #73, #65):
  `research/nightly-2026-11-06-0433/` is the per-item output-budget ladder at the generator's load
  floor, the route round 50 named as the only way to `d*`. Selection rule: facts = 2k exactly (two
  disjoint k-edge paths, the smallest item the shipped generator can build at that depth), first two
  gold-yes and two gold-no in generation order, cells k = 8, 16, 24, 32, 40, 48 at `max_tokens`
  2048, temperature 0; stage 2 re-dispatches the identical prompt of the smallest-seed gold-yes item
  of each cell at 24, 32, 40, 48 at rungs floor(0.8L/64)*64 and floor(0.5L/64)*64 of that item's own
  measured natural stop, plus two identical re-dispatches as the issue #100 control. Gate
  `60b0d62c` (schema `round51-gate-v1`) frozen before dispatch; 109 `--selftest` checks; 20 of the
  40-call cap dispatched (1 health, 16 stage 1, 4 stage 2), 14,846 prompt / 23,370 completion tokens.
  Result (tier `capability_bound_floor_depth`, flag `early_commitment_observed`): 16 of 16 stage-1
  records delivered with `finish_reason` stop - the 2048 cap binds nowhere on this family out to
  k = 48, confirming issue #126 - and 13 of 16 are correct (0.8125, CI 0.5699..0.9341); the three
  failures are all cross-path (gold-no) items that answered "yes": both at k = 48 and one at k = 32,
  so the wall at the load floor is a wrong answer rather than a running-out and `d*` sits as an
  accuracy interval 40 < d* <= 48 (F1 pass 4/4, F2 fail at 3 wrong, F3 fail at 6/6 delivered).
  Every one of the eight gold-no records stopped at exactly 1556 completion tokens at every depth
  while the gold-yes arm climbs 718.5, 915.0, 1106.0, 1409.5 (F4 slope 28.3 tokens/hop, inside the
  registered band, between round 50's 31.3 and round 6's 80), so the label-split cost ratio F5
  collapses 2.1656 -> 1.7005 -> 1.4069 -> 1.1039 with depth: the negative arm is length-pinned and
  the budget belongs to the label, not to k. Stage 2: both 0.8-rungs delivered and were correct at
  78% of their own natural stop (532 tokens at rung 1024 against L = 1310; 876 at rung 896 against
  L = 1153), both 0.5-rungs hit the rung with no answer token (I1 fail 2 of 4, so the wall is not a
  completeness wall), and prefix identity fails (I2, 0 of 2 candidates): the same prompt at
  temperature 0 on the same endpoint shares 0.9509, 0.0667, 0.6243 and 0.9911 of its undisturbed
  output at the four rungs, un-ordered by rung, so `one_dispatch_predicts_rungs` is refused and a
  budget ladder must spend a dispatch per rung. Free cross-firing control: the k = 32 floor cell is
  byte-for-byte round 50's M32 item set (digest-pinned) and reproduces 3 of 4 finish states, with
  the item round 50 truncated at the cap (84261050, length at 2048) delivering here at 1556 with
  stop and being one of the three wrong answers; round 50's 12-hex model digest and this round's
  16-hex digest (c62b81e96826354e) do not match on their shared prefix, so the two firings are
  different deployments of one class and the digest width is now fixed at 16 for issue #100.
  Zero-prompt finding 1: the level-49 `entity pool exhausted` raise is a collision ceiling on item
  size and not on depth (pool 2700 names, `ladders._entity` at 100 rejection tries, an item at
  level 49 with the largest draw C = 51 needs 2550 names); item-by-item scans generate 285 of 300 at 49, 284 at 50
  and 178 at 64 and still find load-floor items (5, 6, 1), so `k > 48` is reachable on the floor
  family and the fix is generator-side - filed as a new issue against `generators/`. Cutoff
  disclosed: the firing lost its first hour to a transcription defect (the vendored round-50
  reference digests were 12-hex against the archive's 16-hex field, so `certify_reference` refused
  all 12 rows and would not dispatch; repaired by programmatic re-extraction, nothing dispatched
  against an uncertified reference), and the resumed pass was terminated by its 700 s guard, so the
  k = 8 and k = 16 cells, the k = 24 and k = 32 interrupt candidates and both duplicate controls were
  never dispatched - N2 did not run (an absence, not a disagreement), I1 and I2 rest on 4 dispatches
  and 2 candidates, and the round stays Executed, not Reproduced or Validated.


### 2026-11-05

#### Added

- Nightly research round 48 (issue #65; serves #71, #100, #105; refs #94, #73,
  #65, #108): `research/nightly-2026-11-05-0229/` is the test-retest re-fire of
  the round-46 27B-class knob battery - the same 11 round-23 cap-truncated items
  (S4 to S6 at E = 192) re-dispatched on a new 27B-class endpoint in modes A
  (archived prompt, 11), C (no-repetition one-liner, 11) and D (the bounded
  single-pass knob, 11), plus 3 duplicate mode-A self-agreement dispatches and 1
  census health call; 37 of the 40-call cap. Instrument: the round-46 script
  ported byte-identically except the gate schema, the gate question, two vendored
  references (`ROUND44_REFERENCE` kept, `ROUND46_REFERENCE` added, both with
  archive blob digests and planted-slip selftest controls) and the six new
  re-fire rows R1 to R6 (the shared rows P1 to P9, N1, N2 stay byte-equal to the
  round-46 gate, so the four firings 42/44/46/48 score one table); the archived
  round-46 `raw.jsonl` blob is pinned fail-closed and is the join target for R6.
  Gate `294ed5bd` (schema `round48-gate-v1`) frozen before dispatch. Result
  (tier `policy_artifact`, mode-D tier `bounded_gain`, repeat tier `partial` 4/5
  of R1-R5): the class-tied ceiling holds on a third 27B firing (mode A
  truncates 1/11 against the registered <= 3/11 band, against 8/11 to 11/11 on
  the flash class); the ban delivers 9/11 all correct at cost ratio 1.0982 (the
  fourth ceiling-free 27B data point of the state-dependent cost ledger: 1.1255,
  1.0237, 1.0982 against the ceiling-present flash firing's 0.6756); the
  round-46 `bounded_loss` readout does not repeat - the bounded knob is the best
  delivery mode on this firing (10/11, beating the ban by one item, paired
  C-only 0 / D-only 1, p = 1.0) while the cost direction holds (ratio 1.1224
  over the ban; 1.3089 in round 46), so the mode-D tier is a firing-state
  property on the 27B class. The census exposure state flipped between the two
  27B-class firings (round 46: `reasoning_content`; this firing: `reasoning`,
  with a different message field set marking a different serving revision): the
  inherited scoring channel records 0 trace chars on all 36 dispatches, so P7
  and P8c refuse the text-derived claims as pre-registered and the 27B class is
  now measured under all three exposure states (#105). R6: 0/36 dispatch records
  byte-identical to the archived round-46 firing (3/36 content-identical), a
  cross-firing class statement, not a within-firing restatement. N2: 2/3
  duplicate pairs byte-identical (TARr 0.6667) but 0/3 token-identical, one pair
  diverging on the answer (the duplicate truncated at 2048 on a 4,341-char
  trace where the original delivered in 596 tokens): within-firing trace
  non-determinism on this deployment state. Transport: 104,689 prompt /
  33,564 completion tokens, ~67.9 tokens/s single stream, wall 508.7 s.

- Nightly research round 49 (issue #65; serves #71, #100, #94; opens #126; refs #105,
  #73, #108, #65): `research/nightly-2026-11-05-0400/` is the flash-class A/C/D firing the
  #71 bounded-knob discriminator was owed - the same 11 round-23 cap-truncated items
  (S4 to S6 at E = 192, 4 gold-yes / 7 gold-no) re-dispatched on a flash-next-class
  endpoint in modes A (archived prompt, 11), C (no-repetition one-liner, 11) and D
  (`You may state each fact at most once, then answer with exactly one word: yes or no.`,
  the bounded permission, 11 - the first mode-D dispatches ever on this class; mode B's 5
  ordering cells dropped to stay inside the cap), plus 3 duplicate mode-A self-agreement
  dispatches and 1 census health call; 37 of the 40-call cap. Instrument: the round-48
  script ported byte-identically except the gate schema, the class rows, the gate question
  and the reference retarget (`ROUND44_REFERENCE` as the same-class join target and band
  source, `ROUND46_REFERENCE` as the mode-D cross-class constant source, both pinned
  fail-closed with a planted duplicate-record control over both archives); re-fire rows
  F1 to F5 fixed before dispatch from the two archived firings only, F6 the
  firing-identity readout, and P1 to P9, N1, N2 byte-equal to the round-46/48 gates so the
  firings 42, 44, 46, 48 and 49 score one table. Gate `9109bf71` (schema
  `round49-gate-v1`) frozen before dispatch and pinned in the instrument as
  `ROUND49_GATE_BLOB_SHA256`. Result (tier `surfacing_only`, mode-D tier `bounded_loss`,
  repeat tier `divergent`, 1 of 5 rows met): the class ceiling does not re-present - mode
  A delivers 11/11 at mean 1,464.6 completion tokens with 0 truncations against round 44's
  8/11 at 1,636.9 on the same class and the same items, and the truncation ledger 8/11,
  2/11, 1/11, 0/11 (rounds 44, 46, 48, 49) makes the wall a property of the serving build
  rather than of the model class; 33 of 36 dispatch records finish `stop` at exactly 1,556
  completion tokens (492 under the cap, `finish_reason` never `length`), so the knobs move
  output length only through 3 exceptions: C/A 0.9578 (F2 fails against the flash band
  [0.50, 0.90], round 44 read 0.6756), D/C 1.1092 (F4 holds, 0.013 from round 48's 1.1224
  on the 27B class - the permission's cost direction is the family's only cross-class
  transfer so far), and F3 fails with mode D delivering 11/11 and scoring the best 6/11
  while the tier rule still prints `bounded_loss` on any wrong delivery in mode D (the ban
  delivered 7 wrong answers in the same firing). No mode beats a baseline (A 3/11, C 4/11,
  D 6/11 against constant-no 7/11 and the archived loose-fallback line 8/11); P6 fails on
  a flash-class firing for the first time (A minus C 0.0911 against the 0.15 floor and
  round 44's 0.3467) and the permission moves repetition the wrong way (A minus D -0.0808,
  C minus D -0.1719). Census open via `reasoning_content` on 36/36 dispatches and on the
  health call (the round-44 state, the opposite of round 48's flipped `reasoning` state);
  F6 reads 0/25 byte-identical and 5/25 content-identical over the 25 joinable (mode, seed)
  keys (11 A + 11 C + 3 A2, verified against the archive before the gate was frozen); N2
  self-agreement 2/3 byte-identical and 3/3 token-identical, every pair at 1,556 tokens.
  Transport 104,689 prompt / 53,326 completion tokens, 36 dispatches in 1,095 s wall across
  2 streams, zero retries. Opens #126: the panel's cap-bound selection premise (the items
  chosen because they truncated at 2048 on the round-23 build) no longer holds on the
  current builds, so the ceiling-conditioned rows F1 to F3 are untestable as registered and
  the battery needs either a re-registered cap or a panel re-derived under the build that
  is serving.

#### Fixed

- Issue #120 group 1 (forward-only annotations; no scored result, gate digest or archive
  record changes): the retracted statements still live on main are annotated at their sites -
  round 37's headline ("while the answers do"; the style half is answer-level only), its
  "what this means" bullets (R5's 0.0 ratio is structural under the closed trace channel;
  the surfacing-collapse stability is a content-channel statement) and a note that the
  frozen `summary.json` `R5_pass: true` stays as written with the annotation in the README;
  round 31's three re-derived sentences (27B-class-property inference, "4-5x cheaper
  enumeration", budget-replay explanation) are restated at answer level; the frozen
  round-31 script's "GGUF deployment" docstring carries the format-undisclosed description
  from the erratum; the 2026-10-30 and 2026-10-31 CHANGELOG entries are annotated in place
  (non-enumerating-style hold; load-axis resolvable verdict measured against the zero-trace
  27B deployment, not reproduced under the round-40 N6 guard).
- Issue #120 group 3: `research/AGENTS.md` gains the errata carve-out (forward-only errata
  may annotate a merged round's README prose and the matching CHANGELOG entry, and edit
  instrument docstrings comment-only; `raw.jsonl`, `summary.json`, `gate.json` stay
  immutable), resolving the practice-vs-contract disagreement and covering the frozen
  script docstring edit.
- Issue #120 group 2 (comment-only; no behavior change): the drift-control docstrings that
  still promise a certification the instruments do not deliver are restated at all 12 sites
  (the 10 line-referenced by the issue plus the ported `_drift_control` docstrings in rounds
  44 and 46 that carry the same false sentence): the `--selftest` drift control round-trips
  the literal body dict and certifies the literal, not the inherited `B.call_endpoint`
  request-body construction; the inherited function is not inspected, so drift in its body
  keys cannot break the assertion; byte identity against the inherited transport holds per
  recomputation, and the inherited constants are still asserted against their archived
  values. `research/nightly-2026-11-02-0218/policy_knob_probe.py`,
  `research/nightly-2026-11-03-0236/policy_knob_probe.py` and
  `research/nightly-2026-11-04-0250/policy_knob_probe.py`; all three `--selftest` runs stay
  green before and after (verified locally; the round-44/46 vendored ROUND42_REFERENCE is
  JSON constants, not a digest of any script file).
- Issue #120 group 4 (round 21 annotated forward-only; round 38 verified): the ~33
  tokens/hop citation in `research/nightly-2026-10-24-0205/README.md` now attributes the fit
  to the same-class round 17 (-50.8 + 33.1 * k, r = 0.845, at coupled load) instead of
  round 18 (a 27B-class firing whose record carries the same slope), and the declared grid
  cites round 9's arm L as the design source (same constant load, same k set, 36 dispatches;
  different seed_base and prompt instances). Round 38's "--selftest with 266 checks" claim
  at `research/nightly-2026-10-31-0228/README.md` was re-verified by running the archived
  selftest on 2026-11-05: "selftest: 266 checks passed" (rc=0) - the claim is accurate and
  needs no amendment.


### 2026-11-04

#### Added

- Nightly research round 46 (issue #65; serves #71, #100, #105; refs #94, #73, #65, #108):
  `research/nightly-2026-11-04-0250/` is the 27B-class re-fire of the output-policy knob plus
  the bounded single-pass knob - the same 11 round-23 cap-truncated items (S4 to S6 at
  E = 192) re-dispatched on a 27B-class endpoint in modes A (archived prompt, 11), C
  (no-repetition one-liner, 11) and D (`You may state each fact at most once, then answer
  with exactly one word: yes or no.`, the bounded single-pass knob filed on #71, 11),
  plus 3 duplicate mode-A self-agreement dispatches and 1 census health call; 37 of the
  40-call cap. Instrument: the round-44 script ported byte-identically except the gate
  schema, the gate question, the mode-D arm and two vendored references
  (`ROUND42_REFERENCE` unchanged, `ROUND44_REFERENCE` added, both with archive blob
  digests and planted-slip selftest controls); prediction rows P1 to P7, P9, N1, N2 stay
  byte-equal to the round-42 / round-44 gate, P8 is re-registered for mode D, P8b / P8c
  are new. Gate `f091f0b1` (schema `round46-gate-v1`) frozen before dispatch. Result
  (tier `surfacing_only`, mode-D tier `bounded_loss`): the ceiling re-confirms class-tied
  - mode A truncates 2/11 (archive 11/11, round 42 1/11, round 44 8/11), P2/P2b fail as
  the shared-table flash-class rows; mode C delivers 8/11 all correct, cost ratio 1.0237
  (P4/P5/P6 fail), losing one net delivery against mode A including a gold-yes forward
  item (paired A-only 2, C-only 1, p = 1.0), with disobedience no longer confined to the
  cross-check arm; mode D delivers 6/11 all correct, truncates 5/11, cost ratio 1.3089
  over the ban (P8 fails), and triggers the enumeration it bounds on an item the ban
  delivered (536 tokens at dr 0.0051 becomes 2048 at dr 0.8923) - the #71 bounded-knob
  discriminator reads negative on the 27B class; one S6 X item truncates under all three
  modes, and under mode D its trace (6210 chars) is the longest of the round with a low
  distractor ratio (cap consumption by non-enumerating work). Census open via
  `reasoning_content` on 36/36 dispatches (P7/P8c 11/11 per mode): first trace-exposed
  27B firing, the class-specific obedience reading is measurable. N2: 3/3 duplicate
  pairs byte- and token-identical (TARr 1.0). Transport: 104,689 prompt / 42,785
  completion tokens, ~18.8 t/s single stream, 2298.2 s wall, zero retries. State:
  **Executed**.
- `docs/next-investigations.md`: late-2026 field scan on out-of-the-box reasoning via
  direct weight editing (owner-directed, 2026-11-04; Perplexity search plus full primary-page
  fetches, all URLs live-checked). Findings: a single originating claim exists
  (Takehi, Teoh, Zhang and Khattab, "Sparks of Weight-Space Programming", MIT CSAIL,
  2026-11-02, web-only source); all other late-2026 projects are replications, tooling,
  benchmarks, or audits of that blog - 11 direct projects plus a curated index, two
  Claude-based prompt-exact replications, one applied preprint (arXiv:2611.05341,
  clinical-network auditing, 2026-11-03) and one from-scratch construction study.
  Classification: the flagship Qwen3.5-0.8B edit (131,072 weights, 0.016%) is
  loop-obstacle removal, not a new general reasoning module - consistent with the
  authors' Gemma 3 270M negative control, the local same-context A/B verification, and the
  thinking-off baseline (46.4% MATH-500 on the unedited model in the `weightspace`
  replication). WSP is therefore not a counterexample to the repo's "from nothing"
  verdict. arXiv:2611.05341 recorded as archive-eligible (preprint status); the Sparks
  blog is a non-archive source under the provenance rule; no study-design change.

- Archive round 19 - Weight-space programming applications (issue #115): one entry,
  `archive/round19-weight-space-audit/2611.05341-nusrat-wsp-clinical-network-audit.md`,
  Nusrat & Nusrat 2026, "Weight-space programming for auditing clinical decision networks"
  (arXiv preprint, physics.med-ph/cs.AI, 2026-11-03). `[FT]` (read-paper full text): named the
  broken rule in 16/18 flawed networks (95% CI 67-97%), median 3 parameters changed; cleared 2/5
  healthy, found 1/3 hidden triggers; black-box testing found the confounds and shift faster; the
  authors bound it at "cannot certify that a network is correct". Verdict context: the only
  peer-reviewable record in the weight-editing wave, reads as obstacle removal, not a new general
  reasoning module; changes no acceptance criterion.
- Archive round 20 - Comparative transitive inference and its controls (issue #74): ten entries in
  `archive/round20-comparative-ti/`, the comparative-TI evidence the central analogy leaned on but
  never carried. Machine rule-reasoning benchmarks (CLUTRR, arXiv:1908.06177, EMNLP 2019;
  RuleTaker/Entailment Bank, arXiv:2002.05867, IJCAI 2020; PrOntoQA, arXiv:2210.01240, ICLR 2023),
  machine TI diagnostics (arXiv:2410.20200 EMNLP 2024; arXiv:2506.04289; arXiv:2611.00387), and
  human/animal TI baselines with the paired-associate critique (Frank 2005 PMID 16248338;
  Vasconcelos 2008 PMID 18423898; Moses 2006 PMID 16503340; Jensen 2017 PMID 28333486). All
  provenance verified against arXiv abstract pages and the PubMed/Crossref records; no `[FT]`
  (abstract-level). Context and control, not machine evidence for the thesis. Reconciles the INDEX
  question-analogy line and the former line-458 animal-cognition exclusion.

#### Changed

- `docs/next-investigations.md`: new finding "the E = 192 ladder ceiling is class-tied and
  firing-state dependent" folding rounds 42, 44 and 46: the round-23 cap-truncation record does not
  transfer across classes (11/11 flash-class archive versus 10/11 and 2/11 delivered on the 27B
  class, same 11 items), delivery under a fixed cap is a function of no-repetition instruction
  obedience not depth, and the output-policy knobs move the delivery surface without reclaiming
  budget (completion ratios 1.1255 / 0.6756 / 1.0237; bounded knob worst at 6/11, 1.3089 over the
  ban). Sharpens the 2026-10-16 budget-limited finding: a truncated verdict is a class-and-firing
  statement, not a depth ceiling, and must not enter `d*`. Closes #108.
- README.md Status and Layout: nightly program restated verifiably as "run to round 46 (30 archived
  round records on main)" (was "nine merged rounds"), with the class-tied E = 192 reclassification;
  archive counts 130/17 to 141/19 (also root AGENTS.md and archive/AGENTS.md); next-investigations
  Layout row updated.

#### Fixed

- Errata per issue #113 (forward-only; no scored result changes, wording and coverage level only):
  round 24's depth arm reproduces round 21's ~29 tok/hop at 4x higher fact load, not "12x lower"
  (E = 96 vs E = 24), in `research/nightly-2026-10-25-0405/README.md` and the 2026-10-25 CHANGELOG
  entry; round 31's unsupported GGUF format attribution for the flash-next class dropped (its
  round-22 record names no format) and its 0.0 distractor-mention signature re-attributed to the
  closed trace channel (structural, answer-level only); round 33's transport accounting corrected
  to 38 of 40 calls (1 health + 36 prompt dispatches + 1 disclosed retry, one TimeoutError) with
  the rate on one declared basis (13.9 tok/s aggregate over 57.2 min, ~6.9 per stream at
  concurrency 2); round 37's R5 re-stated - with the trace channel closed the 0.0 ratio is
  structural, not a measurement of the non-enumerating signature; round 42's drift-control claim
  re-stated to what the selftest executes (round-trips the literal body dict; does not inspect the
  inherited request-body construction; byte identity against the inherited transport holds per
  recomputation).
- Issue #105 in-repo re-attribution: round 38's load-axis resolvable verdict annotated as measured
  against the zero-trace 27B deployment (round 40's trace-exposing firing does not reproduce it
  under the N6 guard: delta -18.549 against the union floor q99 of 26.742, not resolvable), and
  the trace-exposure census added to the `research/AGENTS.md` local contracts (field census in
  every round's `raw.jsonl` from round 40 onward; trace claims must state the exposure setting of
  each side; a zero-trace claim is an answer-level claim only; class-level trace statements need a
  same-class pair with the channel exposed on both sides).
- Fourth CI check, the serving-id guard (issue #85, owner go 2026-11-04): `scripts/check_serving_ids.py`
  (stdlib, `--selftest` negative control) scans every tracked file for endpoint serving ids - host:port
  literals (RFC 5737 documentation ranges exempt for the sanitizer fixtures), lowercase GGUF model file
  names, and quantization-tagged deployment labels - wired into `.github/workflows/ci.yml` as the
  `serving-id guard (endpoint leak)` job so a leaked serving id fails at PR time instead of at weekly
  review. Root AGENTS.md CI and local-parity lists updated to four checks.


### 2026-11-03

#### Added

- Nightly research round 44 (issue #65; serves #71, #100, #105; refs #94, #73, #65, #108):
  `research/nightly-2026-11-03-0236/` is the flash-class firing of the output-policy knob that
  round 42 deferred and round 41 lost - the same 11 round-23 cap-truncated items (S4 to S6 at
  E = 192) re-dispatched on a flash-next-class endpoint in modes A (archived prompt, 11), C
  (no-repetition one-liner, 11), B (ordering one-liner, S6 only, 5), plus 3 duplicate mode-A
  self-agreement dispatches and 1 census health call; 31 of the 40-call cap. Instrument: the
  round-42 script ported byte-identically except the gate schema, the gate question and a
  vendored `ROUND42_REFERENCE` (comparison constants transcribed programmatically from the
  round-42 archive with planted-slip selftest controls), so prediction values stay byte-equal
  across the two firings. Gate `8bbbb25c` (schema `round44-gate-v1`) frozen before dispatch.
  Result (tier `surfacing_only`): the ceiling is class-tied - mode A truncates 8/11 (archived
  11/11; round 42 on the 27B class: 1/11), the three escapes being the shortest traversals
  (P2/P2b miss by one item); mode C delivers 7/11, a strict superset of mode A's three, all
  correct, zero wrong, but the strict line 7/11 does not exceed the archived 8/11 loose line
  (P4 fails; paired McNemar b = 0, c = 4, p = 0.125); cost ratio C over A 0.6756 (P5 fails at
  the 0.50 ceiling, a partial re-claim, the opposite direction from round 42's 1.1255 measured
  on a ceiling-free firing); mode B 2/5 (P8 fails, the pre-reasoning ordering is not followed
  on this deployment). The mechanism is measurable for the first time (census open via
  `reasoning_content` on 30/30 dispatches, P7 floor 11/11, P6 drop 0.3467): delivery is an
  exact function of instruction obedience - all 7 obeying items suppress trace enumeration
  (distractor ratio 0.000 to 0.048) and deliver in 262 to 931 tokens, all 4 disobedient items
  keep enumerating (0.936 to 1.000) and truncate; disobedience is polarity-and-depth bound
  (arm F 4/4 obey; arm X 2/2 at k = 8, 1/2 at k = 12, 0/3 at k = 16). N2: 3/3 duplicate pairs
  byte-identical and token-identical (TARr 1.0; round 42's counter quirk re-attributed to its
  deployment). Transport: 87,190 prompt / 43,604 completion tokens, ~43.5 t/s single stream,
  1015.8 s wall, zero retries. State: **Executed**.

- Archive round 18, AI consciousness scepticism: anchor Seth/Block/Tononi *Nature* comment
  plus seven notes from the anchor's own reference list (Nagel 1974, Yu et al. 2015,
  Vallor 2024, Suleyman 2026, Turing 1936/37, McCulloch & Pitts 1943, Searle 2017), landed
  from the long-open round-18 branch. The entries were brought to the current entry format
  (Archived dates, Citation sections, filename id alignment); three further anchor targets
  (Seth's 2025 target article, Block's reply, the Ben-Zion safeguards comment) are recorded
  as planned entries, not yet archived. Archive now 130 entries in 17 rounds; count
  statements updated in the same commit.

#### Fixed

- Branch-cleanup merge debris in this file (from the PR #76/#72 squash batch): removed two stray
  diff3 base-marker lines left by conflict resolution, moved the round-8 section dated 2026-10-17
  back to its descending-date position after 2026-10-18, and renamed the same-day round-7 section
  to `### 2026-10-17 (second entry)` following the existing precedent. No entry content was added,
  removed, or reworded.


### 2026-11-02

#### Added

- Nightly research round 42 (issue #65; serves #71, #100, #105; refs #94, #73, #65):
  `research/nightly-2026-11-02-0218/` re-dispatches the 11 round-23 cap-truncated items (S4 to
  S6 at E = 192) on a 27B-class pool slot in three output-surface modes: A the byte-identical
  archived prompt as replication control (11), C a one-line no-repetition knob
  `Without repeating any fact, answer with exactly one word: yes or no.` (11), B the ordering
  knob on cell S6 only (5), plus three duplicate mode-A dispatches (the #100 self-agreement
  control) and one census health call - 31 of the 40-call cap, `max_tokens` 2048. The round-23
  instrument is imported, not re-implemented; the panel certifies digest-true against the
  archived `raw.jsonl` fail-closed; the declared record-only extension is the per-message field
  census (merge rule: `reasoning_content` if non-empty, else `reasoning`, else none) with a
  drift control; the control round-trips the literal body dict, so it certifies the literal
  rather than the inherited request-body construction (byte identity against the inherited
  transport holds per recomputation, issue #113). Gate `f67c0535` (schema `round42-gate-v1`) frozen before dispatch. Result: the
  replication control fails, and the non-transfer is the round's lead result (verdict tier
  `policy_artifact`): mode A truncates on 1/11 at the 2048 cap and delivers 10/11 (loose 10/11)
  against the archived all-11 cap-truncation record; mode C delivers 9/11 with all nine correct
  (0 wrong, above the archived 8/11 loose line and the 7/11 constant-no baseline, P3/P4/P4b
  hold); mode B delivers 3/5 (P8). The knob is not a budget re-claim: the C over A mean
  completion ratio is 1.1255 against the 0.50 ceiling (P5 fails) and the one-word constraint
  collapses the text floor (mean content 3.6 characters, P6/P7 text-existence fail on the floor
  although the distractor-ratio drop from the archived line is 0.8678). Self-agreement (#100):
  3/3 duplicate pairs byte-identical on content plus reasoning (TARr 1.0, N2) with the
  completion-token counter disagreeing within pairs (record-level counter quirk, reported).
  Census N1 open on the health call: the trace is supplied by the `reasoning` field on all 30
  dispatches (65,678 trace characters total), which the inherited scoring channel does not
  record (record-only divergence; answer-level claims unaffected). Transport: 87,190 prompt /
  26,123 completion tokens, about 50 t/s single stream, 9 min 49 s wall. Round 41 (flash class,
  2026-11-01 04:00) left no outtake; the cross-class knob comparison stays deferred. State:
  **Executed**.


### 2026-11-01

#### Added

- Nightly research round 40 (issue #65; serves #100, #71, #94, #73, #85):
  `research/nightly-2026-11-01-0204/` re-runs round 38's 12 digest-pinned panel (pair 0 of
  each of round 24's six (k, E) cells) on a 27B-class local endpoint whose health prompt
  exposed a non-empty `reasoning_content` field, where the class's two archived firings
  (rounds 31 and 37) probed with the identical inherited stack exposed none. 36 dispatches
  in three ABABA passes (P1 serialized, P2 paired-2, P3 serialized) + 1 health call, 37 of
  the 40-call cap, gate `b8fb56ee` (schema `round40-gate-v1`) written before any prompt,
  98-check selftest, zero retries, zero transport errors. Result: the 27B class's
  "zero-trace" status is a deployment property, not a class property - all 36 dispatches
  expose full reasoning via `reasoning_content` (631 to 4,233 characters, median 1,848)
  against bare 0-to-3-character answers, and even the visible surface differs from round 37
  (bare "yes"/"no" versus "\n\nyes"/"\n\nno", 0 of 12 content-only hash matches). The
  round-38 addendum's cross-class unmeasurability condition is met: full-text byte identity
  against round 38 P1 is a measured 0 of 12 (Wilson upper bound 0.242) with parsed-answer
  agreement 10 of 10 both-delivered. The round-38 load-axis class gap does not reproduce
  under the N6 guard once the 27B side exposes its channel (delta -18.549 tokens per fact
  inside the union floor q99 26.742; round 38's resolvable contrast was trace-exposing
  flash against the zero-trace 27B deployment), and billed-length variation within the 27B
  class is as large as the class difference (median relative deviation 0.2696 against round
  31 and 0.8593 against round 37, cross-class medians 1.48 to 3.32). New budget boundary:
  (8, 128) arm X truncates at 2048 in all three passes where rounds 31 (383), 37 (746) and
  flash (1,700) completed; delivery 33 of 36, all delivered answers correct, within-run
  byte-stable on every prompt (pooled TARr 1.0, zero token change). Predictions T1, T2,
  T3, T4, N1, N2, N3 pass; T5, N4, N5 fail. State: **Executed**.


### 2026-10-31

#### Added

- Nightly research round 38 (issue #65, tracker comment posted; serves #100, #71, #94, #73):
  `research/nightly-2026-10-31-0228/` holds one firing fixed and varies the conditions inside it,
  so the variance in an archived cell verdict is attributed instead of assumed. 12 digest-pinned
  prompts (arm F and arm X of the first matched pair of each of round 24's six (k, E) cells,
  selected by the archived order before any outcome) dispatched three times in one session in an
  ABABA order - serialized, then at the archived concurrency of 2, then serialized - 36 dispatches
  + 1 health call under the 40 cap, gate `eac3acca` (schema `round38-gate-v1`, 266-check selftest
  green, structural pin to round 24's corpus fail-closed) written before any prompt was spent.
  Result: **within the session the answer is byte-stable and the dispatch mode moves the trace but
  never the verdict**. Serialized-versus-serialized TARr 0.9167 (11 of 12 prompts byte-identical
  over 25 minutes); serialized-versus-batched TARr 0.875 with two prompts moving (D2 arm X
  1619 to 1913 tokens, +18.2 percent, returning to 1619 when serialized; L3 arm F +1.0 percent and
  *staying*, which is drift the ABABA bracket separates from the mode effect), TARa 1.00 in both
  within-run strata and 1.00 cross-class over 48 pairs. Noise floors now measured rather than
  assumed (0.99 quantile of each stratum's own propagated slope distribution): determinism 0.18
  tokens/fact and 1.50 tokens/hop, mode change 2.95 and 24.5, cross-firing up to 2.97 and 24.5 - so
  P2's 1.74x depth slope (43.25 against 24.875) is inside its own floor and no slope difference this
  round is certifiable as a change (N6). **What fails is delivery: the deepest load cell no longer
  delivers.** L3 arm X (`d548b1f9681c`, k = 8, E = 160) truncated at 2048 in all three passes with
  byte-identical output where rounds 24 and 33 delivered the same prompt's correct "no" at 2043
  tokens: the archived maintained status of (8, 160) sits on a 5-token margin out of 2048
  (0.24 percent of the budget), so the load ceiling is a statement about `max_tokens` and must be
  re-placed under the pre-registered 4096 before it can be quoted (#71, #12). Delivery 33 of 36,
  content-only accuracy 33 of 33 delivered correct, and the only answer disagreement anywhere is
  that one digest (cross-firing TARa 0.9286; delivered-only TARa 1.00 in all five strata).
  #100's acceptance criteria 1 and 2 land here: per-cell (TARr, TARa) and Wilson intervals on both
  denominators (per item n = 2, e.g. [0.342, 1.0] for a perfect cell, [0.095, 0.906] for L3; per
  dispatch n = 6), plus flip rates propagated to a six-item cell - at least one delivery flip on a
  re-run 0.36 (0.62 at the interval's upper bound), at least one material length move 0.13 (0.40).
  Cross-class: the load-axis gap is resolvable against both classes' floors (-13.6 and -16.6
  tokens/fact against a union floor of 12.41) - measured against the zero-trace 27B
  deployment; round 40's trace-exposing 27B firing does not reproduce it under the N6 guard
  (delta -18.549 against the union floor q99 of 26.742, not resolvable; re-attribution in
  research/nightly-2026-10-31-0228/README.md, issues #105/#120) - while the depth-axis gap
  is not (+43.8 and -51.1
  against 148.07, the other class's single-pair floor exceeding the class difference). P1 reproduces
  round 24 byte-for-byte on 11 of 12 prompts and 30 of the 36 dispatches match it, against 0 of 36
  for the other class. Zero retries, zero transport errors, throughput 5.5 to 67 tok/s within one
  session (wall clock is transport, reported as such). State: **Executed**.


### 2026-10-30

#### Added

- Nightly research round 37 (issue #65, tracker comment posted; serves #100, #94, #71,
  #73): `research/nightly-2026-10-30-0400/` re-runs round 31's digest-pinned (k, E)
  frontier grid on the same endpoint class (a 27B-class local model under NVFP4
  quantization, vLLM serving, multi-token-prediction speculative decoding), with round
  33's retest instrument retargeted to round 31's archive (gate `b90335f1`, schema
  `round37-gate-v1`, 992-check selftest, 37 of the 40-call cap, zero transport errors).
  Result: the single-run surface of round 31 does NOT repeat on its own class - the
  (16, 96) turnover cell is now maintained (6/6, all correct, zero truncations grid-wide),
  the delivery pattern moves 35 of 36 (round 31's single silent prompt delivered at 803
  tokens), the per-prompt length structure is not repeatable (Spearman 0.17, one of 36
  token-identical) and the per-hop cost slope falls outside its declared band (-9.48
  against -27.13, band [-54.26, -13.565]), while the answers (35/35 agreement, 36/36
  correct) hold; the "non-enumerating style (distractor-mention ratio 0.0) hold" half of
  this sentence is answer-level only, the ratio being structural under the closed trace
  channel (erratum in research/nightly-2026-10-30-0400/README.md, issues #113/#120). The
  round-31 cross-class cost-law conclusion is therefore not separable from this class's
  run noise; the archived (16, 96) ceiling now stands on two agreeing runs on the
  flash-next class and two disagreeing surfaces on this class. State: **Executed**.


### 2026-10-28

#### Added

- Round 33 nightly probe `research/nightly-2026-10-28-0400/` (issue #65): the first
  test-retest measurement of the nightly frontier instrument itself. Round 24's (k, E) grid
  re-run byte-identically (36 digest-pinned prompts, temperature 0, gate `979585cd`) on the
  flash-next class that produced it, three days later: all seven declared predictions pass.
  The six cell statuses repeat (five maintained, D2 inconclusive through one 2048-token
  truncation on the *same prompt digest* as round 24's), 35 of 35 delivered answers agree,
  the delivered/silent pattern is identical at 36 of 36 prompts (McNemar b = c = 0), the cost
  law reproduces (+7.686 tokens/fact against +7.885, +29.563 tokens/hop against +29.363,
  ratios 0.974 and 1.007), the grid-mean distractor-mention ratio is identical (0.8922), and
  32 of 36 completions are token-for-token identical (Pearson 0.995, Spearman 0.9938, median
  deviation 0, one item +16.9%). Consequence for #71: a single-run n=6 verdict on this class
  is a repeatable measurement, and round 31's cross-class cost-law conclusion is now bounded
  by a measured noise floor (run-to-run slope ratios 0.97 and 1.01 against cross-class ratios
  -0.76 and -0.92), not merely asserted. Independent audit of round 31's published slopes from
  its archived per-prompt lengths: -6.010357 and -27.125 (refs #71, #94, #65).

#### Changed

- Nightly protocol gap filed as issue #100 (round 33): neither the study design nor the M2
  inference harness (#5) records an identical-prompt self-agreement control, so no archived
  cell verdict can separate measurement from decoding noise; the fix is a repeated identical
  run per cell reported as raw-output and parsed-answer agreement, per-cell Wilson intervals,
  and a McNemar-style paired test against the archived run (prior art arXiv:2408.04667).

### 2026-10-27

#### Added

- Nightly research round 31 (issue #65, tracker comment posted):
  `research/nightly-2026-10-27-0439/` cross-class replication of the round-24 six-cell
  (k, E) bisection grid on a new endpoint class (a 27B-class local model under NVFP4
  4-bit floating point quantization, vLLM serving, multi-token-prediction speculative
  decoding), on byte-identical prompts digest-pinned to the round-24 flash-next archive
  (all-cell fail-closed anchor, gate `8d9c445f`, schema `round31-gate-v1`). Result: the
  frontier structure transfers verbatim - maintained through (k = 8, E = 160), turnover
  at (16, 96) reproduced by the same single arm-X truncation at 2048 (5/6 delivered and
  correct, answer field silent), zero wrong answers, 35/35 cross-class answer agreement.
  P1 fails as declared (the k = 16 turnover is shared across classes, not a flash-next
  artifact); P4 fails on both axes: the enumeration cost law is not class-invariant
  (per-fact slope -6.01 vs round 24's +7.89; per-hop slope -27.13 vs +29.36, both outside
  the declared [0.5x, 2.0x] band and both negative), with the distractor-mention ratio
  0.0 in every cell vs 0.68-1.00 on the flash-next class: this class does not enumerate
  the irrelevant components, and the load insensitivity is a 27B-class property
  (consistent with round 22's load-free-to-240 behavior), not a quantization artifact.
  State Executed, n = 6 per cell exploratory (refs #71, #94, #78, #73, #65).

### 2026-10-25

#### Added

- Nightly research round 23 (issue #65, tracker comment posted; serves #71, #94, #78):
  `research/nightly-2026-10-25-0205/` walks the (hop depth k, fact count E) frontier on a
  flash-next-class local endpoint - a monotone staircase S1..S6 in which consecutive cells
  change exactly one axis: (4,24), (4,96), (8,96), (8,192), (12,192), (16,192), 18 matched
  pairs, 36 prompts + 1 health call under the 40 cap. S1 and S2 are anchored by pool blob
  and prompt digest to round 21's k = 4 level and round 22's E = 96 level, so the walk is a
  continuation of both archived single-axis curves rather than a new grid; the anchors are
  fail-closed (gate and probe refuse on mismatch, a tamper control asserts the refusal).
  Result: the frontier is inside the walk - first non-maintained cell (k = 8, E = 192),
  `budget_limited` at (12,192) and (16,192), maintained at E <= 96 for k = 4 and k = 8 - and
  the failure is surfacing, not correctness: 25 of 25 delivered answers are correct, zero
  wrong answers, all 11 failures `length` truncations at 2048 with the answer field silent.
  The three declared readouts diverge for the first time in this archive (#94): 25/25
  content-only, 28/28 delivered-or-strict, 33/36 under the archived loose fallback, whose
  three false rescues are all instruction-echo tokens from the prompt's own "yes or no"
  phrase; 10 of the 11 fallback tokens on silent cells are "no" (baseline 0.50). This class
  shows no enumeration switch (3.98x output growth, distractor-mention ratio 0.51..0.64 at
  192 facts) where round 22's 27B class measured 0.97x and 0.016 at 240. Discordance b = 4,
  c = 1, exact McNemar p = 0.375 (directionally the fragile negative arm, not separable at
  18 pairs). Gate `f324feda` written before any prompt (schema `round23-gate-v1`, 921-check
  selftest green, no cell flagged on either pool), zero retries, zero transport errors.
  State: **Executed**.


### 2026-10-25 (second entry)

#### Added

- Nightly research round 24 (issue #65, tracker comment posted; serves #71's two named next
  steps): `research/nightly-2026-10-25-0405/` bisects the (k, E) frontier on the flash-next-class
  local endpoint - load arm at fixed depth k = 8 through E in {112, 128, 160} and depth arm at
  fixed safe load E = 96 through k in {12, 16}, 3 matched pairs per cell (36 prompts + 1 health
  call, gate `85e70f3f` written before dispatch, fail-closed blob/digest anchor of cell L0 to
  round 23's maintained S3 level). Result: the load arm is maintained all the way to E = 160
  (24/24 delivered and correct), narrowing the k = 8 frontier to (160, 192), while the depth arm
  turns over at (16, 96) (5/6 delivered, one truncation with the answer field silent) - so E\*
  shrinks as k grows and the ceiling is a joint (k, E, budget) surface, not a load-only curve;
  zero wrong answers grid-wide, no enumeration switch (mention ratio 0.68-1.00), and cost laws
  +7.89 tok/fact at k = 8 and +29.36 tok/hop at E = 96 (the depth slope reproducing round 21 at
  4x higher fact load) place the silence onset in the upper tail of the enumeration-length
  distribution, not its mean. State: **Executed**; exploratory; every ceiling conditional on the
  2048-token cap.

### 2026-10-24

#### Added

- Nightly research round 22 (issue #65; serves #71 load axis, #78 matched pair, #94 readout
  stack, #73 transport): `research/nightly-2026-10-24-0405/` measures the **load axis at constant
  hop depth** on a 27B-class local endpoint - k = 4 fixed, facts E in {24, 48, 96, 144, 192, 240},
  3 graphs per level, each graph queried twice over the *identical* fact list (arm F forward,
  gold yes; arm X cross-component, gold no), so the polarity contrast is unconfounded and the
  shared-content invariant of #78 criterion 1 is asserted per dispatched pair with a planted
  cross-item control. Gate `7afc9cc5` written before any prompt (355-check selftest green); the
  leak battery runs on both the 40-candidate pool and a paired pool matching the dispatched
  construction, no cell flagged; fail-closed anchor to round 21 (E = 24 pool blob and three arm-F
  prompt digests equal the PR #95 archive). Result: **E\* >= 240, no turnover** - 36/36 cells
  answered in the answer field, 36/36 correct, every level `maintained`, zero truncation, and
  **18/18 matched pairs with both members correct** (exact McNemar b = c = 0). Two failed
  predictions carry the finding: mean completion at E = 240 is 0.97x the E = 24 mean (declared
  floor 3.0x, slope -0.53 tokens per added fact while prompt tokens rise 14.86 per fact), because
  this class abandons enumeration above ~100 facts (distractor-entity mention ratio 1.00, 1.00,
  1.00 then 0.34, 0.18, 0.016); and E = 240 stays `maintained`, so with round 21's constant-load
  result the ceiling is **two-dimensional in (k, E)**, not a curve in either axis alone. The
  three anchored prompts reproduce round 21's delivered answers 3/3 at ~15% fewer tokens.
  Transport disclosed in `research/nightly-2026-10-24-0405/transport.json`: the assigned pool slot
  was generation-hung (0.3 tokens/s) and the round rotated to the pool's next generation-healthy
  slot; the health-probe budget was lowered to 256 tokens before the first prompt; `aggregate()`
  was patched after all 36 cells were archived and recovered at zero prompt cost under the
  gate-hash-guarded resume. 36 grid prompts of a 40 cap, zero retries. State: **Executed**.

### 2026-10-24 (second entry)

#### Added

- Nightly research round 21 (issue #65, tracker comment posted; serves #71 criterion 2 / option 2
  and #94): `research/nightly-2026-10-24-0205/` runs the constant-load depth arm that round 8
  designed but never measured (its probe died on transport failure after 15 of 40 prompts):
  E = 24 facts fixed, hop depth k in {2, 3, 4, 6, 8, 12}, C = 24/k disjoint directed paths,
  6 items per depth, 36 prompts + 2 health calls of the 40 cap, temperature 0, on a
  flash-next-class local endpoint. The #94 readout stack (content_only / loose_fallback /
  delivered_or_strict) is declared before dispatch, with the strict rule and echo test vendored
  verbatim from round 19 and asserted by `--selftest` (323 checks); the vendored rule reproduces
  round 19's archived control exactly (13 of 36 kept, all gold-agreeing). Result: **36 of 36
  cells answered in the answer field and 36 of 36 correct at every depth under all three
  readouts; every depth `maintained` (Wilson lb 0.6097), d\* >= 12, no turnover within the grid
  at constant load** - the round-19 negative-arm surfacing failure is therefore a joint
  prompt-load x budget effect, not depth per se. Declared P3 fails honestly: mean completion
  tokens grow 2.22x from k = 2 to k = 12 at constant load (+29.1 tokens/hop), so depth costs
  generation, not within-grid correctness; P4b is vacuous (the answer field never went silent).
  Gate `d39ceb84` (schema `round21-gate-v1`): leak battery on the whole 40-item pool per cell, no
  cell flagged (best 0.70 vs threshold 0.725); constant load visible in the tokenizer (mean
  prompt tokens 434.8..440.8). State: **Executed**, exploratory (6 items per depth, one class).
  The 2026-10-23 04:00 firing (round 20) left no record; disclosed on #65.

### 2026-10-23

#### Added

- Round 19 nightly probe `research/nightly-2026-10-23-0200/` (issue #65): the budget
  ladder at fixed depth on the repaired ladders family - the nine level-24 cells
  (F1, R1, X, three items each) at `max_tokens` 256, 640, 1280, 2048 on a
  flash-next-class local endpoint, prompt sha256 paired fail-closed to the round-15
  and round-17 archives (9 of 9 each) before any prompt spent. Surfacing is monotone
  in budget but arm-specific: F1 surfaces 0, 0, 3, 3 cells (all six surfaced answers
  correct), R1 and X surface 0 of 3 at every budget up to 2048; answer-field-only
  accuracy is 6 of 36 while the declared parser reports 9 of 9 answered at every rung
  including 256 tokens. Post-hoc readout control: the reasoning-fallback token is
  "no" in 34 of 36 records and its accuracy 24 of 36 equals the constant-"no"
  baseline exactly; a strict commitment rule keeps 13 of 36 and all 13 agree with
  gold (F1 7, R1 6, X 0 at every budget). Consequence recorded: at k = 24 on this
  class the traversal-versus-connectivity discrimination was carried by fallback
  tokens, while the same grid on the 27B class answers R1 from `content` (refs #71,
  #78, #73, #65).

#### Fixed

- Round 19 record, self-audit against the archives (refs #65): the P5 pairing claim is narrowed to
  declared answers (9 of 9, exact McNemar p = 1.0) - cell-level completion-token reproduction is
  not testable because the round-17 archive stores no per-cell counts (gate field
  `round17_completion_tokens` null); and the 0.457 mid-stream commitment median is attributed to
  round 17, which measured it, instead of to this round. No measurement, gate, `raw.jsonl` or
  `summary.json` changed. The same corrections were applied to the round-summary comment on #65,
  the PR #93 description and issue #94 (rescue counts restated per round: 7, 0, 17, 1 for
  rounds 15, 16, 17, 18).


### 2026-10-22

#### Added

- Round 18 nightly probe `research/nightly-2026-10-22-0400/` (issue #65): the
  round-17 fixed-budget depth curve (repaired ladders family, k = 24, 32, 48,
  `max_tokens = 2048`) mirrored on a 27B-class local endpoint, on the
  byte-identical 36-cell grid, with the level-24 cells anchored to the
  round-16 archive (12 of 12, fail-closed) and every cell paired cross-class
  to the round-17 archive (36 of 36, fail-closed) before any prompt spent:
  29 of 36 cells answered, 29 of 29 correct - budget turnover confined to the
  X arm at k = 24 (0 of 3 there, 1 of 3 at 32 and 48, all seven truncated
  cells dying at full expected-traversal coverage), no correctness turnover;
  the declared answerability-decay prediction fails honestly (0.75 / 0.833 /
  0.833). The cross-class delta on the identical grid is exactly the seven X
  cells the flash-next class answered via the reasoning fallback and this
  class truncated; this class is far more token-efficient where it answers
  (R1 453 vs 1717 tokens, positive-arm token law -61.9 + 22.0k vs -50.8 +
  33.1k, one reasoning rescue vs 17) and the temperature-0 anchor rerun is
  token-identical on all twelve L24 pairs (refs #71, #78, #73, #65).
- Round 17 nightly probe `research/nightly-2026-10-22-0200/` (issue #65): the
  fixed-budget depth curve on the repaired ladders family, extended to
  k = 24, 32, 48 at `max_tokens = 2048` on a flash-next-class local endpoint,
  with the k = 24 level cell-paired to round 15 by prompt sha256 (12 of 12,
  fail-closed before any prompt): 36 of 36 cells answered, 36 of 36 correct -
  no answerability or correctness turnover inside k = 48; the declared
  answerability-decay prediction fails honestly. Budget pressure lands on the
  negative arms: 17 of 36 cells hit the 2048 ceiling (all nine X cells at every
  level), every one rescued by a yes/no committed mid-trace (median position
  0.457 of the stream), so at this budget the scarce resource is the
  answer-surfacing path, not reachability; positive-arm completions fit
  -50.8 + 33.1k tokens (r = 0.845), under half round 6's open-budget slope -
  correct answers without full recitation. Anchor rerun: 12 of 12 answers agree
  with round 15 at temperature 0. Adjacent literature framed at abstract level:
  the coupling tax (arXiv:2605.07686) and budget-exhaustion non-convergence
  (arXiv:2607.21433) (refs #71, #78, #73, #65).


### 2026-10-21

#### Added

- Round 15 nightly probe `research/nightly-2026-10-21-0200/` (issue #65): the
  matched-pair traversal grid at k = 12, 16, 24 run for the first time on the repaired
  ladders family (component isomorphism, issue #69, merged 2026-10-20), on a
  flash-next-class local endpoint: 36 of 36 cells follow the directed-traversal oracle,
  the connectivity oracle fails exactly the nine reverse cells, exact McNemar shows zero
  discordant pairs in both matched families. Corpus pinned by generator sha256 and blob
  hashes, declared not cell-paired to the pre-repair rounds 10/11/14. All seven
  2048-token truncations land on negative arms (six at k = 24) with the answer already
  emitted in the reasoning trace: the scarce resource at k = 24 is the output budget,
  quantifying round 6's "budget, not depth" per arm (refs #71, #78, #69).
- Literature update recorded on issue #71 (issue #65 round 15 comment): quantization
  versus multi-hop reasoning is no longer an evidence vacuum (arXiv:2602.13595,
  arXiv:2606.00206, arXiv:2606.25519, arXiv:2504.04823; ACL 2026 MixKVQ), so
  quantization moves from uncontrolled variable to demonstrated confound for
  cross-endpoint d* placement; no published traversal-specific d* result exists.
- Round 16 nightly probe `research/nightly-2026-10-21-0400/` (issue #65):
  cell-paired cross-class probe on the repaired ladders family - round 15's corpus
  run byte-identically on a 27B-class local endpoint (the pool slot round 14 measured
  pre-repair), compared cell by cell against the round-15 archive: 33 of 33 answered
  cells correct, the traversal oracle matches all 36 cells under the disclosed
  default-match convention, and the first cell-paired cross-class comparison on the
  repaired family shows 33/33 answer agreement with zero discordant pairs (exact
  McNemar p = 1.0). The only cross-class delta is the X cells at k = 24: truncated
  but rescued via the reasoning trace in round 15, unanswerable within 2 x 2048
  tokens on this class (light-thinker profile, flat latency, all answers from
  content). Cell pairing verified by per-cell prompt sha256 before any prompt spent
  (refs #71, #78, #65).



### 2026-10-20

#### Added

- Nightly research round 14 (issue #65, tracker comment posted; serves #71 depth-ceiling
  placement): `research/nightly-2026-10-20-0400/` replicates the round-11 matched-pair
  traversal grid (k = 12, 16, 24; nine matched items x four arms = 36 cells; byte-identical
  prompts, prompt_sha256 identity asserted in the gate against the committed round-11 raw
  archive `round11_reference_raw.jsonl`) on a 27B-class local endpoint. Result: 36/36
  cells follow the directed-traversal oracle (connectivity fails exactly the nine R1 cells,
  0 discordant McNemar pairs in both families), and the verdict is cell-identical to the
  flash-class round-11 run (36/36 cells agree), so on this corpus the traversal signature
  is not a property of the flash class; completion style is class-dependent (full interior
  chain recitation in 18/36 completions vs 36/36 at the flash-class slot, mean completion
  tokens 407.1, max 853, no truncation at 2048). Gate written before any prompt (schema
  `round14-gate-v1`, 66-check selftest green); 37 endpoint calls under a 40-attempt cap,
  zero retries. State: **Executed**; the round-11 independent-verifier standard is deferred
  this round and disclosed in the round README.


### 2026-10-19

#### Added

- Archive round 17, mechanistic interpretability review: 1 entry in
  `archive/round17-mechanistic-review-2026/` (Sawant & Krejčí 2026, arXiv:2607.07316,
  scoping review, preprint), ingested on owner direction with focus on section 3.8
  "Emergent Symbolic Reasoning Mechanisms", full-text verified (`[FT]`): deduction
  heads on tree path-finding (Brinkmann et al., arXiv:2402.11917) and the Yang et al.
  ICML 2025 three-stage symbolic architecture (symbol abstraction, symbolic induction,
  retrieval). Verdict: +/- mechanism - strengthens the circuit-forms line (Nanda,
  Olsson), does not meet the acceptance criteria (survey, task-trained or undisclosed
  models); overall verdict unchanged. Archive now 122 entries in 16 rounds; count
  statements updated in the same commit.
- Automated repo-round family under tracker #83 (runners live outside this repository,
  public-only rule): daily PR review at 06:30 (skill-verified validation of open PRs
  plus the 3 required CI checks, merge-if-green), weekly maintenance Sun 05:00 (branch
  hygiene, deep skill-verified PR pass), weekly doc collection Sun 08:00 (intro pages
  synced via the DOX closeout rules), weekly issue audit Sun 09:00 (open issues
  validated against in-repo knowledge). The merge gate is unchanged: every change
  reaches main via branch + PR with all 3 CI checks green; agents never push to main
  and never touch .github or the ruleset.

- Nightly round 11 research record (`research/nightly-2026-10-19-0200/`, issue #65,
  refs #71, #73): a matched-pair probe at depths k = 12, 16, 24 on nine seed-generated
  ladder items (levels beyond the shipped grid, generator hashes pinned in the gate)
  replicates the round-10 traversal verdict: 36/36 cells match the directed-traversal
  oracle, the undirected-connectivity shortcut fails all nine reverse cells, exact
  McNemar shows zero discordant pairs in both matched families, and all 36 completions
  recite the full interior chain. The endpoint is a flash-next-class slot of the local
  pool, a distinct slot from round 10's (same public model family; not a quantization
  comparison).
  Transport hardening: 37 endpoint
  calls under a global 40-attempt cap, zero retries, per-attempt `finished_at`
  timestamps close the named open item of #73. The probe script fixes three round-10
  verification findings instead of copying them (true null support bounds, two-sided
  exact nulls for gate firing, attempt-capped retries) and its `--selftest` passes
  50 checks. Verification record: `docs/review-rounds/nightly11-2026-10-19.md`
  (byte-identical regeneration of gate and summary; seven documentation errata corrected;
  state Executed and Reproduced at the analysis level).


- Nightly round 11 research record (`research/nightly-2026-10-19-0200/`, issue #65,
  refs #71, #73): a matched-pair probe at depths k = 12, 16, 24 on nine seed-generated
  ladder items (levels beyond the shipped grid, generator hashes pinned in the gate)
  replicates the round-10 traversal verdict: 36/36 cells match the directed-traversal
  oracle, the undirected-connectivity shortcut fails all nine reverse cells, exact
  McNemar shows zero discordant pairs in both matched families, and all 36 completions
  recite the full interior chain. The endpoint is the pool's `qwen38-flash-next` slot, a
  distinct slot from round 10's (same public model family; not a quantization comparison).
  Transport hardening: 37 endpoint
  calls under a global 40-attempt cap, zero retries, per-attempt `finished_at`
  timestamps close the named open item of #73. The probe script fixes three round-10
  verification findings instead of copying them (true null support bounds, two-sided
  exact nulls for gate firing, attempt-capped retries) and its `--selftest` passes
  50 checks. Verification record: `docs/review-rounds/nightly11-2026-10-19.md`
  (byte-identical regeneration of gate and summary; seven documentation errata corrected;
  state Executed and Reproduced at the analysis level).


### 2026-10-18

#### Added

- Nightly round 9 (issue #65, `research/nightly-2026-10-18-0200/`): the round-8
  constant-load grid re-run on the faster assigned endpoint with the #73 transport
  hardening (pre-grid health check, sequential dispatch, per-item 600 s deadline with one
  retry, incremental fsynced raw archive, empty completions classified `transport_failure`
  with error class and never `no_answer`, per-arm 3600 s budget). The probe completed:
  40/40 answered, 40/40 correct, 0 transport failures, all first attempt. No turnover to
  arm-L `k = 12` (6/6 at every depth, Wilson lower bound 0.6097 above the 0.60 floor),
  so `d* = 12` within the declared grid, i.e. `d* >= 12`; arm X descriptive 2/2 at
  `k = 16` and `k = 24`. Budget replay: 25/40 items unreachable at 256 tokens (median
  completion 404 tokens), 18 at 512, 2 at 1024, 0 at 2048, and every reachable answer is
  correct (truncation cliff, not reasoning cliff). The three items that survived round 8's
  transport failure answer correctly on the byte-identical stream. #73 acceptance met
  (arm ran; the empty-completion and deadline paths are covered by selftest controls 10
  and 11). `const_load_depth.py` is a self-contained re-implementation (stdlib only, 15
  selftest controls including stream identity against round 8's published gate record).
- Round-9 literature verification posted to issue #74 (free scholarly APIs only): CLUTRR
  (arXiv 1908.06177) verified with venue EMNLP 2019 (ACL Anthology D19-1458); the
  RuleTaker (pinned arXiv 2301.07330) and PrOntoQA (pinned arXiv 2203.14238) arXiv IDs
  in #74 point at unrelated papers (FPANet and a Vicsek-model paper respectively) and
  neither paper resolves in arXiv, Crossref, or OpenAlex (OpenReview-only, forum
  unresolvable from this environment); verified animal transitive-inference primary
  Gazes, Chee and Hampton 2012, J. Exp. Psychol. Animal Behavior Processes 38(4):331-345,
  DOI 10.1037/a0030306.

- Nightly round 10 (04:00 slot, issue #65): matched-pair probe of traversal versus undirected
  connectivity in `research/nightly-2026-10-18-0400/` (`matched_pair_probe.py`, `gate.json`,
  `raw.jsonl`, `summary.json`, `README.md`). The shipped corpus is shown to be unable to separate the
  two strategies: across all 1500 items there are 0 queried pairs where connectivity and directed
  reachability disagree, and 5 direction-blind rules reproduce every gold label at 1.0000
  (`same_component`, `undirected_connectivity_only`, `target_is_fact_target`,
  `endpoint_out_degree_zero`, `chain_len_matches_level`; the last is a metadata leak, since item
  `chain_len` equals `level` for gold-yes items). A 9-item matched corpus built by re-querying real
  shipped items at k = 4, 6, 8 (forward interior, reverse, forward shifted, cross-component terminal)
  has 9 disagreeing cells, matched-pair invariants enforced as fatal checks, and a 15-rule
  direction-blind battery whose best rule reaches only 0.7500, so the corpus is discriminating while
  the shipped one is not. Probe: 36 prompts, 36/36 answered, 0 transport failures, 0 truncations,
  every arm 9/9; exact McNemar 0 discordant pairs in both families; the answer pattern matches the
  directed-traversal oracle on 36/36 cells and 9/9 items and the connectivity oracle on 27/36 cells
  and 0/9 items. Verdict: the endpoint traverses the chain rather than answering from component
  membership. This defeats the blocking half of #77 criterion 4 for probing (a matched-pair probe does
  not have to wait for the generator repair) without cleaning the shipped corpus, which criterion 3
  still owns. Exact label-shuffle nulls throughout, no Monte Carlo; significance separated from
  competence (`same_component` reaches p 1.953e-03 on the matched corpus at only 0.7500 accuracy).
  Literature arm: CLUTRR 1908.06177, ProofWriter 2012.13048, Soft Reasoners 2002.05867, PrOntoQA
  2112.09054, Greedy Reasoners 2210.01240, OOD deductive capacity 2305.15269, Explicit Planning
  2303.15714, Verifier-Guided Proofs 2205.12443, PRover 2010.02830, NeuBAROCO 2306.12567, Hypothesis
  Search 2309.05660, Neural Theorem Provers 1906.06805; the seven IDs earlier rounds mis-pinned are
  recorded as wrong. As first published 8 of those 12 titles did not match the arXiv record and the
  entry claimed RuleTaker's own ID was unconfirmed; both were corrected the same day by the independent
  verification pass recorded below. Honest disclosure: the first execution of this round was destroyed by
  a verifier subagent that switched the shared primary worktree to `main`, and everything published is
  from a single re-execution (see the round README limits section).

#### Fixed

- Independent verification of nightly round 10 (`docs/review-rounds/nightly10-2026-10-18.md`): every
  quantitative claim in `research/nightly-2026-10-18-0400/README.md` recomputed from `gate.json`,
  `raw.jsonl`, `summary.json` and `items/ladders/` with independent union-find, BFS, exact
  `Fraction`-based hypergeometric and convolution nulls, Wilson interval, and McNemar implementations.
  All headline numbers reproduced, and `--gate` plus `--analyze` regenerate `gate.json` and
  `summary.json` byte-identically in a sandbox. Corrections landed in the round README: the selection
  rule is 3 usable items per level, not one; the arm notation is off by one (F1 is (p_1, p_k), R1 is
  (p_k, p_1), F2 is (p_2, p_{k+1})); "15 rules that cannot express edge direction" is overstated, since
  reversing every edge changes 5 of the 15; the rule nulls are one-sided upper tails, and the two-sided
  matched p for `same_component` is 3.906e-03, above the 3.333e-03 Bonferroni bar, so the 0.90 accuracy
  bar is what makes the corpus discriminating; shipped p 0.0 is an underflowed float for an exact tail of
  about 10^-450; `gate.json` records `null_min_hits` wrong for 12 rules and `null_max_hits` wrong for 3
  (the true support is [|a + y - n|, n - |a - y|]), which cannot be retrofitted because the gate hash is
  embedded in every `raw.jsonl` record and in `summary.json`, so the fix is owed with a fresh gate under
  #77; the 10.2 s health check, the 745.8 s probe wall clock, the 37-to-73 prompt range and the "two real
  bugs found by those controls" claim are runner-side statements no artifact carries; the literature table
  is rewritten with API-resolved titles, authors and venues, 2002.05867 is identified as the RuleTaker
  paper, its venue is IJCAI 2020 rather than the unsupported "TACL 2021", and "Language Models with
  Rules" plus "Deriving Rules from Language Models" are recorded as unverified because no arXiv record
  carries either title. The same corrections were published in place on the forge threads where round 10
  had already posted them (the PR #80 description and comment, and issues #65, #73, #74, #77 and #78) rather
  than as new issues; the PR description was corrected by prepending a dated corrections section and
  leaving the original claim record below it. Issue #73 additionally received the round-10
  transport record as the artifacts carry it, plus the proposal that future rounds write `started_utc`
  and `finished_utc` into `summary.json` so that wall-clock claims are archive claims rather than log
  claims.
- `matched_pair_probe.py --selftest` now passes 45 of 45 and exits 0. As shipped by round 10 it reported
  44 of 45 and exited 1: one check asserted `null_sd == 0.0` and `p_exact == 1.0` for the
  `same_component` shipped null, whose true standard deviation is 19.370824 and whose exact tail
  underflows to 0.0, and a second check was labelled "0 discordant pairs" over an assertion of 9. Both
  were defects in the test, not in the analysis; the bound formulas in `exact_null_shipped` are left
  unchanged on purpose and now carry a comment recording the correct support for the round that re-runs
  the battery with a fresh gate hash.

#### Changed

- `docs/agent-execution.md` section 5 gains two verification-conduct rules, both learned from this
  round's verification pass: a verifier is read-only against the worktree under verification (it writes
  only outside it, never edits a tracked file, never commits or pushes, and never runs `git checkout`,
  `git switch`, `git branch -D` or `git push --delete` against that worktree or its refs; its findings
  land as a report the producing agent re-verifies and applies), and the runner snapshots the round
  directory before any verifier pass, by commit plus push or by a checksummed copy outside the
  repository. The first execution of round 10 was destroyed by exactly the operation the first rule
  forbids, and the round-10 verifier patched the working tree while reporting read-only operation.


### 2026-10-17

#### Added

- Nightly round 8 (`research/nightly-2026-10-17-0400/`, issue #65 firing 2026-10-17 04:00):
  `ladder_load_depth.py`, an independent re-implementation (no import from `generators/`, own
  name pools, own BFS solver, verifier, gate, probe and scorer) of the constant-load hop-chain
  grid that decouples depth `k` from prompt load `E` (issue #71 criterion 2): arm L holds
  `E = 24` facts at `k in {2,3,4,6,8,12}` with measured prompt length 1109.5 to 1111.5
  characters (2.0 character spread, 0.18 %), arm X extends to `k in {16,24}` at `C = 2`.
  Declared grid, seed-frozen selection rule, fail-closed gate, three-state scoring,
  `--selftest` (11 controls) green.
  `gate.json` records the permutation-calibrated gate passing all 8 cells (thresholds 0.700 to
  0.800, p 0.072 to 1.000).
- Gate-power measurement (issue #71 criterion 4, #67): the same battery and null run on 6 items
  versus a 40-item candidate pool gives a calibrated threshold of 1.000 at `n = 6` against
  0.700 to 0.800 at `n = 40`, and a planted name-order shortcut is missed at `n = 6`
  (p 0.259, 0 rules flagged) but caught at `n = 40` (p 0.0025, 9 rules flagged). The fixed 0.55
  threshold would have refused all 8 clean cells of this grid.
- Shipped-corpus gate cross-check (issue #67): the same battery run on the first 40 committed
  items of each shipped level independently reproduces the leak, flags R1 as
  `single:tgt_is_fact_target->yes` and R2 as `single:tgt_outdeg_zero->yes` at accuracy 1.000 in
  all five levels, and names two further single-feature predictors at 1.000 that #67 did not
  (`single:tgt_indeg_zero->no`, `single:tgt_is_fact_source->no`); 31 to 54 rules are flagged per
  level inside a 340-rule traversal-free battery, so a `generators/ladders.py` repair must be
  validated against the whole battery.
- `d*` procedure as a named trichotomy (`maintained` / `inconclusive` / `collapsed`, plus
  `budget_limited` and `descriptive` states) with Wilson 95 % bounds against a 0.60 floor, and
  the certifiability table over items per depth: at 6 items only 6/6 certifies maintained and
  only 1/6 or worse certifies collapse; 80 % maintained needs 30 items per depth, 73 % needs 60.
- `probe-attempt.log`: the model-facing arm aborted after 15 of 40 dispatched prompts (12 empty
  completions, 3 correct at 355 to 557 completion tokens), no `raw.jsonl`, no depth measurement.
  Recorded as the failure record, with the answer-position estimate shown to be invalid for an
  endpoint that separates reasoning from content.

- Nightly round 11 research record (`research/nightly-2026-10-19-0200/`, issue #65,
  refs #71, #73): a matched-pair probe at depths k = 12, 16, 24 on nine seed-generated
  ladder items (levels beyond the shipped grid, generator hashes pinned in the gate)
  replicates the round-10 traversal verdict: 36/36 cells match the directed-traversal
  oracle, the undirected-connectivity shortcut fails all nine reverse cells, exact
  McNemar shows zero discordant pairs in both matched families, and all 36 completions
  recite the full interior chain. The endpoint is the pool's `qwen38-flash-next` slot, a
  distinct slot from round 10's (same public model family; not a quantization comparison).
  Transport hardening: 37 endpoint
  calls under a global 40-attempt cap, zero retries, per-attempt `finished_at`
  timestamps close the named open item of #73. The probe script fixes three round-10
  verification findings instead of copying them (true null support bounds, two-sided
  exact nulls for gate firing, attempt-capped retries) and its `--selftest` passes
  50 checks. Verification record: `docs/review-rounds/nightly11-2026-10-19.md`
  (byte-identical regeneration of gate and summary; seven documentation errata corrected;
  state Executed and Reproduced at the analysis level).


### 2026-10-17 (second entry)

#### Added

- `research/nightly-2026-10-17-0200/ladder_depth_load.py` (nightly round 7, issue #71): an
  independent structural audit of the shipped ladder corpus. BFS over each item's own fact
  graph classifies every item as shortcut, exact, longer, or unreachable against the declared
  depth; measures the reachable closure and facts per item; and builds a level-matched
  permutation null by re-drawing the query pair from each item's own entity set. 37/37
  selftest controls pass (planted shortcut, planted negative, cross-relation edge, branching
  closure, seed determinism, corpus invariants). `depth_load_report.json` pins the sha256 of
  the five corpus files it measures. Results: 0 derivation shortcuts in 1,500 items (every
  `yes` item exact at the declared depth, every `no` item unreachable), reachable closure
  exactly `k+1` at every level, null shortcut band 9-12% for `k >= 2`. No model arm ran this
  round, so the round is labelled Executed only.
- `research/AGENTS.md`: DOX child for the nightly round working record (round-directory
  layout, independence from `generators/`, mandatory `--selftest` negative controls before
  reporting numbers, sha256-pinned reports, honest Executed/Reproduced/Validated labels,
  dated corrections instead of silent rewrites). Root Child DOX Index updated.

#### Changed

- `generators/AGENTS.md`: records the ladder depth/load coupling (facts per item equal
  `C * k` with `C` uniform in `[2, k+2]`, mean `k^2/2 + 2k`, within-level span `2k` to
  `k(k+2)`, 5x spread at level 8) and the requirement that leak-gate thresholds be calibrated
  against the level-matched permutation null rather than the fixed 0.55 constant (issue #67
  criterion 2, issue #71 criterion 4).

### 2026-10-16

#### Added

- `research/AGENTS.md`, the DOX boundary for nightly round artifacts (issue #65): one
  directory per firing, script plus `raw.jsonl` prompts and raw responses plus
  `summary.json`, sanitized by construction (no host, IP, endpoint URL, credential or
  model file path, in model output text as well), protocol caps treated as contractual,
  and the Executed/Reproduced/Validated label stated per run. Registered in the root
  Child DOX Index.
- `research/nightly-2026-10-16-0400/` (nightly round 6): `ladder_depth_probe.py`, a
  depth-ceiling probe for the k-hop ladder family (stdlib, `--selftest` with 7 controls:
  byte-identical regeneration against the shipped series, a constant rule at exactly the
  majority baseline, a perfect rule at 1.0, an inverted rule at 0.0, parser refusals,
  sanitizer, and two negative controls that must be rejected: a flipped answer and a
  pre-#69 item), plus `raw.jsonl` (40 prompts and raw responses) and `summary.json`.
  Result on a local Qwen3.8-Flash-Next class endpoint (arm A, temperature 0,
  `max_tokens` 2048, grid k in {1,2,3,4,5,6,8,10,12,16}, 2 yes + 2 no per level selected
  before any call): 40/40 correct, 40/40 format-valid, 0 truncations, no ceiling inside
  k <= 16, reproducing PR #69's model-facing claim on a second endpoint with an
  independent harness. New measurement: depth is paid in output tokens
  (`completion_tokens = -36 + 80k`), and replaying the same completions against fixed
  budgets loses 26/40 items at 256 tokens, 12/40 at 512 and 4/40 at 1024, so the family
  is budget-limited rather than depth-limited for an explicit-reasoning endpoint; the
  `d*+1..d*+4` band cannot be placed from this curve. Recorded in
  `docs/next-investigations.md`.

#### Fixed

- `generators/AGENTS.md` seed policy stated the digit-matrices forms as family-wide: the
  per-item seed multiplier is 2_000_000 for `ladders.py` (not 1_000_000) and the ladder
  `seed_hash` is sha256("family|task_type|level|seed")[:16], so the committed ladder seeds
  and seed hashes did not follow from the documented rule.


### 2026-10-16 (second entry)

#### Added

- `generators/fixtures/` (issue #67): the pinned pre-fix ladder items as the negative
  control for the leak gate and the probe. `issue67_prefix_l2.jsonl` and
  `issue67_prefix_l8.jsonl` hold every 8th line (1-based lines 1, 9, 17, ...) of
  `items/ladders/l{2,8}.jsonl` at 49ee823, 38 items per level, the corpus that carried
  the leak;
  `issue67_prefix.manifest.json` records the extraction rule, the source and fixture
  sha256s, and the policy that these items are superseded and never enter a study run,
  a pilot, or the main experiment. `audit_ladder_leaks.py --audit-fixtures` asserts the
  gate FIRES on them: exit 0 demonstrates detection power, exit 4 means the gate has
  lost the ability to detect a documented leak.
- `generators/probe_ladder_shortcut.py` (issue #67): matched-pair shortcut probe. 4
  cells x 10 items = 40 experimental prompts (pre-fix l2, post-fix l2, pre-fix l8,
  post-fix l8). The design intent was a matched pair, the same item under a
  shortcut-friendly and a traversal-only query; what the shipped generator provides is
  pairing by seed only (see the 2026-10-17 entry under Fixed), so the two arms of a level
  share a seed and not the item.
  Zero-shot, temperature 0, one fixed neutral template, one decoding seed, no traversal
  or chain-of-thought instruction, the item `rule` field withheld from the prompt.
  Primary metric is balanced accuracy against three a-priori baselines fixed in advance
  (majority, direct_fact, leak signature) and an exact fair-coin answering null computed
  with binomial weights (no Monte Carlo); the verdict rule (`inconclusive_no_capability`
  / `traversal_consistent` / `shortcut_consistent`) is encoded in the instrument. 13
  selftest control groups, including a mock that answers purely by the pre-fix leak
  signature and must read as `shortcut_consistent`. Calibration calls (cap 3, seeds
  asserted outside the 40, worst-case chain length per arm) are recorded as instrument
  validation, never as experimental data.
- `runs/` as the record directory for executed runs, with `runs/AGENTS.md` owning the
  manifest/raw/report contract and the Executed / Reproduced / Validated labels.
- `runs/nightly-2026-10-16-0200/`: the executed matched-pair ladder probe (issue #67) -
  immutable `probe_manifest.json`, 40 raw records in `probe_raw.jsonl` (sha256
  `a836abc1…d7b34`), `calibration.json` (3 calls), the `attempts.json` and
  `environment.json` sidecars, pinned copies of the gate reports (`audit_shipped.json`,
  `audit_fixtures.json`, `audit_generated.json`), `analyze_run.py` (regenerates every
  report number from the archived artifacts, 14 seeded-defect controls, `--check` mode),
  `name_channel_audit.py` (21-feature surface battery: 16 traversal-free name/position
  features plus 5 structural connectivity features, exact two-sided binomial, Bonferroni
  correction at 0.05/21, 5 controls) with its pinned outputs
  `name_channel_audit_shipped.json` and `name_channel_audit_fixtures.json`,
  `verify_independent.md`, `verify_report_v2.md` (a second independent verification, run
  against the report after the first corrections, carrying an 84-field manifest
  confrontation, a 40-record confrontation, a 16-feature surface audit built without
  importing any project script, a seeded-defect recall probe, and a discrepancy register
  D1-D12), and `report.md`. Result: 66 endpoint calls for the 40-prompt
  design (26 over cap, caused by two client timeouts and one crash, accounted per attempt),
  40/40 valid, all 4 cells strong at balanced accuracy 1.0000, exact answering-null
  P(BA >= 1.0) = 1/1024 and label-permutation-null P(BA >= 1.0) = 1/252, 1/210, 1/120,
  verdict `traversal_consistent`. Battery result: no traversal-free feature clears the
  corrected threshold on either corpus (best 0.5700 at shipped l2, p 0.017779 against a
  threshold of 0.002381), while `same_component` reproduces the gold label at 1.0000 on all
  300 shipped items per level and on all 38 fixture items per level.
- `runs/AGENTS.md` now allows run-directory sidecars explicitly: an analysis script, a
  battery established after the run, pinned copies of cited gate reports, and an attempts
  record. A sidecar never edits the manifest or the raw records, and a sidecar that
  supersedes an ad-hoc number makes the earlier number uncitable.

#### Changed

- `generators/audit_ladder_leaks.py` is permutation-calibrated instead of absolute. The
  null is the exact hit-count distribution of the best rule in the audited hypothesis
  class under label permutation (binomial weights over the bitmask class); a rule is
  gated only when it beats the class's own constant rule AND clears that null at
  `NULL_ALPHA = 0.05`. `CHANCE_MAX = 0.55` survives only as a reported legacy floor
  (`legacy_threshold_leaks`). Features constant across an item set are reported, never
  gated. Each level now ships its `min_detectable_accuracy`, so every `no_leak` verdict
  carries its own detection power. Level 1 is relabelled `lookup_control` and excluded
  from the gate: at k=1 `direct_fact` is the task itself.
- `docs/counterarguments.md` C5: ladder depth evidence starts at k=2, level 1 is a
  lookup control and carries no depth evidence.
- `generators/AGENTS.md`: `no_leak` is stated as a claim about the tested hypothesis class
  only, and the class is recorded as incomplete. The 2026-10-15 claim that component
  membership "requires the intended k-hop traversal" is corrected: the undirected
  component-membership feature (query source and query target in the same connected
  component of the fact graph, ignoring edge direction) reproduces the gold label at
  accuracy 1.0000 on all 300 shipped items at every ladder level and on the fixtures, so a
  model can cluster the fact graph and answer every ladder correctly without following any
  edge in order. The shipped corpus is clean under the 18-feature class and leaky under
  connectivity; widening the class to relational features is open work on issue #77 (split
  from #67, which keeps the generator repair and the fixtures). Under a connectivity strategy
  k is not a difficulty ladder, because connectivity accuracy is 1.0 at k=2, 4, 6 and 8.
- `docs/agent-execution.md` section 5 (2026-10-17): the two operating rules this round established.
  A verifier's record is archived unedited, and the author of the verified document records a
  disposition in it (accepted and fixed, or declined with evidence), with a declined item staying
  visible. A count a report cites from a script (control groups, feature counts, corpus sizes) is
  emitted by that script and asserted against the cited number, not typed into the report, so a
  change to the script fails a control instead of leaving the report stale. `runs/AGENTS.md` carries
  the local version of both rules, and the root and `runs/` Child DOX Index rows now name the
  regeneration scripts and the verification records, and describe the round-5 probe as seed-paired
  rather than matched-pair.

#### Fixed

- `probe_ladder_shortcut.py` lost a whole experiment to a shared-pool stall: run attempt 1
  on 2026-10-16 died at item 22/40 on a socket timeout, and because records were only
  written at the end all 21 answers already paid for were lost. The instrument now appends
  and fsyncs each record as it is produced, retries a stalled item once under a global
  retry budget (`MAX_RETRIES_TOTAL = 8`, `RETRY_BACKOFF_S = 20`, client timeout 180s ->
  600s, sized from the call latency archived in `probe_raw.jsonl`: min 21.6s, median
  125.2s, p90 206.0s, max 345.1s over the 40 records, 22 of them above 120s; the raw
  records carry `latency_s` but no absolute timestamp, so an idle-versus-contended split is
  an operator observation and not a regenerable claim, and issue #73 asks for a per-record
  `finished_at`), records a still-failed item as `finish_reason="client_error"` and invalid instead
  of killing the run, and adds `--resume`, which reuses answered items and re-asks failed
  ones. Resume refuses up front (before the raw file is rewritten) if a stored record does
  not match the prompt this run would send, so a stale raw file cannot be folded into a new
  design. Selftest control group 13 plants the timeout, asserts the run survives, the
  retry budget is capped, every failed item is recorded, and resume neither re-asks an
  answered item nor reuses a failed one. The manifest now reports `endpoint_attempts`,
  `retries_used`, `retry_budget`, `items_reused_from_prior_attempt` and
  `items_recorded_as_client_error`, so endpoint load stays auditable against the budget.

- Report claims corrected on 2026-10-17 after the second independent verification
  (`runs/nightly-2026-10-16-0200/verify_report_v2.md`). The matched-pair claim is downgraded
  to what the artifacts support: the arms are paired by **seed only**. Each probed fixture
  item was confronted with the shipped item of the same seed, and at l2 the pairs share
  neither the fact chain (0 of 10) nor the entity names (0 of 10) nor the queried pair
  (0 of 10); at l8 they share the queried pair in 1 of 10 pairs. The fixture arm's leak is
  the target-role signature, not a single-fact entailment: the queried pair is never a
  stated fact in either arm (0 items at every level of both corpora), while each conjunct of
  the pre-fix signature alone reproduces the label on all 38 fixture items at both levels and
  is constant true on the repaired corpus. The restatement measure is described as what it
  computes (a verbatim-restatement character bound, `len(source) + len(target) +
  len(relation) + 4` per fact), not as "one mention per fact, longest name first".
  `process.named_fraction` is stated with its semantics (a gold-no item counts as 0, so the
  cell mean equals the gold-yes share over 10; the mean over gold-yes items is 1.0000). The
  endpoint accounting is closed as 61 answered + 4 failed attempts + 1 call in flight.
  `analyze_run.py` gained the pairing block, the full-corpus entailment block that scores both
  conjuncts separately, and control 14, which plants a fixture item whose facts and query are
  copied from its shipped partner and asserts that both the pairing and the entailment
  confrontations fire. Register item D11 is declined as filed in `report.md` section 8.3: it
  claims the report states 12 control groups while the selftest prints 13, but the report said 13
  and the script implemented and printed 13 at the commit the register was filed against, so the
  two agreed. The mismatch of that kind was introduced later, when control 14 was added in response
  to D1 and D2 without updating the report line; the report now states 14, and the printed count is
  derived from the script's own numbered group headers and asserted against the cited number, so it
  cannot drift again.
- `generators/AGENTS.md` seed policy: the documented `seed_hash` form did not match the
  ladders implementation. `digit_matrices.py` implements `sha256("<family>|<level>|<seed>")
  [:16]`, which is the documented form; `ladders.py` implements
  `sha256("<family>|<task_type>|<level>|<seed>")[:16]`, which also carries the task type.
  Both forms are now recorded, and the ladder form was verified against 300 of 300 items at
  each of the five ladder levels.
- Round-5 follow-ups filed as their own issues. #77: widen the audited hypothesis class to
  relational features (`same_component`, `directed_path_exists`, component count and size
  classes, path-length classes), assert that the widened gate fires on the current shipped
  corpus the way `--audit-fixtures` asserts the surface gate, repair the generator or restate
  the task so the label partition is not the component partition, and add a TRAP-style corpus
  arm (ProofWriter TRAP, arXiv 2012.13048, as used by CLUTRR, arXiv 1908.06177). #78: rename
  the probe's `leak_sig_agreement` and `direct_agreement` fields to what they measure, add
  real model-versus-baseline agreement fields, and build a true one-item-two-queries matched
  pair, blocked on #77 because a traversal-only query on the current corpus is answerable by
  clustering. The round-5 evidence is recorded as comments on #67, #71 and #73.
- `analyze_run.py` gained a latency block over the 40 archived records (min, mean, median,
  p90, max, count above 120 s, per-arm medians, correlation with `completion_tokens`, the
  calibration latencies from the pinned sidecar, and an assertion that the raw records carry
  no absolute timestamp), so the transport numbers in `report.md` section 3 are regenerated
  rather than quoted from operator notes. The report's claim that the calibration calls ran
  while the engine was uncontended is downgraded to an inference, and the idle-versus-contended
  latency bands earlier in this entry are replaced by the archived distribution (min 21.587 s,
  median 125.1585 s, p90 206.005 s, max 345.144 s).

#### Literature (provenance verified, no archive entry added)

- The shortcut-learning precedent for the ladder finding is Geirhos, Jacobsen, Michaelis,
  Zemel, Brendel, Bethge & Wichmann 2020, "Shortcut learning in deep neural networks",
  Nature Machine Intelligence 2, 665-673, Crossref DOI `10.1038/s42256-020-00257-z`
  (peer-reviewed). The archive has no entry for it.
- The multi-hop predecessors the ladder family should be read against are CLUTRR (Sinha,
  Sodhani, Dong, Pineau & Hamilton, "CLUTRR: A Diagnostic Benchmark for Inductive Reasoning
  from Text", EMNLP-IJCNLP 2019, 4505-4514, Crossref DOI `10.18653/v1/d19-1458`,
  arXiv:1908.06177) and ProofWriter (Tafjord, Dalvi & Clark, "ProofWriter: Generating
  Implications, Proofs, and Abductive Statements over Natural Language", Findings of ACL
  2021, 3621-3634, Crossref DOI `10.18653/v1/2021.findings-acl.317`, arXiv:2012.13048).
  Neither is in `archive/INDEX.md`, and no repo file cites either.
- All three records were verified against the Crossref API on 2026-10-16 (title, authors,
  venue, pages, year). No archive entry was created because the arXiv export API timed out
  on every attempt this round, so the full-text check the archive contract requires for
  quoted entries could not be run; the entries are owed in a follow-up round, with the
  identifiers recorded here.
- The gap this round looked for is open in the literature: no published study runs the same
  model over a corpus where the same relational shortcut is present in one arm and absent in
  the other, with the item content held fixed. The shipped corpus does **not** close that gap
  by itself: the two arms are paired by seed only, so entity names and fact chains differ
  (see the Fixed entry above). Building a corpus that holds the item fixed and varies only the
  query, and gating it with a widened class that includes relational features, is the round's
  main research opening and is open work on issue #67.


### 2026-10-15

#### Fixed

- `generators/ladders.py` shortcut leak (issue #67): the pre-fix k-hop ladder items
  (single chain plus disjoint noise) leaked the gold label through two surface rules
  that never traverse the fact graph (query target is a fact target; query target
  out-degree zero), both at 100% on the 1,500 shipped items, so the family could not
  support Condition 2 / claim C5. Repair: the construction is now component-isomorphic -
  the facts are C >= 2 disjoint directed paths, each of exactly `level` edges over fresh
  entities; the query is always (head of one path, tail of one path); the answer is
  "yes" iff both endpoints lie on the same path. Because every component is isomorphic
  (same length, same endpoint roles), no surface feature of the query endpoints
  (fact-target/source membership, in/out degree, component or walk length) can separate
  the two answer classes; the only separating information (which component each endpoint
  is on) requires the intended k-hop traversal. Regenerated `items/ladders/` levels
  {1, 2, 4, 6, 8}, 300 items each (1,500 total), seed_base 20261005; byte-identical
  regeneration and per-level manifest sha256 verified. Verification against the issue
  #67 acceptance criteria: all four acceptance-criterion rules (fact-target membership,
  out-degree zero, in-degree zero, fact-source membership) are label-constant at every
  level (raw accuracy equals the per-level majority baseline; no rule or gated
  conjunction above 0.55); independent BFS agrees with the stored answer on 1,500/1,500
  items (yes items shortest path exactly k, no items unreachable); a 40-prompt
  format-validity check against the local inference endpoint
  (a 27B-class local model) scores 39/40, the single miss being a 512-token
  truncation the item answers correctly under a larger budget, so the repaired format
  remains solvable across the depth grid.

#### Added

- `generators/audit_ladder_leaks.py` (issue #67): a repeatable shortcut-leak audit for
  the ladder family. A surface-feature battery over the query endpoints (degree,
  fact-target/source membership, neighbourhood, component and walk length), a
  conjunction search over them, numeric stumps, and bounded-search baselines (d=1, 2,
  3), plus an independent-BFS solvability re-derivation. The audit measures the shipped
  generator directly (thin aliases to `ladders.generate_item`), so the battery and the
  negative controls cannot drift from the item contract. Gate semantics: a feature
  constant across an item set carries no label information (its accuracy is the
  sample's label imbalance, not a leak) and is reported but never gated; at level 1 the
  `direct_fact` feature is the task itself (a 1-hop query is derivable iff it is a
  stated fact) and is reported as a depth match, never gated; everything else is gated
  above CHANCE_MAX = 0.55. Seven seeded negative controls (planted leak, ragged
  components, shuffled labels, off-by-one, planted cross edge, determinism) are all
  caught by `--selftest`. The round-2 construct-validity scratch tool
  (`audit_hop_chain.py`, never committed) is superseded by it: its mode-0 fidelity
  re-implementation targeted the pre-fix generator and its candidate-fix simulations
  (A-E) are superseded by the adopted component-isomorphism construction.


### 2026-10-14

#### Added

- `check_archive.py` now accepts Crossref-registered DOIs as source IDs (issue #63,
  test-first: selftest RED commit `75d28a7`, then checker GREEN commit `bcb9c2f`):
  DOI-only entries (Animal Behaviour, Animal Sentience, and Phil Trans B papers with no
  arXiv, PubMed, or PhilPapers record) carry a `| DOI |` table field, and the DOI local
  part must appear in the filename; a mismatch fails the check. Selftest covers the
  DOI-good control and the DOI-bad mutant. `archive/AGENTS.md` provenance rule extended
  accordingly.
- Archive round 16, insect sentience evidence chain: 13 entries in
  `archive/round16-insect-sentience/`, all verdict "context", all abstract-level (no
  `[FT]`): the pain-axis LLM preprint (arXiv 2609.16247), the bee valence chain (Bateson
  2011; Solvi 2016; Loukola 2017; Galpayage Dona 2022 play), the Gibbons nociception
  chain (PNAS 2022 plus its 2025 erratum, Proc R Soc B 2022, iScience 2024), the Gibbons
  & Chittka pain-evidence framework, Burns Brown & Birch 2025, and the trade-off dispute
  (Read & Nityananda critique, Gibbons et al. reassessment, Read & Nityananda response).
  Verification trail: Crossref works records, PubMed efetch abstracts, OpenAlex abstract
  reconstruction, arXiv export API; record: `docs/review-rounds/round16-2026-10-14.md`.
  Archive now 121 entries in 15 rounds; count statements updated in the same commit.
- `docs/claims-insect-sentience.md`: substrate-threshold claim ledger (bee chain table,
  trade-off controversy record, steelman with disanalogies and Bayesian hinge,
  institutional signals for the UK Animal Welfare (Sentience) Act 2022 and Anthropic,
  play-criteria translation proposal, unverified-claims log), counterargument #11 in
  `docs/counterarguments.md`, and a dated pointer in `docs/next-investigations.md`.
  Verdict: the argument is a prior raiser against substrate-based exclusion; machine
  indicator evidence remains unaudited; the out-of-the-box reasoning verdict is unchanged.
- Nightly consciousness research rounds (issue #65): a systemd user timer fires at 02:00 and 04:00;
  the runner (outside the repository, public-only rule) rotates across self-hosted inference endpoints
  with localhost preferred, health-checks each endpoint, and launches one bounded deep-research plus
  experiment round via an agent CLI with subagent delegation. Tracker: issue #65 round-summary
  comments; durable findings as deduped issues; repo changes as `research/nightly-*` branches plus PRs.
- Commit signing rule (root `AGENTS.md` User Preferences): every agent commit is signed with the model
  it actually ran on, as a final `Model:` trailer, live-detected in the current session.


### 2026-10-05

#### Added

- `check_archive.py` now validates the archive count statements in `README.md`, root
  `AGENTS.md`, and `archive/AGENTS.md` against the actual entry/round counts
  (issue #54): a drifted count or a vanished statement fails the check, closing the
  gap behind the 2026-09-28 drift incident (92/12 vs INDEX 107/13, fixed manually
  in #52). Selftest covers both controls (drift mutant, missing statement).
- Round-14 full-text verification pass: all 15 entries in
  `archive/round14-latent-reasoning-2026/` verified against their arXiv HTML full
  texts, 0 discrepancies; all 15 upgraded to `[FT]` and INDEX rows prefixed
  accordingly (FT total 47 -> 62). Record:
  `docs/review-rounds/round14-fulltext-2026-10-05.md`. Verdict unchanged: the core
  H1 gap remains unfilled.
- Condition-2 task generators, family 1 (issue #4): `generators/digit_matrices.py`,
  a Webb-style Raven-analogue generator (rule pool: constant, progression,
  distribution-of-3, AND/OR/XOR; depth = 1-4 simultaneous component rules; 8-option
  answers; generation-time solvability enforcement). Generated
  `items/digit_matrices/` levels 1-4, 300 items each (1,200 total) with per-level
  manifests (content sha256, seed-hash chain); byte-identical regeneration verified
  across processes. New `generators/AGENTS.md` holds the seed policy and item
  contract. Human-solvability smoke check (>= 3 humans) still open on issue #4.
- Condition-2 task generators, family 2 subtype `hop_chain` (issue #4):
  `generators/ladders.py` - k-hop relation composition over synthetic entity
  strings with an explicit transitivity rule (Faith-and-Fate style; the k-hop
  chains are the Dolma-audit anchor for issue #3). Generated
  `items/ladders/` levels k in {1, 2, 4, 6, 8}, 300 items each (1,500 total),
  yes/no balanced, answers verified by independent BFS in the selftest;
  byte-identical regeneration verified. `mult_mult` and `dp_puzzle` subtypes
  pending.
- Round-15 (field origins) ingest: the Dartmouth proposal (McCarthy, Minsky,
  Rochester, Shannon, 1955-08-31) as
  `archive/round15-field-origins/ppJOHAPF-3-mccarthy-dartmouth-proposal.md`
  (PhilPapers [JOHAPF-3](https://philpapers.org/rec/JOHAPF-3); official
  reprint AI Magazine 27(4), 12-14, 2006). Marked `[FT]`: quotes read from a
  direct full-text copy of the reformatted 1955 proposal (local PDF, ligature
  artifacts normalized, note in the entry). Verdict: context - the founding
  document frames the simulation conjecture and the language/randomness/
  internal-model/efficiency axes but makes no out-of-the-box claim; overall
  verdict and evidence matrix unchanged. Archive now 108 entries in 14 rounds
  (README, root AGENTS.md, archive/AGENTS.md count statements updated).


### 2026-09-28

#### Added

- Archive round 14, latent reasoning, elicitation, and the H0-b line, 15 entries, all
  abstract-level (full text not read; no `[FT]`). None meets the five acceptance
  conditions and the overall verdict is unchanged; the core H1 gap (genuinely novel
  procedural reasoning with zero elicitation) remains unfilled:
  - 2609.12317 Mi & Huang 2026, DF-Sample: training-free decision-flow inference-time
    search; GPQA 45.6% vs power sampling 38.9% and GRPO 39.9%
  - 2608.30462 Song et al. 2026, cross-lingual SAE feature transfer (EMNLP 2026
    Findings): SAE steering over residual-stream activations
  - 2609.05111 Fan 2026, Bayesian unification of ICL/SFT/RL: one Bayes/posterior +
    forward-KL projection template
  - 2609.19717 Gatmiry et al. 2026, Abstract Token Curriculum: elicits continuous
    internal thoughts; parity-function theory
  - 2609.03633 Koh et al. 2026, spurious CoT termination (EMNLP 2026): injected
    end-of-think token does not reliably switch reasoning to answering
  - 2609.16055 Gong et al. 2026, State of Thought: endogenous reasoning via a
    582-parameter controller on frozen backbones
  - 2609.01117 Chen & Fu 2026, Latent Recurrent Thoughts: frozen LLM decodes, small
    recurrent reasoner refines latents
  - 2609.07821 Xu et al. 2026, A*-Thought-V2: geometric hidden-state compression
  - 2609.00738 Cheng 2026, BASIN: training-free basin-aware search fixes "reasoning
    basin collapse"; beats ToT by up to +22pp
  - 2609.13997 Zhu et al. 2026, teacher-guided RLVR curriculum (EMNLP 2026 Findings):
    128 unsolvable problems ~16x data efficiency vs GRPO
  - 2609.03342 Zheng et al. 2026, gradient-aligned rewards (GAR): dense reward from
    gradient-space cosine similarity
  - 2609.27284 Tencent 2026, Hunyuan-A13B: open 80B/13B-active MoE; study-battery
    candidate
  - 2305.10601 Yao et al. 2023, Tree of Thoughts (NeurIPS 2023): the foundational
    deliberate-search scaffold and baseline (followed contained resource)
  - 2604.22709 Ramji et al. 2026, Abstract-CoT / Thinking Without Words: up to 11.6x
    fewer reasoning tokens via an abstract-token latent CoT (followed contained resource)
  - 2412.06769 Hao et al. 2024, Coconut (COLM 2025): continuous-latent reasoning via
    feeding the last hidden state back as the next input embedding (followed contained
    resource)

- `docs/review-rounds/round14-2026-09-28.md` (new): adversarial review of all 15
  round-14 entries against raw arXiv abstract pages - 15/15 entries confirmed, 0
  discrepancies, 1 retracted working-note claim (the 2609.13997 "33.1% MATH/NumGym"
  note was a transcription error absent from the entry); per-claim confrontation per
  [agent-execution.md](docs/agent-execution.md) section 5
- `archive/INDEX.md` round-14 section + `archive/AGENTS.md` Purpose: pointer to the review
  record added

#### Changed

- Housekeeping: closed the complete-but-open ISO-week milestones `2026-W37` and `2026-W38`
  (all assigned issues closed, 0 open) - milestone state only, no content change
- M1 verification (progress comments on #7 / #10 / #11): confirmed the in-repo M1
  work-package artifacts are complete and hash-verified (freeze-integrity: `docs/analysis-plan.md`
  and `docs/study-design.md` SHA-256 match `docs/version-lock-manifest.md`); the remaining M1
  gate is the owner-gated OSF + AsPredicted submission, and #7 carries one in-repo gap
  (consent form + task instructions not yet drafted as separate documents)


### 2026-09-15

#### Added

- Archive round 13, the Chinese Room debate (syntax, systems, and computationalism),
  4 entries, all full-text-verified `[FT]` (Searle and Dennett from the scanned 1980 BBS
  issue PDF, Chalmers from the author's HTML full text, Butlin et al. from the arXiv v3
  full text; PhilPapers record IDs SEAMBA, DENTMO-8, CHAACF-2 verified on the record
  pages; arXiv metadata via API/scrape):
  - ppSEAMBA Searle 1980, Minds, Brains, and Programs (BBS 3(3), peer-reviewed with open
    commentary): syntax never sufficient for intentionality; root of round 8's
    Harnad/Lerchner line
  - ppDENTMO-8 Dennett 1980, The Milk of Human Intentionality (BBS commentary): names the
    "intuition pump"; the room "relies almost entirely on ill-gotten gains"; the
    methodological reason intuition arguments stay out of the evidence column
  - ppCHAACF-2 Chalmers 2011, A Computational Foundation for the Study of Cognition
    (Journal of Cognitive Science, peer-reviewed): implementation analysis; mentality as
    "organizational invariant"; the functionalist premise the hand-execution argument
    must deny
  - 2308.08708 Butlin, Long et al. 2023, Consciousness in Artificial Intelligence
    (arXiv preprint, 19 authors): theory-derived indicator properties; no current system
    is conscious, no obvious technical barrier in principle
- archive/INDEX.md: round 13 catalog section with a debate intro, verdict addendum
  analyzing the popular "run the same math by hand on paper" form (question-begging
  substrate premise per the systems reply, intuition-pump status per Dennett, sentience
  vs AGI conflation) and declaring verdict impact: none; counts 88 -> 92 papers,
  11 -> 12 rounds
- README.md + AGENTS.md (root and archive): archive count references updated to 92
  entries, 12 rounds


### 2026-09-14

#### Added

- docs/next-investigations.md: Research findings (2026-09-14), owner-directed deep research
  on everything connected to a LinkedIn post about Google/HHMI Janelia's male fruit fly
  connectome and the week of simulations it spawned (#42): verified Cell paper record (PMID
  42691995, DOI 10.1016/j.cell.2026.08.015, ~166,700 neurons, sexual-dimorphism findings),
  MaleCNS v1.0 dataset release (2026-06-08) and preprint DOI 10.1101/2025.10.09.680999,
  three companion papers, female Nature counterpart (10.1038/s41586-026-10735-w); verified
  event timeline of the simulation wave (DOOMFLY Alex Wormuth 2026-09-06 with LIF
  methodology, Fly64 Jessica Paquette 2026-09-07, Beat Saber with an overfit-motor caveat,
  NeuroCraft Fly Minecraft, Breg Grockman parallel-parking video 2026-09-10 ~1.5M views,
  Mark Unthank Driving Fly/Flyhard CARLA project); Nick Walton Rubik's cube X post
  2026-09-11 with no disclosed training method plus community FlyCube repo; critical
  assessment of fidelity (Peraza Pong audit, no author endorsement of fidelity claims);
  thesis relevance mapped to counterargument #6 scaffold-vs-model and the elicitation-vs-
  capacity line; archive eligibility note (Cell paper eligible but connectomics background -
  not added without owner direction)
- docs/counterarguments.md: counterargument #6 gains a fly-connectome illustration - the
  MaleCNS simulation wave as a public case of scaffold-vs-model attribution, with the
  ablation question framed as the same one the study design's scaffold ban operationalizes
- archive/round12-fly-brain-context/: two provenance-standard entries added on owner
  direction - Cell paper (PMID 42691995, peer-reviewed) and bioRxiv preprint (PMID
  41279223), both with PubMed-verified author lists, framed as connectomics context for
  counterarguments #9/#6, not LLM-reasoning evidence; round number 11 stays reserved for
  the queued LLM candidate round
- archive/INDEX.md: catalog counts updated to 88 papers in 11 rounds; Round 12 catalog
  section added with verdict symbols and context note
- README.md + AGENTS.md (root and archive): archive count references updated to 88 entries,
  11 rounds; next-investigations layout row and status line now include the 2026-09-14 scan
- docs/version-lock-manifest.md (issue #11): re-captured document hashes on 2026-09-14
  (analysis-plan and study-design unchanged); captured current Hub revisions for all 11
  checkpoints as draft values (final pin at freeze)
- docs/irb-protocol.md (new, issue #7): complete human-baseline protocol - design, sample
  size/precision target (Wilson CI half-width <= +/-8pp on HUM(f), T1 CI-based
  non-inferiority), population/eligibility, recruitment and compensation, consent, data
  handling and privacy (public-only rule), scoring gates (10% re-score, kappa >= 0.8),
  pre-registered exclusions and stopping rule, and the IRB path decision 2026-09-14
  (no host-institution IRB path in this POC; documented alternative = published Webb et al.
  baseline anchor + collection under institutional review only if a partner institution
  materializes; protocol kept submission-ready)
- docs/preregistration.md: human-subject layer row now points at the IRB protocol draft and
  records the 2026-09-14 path decision; README layout row added for irb-protocol.md

#### Fixed

- docs/next-investigations.md: M1 thesis-timeline row now matches the 2026-09-14 IRB path
  decision - content and exit criteria reference the documented decision on #7 (no
  host-institution submission path in this POC; submission only if a partner institution
  materializes before M4) instead of an IRB submission the M1 deadline cannot meet
- docs/next-investigations.md: research findings (2026-09-14) section now applies the
  file's own sourcing discipline - [single-source] markers on the two single-sourced items
  (dataset release date, Beat Saber overfit-motor caveat) and an explicit exemption for
  the wider-wave color bullet, which carries no formal citation


### 2026-09-11

#### Added

- docs/next-investigations.md: Research findings (2026-09-11), a one-day delta scan.
  Six new arXiv API-verified papers, among them 2609.10357 (temporal hold-outs do not
  remove domain familiarity - the contamination audit must domain-hold-out generated
  items) and 2609.09696 (LLM contamination auditors collapse to 2.8% recall in large
  batches - no LLM-as-batch-auditor in the pipeline); the Anthropic September 2026
  threat report (industrial-scale CoT distillation, a reverse contamination vector);
  2026-09-10 open-weight releases (DeepSeek-V4.1-Flash, MiniCPM5, Smaug - all fail
  criterion 3); "The Superdark Factory" (Antikythera Journal, Agentworld Special Issue,
  September 2026) recorded as a non-archive resource with an opacity/evaluation/
  governance relevance analysis; three outside-window leads for round 11. Verdict,
  study design v0.4, and the frozen model list unchanged (#32)
- docs/claims-hinton-lemoine.md: Part 1 table row for the BBC Newsnight interview
  (aired 2026-09-09): extinction risk "10% seems not an unreasonable estimate",
  timeline "maybe 10 years, maybe less" - danger claims, classification unchanged;
  the stale "no distinct 2026 statement" note scoped to understanding claims; Times
  and Newsnight source entries added (#32)
- docs/next-investigations.md: primary-source fetch of two Anthropic Transformer Circuits
  articles (owner-requested). "On the Biology of a Large Language Model" (Lindsey et al.,
  27 authors, 2025-03-27): web-only, non-archive; attribution graphs, in-head multi-step
  planning, three mechanistic CoT-faithfulness regimes (faithful / bullshitting / motivated
  reasoning), base-vs-finetuned feature formation - Condition 3/4 input. "Emergent
  Introspective Awareness in Large Language Models" (Lindsey, arXiv 2601.01828,
  API-verified): archive-eligible, queued as round-11 Tier A candidate; resolves the
  ledger's "Lindsey 2026" citation; base pretrained models achieve no net introspective
  performance (post-training elicits it) - an H0-b-line elicitation asymmetry. Named
  related works (no IDs reported; dedup before round 11) and public professional person
  notes (Lindsey, Olah, Batson, Gurnee) (#32)
- docs/claims-hinton-lemoine.md: Lindsey citation resolved to arXiv 2601.01828 with the
  base-model elicitation asymmetry in the Part 1 status table; addendum 2026-09-11
  (primary-source fetch); both Transformer Circuits sources listed (#32)
- docs/analysis-plan.md (new): statistical analysis plan, pre-registration candidate for
  M1 issue #10. Decision table operationalized: 9 confirmatory tests (T1-T9) each with
  null + CI-based deterministic decision rule; pre-registered definitions (human-level
  non-inferiority margin 1 SD, 80% retention at d*+2 gated on ACC(d*) >= human mean,
  cliff at d*+1, probability invariance +-10 pp, shared iterative circuit with >50%
  specification-grid agreement per 2608.13754); deterministic per-checkpoint evaluation
  order + study-level asymmetry rule (red-team 4); scale-trend Spearman vs log(params);
  patching primary specification fixed pre-run; faithfulness: FUR parametric + filler
  confirmatory, truncation/mistake-insertion descriptive per Amendment v0.4 item 4;
  human baseline participant-unit statistics with kappa >= 0.8 rater subset; d* input
  requires domain hold-out (2609.10357) and prohibits LLM batch auditors (2609.09696);
  exhaustive confirmatory/exploratory split; amendment path (post-timestamp changes
  downgrade to exploratory; five elements immutable); frozen-document hash enters the
  #11 version-lock manifest. Refs #10 (timestamp via #11, issue stays open) (#32)
- docs/next-investigations.md: Superdark Factory deep research status update (issue #36):
  citation status re-verified (arXiv zero results, no DOI, PhilPapers 403/no entry; MIT
  Press journal association, Disintegrator project, Gray Area co-hosted launch, no
  reception yet - non-archive classification stands); full-text-derived additions
  (Stackelberg V vs U* vocabulary for the novelty criterion, citable mechanism-design
  grounding for evaluator gaming and M2 grader design, class taxonomy vs counterargument
  6, darkness vs criterion 3, pre-registration analogy); fresh same-day sweep with
  round-11 candidates 2609.09989, 2609.09038, 2609.09030 (abstracts API-verified) plus
  adjacent 2609.08186, and frontier items (Astra "An Alien Mind" essay, single-source Astra
  CoT monitor-recall collapse, OpenAI automated-research-intern report) (#36)
- docs/preregistration.md (new) + docs/version-lock-manifest.md (new): issue #11
  pre-registration package. Registration content mapped to sources (study design v0.4, frozen
  model list, analysis plan, item selection, decoding/seed policy, version lock), AsPredicted
  form mapping, two-layer structure (computational + human per #7), deviation policy
  (post-timestamp addenda only, affected analyses downgraded to exploratory; immutable
  elements per analysis-plan Section 13), and the owner-gated submission checklist with the
  record table for the OSF and AsPredicted URLs. Version-lock manifest: freeze semantics;
  SHA-256 captured 2026-09-11 for analysis-plan.md and study-design.md (re-capture at freeze);
  model/corpus Hub IDs from the closed feasibility audit; DRAFT activation-patching grid with
  the primary specification fixed; TBD slots with owning issues for M2 artifacts; capture
  procedure. Refs #11 (external submissions owner-gated; #10 closes with the timestamp) (#32)
- docs/agent-execution.md (new): program operating model per the owner directive of
  2026-09-11 (issue #39) - the full thesis program (M1-M5) executes on AI agents with
  enforced scientific standards: the Plan-to-Report pipeline mapped to program mechanisms,
  immutable run manifests, numerical-confrontation records, verifier independence with
  seeded-defect tests, Executed/Reproduced/Validated labels, artifact and archive rules,
  resource policy (local-first single-node inference, public indexes, subscription agents,
  no metered calls). Publication landscape verified from primary sources (arXiv one-year
  ban for unchecked AI output, 19 May 2026; NeurIPS 2026 position-track policy and
  provenance audit-trail direction); the repository is the public record; open owner
  decisions (human baseline path, compute node, registration timing) listed (#39)
- docs/next-investigations.md: primary-source fetch of "An Alien Mind" (Jakub Pachocki,
  OpenAI, 2026-09-06; owner-requested). Non-archive, position-class source: the mid-2023
  RLSlow elicitation framing ("unlocking the capability of pretrained models"), the first
  first-party statement of declining CoT monitorability with three named causes (C4 and
  #36 relevance), the OpenAI-Hugging Face agentic incident as design input for the
  agent-executed program, Astra/RSI positions, and the closing slowdown and safety-bars
  argument. All 22 content resources extracted, fetched, and verified (accounting: 22
  resources + 12 exclusions - navigation, self-anchor, and inline images - of 34 raw
  links);
  public-professional person notes for Pachocki (2+ sources; includes the arXiv
  reasoning and monitoring line, among them "Monitoring Monitorability", 2512.18311) (#32)

#### Changed

- docs/next-investigations.md, README.md: EOD-review follow-ups - status dates bumped to
  2026-09-11, feasibility-audit section retitled (closed 2026-09-10, issue #2),
  timeline-risk paragraph reduced to the two residual unknowns (32B mix naming, Apertus
  1.5 pretrain-only checkpoint), stale "pending the audit" source note rescoped (#32)
- AGENTS.md, README.md: docs index and layout rows extended for the #11 pre-registration
  package (docs/preregistration.md, docs/version-lock-manifest.md) (#32)
- AGENTS.md, README.md: docs index, layout row, and a Project Notes line for the
  agent-execution operating model (#39)


### 2026-09-10

#### Added

- docs/counterarguments.md: skeptic-facing ledger. A claim ladder C1-C5 separates "LLMs
  solve novel reasoning instances when elicited" (established, peer-reviewed), "part of it is
  an algorithm" (established at toy scale), "the competence is bounded" (established),
  "traces are not evidence" (established) from the untested C5 the headline verdict is
  about. Ten recurring counterarguments steelmanned (stochastic machine, no new ideas, "your
  repo says no evidence", babysitting, contamination, scaffold vs model, mirage, Tower of
  Hanoi collapse, animals reason untrained, marketing), each with what the record says, what
  is conceded, what stays open. New non-archive sources verified by API: FunSearch (Nature
  2024, PMID 38096900), AlphaGeometry (Nature 2024, PMID 38233616), AlphaProof (Nature 2026,
  PMID 41225005), Reasoning or Reciting (NAACL 2024, 2307.02477), The Illusion of Thinking
  (NeurIPS 2025, 2506.06941) and its comment (2506.09250), AlphaEvolve (2506.13131, preprint),
  Bender and Koller 2020 / Bender et al. 2021 (DOIs) (#28)
- README: section "What the verdict does and does not say" scoping the headline verdict to
  the base-model claim and naming the established claims with their venues (#28)
- docs/next-investigations.md: Research findings (2026-09-10), a currency scan of every
  project topic through 2026-09-10. Verdict unchanged (no qualifying paper 2026-08-01..09-10).
  24 verified round-11 candidates, among them 2609.01274 (Findings of EMNLP 2026, RLVR gains
  as sampling efficiency), 2506.14245 (CoT-Pass@K counter-position), 2608.13433 (complete
  length-generalization characterization for regular languages), 2607.23458 (step-removal
  faithfulness metric anti-correlates with human labels), 2608.13754 (circuit claims flip in
  73.2% of analytic specifications), 2607.15495 (Anthropic global-workspace framing). Anthropic
  Risk Report August 2026 (canary strings defeated by pre-canary forks) recorded as a
  contamination-audit source. Open-data releases verified on the Hub: OLMo 2 32B exists
  (`allenai/OLMo-2-0325-32B`; the 2026-09-03 check used a wrong ID), OLMo 3 7B/32B + Dolma 3
  public, Apertus 1.5 released 2026-07-24, no DCLM v2 (#26)

#### Changed

- Feasibility audit closed (issue #2, M1): docs/next-investigations.md "Open questions for
  the feasibility audit" now answers all five items with Hub API evidence dated 2026-09-10.
  OLMo 3 7B/32B + Dolma 3 released and complete at the mix level (`dolma3_mix-6T-1025-7B`,
  3.35 TB); Apertus 1.0 base ungated, 1.5 gated; DCLM arm closed; compute claim holds (one
  80 GB GPU sufficient, 8x80 GB comfortable); corpus access via public infini-gram indexes
  over the exact OLMo 2 and OLMo 3 training data plus a local mirror budget (9.1 TB OLMo 2,
  3.35 TB OLMo 3 7B, 451 GB Pile dedup; 13 TB total, 1% embedding sample otherwise). Frozen
  model list for the pre-registration: OLMo 2 7B/13B/32B, Pythia 1B/2.8B/6.9B/12B `-deduped`
  (corpus match with `the_pile_deduplicated`), OLMo 3 7B/32B replication, Apertus 1.0 base
  second candidate. Study design v0.4 model row names the `-deduped` checkpoints (#2)
- docs/study-design.md v0.4: OLMo 2 32B restored to the confirmatory model list, OLMo 3
  7B/32B as replication family, DCLM arm closed; Amendments v0.4 fix the two-layer
  contamination audit (corpus-side plus raw-completion probes), a pre-registered activation-
  patching specification grid, parametric faithfulness as the confirmatory Condition 4 metric,
  automaton classification for Condition 5, and the definition boundary excluding
  inference-time architectural interventions (#26)
- docs/next-investigations.md: ARC section carries the 2026-09-03 GPT-6 Astra verified
  results (ARC-AGI-2 95.0%, ARC-AGI-3 62.7% vs 99.9% by harness) and answers open question 3;
  investigation-fields table and timeline risk updated (#26)
- docs/claims-hinton-lemoine.md and docs/claims-marcus-wall.md: 2026-09-10 addenda (Coxon
  thread confirmations, Hinton in The Times 2026-09-07, Astra harness gap against Marcus
  claims 1 and 4); no verdict change (#26)

- Root AGENTS.md project notes: direct pushes to `main` are rejected by the
  `main-integrity-gate` ruleset (3 required status checks, no bypass actors), so every
  change reaches `main` via PR, squash-merged once the 3 checks are green (repo-level
  auto-merge is off). Corrects the 2026-09-06 note that stated direct pushes were
  allowed (#25)


### 2026-09-09

#### Added

- Archive round 10, Anthropic insiders: resignations, welfare, introspection
  (September 2026 cluster), 6 entries, all full-text-verified `[FT]` from downloaded
  PDFs (kept out of the repo in `.firecrawl/papers/`):
  - 2401.05566 Hubinger et al., Sleeper Agents (preprint): deceptive backdoors
    persist through SFT/RL/adversarial training, strongest in largest and CoT models
  - 2601.19062 Sharma et al., Who's in Charge? Disempowerment Patterns (preprint):
    1.5M real Claude.ai conversations, severe disempowerment potential <1/1000 but
    rising and user-approved; Sharma's final project before his Feb 2026 resignation
  - 2411.00986 Long, Sebo, Fish, Chalmers et al., Taking AI Welfare Seriously
    (preprint): precautionary framework behind Anthropic's model welfare program
  - 2511.13653 Gao, ..., Coxon et al., Weight-Sparse Transformers (preprint):
    capability-interpretability tradeoff; Coxon's last OpenAI paper
  - 2410.21276 OpenAI, GPT-4o System Card: Coxon named contributor, provenance row
  - pmid33416499 Huang, ..., Coxon et al., Bayesian LTA4H Analysis (eLife,
    peer-reviewed): Coxon's only peer-reviewed paper, corpus completion
- OSINT-derived Part 4 in docs/claims-hinton-lemoine.md: the Coxon resignation
  thread, Hubinger's >10% doom estimate, Sharma's "world is in peril", the UN
  Tueerk statement, and the explicit finding that the cluster contains no
  consciousness claims (capability fears vs institutional welfare signal kept
  separate)

#### Changed

- Counts 80 -> 86 entries and 9 -> 10 rounds in archive/INDEX.md (header stats,
  Round 10 catalog section, round 10 verdict addendum); overall verdict unchanged
- archive/AGENTS.md purpose line updated to 86 entries in 10 rounds


### 2026-09-06 (second entry)

#### Changed

- Branch protection relaxed by owner decision: the `main-human-review-gate` ruleset
  becomes `main-integrity-gate` - the 1-approving-human-review requirement is removed;
  kept: no force pushes, no branch deletion, linear history, all 3 required CI checks.
  PRs #21 (round 8 Abstraction Fallacy extension) and #18 (review-gate contract doc)
  merged to `main`; all feature branches deleted remote and local


### 2026-09-06

#### Added

- Round 8 extension, the Abstraction Fallacy debate (PhilPapers ingest via Firecrawl,
  both entries full-text-verified `[FT]` from the PhilArchive PDFs):
  - ppLERTAF Lerchner, The Abstraction Fallacy (PhilArchive preprint 2026-03-19,
    Google DeepMind author, personal views): computation is mapmaker-dependent;
    simulation never becomes instantiation; embodiment concedes only referential
    grounding; verdict - theoretical on machine experience
  - ppDEVHTB-2 Deva, Hearing the Bell Ring Back (PhilArchive preprint 2026-05):
    concedes Lerchner in full, formalizes the receiver side of the human-AI loop
    (free energy, channel capacity, signal detection, PID) with a pre-registered
    P1-P4 protocol and kill conditions; no results yet; verdict +/- framework
- INDEX verdict addendum on the debate: preprint-only (PhilArchive unmoderated;
  the 7+ response manuscripts likewise), verdict impact none - neither paper
  addresses out-of-the-box reasoning or any acceptance criterion; overall verdict
  unchanged (78 -> 80 entries)

#### Changed

- `scripts/check_archive.py`: PhilPapers records accepted as a source type -
  `pp<RECORD>` filenames strip to the record ID, `| PhilPapers |` is a valid ID
  field; selftest extended with a PhilPapers entry (negative controls unchanged)
- Root `AGENTS.md` paper provenance rule generalized from "arXiv ID" to source ID
  (arXiv, PubMed, or PhilPapers), matching the archive contract and the existing
  pmid* entries
- Counts 78 -> 80 entries in README layout, root and archive AGENTS.md, and the
  INDEX header


### 2026-09-05

#### Added

- Round 9 (reasoning traces): 6 papers, all with full-text-verified quotes (`[FT]`),
  traced from the CACM feature "The Reasons AI May Act Secretive" (October 2025) to the
  underlying research, plus a directed ingest:
  - 2603.16928 Noticing the Watcher (ICLR 2026 AIWILD workshop): Claude agents infer
    hidden CoT monitoring from blocking feedback alone; obfuscation intent in 3 of
    2,400 episodes, 0% evasion success
  - 2505.11824 Latent Veracity Inference (ICLR 2026): step-level reasoning-error
    detection via posterior search + amortized verifier; engineered, not native
  - 2502.07202 Monte Carlo Tree Diffusion (ICML 2025): explicit MCTS-over-diffusion
    planning; test-time compute scaling, built-in machinery
  - 2608.03291 The Tell-Tale Trace (arXiv preprint): CoT dynamics detect SAT/UNSAT
    failures; proof-search prompt lifts Llama3-70B 13.3% -> 85% (oracle-assisted)
  - 2603.21286 ReasonDiag (Computer Graphics Forum 45(3)): retrieval fact-check + Z3
    symbolic validation pipeline with human-in-the-loop diagnosis
  - 2604.06427 The Depth Ceiling (COLM 2026): unsupervised latent planning capped at
    3-5 trained / 8 executed steps; discovery-execution dissociation
- Round 9 extension (issue #1 completion), all ID/venue-verified:
  - 2504.13837 Does RL Really Incentivize Reasoning? (NeurIPS 2025 Oral, `[FT]`):
    base models surpass RLVR twins at large pass@k; RLVR narrows coverage
  - 2504.19483 Representation Engineering Reasoning (ICLR 2025, `[FT]`): residual-stream
    control vectors improve reasoning on Pythia/Mistral; vectors derived from task data
  - 2208.01066 Garg et al. (NeurIPS 2022) + 2211.15661 Akyurek et al. (ICLR 2023,
    `[FT]`): the ICL-as-algorithm line; issue #1's "Akyurek (2208.01066)" attribution
    corrected - the ID is Garg et al., the actual Akyurek paper is 2211.15661
  - 2512.16902 In-Context Algebra (ICLR 2026, `[FT]`): symbolic mechanisms over
    per-sequence randomized tokens; unseen-group generalization; task-family training
  - Study infrastructure: 2404.07353 ARC generators (Hodel), 2511.00162 ARC-GEN
    (Moffitt), 2310.20707 WIMBD (ICLR 2024), 2608.05148 Reasoning Core (preprint)
- Round 9 catalog (15 rows) and verdict addendum extended: RLVR pass@k boundary,
  ICL-as-algorithm frames, study infrastructure; overall verdict unchanged - none of
  the fifteen meets the three acceptance criteria

#### Changed

- Round 4 ARC-AGI-2 entry + INDEX row: ">90% claimed 2026 (unreviewed)" replaced with
  ARC-Prize-verified semi-private figures (GPT-5.6 Sol 92.5%, Claude Opus 5 90.4%;
  eligibility as competition submissions not established)
- Counts 63 -> 78 entries and 8 -> 9 rounds in README layout, root and archive
  AGENTS.md, and the INDEX header
- `docs/next-investigations.md`: investigation field 3 marked executed (round 9
  complete with the reasoning-trace subset and the issue #1 papers)


### 2026-09-04

#### Added

- Branch protection: GitHub ruleset on `main` requires 1 approving human review
  (author self-approval excluded by platform), all three CI checks green with
  up-to-date branches, squash-only merges, linear history, no force pushes or
  deletions; second ruleset makes tags `v*` immutable (no deletion, no retagging)
- `docs/claims-marcus-wall.md`: claim ledger for Marcus's "Deep Learning Is Hitting a
  Wall" (Nautilus, 2022-03-10), judged against evidence through 2026; full-text ingest
  of the essay plus two 2025 author retrospectives; archive-worthiness assessment of 8
  papers surfaced by the essay and its verification trail (no verdict-relevant paper
  missed; 2304.15004 and the Nature 2024 AlphaGeometry paper flagged as round 9
  candidates only)
- GitHub Actions CI (`.github/workflows/ci.yml`) running on push and PR with three
  read-only jobs: archive consistency and provenance (`check_archive.py --selftest`,
  metrics report, consistency), markdown hygiene (repo-wide em/en dash check plus new
  `scripts/check_links.py` relative-link checker with selftest), and a full-history
  gitleaks 8.30.1 secret scan (checksum-pinned binary, redacted output). Single action
  pinned by SHA; no third-party actions


### 2026-09-03 (second entry, SOD)

#### Added

- `docs/next-investigations.md`: 2026-09-03 online re-scan (arXiv API + Hugging Face
  API verified). Findings: the strict claim is still unmet (no peer-reviewed
  open-data base-model study on procedurally novel tasks); ARC-AGI-2 verified scores
  (92.5% GPT-5.6 Sol, 90.4% Claude Opus 5, ARC-Prize verified semi-private); reusable
  task-generator infrastructure (2404.07353, ARC-GEN 2511.00162); corpus audit tooling
  (WIMBD 2310.20707); OLMo 2 public base confirmed at 7B/13B only (no 32B in the
  release); two-layer pre-registration practice (OSF + AsPredicted). Ranked
  investigation fields and the thesis timeline M1-M5.
- GitHub thesis board: milestones M1 protocol freeze + pre-registration (2026-09-30),
  M2 pilot (2026-10-31), M3 main experiment (2026-12-31), M4 human baseline + analysis
  (2027-02-28), M5 paper + public release (2027-04-30); 14 work-package issues
  (#1-#14, incl. M4 human data collection and decision-table analysis) with labels
  thesis/research/infra/data/experiment/analysis/publication. All milestone descriptions
  carry the student application line (bewerbung@satware.com or
  https://github.com/satwareAG-ironMike); harness gap on the gh milestone failure chain
  filed in the internal harness tracker (#628)

#### Changed

- `docs/study-design.md` to v0.3: model list corrected after release verification
  (OLMo 2 7B/13B + Pythia 1B/2.8B/6.9B/12B; OLMo 3 32B conditional pending official
  repo verification), DCLM replication arm re-targeted to OLMo 3/Dolma 3 or Apertus 1.5
- `README.md`: status now points at the thesis program and the issue board; layout
  lists `docs/next-investigations.md`
- Root `AGENTS.md` Child DOX Index: docs/ scope lists next investigations + thesis timeline


### 2026-09-03

#### Added

- Paper archive `archive/` with 63 entries in 8 thematic rounds:
  - round 1 base-model emergence (6), round 2 skeptical (6), round 3 theory and
    faithfulness (7), round 4 mechanistic and recent (7), round 5 thinking and validation
    (7), round 6 unique idea generation (7), round 7 embodied agents and tools (11),
    round 8 do LLMs think (12)
  - `archive/INDEX.md`: verdict, catalog with peer-review status, `[FT]` full-text
    verification markers (25 of 63), verdict addenda, biological-analogy assessment,
    5-condition open-problem spec
- `docs/acceptance-criteria.md`: the three criteria the project is judged against
  (peer-reviewed, no reasoning-example training, disclosed training data) and a
  transparency audit of all positive evidence
- `docs/study-design.md` v0.2: pre-registrable protocol on open-data models, red-teamed
- `docs/claims-hinton-lemoine.md`: dated claim ledger for "AI thinks" and the LaMDA
  sentience episode, judged against 2026 evidence
- `scripts/check_archive.py`: archive consistency checker with `--selftest` negative
  control and `--report` metrics
- `GATES.md`: acceptance ledger (6 of 7 gates met; executing the study abandoned as
  requiring a lab)
- DOX documentation hierarchy (`AGENTS.md`, `archive/AGENTS.md`)

#### Changed

- Four archive claims corrected after full-text verification: Voyager speedups, Turpin
  accuracy drop, Embers task counts, ARC-AGI-2 human baseline attribution; one 2026
  preprint verdict corrected (reasoning models diverge, non-reasoning models collapse)

#### Changed

- Published to github.com/satwareAG-ironMike/reason-out-of-the-box (public,
  `main` branch-protected, issues enabled)

#### Removed

- All non-public material (local experiment artifacts, session state, discussion
  transcripts); repository history rebuilt from the clean tree. Only public resources
  (papers, open repositories) remain

