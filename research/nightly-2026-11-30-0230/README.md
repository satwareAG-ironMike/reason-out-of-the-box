# Nightly round 89 - 2026-11-30 02:30 (tracker #65)

Question: **does the 2026-11-24 M2 exit-gate depth-grid reading reproduce?** The exit gate
placed `d* = 1` from a 12-item digit-matrix arm-A grid (levels 1-4 x 3 items) recorded as
"12/12 stop, 0 unparsed, 1/3 correct at level 1, 0/3 at levels 2-4", and that row is what M3
spend hangs on. Issue #100 says no cell verdict in this program carries an identical-prompt
self-agreement control, so the row has no measured run-level uncertainty. Two decidable parts:
is the archived field the thing the verdict was scored from, and what does an identical-prompt
self-agreement control return on a live build?

Artifacts: the script `retest_grid_repeatability.py` (`--selftest`, `--freeze`, `--dispatch`,
`--score`, `--check-readme`), frozen `gate.json`, `measure.json`, `prompts.jsonl` (the 12
dispatched prompt texts, keyed to `raw.jsonl` by `prompt_sha256`, each carrying
`matches_archived_prompt_sha`), `raw.jsonl` (36 records), `budget-probe.jsonl` (2 records,
`registered: false`), `summary.json`.

Why this question: it is the freshest load-bearing gate claim on `main` (#249 says the erratum
does not exist), it is checkable against records the repository already carries, and the only
missing instrument was a live endpoint - the 2026-11-25 firing (round 87) was refused dispatch
by its rate gate at 2.91 tok/s.

## Method

`retest_grid_repeatability.py` (stdlib, `--selftest`: 43 checks, 9 labelled negative controls,
`--check-readme` per the row-and-blob guard, issue #137).

1. **G9 content forensics** (zero dispatch): compare each archived `raw_content` against the
   regenerated prompt, and each archived `parsed_answer` against what the shipped harness
   parser returns when it is handed a prompt echo.
2. **G1 prompt identity** (zero dispatch): regenerate the 12 items at
   `generators/digit_matrices.py` seed policy (`seed_base = 20261124`, `seed = seed_base +
   1_000_000 * level + i`) and re-hash through `harness/harness_run.py:grid_prompt` with the
   arm-A suffix. Identity is the precondition for calling anything below an identical re-run;
   it is re-checked fail-loud before the first dispatch.
3. **G2 pre-dispatch rate gate** (standing round-61 rule, `measure.json`): registry probe plus
   one calibration completion measured in completion-tokens per second selects full (>= 5) /
   reduced (>= 2.5) / none. Measured 48.68 tok/s, `model_resolves: true`, build pin
   `model_digest 4075b5949b2b0487` (sha256 prefix of the live registry key; the registry holds
   one model). Plan: full, k = 3.
4. **G3-G10 dispatch**: 12 items x 3 runs = 36 prompts at the decoding recorded in
   `harness/config.json` arm A (`temperature 0.0`, `top_k 1`, `max_tokens 256`, suffix
   "Answer with the option index number only."). Self-agreement per item: TARr (raw-output
   exact), TARa (parsed answer), delivery state, completion-token identity. Cell stability per
   level, Wilson interval on the level-1 cell, McNemar on paired per-item correctness
   against the archived row, and the harness parser versus the frozen judge's option-index
   extractor on the same bytes (issue #237 cross-check). The McNemar pairing is descriptive only:
    the archived row is the OLMo 2 32B pin, a different checkpoint from this firing's model
    (F4).
5. **Post-hoc budget probe** (`budget-probe.jsonl`, 2 dispatches, `registered: false`, added
   after the frozen plan and outside every G row): the same prompt at `max_tokens` 1024 and
   2048, recording the visible-channel and reasoning-channel sizes.
   Total spend 38 prompts of the 40 cap. No metered provider was used.

Frozen gate: `gate.json`, blob `f8956717b433f18389a798276cf3f35b76cb98b1df5e3d068cd12b2784f75f24`.
Reproduce: `--selftest`, then `--freeze` (needs the endpoint environment), `--dispatch`, `--score`.

Disclosed instrument note (same firing, after the dispatch, before the PR): the sanitizer's path
pattern was rewritten to `/(?:home|root|mnt|media)/\S*`, because a literal home root written out in
the pattern was itself a hit for `scripts/check_serving_ids.py` (the guard reads a leading-slash
home root plus a following token as a home path). Matching behavior is
unchanged - absolute paths under the home, root, mount and media roots are still replaced with
`[PATH]` and `/tmp/...` is still kept - no registered row moved, `raw.jsonl`, `summary.json` and
`gate.json` are byte-unchanged, and the blob above still holds. `prompts.jsonl` was also added
after the dispatch: the prompts are a pure function of the frozen seed policy and every one of its
12 `prompt_sha256` values equals the digest already recorded in `raw.jsonl` and in the archive.

## Findings

**F1 - the archived d\* grid carries no model output. All 12 `raw_content` values are
byte-identical to the prompt** (`raw_content_is_prompt: 12/12`, exact equality, not a prefix),
and **all 12 archived `parsed_answer` values equal the last digit-only token of that prompt**
(`parsed_equals_prompt_last_digit: 12/12`). The single non-zero cell in the exit gate is the
level-1 item seed 21261124: its prompt lists `7: 3` as the last option and its gold is 3, so the
prompt echo parses as correct. `gold_equals_last_option_value` is true for 1 of 12 records, and
that record is the record the `d* = 1` reading rests on. Supporting arithmetic: the archived
`completion_tokens` equals the archived `prompt_tokens` minus a constant 7 at every level
(145/177/209/241 vs 138/170/202/234) - the token fields vary with item size, not with a
response. Evidence level: `Executed`, deterministic byte comparison against tracked files.

**F2 - the prompts are reconstructible. 12/12 regenerated prompt digests reproduce the archived
`prompt_sha256`** through `origin/main`'s generator and harness prompt builder, so the exit-gate
item set is recoverable and this round's dispatch is a true identical-prompt re-run. This is the
one part of the exit-gate record that survives intact.

**F3 - the delivery surface is exactly repeatable, and repeatability of answers was not
measurable. TARr = 1.000 (min 1.000) across k = 3**: all 36 completions are byte-identical to
each other and all 36 completion-token counts are identical. **TARa = 1.000 is vacuous**: every
value is the null parse, because **36 of 36 records are `finish_reason: length` at the 256-token
arm-A cap with an empty visible `content` channel** (sha256 `e3b0c44298fc1c14`, the empty
string), with the whole budget consumed by the `reasoning_content` channel. The post-hoc probe
shows the same at 1024 (0 content chars, 2990 reasoning chars, `length`) and at 2048 (0 content
chars, 4824 reasoning chars, `length`): within the protocol's 2048-token cap the arm-A delivery
contract never reaches the answer channel on this deployment. Evidence level: `Executed`.

**F4 - the archived cell could not be re-run on this pool, and the live reading on this endpoint
delivers nothing at any level.** The archived grid was dispatched on the OLMo 2 32B confirmatory
pin (`dstar-verdict.md`), which was not the model served in this firing's slot, so the 36
dispatches below are an identical-prompt run on a *different* model, not a reproduction of the
OLMo cell. On this endpoint the reading is 0/3 at levels 1, 2, 3 and 4 in all three runs: 1
distinct per-level vector across runs, pooled level-1 cell 0/9, Wilson 95% interval [0.0, 0.299].
McNemar run 1 versus the archived row: b = 0, c = 1, exact p = 1.0, and that comparison is
cross-model, so it carries no inference. The refutation of the exit-gate row does not rest on it:
F1 is model-independent, because the field the verdict was scored from holds the prompt whoever
was dispatched. What F4 adds is the delivery finding for this deployment: 36 of 36 records are
`finish_reason: length` with an empty visible `content` channel at 256 tokens, and 0 content
characters at 1024 and 2048 as well.

**F5 - the round-87 constant-answer-floor test (G7) cannot be run on this build.** Per-item
modal-answer stability is 1.000 on all 12 items only because every item returns the same null; a
shortcut-vs-noise reading needs delivered answers. G7 is recorded as not evaluable here, not as
a pass.

**F6 - trace exposure (#105): 36/36 records expose `reasoning_content`** (message fields
`content, reasoning_content, role`, merge rule selects `reasoning_content`). The shipped harness
reads `message["content"]` only, so neither its raw archive nor this round's arm-A readout can
see either the trace or the answer. Any statement about this deployment's answer channel is a
statement about an empty channel.

**F7 - the scorer cross-check (G8) was not exercised.** Harness-parser-versus-frozen-judge
disagreement is 0 of 36 only because both scorers return no-delivery on an empty channel. This
round provides no evidence about issue #237 either way.

**F8 - two prompt builders exist for the same family and they do not agree.** For the same item,
`harness/harness_run.py:grid_prompt` emits 379 characters with numeric option indices and
"Answer with the option index number only", while `evaluation/frozen/verify.py:build_prompt`
emits 307 characters with letters A-H and "Answer with exactly one option letter" (`identical:
False` at levels 1 and 4). The frozen judge's byte-identical-prompt requirement between the #5
harness dispatch and a scored cell is therefore unsatisfiable today. Filed as a new issue.

## What this changes

- The `d* = 1` exit-gate row is refuted on deterministic grounds, which are stronger than
  round 87's chance-floor grounds: the cell was never a measurement of a response. This is the
  evidence #249 asks the forward-only erratum to carry.
- #100 gets a second deployment measurement, and a warning: a repeatability control on a
  deployment that delivers nothing measures the delivery surface, not the answer. #100 stays
  open; the confirmatory harness change it proposes (a repeated identical run recorded per cell,
  TARr/TARa plus Wilson) is still owed, and it must first be able to deliver an answer.
- The 2048-token truncation wall (#126, re-armed in the 2026-11-24 refreeze) has a new surface
  on this build: the wall is not truncation of a visible answer, it is that no visible answer is
  ever produced within the cap.

## Next steps

1. Forward-only erratum on the M2 exit-gate record (#249), carrying F1 and F4.
2. Harness channel selection and a delivery-budget calibration before any depth claim on a
   thinking deployment (new issue; refs #5, #105, #126, #145, #237).
3. One prompt builder for the digit-matrix family, or an explicit recorded mapping between the
   harness and the frozen judge (new issue; refs #5, #194).
4. Re-fire this same frozen gate on a build where the answer channel is reachable, to give
   #100 a TARa that is not vacuous.

Evidence label: `Executed`, exploratory, no confirmatory cell, no beyond-depth reading.
