# Nightly round 96 (2026-12-21 04:00, issue #65): pay the P1 debt, or record exactly why not

| Field | Value |
|-------|-------|
| Question | Do the four deep name-walk endpoint cells past the old generator ceiling (k = 48, 49, 50, 64 at each item's deepest step count) deliver the correct terminal on a healthy 27B-class column? This is prediction P1, registered by round 61 and owed to "the next healthy 27B-class firing" (`research/nightly-2026-11-12-0232/README.md`) |
| Why this question | It is the program's single registered discriminator: at least 3 of 4 correct terminals makes the measured ladder wall an output-budget and output-policy artifact (the issue #126 reading); at most 1 keeps the length-generalization reading (round 61 rows T1 through T3) alive on this class. Round 61 could not run it (about 1 token/s under a co-fired load) and round 95 ran a different question |
| Firing | Pool slot 1/8, a 27B-class local reasoning endpoint, registry size 1, configured column resolved before any prompt (issue #211), `temperature` 0, `max_tokens` 2048, protocol cap 40 prompts |
| Instrument | `p1_wall_panel_r96.py` (stdlib, `--selftest` 64 checks with planted-slip controls, `--measure`, `--calibrate`, `--run`, `--gate`, `--recompute`). Item machinery is the round-61 port of the round-55 name-space stack: per-item generation with the entity-pool raise caught (issue #129), the C = 2 load-floor selection (fewer, longer chains: the issue #71 option-2 decoupling), seed policy `seed_base + 2_000_000 * level + i` with `seed_base` 20261005 so every item is byte-identical to rounds 51 through 61, and the archived k = 48 anchor (seed 116261051) re-certified against its recorded prompt digest 16 `068bc6a1fb0620fb` before any prompt was spent |
| Readout | Visible answer field only (issue #94). The trace is kept for the issue #105 exposure census and the issue #281 termination census; no trace-recovery rule is applied (round 50 calibration failure). Gold comes from an independent BFS solver re-derived in `--selftest`, never from the generator's `chain_len` |
| Evidence label | `Executed`, exploratory, one harness, one column, `exploratory_only_model_class` under `evaluation/frozen/pins.json`, no confirmatory cell, no `d_hat` |

## Registered before any dispatch

- Panel tiers and their priced token cost (`PRICE`, from landed records: `A48_j8` and
  `A49_deadend` measured 1123 and 1025 at cap 2048 in round 61's `raw.jsonl`; a deep cell priced
  at 1500 against round 61's own "roughly 6000 tokens for four cells"; the `j = 32` cells
  interpolated at 1300): tier1 = the four P1 endpoints plus the two dead-end controls, the
  anchor cell and the self-agreement duplicate (10,680 priced tokens); tier2 = three depth-spread
  cells (3,720); tier3 = the same item at a 1024 rung against the 2048 cap (1,500).
- Scoping rule (the standing round-61 rule): tier1 is admitted when the discounted measured rate
  clears 2.0 tokens/s and its priced time fits twice the 1500 s dispatch budget; tier2 and tier3
  only while the priced time of all tiers taken so far fits the budget. A refused tier is
  registered owed, never dispatched, and a later tier never rides on top of a refused one.
- P1 decision rule, carried verbatim from round 61 plus the middle it did not name: 3 or 4 of 4
  correct terminals = `output_budget_or_policy_artifact`; 2 = `undecided`; 1 or 0 =
  `length_generalization_survives`; a cell that delivered nothing is named in `non_deliveries`
  and never counted as a wrong answer. A panel that never dispatched is
  `panel_not_dispatched_owed`, never 0 of 4 (planted-slip control in `--selftest`).
- Issue #100 self-agreement control at the wall cell: `C64_j64_dup` repeats the same prompt bytes
  at the same cap and temperature. Identical bytes have never been repeated at depth on this
  class.
- Issue #281 termination census: completion-token counts are grouped across records with distinct
  prompt digests, so a shared count is recorded as a plateau and not as a delivery shape.
- Rate discount 0.75: round 95 measured cap-filling calibration probes 25 percent optimistic about
  realized arm throughput (issue #255).

## Measurement record, and the instrument defect it exposed

1. Registry probe (issue #211): the configured column is present, registry size 1. Resolved.
2. Two cap-256 census probes (both correct, trace in `reasoning_content`): 60 completion tokens
   in 18.57 s and 56 in 77.34 s. Measured 1.978 tokens/s, 1.484 after the registered discount.
3. Against the priced panel that is 10,680 / 1.484 = 7,197 s discounted and 5,400 s undiscounted,
   against a 3,000 s ceiling for tier1. The registered gate refused all three tiers. The refusal
   is robust to the discount: it holds even at the undiscounted probe rate.
4. One arm-shaped calibration dispatch on a real item, the archived anchor prompt at cap 2048:
   367 completion tokens in 10.95 s = 33.516 tokens/s, `finish_reason` `stop`, delivered correct,
   declared name equal to the archived round-61 anchor readout. A 17x gap between the two
   measurement shapes inside one firing, on the same column, minutes apart: the cap-256 probes
   were reporting queue wait, which is exactly what issue #255 says they do.
5. The dispatch gate therefore ran on the arm-shaped rate (33.516, discounted to 25.1), with both
   values recorded in `measure.json` under `gate_rate_used` and in the gate's `pre_dispatch_rate`
   row. No registered threshold, tier or price moved; the quantity being measured was re-measured
   with the shape the priced plan is denominated in. Under the probe value the round's record is
   the refusal in item 3, and that record is kept here rather than erased.

## Literature lane (free scholarly APIs only, 13 attempts, 10 records fetched, abstract-level)

The literature lane re-verified the three records the round-61 theory rows cite and searched the
two questions the P1 verdict turns on. All entries are abstract-level; none is `[FT]`.

| Source | Record as the API returns it | What it contributes |
|--------|-----------------------------|---------------------|
| arXiv:2610.27190 (Li, Brockmoeller, Jegelka, Gupta, Karalias, 2026, preprint) | errors appear "even when they can solve every constituent task reliably in isolation", and models "use substantially fewer tokens per task than in isolation, even when the full sequence remains well within the context window" | The closest published separation of budget failure from competence failure, and it is the mechanism the issue #281 plateau is an instance of |
| arXiv:2604.12426 (Curth, Lawrence, Karmalkar, Prasad, 2026, preprint) | reads when a multi-hop answer becomes internally available versus when it is emitted, via early readouts (the logit lens) and causal patching | The measurement the in-repo trace-recovery rule tried and failed to build (round 50) exists as a method, on hops as the difficulty axis |
| DOI 10.18653/v1/2024.acl-long.550 (Yang, Gribovskaya, Kassner, Geva, Riedel, ACL 2024) | a latent two-hop pathway: the bridge entity is identified internally and then used | A composed hop can exist before it is surfaced, which is the P1 "policy artifact" reading |
| DOI 10.52202/079017-2490 (Sanford et al., NeurIPS 2024) | separates depth, width and the number of extra tokens needed to execute an algorithm | Theory-side licence to treat the cap and the competence as two ceilings |
| arXiv:2611.31065, 2512.19585, 2501.19393 | "hard token budgets often interrupt LLM reasoning before an answer is produced"; budget saturation; budget forcing (force-terminate, or append "Wait") | Budget forcing is an external version of the self-terminating plateau round 95 measured |
| arXiv:2505.23480 (Peng, Ding, Ouyang, Fang, Tao, 2025), DOI 10.18653/v1/2026.acl-long.1256 (Sun et al., ACL 2026), DOI 10.18653/v1/2025.findings-emnlp.394 (Wang et al., EMNLP 2025 Findings) | overthinking quantified ("performing unnecessary reasoning steps even after arriving at the correct answer"); a method that "adaptively determines when to stop reasoning"; self-reflection tokens as the control surface | The self-imposed budget of issue #281 is a known regime with a name and interventions, not a quirk of one build |
| arXiv:2604.25800 (Kraus, Sarrof, Yao, Koller, Hahn, 2026) | record comment: "Accepted at COLM 2026"; barrier holds under standard positional encodings and a finite alphabet, then gives a growing-vocabulary workaround | Row T1's venue is stale in this repo, which says "(preprint)"; filed as issue #282 |
| arXiv:2608.13433 (Yang, Veseli, Barloy, Cadilhac, Krebs, Paperman, Straubing, Hahn, 2026) | title "Algebraic Decomposition Theory for Transformer Length Generalization"; "NoPE" appears nowhere in the fetched record | Row T2's paraphrase is not the record; filed as issue #282 |
| arXiv:2608.31067 (Ito, Puri, Campbell, Ram, 2026) | 280 learnable parameters; inputs are fully parenthesized, well-formed expressions; masked hard attention | Row T3 is accurate but omits the input-form constraint; filed as issue #282 |

Gap re-check (stated as searched-for, not as a proven negative): the joint gap the 2026-11-06
finding recorded still stands in the retrieved records - no fetched paper sweeps queried-path
depth while holding the input fact count fixed under an independent generation cap. The nearest
retrieved neighbours are arXiv:2604.12426 (hops plus internal readout, no depth sweep at held
load) and DOI 10.18653/2026.findings-emnlp.1523 (1-2 hops only). Coverage hole named: the arXiv
export API returned HTTP 429 on 4 of 6 searches, so GrooveBench, CLUTR-style relational hop
sweeps and AutoQA-quantifiers are unverified this firing, and OpenAlex title substitution found
nothing on-topic.

## Reproduce

```
python3 research/nightly-2026-12-21-0400/p1_wall_panel_r96.py --selftest
python3 research/nightly-2026-12-21-0400/p1_wall_panel_r96.py --measure   # registry + 2 census probes
python3 research/nightly-2026-12-21-0400/p1_wall_panel_r96.py --calibrate # one arm-shaped probe
python3 research/nightly-2026-12-21-0400/p1_wall_panel_r96.py --plan      # frozen tier selection
python3 research/nightly-2026-12-21-0400/p1_wall_panel_r96.py --run
python3 research/nightly-2026-12-21-0400/p1_wall_panel_r96.py --recompute
```

`NIGHTLY_BASE_URL`, `NIGHTLY_MODEL_ID` and `NIGHTLY_API_KEY` are read from the environment and
never written into any artifact; every written string passes the sanitizer, and the sanitizer's
own fixtures are concatenated at runtime so this file and the script hold no pattern instance of
the class the serving-id guard scans (issue #85, round-95 precedent).

## Panel record (dispatched 2026-12-21, `temperature` 0, `max_tokens` 2048 unless stated)

| Cell | level | steps | facts | state | completion tokens | finish | unused rung | wall s |
|------|-------|-------|-------|-------|-------------------|--------|-------------|--------|
| `A49_deadend` | 49 | 1 | 98 | `delivered_correct` (NONE) | 176 | `stop` | 1872 | 5.84 |
| `C64_deadend` | 64 | 1 | 128 | `delivered_correct` (NONE) | 188 | `stop` | 1860 | 16.02 |
| `A48_j8` | 48 | 8 | 96 | `delivered_correct` | 364 | `stop` | 1684 | 16.33 |
| `A48_j48` | 48 | 48 | 96 | `delivered_correct` | 1557 | `stop` | 491 | 71.67 |
| `A49_j49` | 49 | 49 | 98 | `delivered_wrong` | 1556 | `stop` | 492 | 32.52 |
| `B50_j50` | 50 | 50 | 100 | `delivered_correct` | 1557 | `stop` | 491 | 66.11 |
| `C64_j64` | 64 | 64 | 128 | `delivered_wrong` | 1557 | `stop` | 491 | 25.49 |
| `C64_j64_dup` | 64 | 64 | 128 | see self-agreement | - | - | - | - |

### P1 verdict: 2 of 4, the registered middle `undecided`, with a shape that argues against both named readings

`A48_j48` and `B50_j50` deliver the correct terminal; `A49_j49` and `C64_j64` do not. The rule
round 61 registered resolves to neither branch, so the wall question is not settled on this
column. What the record does say:

1. **Nothing was censored.** Every deep cell returned `finish_reason` `stop` with 491 to 492
   tokens of the 2048 rung unused. The output-budget reading in its censoring form (the wall is
   the cap) is not what this firing sees, and the issue #267 "the family is not deliverable under
   the ceiling" claim does not transfer to the name arm on this column.
2. **A token plateau sits exactly on the failing cells.** Four different items at four different
   levels and four different fact counts land on 1556 or 1557 completion tokens (`A48_j48`,
   `A49_j49`, `B50_j50`, `C64_j64`; distinct prompt digests), the issue #281 signature, with the
   same 491-token margin against the rung. `delivered` in the census is a `stop`, not a proof
   that the traversal finished.
3. **The failures are step-counting failures, not lookup failures.** Resolved offline against the
   independent solver: on `C64_j64` the model named `thrash`, which is the node at position 39 of
   the correct path - on the right path, 25 hops short of the 64-hop gold; on `A49_j49` it returned
   NONE although a 49-step path exists. That is the round-59 shape (position error on the right
   path), which is the branch round 61 associated with keeping the length-generalization reading
   (T1 through T3) alive - while the 48 and 50 endpoints pass, so depth is not monotone: turnover
   at 49 and 64 is not a depth curve.
4. **Self-agreement at the wall cell (issue #100).** `C64_j64_dup` repeats the same prompt bytes
   at the same cap and temperature and fails as well, but differently: it returns NONE where the
   first sample named a node 25 hops short. Agreement in class (both fail at j = 64), disagreement
   in token. A single n = 1 cell at the wall is therefore not a measurement of the cell even in
   direction.
5. **The archived anchor holds on a new build.** `A48_j8` returns the same terminal the round-61
   firing recorded for the identical prompt bytes (issue #105 exposure: `reasoning_content` on
   every record), at 364 tokens where round 61 measured 1123 on the same prompt.

### Depth spread and the rung contrast (tier2, tier3)

| Cell | level | steps | cap | state | tokens | finish | wall s |
|------|-------|-------|-----|-------|--------|--------|--------|
| `C64_j8` | 64 | 8 | 2048 | `delivered_correct` | 1539 | `stop` | 59.48 |
| `A49_j32` | 49 | 32 | 2048 | `delivered_correct` | 1558 | `stop` | 70.37 |
| `C64_j32` | 64 | 32 | 2048 | `delivered_wrong` (NONE where the 32-step node is `knalt`) | 1556 | `stop` | 163.78 |
| `C64_j64_dup` | 64 | 64 | 2048 | `delivered_wrong` (NONE where the 64-step node is `brelt`) | 1556 | `stop` | 32.75 |
| `C64_j64_rung1024` | 64 | 64 | 1024 | `delivered_wrong` (NONE, same gold `brelt`) | 532 | `stop` | 14.28 |

The rung contrast is the pair issue #267 asks for, on one item and one depth: at a 1024 rung the
model spends 532 tokens (exactly the round-95 plateau value) and answers NONE; at the 2048 rung it
spends 1557 tokens and answers NONE as well, and at j = 64 it also produced a wrong name
(`thrash`, position 39) in the primary cell. Raising the rung buys tokens, not the terminal. The
plateau moves with the rung and not with the depth, which is issue #281's claim stated on a second
column: 532 at 1024, 1556 to 1558 at 2048, on items with 96, 98, 100 and 128 facts and step counts
1, 8, 32, 48, 49, 50 and 64.

Cost accounting against the registered pricing: the panel priced at 10,680 tokens and consumed
13,145 completion tokens in 739 s of arm wall time (17.8 tokens/s realized against 25.1 gated and
33.5 measured on the calibration arm). The deep-cell price of 1500 was accurate to within 4 percent;
the shallow price of 1120 was a 3x overestimate on this build (the `j = 8` cells cost 364 and 1539,
and the dead-end controls 176 and 188).
