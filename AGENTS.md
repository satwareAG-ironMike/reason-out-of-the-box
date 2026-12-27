# DOX framework

- DOX is highly performant AGENTS.md hierarchy installed here
- Agent must follow DOX instructions across any edits

## Core Contract

- AGENTS.md files are binding work contracts for their subtrees
- Work products, source materials, instructions, records, assets, and durable docs must stay understandable from the nearest applicable AGENTS.md plus every parent AGENTS.md above it

## Read Before Editing

1. Read the root AGENTS.md
2. Identify every file or folder you expect to touch
3. Walk from the repository root to each target path
4. Read every AGENTS.md found along each route
5. If a parent AGENTS.md lists a child AGENTS.md whose scope contains the path, read that child and continue from there
6. Use the nearest AGENTS.md as the local contract and parent docs for repo-wide rules
7. If docs conflict, the closer doc controls local work details, but no child doc may weaken DOX

Do not rely on memory. Re-read the applicable DOX chain in the current session before editing.

## Update After Editing

Every meaningful change requires a DOX pass before the task is done.

Update the closest owning AGENTS.md when a change affects:

- purpose, scope, ownership, or responsibilities
- durable structure, contracts, workflows, or operating rules
- required inputs, outputs, permissions, constraints, side effects, or artifacts
- user preferences about behavior, communication, process, organization, or quality
- AGENTS.md creation, deletion, move, rename, or index contents

Update parent docs when parent-level structure, ownership, workflow, or child index changes. Update child docs when parent changes alter local rules. Remove stale or contradictory text immediately. Small edits that do not change behavior or contracts may leave docs unchanged, but the DOX pass still must happen.

## Hierarchy

- Root AGENTS.md is the DOX rail: project-wide instructions, global preferences, durable workflow rules, and the top-level Child DOX Index
- Child AGENTS.md files own domain-specific instructions and their own Child DOX Index
- Each parent explains what its direct children cover and what stays owned by the parent
- The closer a doc is to the work, the more specific and practical it must be

## Child Doc Shape

- Create a child AGENTS.md when a folder becomes a durable boundary with its own purpose, rules, responsibilities, workflow, materials, or quality standards
- Work Guidance must reflect the current standards of the project or user instructions; if there are no specific standards or instructions yet, leave it empty
- Verification must reflect an existing check; if no verification framework exists yet, leave it empty and update it when one exists

Default section order:
- Purpose
- Ownership
- Local Contracts
- Work Guidance
- Verification
- Child DOX Index

## Style

- Keep docs concise, current, and operational
- Document stable contracts, not diary entries
- Put broad rules in parent docs and concrete details in child docs
- Prefer direct bullets with explicit names
- Do not duplicate rules across many files unless each scope needs a local version
- Delete stale notes instead of explaining history
- Trim obvious statements, repeated rules, misplaced detail, and warnings for risks that no longer exist

## Closeout

1. Re-check changed paths against the DOX chain
2. Update nearest owning docs and any affected parents or children
3. Refresh every affected Child DOX Index
4. Remove stale or contradictory text
5. Run existing verification when relevant
6. Report any docs intentionally left unchanged and why

## User Preferences

When the user requests a durable behavior change, record it here or in the relevant child AGENTS.md

- Every agent commit must be signed with the model it actually ran on: the commit message ends with a
  trailer line `Model: <public model name>` only (issue #149, owner ruling 2026-11-19: no provider
  or model-id parenthetical and no quantization-tagged deployment label - squash merges replay trailer
  text onto `main`, and those label shapes are the leak class the serving-id guard rejects in tracked
  files). Detect the model live in the current session (runtime metadata plus a `/v1/models` probe of
  the serving endpoint), never from memory, and quote only the public model name.
  No host paths, hostnames, IPs, or device names in the trailer (public-only rule).

## Project Notes

- This is a research POC (no build, no runtime). Question, verdict, and evidence map live in README.md
- The thesis program (M1-M5) runs on AI agents under docs/agent-execution.md; the repository is the public record; standards are enforced (confrontation records, verifier independence, Executed/Reproduced/Validated labels); resources stay minimal
- Git: `main`, remote github.com/satwareAG-ironMike/reason-out-of-the-box - protected by the
  `main-integrity-gate` ruleset: no force pushes, no branch deletion, linear history, the 3
  ruleset-required status checks (named in the CI bullet below) enforced on every commit
  reaching `main`, no bypass actors. Human review requirement removed 2026-09-06 by owner
  decision. Every change reaches `main` via PR, squash-merged once those checks are green
  (repo-level auto-merge is off, so `gh pr merge --auto` is refused; watch the checks, then
  merge); direct pushes are rejected (GH013) because a pushed commit must already carry the
  passing checks. The required checks carry the strict up-to-date policy: sync the PR branch
  (`gh pr update-branch`, or a local rebase resolving CHANGELOG collisions) before merging.
  A merge is legitimate only with a ``[pr-reviewer] verdict at head `<sha>`: MERGED``
  comment at the exact current head (`scripts/check_pr_reviewer_verdict.py`; a NOT MERGED
  verdict fails the gate, issue #193). Merge head-pinned through the merge API with explicit
  commit_title/commit_message: the fixture lane (issue #206) stacks commit text on PR heads
  within seconds of each push, and a squash landing message composes from the subject and
  body of every squashed commit - the 2026-11-24 sweep kept four of five landings clean this
  way; the exception `76b2807` stands forward-only. Never edit the ruleset without explicit
  user instruction
- Public-only rule: the repository holds only public resources (papers, open repositories, published tools). No personal data, device or network inventories, session state, credentials, or private discussion content - in files or in history
- Paper provenance rule: every archive entry must carry a source ID (arXiv, PubMed,
  or PhilPapers record), authors, venue, year, and peer-review status; entries with
  quotes verified against paper full text are marked `[FT]` in archive/INDEX.md
- No em dashes in any file (project punctuation standard)
- Changes of substance get a CHANGELOG.md entry under [Unreleased] until a version is cut
- CI: GitHub Actions run on every push and PR - archive consistency (`scripts/check_archive.py`),
  markdown hygiene (em/en dashes, `scripts/check_links.py`), a full-history betterleaks secret
  scan, and a serving-id guard (`scripts/check_serving_ids.py`, literal endpoint
  host:port (localhost, 127.x, IPv4) / named device host plus port / GGUF file
  names / quantization-tagged deployment labels / absolute home paths that carry a user name,
  issues #85, #149 and #207; the guard also scans the push-range commit messages on `main`,
  the PR title plus body, and the PR's own commit list on `pull_request` - a squash landing
  composes its message from the squashed commits' subjects and bodies, and planted trailers on
  a PR head are caught before merge, issue #206). The conflict-marker guard, the workflow-YAML
  syntax check and the agent-helper-artifact check run alongside them, and the
  `[pr-reviewer]` verdict-at-head merge gate (`scripts/check_pr_reviewer_verdict.py`) is the
  fourth source of the house merge contract. The archive-consistency, markdown-hygiene and
  secret-scan jobs are the ruleset-required checks; the serving-id guard job (owner go
  2026-11-04) runs on
  every push to `main`, and on every PR, but is not in the ruleset's required list. The single
  action is SHA-pinned; the workflow is read-only (`permissions: contents: read`)
- Local CI parity before pushing: `python3 scripts/check_archive.py --selftest && python3
  scripts/check_archive.py` then `python3 scripts/check_links.py --selftest && python3
  scripts/check_links.py` then `set +e; git grep -n -P "\x{2014}|\x{2013}" -- .; r=$?;
  set -e; [ "$r" -eq 1 ]` (strict: passes only when grep reports "no match", fails on
  dashes or grep error) then `python3 scripts/check_serving_ids.py --selftest && python3
  scripts/check_serving_ids.py`. Gate authority is the `origin/main` copy of a checker: run the
  parity suite from a clean checkout of it (or `git show origin/main:scripts/<name>`), a stale
  copy in a dirty side-branch checkout is not the authority (2026-11-24 sweep: a stale local
  `check_pr_reviewer_verdict.py` passed a comment the real gate rejects).
- Local git hooks (`hooks/`, installed via `bash hooks/install.sh` which sets
  `core.hooksPath=hooks`): pre-commit = a checkout-integrity probe that refuses a re-armed bare
  shared checkout (issue #205), then a betterleaks scan of staged files + the house quality
  checks; pre-push = full-history betterleaks scan + the full suite with selftests. The hooks
  are the early local gate; CI still enforces the pinned betterleaks full-history scan and the
  3 ruleset-required checks
- Nightly consciousness research rounds fire at 02:00 and 04:00 via a systemd user timer on the
  maintainer workstation (issue #65). The runner lives outside this repository (public-only rule: it
  holds the local inference pool), rotates across self-hosted inference endpoints with localhost
  preferred, and health-checks each endpoint before use. Each round posts a summary comment on tracker
  issue #65; findings flow through deduped issues and `research/nightly-*` branches plus PRs (never
  push to main, never merge). Round experiment artifacts (script, prompts, raw responses, scores)
  land under `research/nightly-YYYY-MM-DD-HHMM/`, see [research/AGENTS.md](research/AGENTS.md). A
  round whose experiment arm cannot run must say so in its #65 comment and keep the surviving
  failure record (log, gate output) in its `research/nightly-*` directory; an arm that timed out
  is never reported as a result.
- The automated repo-round family (tracker #83) runs via systemd user timers on the maintainer
  workstation; all runners live outside this repository (public-only rule: they hold the local
  inference pool and local state). Cadence: nightly research 02:00+04:00 (#65); daily PR review
  21:30 (skill-verified validation of open PRs, merge-if-green); weekly maintenance Sun 05:00
  (branch hygiene, deep PR pass); weekly doc collection Sun 08:00 (intro pages synced via the DOX
  closeout rules); weekly issue audit Sun 09:00 (open issues validated against in-repo
  knowledge). The merge gate is unchanged: branch + PR, the 3 ruleset-required checks green,
  squash-merged; agents never push to main and never touch .github or the ruleset. Round
  summaries post to #83.

## Child DOX Index

| Path | Scope | File |
|------|-------|------|
| `archive/` | Paper archive: 141 entries, 19 thematic rounds, INDEX catalog and provenance standards | [AGENTS.md](archive/AGENTS.md) |
| `generators/` | Condition-2 task generators (issue #4): digit matrices, k-hop ladders, the TRAP arithmetic arm (issue #77 T7) and the ARC-style grid generator shipped, plus the contamination-audit pipeline and its digit-matrix canary (issue #3); ladders `mult_mult`/`dp_puzzle` subtypes pending; seed policy, solvability and manifest contracts; permutation-calibrated leak gate, pinned issue #67 negative-control fixtures and the seed-paired shortcut probe (issue #67; a true matched pair is owed, issue #78) | [AGENTS.md](generators/AGENTS.md) |
| `items/` | Generated task items and per-level manifests for the shipped families, public seeds and seed hashes; contract owned by [generators/AGENTS.md](generators/AGENTS.md) | - |
| `harness/` | The inference harness (issue #5): `config.json` as the single source of decoding and seed policy, `harness_run.py` with the documented raw-output archive format and the retry rule; governed by root rules | - |
| `docs/` | Durable project documents (acceptance criteria, counterargument ledger with claim ladder C1-C5, study design plus the activation-patching protocol (`docs/activation-patching-protocol.md`, issue #6), pre-registration package: analysis plan + registration skeleton + version-lock manifest + pre-submission checklist (`docs/pre-submission-checklist.md`, issue #11), IRB protocol draft (issue #7), agent-execution operating model + standards (issue #39), next investigations + thesis timeline, claim ledgers: Hinton-Lemoine, Marcus wall, insect-sentience threshold, round-level adversarial review records in review-rounds/); governed by root rules | - |
| `runs/` | Executed-run record: per-round manifests, raw per-prompt responses, calibration records, regeneration and battery scripts, independent verification records, round reports; immutable manifests, public-only artifacts, Executed/Reproduced/Validated labels | [AGENTS.md](runs/AGENTS.md) |
| `scripts/` | `check_archive.py` archive consistency checker, `check_links.py` markdown link checker and `check_serving_ids.py` endpoint serving-id guard (issue #85; stdlib, each with `--selftest`); run all three before any closeout. The frozen-instrument guards `check_frozen_integrity.py` and `check_frozen_owner_go.py` (issue #194) run whenever a change touches `evaluation/frozen/` | - |
| `evaluation/frozen/` | The frozen judge (issue #194): the decision rule, model pins, per-family verifiers, novelty backends, registered baselines, scorer and sha256 manifest that decide the README claim. Owner-merge-only lane; agents prepare and score, never merge or amend a threshold | [AGENTS.md](evaluation/frozen/AGENTS.md) |
| `research/` | Nightly round artifacts (issue #65): per-firing directories with probe scripts, prompts, raw responses, scores, sanitization and evidence-label contracts, the trace-exposure census (issue #105) and the forward-only errata carve-out over immutable raw records (issue #120); the weekly compute cap lives here (issue #195) | [AGENTS.md](research/AGENTS.md) |
| `explore/` | The open exploratory loop (issue #195): one directory per round with hypothesis, task family, non-reasoning prompts, sampler and budget, scored by the frozen judge; `LEDGER.md` one row per round; kill rule on 10 no-gain rounds or the weekly cap; exploratory only, confirmatory claims go to PROMOTE PRs | [AGENTS.md](explore/AGENTS.md) |
