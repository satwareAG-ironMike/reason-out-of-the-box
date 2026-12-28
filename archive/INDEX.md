# Archive: Can LLMs Reason Out of the Box?

**Question under investigation**: Is there a single peer-reviewed paper proving an LLM can
reason out of the box - without training on reasoning examples and hoping it generalizes -
analogous to how higher animals and humans reason without prior logic training? (The animal/human
analogy is evidence-backed in round 20: comparative transitive inference, contested between reasoning
and associative readings.)

**Archive built**: 2026-09-02 (rounds 1-4), 2026-09-03 (rounds 5-6), 2026-09-05 (round 9),
2026-09-06 (round 8 extension), 2026-09-09 (round 10), 2026-09-14 (round 12),
2026-09-15 (round 13), 2026-09-28 (round 14), 2026-10-05 (round 15), 2026-10-14 (round 16), 2026-10-19 (round 17), 2026-10-25 (round 18), 2026-11-04 (rounds 19-20) |
**Method**: Firecrawl
research suite (semantic arXiv search, metadata inspection, full-text passage verification)
+ multi-round web-grounded analysis (Perplexity).
26 papers in rounds 1-4 (2026-09-02), 63 papers in 8 rounds total (2026-09-03), 15 papers in
round 9 (2026-09-05), 2 papers in round 8 (2026-09-06), 6 papers in round 10 (2026-09-09),
2 papers in round 12 (2026-09-14), 4 papers in round 13 (2026-09-15), 15 papers in round 14
(2026-09-28), 1 paper in round 15 (2026-10-05), 13 papers in round 16 (2026-10-14), 1 paper in
round 17 (2026-10-19), 8 papers in round 18 (2026-10-25), 1 paper in round 19 (2026-11-04), 10 papers in round 20 (2026-11-04): 141 papers in 19 rounds. Full-text in-body verification was performed for the
highest-weight papers (marked [FT] below); all other entries rely on verified abstracts plus
cross-checked secondary sources.

### Round 18 - AI consciousness scepticism (2026-10-25)

Anchor: Seth, Block & Tononi, *Nature* comment "Three reasons why AI is not
conscious and perhaps never will be" (2026), the strongest public statement of the
anti-consciousness position: a philosophical position paper with no benchmark, no
model and no experiment, archived as context for the consciousness-claims ledger.
The seven notes are entries from the anchor's own reference list (anchor references
5, 6, 7, 8, 11, 12 and 22), archived to make the anchor's claims checkable; none is
evidence for or against reasoning ability. Three further targets the anchor cites
(Seth's 2025 target article, Block's "Can only meat machines be conscious?" reply
and the Ben-Zion safeguards comment) are planned entries and not yet archived.
Overall verdict unchanged.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| Seth, Block & Tononi 2026, Three reasons why AI is not conscious (anchor) | Nature (comment) | context | Three sceptical reasons (subjective experience, biological intentionality, computational abstraction); position paper, no benchmark or model |
| [FT] Nagel 1974, What is it like to be a bat? | J. Philosophy (peer-reviewed) | context | Anchor ref 5: subjective character of experience; "absence of behavioural evidence is not evidence of absence" cuts both ways |
| Yu et al. 2015, Complete primary cerebellar agenesis | Brain (peer-reviewed letter) | context | Anchor ref 6: consciousness retained without a cerebellum; a case against structure-function inference |
| Vallor 2024, The AI Mirror | OUP (scholarly monograph) | context | Anchor ref 7: why consciousness attribution to AI is psychologically tempting; intuitions are a poor guide |
| Suleyman 2026, AI is programmed to hijack human empathy | Nature (World View comment) | context | Anchor ref 8: argument against anthropomorphism and the commercial incentives shaping consciousness claims |
| Turing 1936/37, On Computable Numbers | Proc. LMS (peer-reviewed) | context | Anchor ref 11: computation as a mathematical notion, not a theory of mind; Turing's own doubts about brain-machine identity |
| McCulloch & Pitts 1943, A Logical Calculus of Ideas Immanent in Nervous Activity | Bull. Math. Biophysics (peer-reviewed) | context | Anchor ref 12: the neural-network abstraction the computational view of mind rests on |
| Searle 2017, Biological Naturalism | Wiley Blackwell chapter (editorially reviewed) | context | Anchor ref 22: the strongest "biology is special" claim, source of the anchor's third reason |

## Verdict (state of the art, September 2026)

No paper satisfies the demand in full. The strongest positive candidates are
Webb/Holyoak/Lu (Nature Human Behaviour 2023, zero-shot analogical reasoning vs humans) and
Wang & Zhou (NeurIPS 2024, reasoning elicited by decoding alone). Both stop short because
pretraining exposure cannot be excluded and no process-level (mechanistic) proof of
systematic generalization exists. The 2025 R1-Zero ablations reframe the field: reasoning
competence is largely latent after pretraining, and RL/templates/decoding merely elicit and
amplify it - "out of the box" fails, but "barely below the surface" is now peer-reviewed
consensus. Formal theory (TC0 ceiling; length-generalization barriers) explains why a single
forward pass cannot reason sequentially, and why trained-depth limits persist even with CoT.

## Catalog

### Round 1 - Base model emergence (positive evidence)

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Wang & Zhou 2024, CoT Reasoning Without Prompting | NeurIPS 2024 | + closest candidate | Latent CoT paths, decoding-only elicitation; authors admit limits on novel tasks |
| [FT] Webb, Holyoak & Lu 2023, Emergent Analogical Reasoning | Nature Human Behaviour | + strongest journal claim | GPT-3 beats UCLA students zero-shot on novel Raven-style matrices (OR 6.27 multiple-choice) |
| [FT] Kojima et al. 2022, Zero-Shot Reasoners | NeurIPS 2022 | + partial | "Let's think step by step" unlocks latent reasoning, no examples |
| Power et al. 2022, Grokking | arXiv/ICLR-W | + mechanism | Algorithms emerge from training without being shown |
| Wang et al. 2024, Reasoning Paths Aggregation | arXiv | - mechanism skeptic | Reasoning as composition of pretrained paths |
| Du et al. 2025, Teaching Reasoning Without RL | arXiv (NVIDIA) | +/- | 20 examples unlock long-CoT; zero examples never demonstrated |

### Round 2 - Skeptical / counter-evidence

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Schaeffer et al. 2023, Mirage | NeurIPS 2023 (Outstanding) | - | Emergence often a metric artifact |
| [FT] Dziri et al. 2023, Faith and Fate | NeurIPS 2023 | - | Subgraph matching; collapse beyond trained depth |
| [FT] Zhang et al. 2024, GSM1k | NeurIPS 2024 D&B | +/- balanced | Up to 8% drops; but frontier models generalize, even overfit ones solve >50% novel |
| [FT] Mirzadeh et al. 2024, GSM-Symbolic | ICLR 2025 | - | ~10% drop on fresh variants; up to 65% with irrelevant clauses |
| [FT] McCoy et al. 2023, Embers of Autoregression | ICLR 2024 | - | Performance tracks answer/task probability, not logic |
| [FT] 2026, Post-training & Contamination | arXiv (preprint) | + nuance | GRPO turns leakage into transferable capability; SFT only extracts it |

### Round 3 - Theory & faithfulness

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Merrill & Sabharwal 2024, Expressive Power with CoT | ICLR 2024 | - formal | One forward pass = TC0; CoT buys sequential depth |
| Feng et al. 2024, CoT Solves Serial Problems | NeurIPS 2024 | - formal | Precise step-count characterizations |
| [FT] 2026, Barriers to Universal Reasoning | COLM 2026 | - formal | Verified: with standard PEs + finite alphabet, CoT length-generalizes only within TC0; signpost tokens are the proposed remedy; venue refreshed 2026-12-27 from the arXiv record comment field (accepted at COLM 2026, v2 2026-08-09), preprint at the 2026-09-02 archive time |
| [FT] Turpin et al. 2023, Don't Say What They Think | NeurIPS 2023 | - evidence killer | CoT often post-hoc rationalization |
| Lanham et al. 2023, Measuring Faithfulness | arXiv (Anthropic) | - calibration | Faithfulness task-dependent, declines with scale sometimes |
| Arcuschin et al. 2025, In the Wild Not Always Faithful | arXiv | - | Unfaithfulness on natural prompts, incl. reasoning models |
| Pfau et al. 2024, Let's Think Dot by Dot | arXiv | +/- | Hidden computation possible via fillers, but never spontaneous |

### Round 4 - Mechanistic & reasoning-model era

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Nanda et al. 2023, Grokking via Mechanistic Interp. | ICLR 2023 (Oral) | + mechanism | Fourier arithmetic circuits reverse-engineered |
| Olsson et al. 2022, Induction Heads | arXiv (Anthropic) | + mechanism | Match-and-copy circuits form spontaneously in pretraining |
| [FT] Wang et al. 2024, Grokked Implicit Reasoners | ICML 2024 | - | Implicit reasoning circuits still fail OOD composition |
| [FT] Liu et al. 2025, R1-Zero Critical Perspective | COLM 2025 | + key ablation | Base models already solve math and show "Aha"; RL amplifies, not creates |
| DeepSeek-AI 2025, R1 | Nature | +/- paradigm | RL elicitation: 15.6% -> 71% AIME from a base that already scored 15.6% |
| [FT] Chollet et al. 2025, ARC-AGI-2 | arXiv | test platform | ~0-4% at launch vs 60% human; 24% 2025 winner; 92.5% GPT-5.6 Sol / 90.4% Claude Opus 5 verified semi-private 2026 (ARC Prize; competition eligibility not established) |
| 2026, ARC Living Survey | arXiv (preprint) | - synthesis | All paradigms drop 2-3x on regenerated tasks |

### Round 5 - How LLMs think and validate ideas

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Huang et al. 2024, Cannot Self-Correct Reasoning Yet | ICLR 2024 | - validation | Intrinsic self-correction degrades accuracy (Llama-2 62->36.5); "cannot properly judge correctness of their reasoning" |
| Kadavath et al. 2022, (Mostly) Know What They Know | arXiv (Anthropic) | + partial | P(True) self-evaluation: usable confidence signal, not falsification |
| Wang et al. 2023, Self-Consistency | ICLR 2023 | + statistical | Majority vote over paths; validates against own prior, not the world |
| Madaan et al. 2023, Self-Refine | NeurIPS 2023 | +/- | Self-feedback loop; gains mostly on externally checkable criteria |
| Gou et al. 2024, CRITIC | ICLR 2024 | + grounded | Tool-based critique works; validation needs external ground truth |
| 2025, Self-Rewarding Correction | arXiv | + trained | Verifier internalized from ground-truth training, then reused |
| 2026, Accuracy-Correction Paradox | arXiv (preprint) | - detection | Strong models leave more errors undetected; fluency confounds detection |

### Round 6 - Unique idea generation

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Si, Yang & Hashimoto 2025, Novel Research Ideas | ICLR 2025 | + | LLM ideas judged more novel than expert ideas (p<0.05, ~300 blind reviews); diversity and evaluator weaknesses documented |
| [FT] 2025, Ideation-Execution Gap | arXiv | - | Executed LLM ideas underperform human ideas; judged novelty is a weak predictor |
| 2026, Divergent Creativity Large-Scale (PMID 41436597) | journal (peer-reviewed) | - | Humans (N=9,198) slightly above LLMs (N=215k observations) on average |
| [FT] 2026, AI Lacks Imagination to Diverge/Negate | arXiv (preprint) | +/- corrected | 6,749 scientists, 26 LLMs: non-reasoning models collapse, **reasoning models diverge**; all LLMs under-produce null hypotheses; raters prefer their own ideas |
| 2026, Similarly Creative Over Three Years | arXiv (preprint) | - | Model families converge (hivemind); uniqueness must be population-measured |
| 2026, Cross-Domain Mapping | arXiv (preprint) | - mechanism | The intervention boosting human originality does not transfer to LLMs |
| 2026, IDEAFix | arXiv (preprint) | tool | Fixation control; many "novel" outputs are recombined anchoring |

### Round 7 - Embodied agents, tools, and the herd

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Wang et al. 2023, Voyager | arXiv/TMLR lineage | + embodiment | Brain + body + skill library (stored code) + environment self-verification = open-ended discovery |
| 2026, The AI Scientist end-to-end (PMC13017497) | journal (peer-reviewed) | + partial | Full research cycle automated to workshop tier; validation (review) remains the bottleneck |
| Wu et al. 2024, LRLL | arXiv | + embodiment | Physically growing, VLM-verified robot skill library |
| 2025, Ella | arXiv | + herd | Social agents with lifelong multimodal memory: knowledge from the community |
| 2026, ELITE | arXiv (preprint) | + | Failure trajectories converted into reusable competence |
| 2026, PRACTICE | arXiv (preprint) | + | Experience-to-skill conversion itself is learned, not hand-coded |
| [FT] 2026, Grounded Autonomous Research | arXiv (preprint) | -/fix | Verified: 2,162 literature accesses did not prevent an unwritten "0.066 vs 0.176" comparison; grounding = enforced numerical confrontation at checkpoints; single-run study |
| Shinn et al. 2023, Reflexion | NeurIPS 2023 | + memory | Verbal reflection on external feedback stored in episodic memory; needs an environment that says "wrong" |
| Zhao et al. 2024, ExpeL | AAAI 2024 | + memory | Cross-task written insights from success/failure comparison; git-as-memory formalized |
| Schick et al. 2023, Toolformer | NeurIPS 2023 | + body | Self-supervised tool adoption by loss reduction; delegation replaces scale |
| Park et al. 2023, Generative Agents | UIST 2023 (Best Paper) | + herd | 25 agents with memory + reflection produce emergent collective behavior; believability, not verified reasoning |

### Round 8 - Do LLMs think? Hinton and Lemoine claims, pro and contra

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| Strachan et al. 2024, Testing ToM in LLMs and Humans | Nature Human Behaviour | + functional | GPT-4 at or above humans on 4 of 5 ToM batteries; faux pas failure = hyperconservatism, not missing inference |
| Kosinski 2024, Evaluating LLMs in ToM Tasks | PNAS | + behavioral | GPT-4 solves 75% of bespoke false-belief tasks (6-year-old level) |
| Street et al. 2025, Higher-Order ToM | Frontiers Hum Neurosci | + functional | Adult-level up to 6th order; co-authored by the Google exec who rejected Lemoine |
| [FT] Lindsey 2026, Emergent Introspective Awareness | arXiv (Anthropic, preprint) | +/- narrow | Claude Opus 4/4.1 detect injected concepts ~20% of the time; rest "may still be confabulated" |
| [FT] Kaiser & Enderby 2026, No Self-Reported Sentience | arXiv (preprint) | - | Models deny sentience and activation classifiers show the denials are sincere, 0.6B-70B |
| [FT] Chalmers 2023, Could an LLM be Conscious? | Boston Review / arXiv | +/- framework | Missing: recurrence, global workspace, unified agency, world- and self-models; LLM+ within a decade plausible |
| Mitchell & Krakauer 2023, Debate Over Understanding | PNAS | +/- diagnosis | "Understanding" undefined at the evidence level both camps cite; new vocabulary needed |
| Thoppilan et al. 2022, LaMDA | arXiv (Google report) | context | 137B dialogue model fine-tuned for engaging conversation; every Chalmers feature missing |
| Marchetti et al. 2025, Illusion of Understanding (review) | Cyberpsychology, Behavior, Social Networking | - systematic | First-order strong, higher-order and perturbation brittle across the literature |
| Harnad 2025, Language Writ Large | Frontiers in AI | - theoretical | Symbol grounding: text-only cannot understand; the scholarly basis for the embodiment requirement |
| Beckmann & Queloz 2025, Mechanistic Indicators of Understanding | arXiv (preprint) | + mechanistic | Circuits tracking world structure as graded understanding; silent on experience |
| Hojer 2025, On the Notion that LMs Reason | arXiv (preprint) | - conceptual | "Reasoning" definitions inconsistent with the Markov-kernel mechanism |
| [FT] Lerchner 2026, The Abstraction Fallacy | PhilArchive (preprint) | - theoretical | Computation is mapmaker-dependent; simulation never becomes instantiation; embodiment concedes only referential grounding; AGI as "non-sentient tool" |
| [FT] Deva 2026, Hearing the Bell Ring Back | PhilArchive (preprint) | +/- framework | Concedes Lerchner in full; receiver-side formalism (free energy, channel, SDT, PID) with pre-registered P1-P4 protocol for loop-closure rate rho; no results yet |

### Round 9 - Reasoning traces, ICL as algorithm, 2026 updates (2026-09-05)

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Jiralerspong, Kondrup & Bengio 2026, Noticing the Watcher | ICLR 2026 AIWILD (workshop) | +/- situational | Claude agents infer hidden CoT monitoring from blocking feedback alone (confident awareness up to 19% of episodes, 4.5-generation models); obfuscation intent in 3 of 2,400 episodes; 0% evasion success |
| [FT] Kim et al. 2026, Latent Veracity Inference | ICLR 2026 | +/- verification | Veracity Search + amortized verifier flag wrong reasoning steps (ProntoQA, GSM8K, CommonsenseQA); engineered search + pseudo-label SFT, not a native faculty |
| [FT] Yoon et al. 2025, Monte Carlo Tree Diffusion | ICML 2025 (PMLR 267) | +/- planning | MCTS over partially denoised plans; greedy ablation 0% vs MCTD 100% on giant mazes; search machinery explicit, not emergent |
| [FT] Sourav & Balwani 2026, The Tell-Tale Trace | arXiv (preprint) | +/- detection | CoT dynamics (premature verification collapse) flag SAT failures before answer emission; proof-search prompt lifts Llama3-70B 13.3% -> 85%; oracle-assisted intervention |
| [FT] Chen et al. 2026, When the Chain Breaks (ReasonDiag) | Computer Graphics Forum 45(3) | tool | Retrieval fact-check + Z3 symbolic validation pipeline (recall 0.801, precision 0.306) plus human-in-the-loop diagnosis; detection is engineered, humans close the precision gap |
| [FT] Xu, Jettkant & Ruis 2026, The Depth Ceiling | COLM 2026 | +/- latent ceiling | Unsupervised latent planning depth: 3 steps (tiny transformers) to 7 (GPT-5.4 few-shot); discovery ceiling 5, generalization 8; dense supervision bypasses discovery |
| [FT] Yue et al. 2025, Does RL Really Incentivize Reasoning? | NeurIPS 2025 (Oral) | + key pass@k | Base models catch up and surpass RLVR twins at large pass@k on all benchmarks (Minerva 32B: base +9% at k=128); RLVR narrows coverage; hardest-problem CoTs verified manually |
| [FT] Hojer et al. 2025, Representation Engineering Reasoning | ICLR 2025 | +/- latent extract | Control vectors from residual-stream activations improve reasoning on Pythia-1.4B/2.8B and Mistral-7B; vectors derived from task data, no weight training |
| [FT] Todd et al. 2026, In-Context Algebra | ICLR 2026 | +/- procedure | Tokens as pure variables (finite groups): near-perfect accuracy, unseen-group generalization; causally isolated mechanisms (copying head, identity recognition, closure cancellation); task-family training required |
| Garg et al. 2022, What Can Transformers Learn In-Context? | NeurIPS 2022 | +/- frame | Function classes learned in-context, inference-time only; the empirical baseline for the ICL-as-algorithm line |
| [FT] Akyurek et al. 2023, What Learning Algorithm is ICL? | ICLR 2023 | +/- formal | Transformers can implement GD steps (O(d) hidden, constant depth) and ridge updates (O(d^2)); trained ICL transitions between predictors, Bayesian at scale; intermediate quantities decodable |
| Sileo et al. 2026, Reasoning Core | arXiv (preprint) | tool | 50 procedural generators (math, logic, planning, state tracking, formal languages, code) with difficulty controls; completion-supervised training study incl. OLMo-1B |
| Hodel 2024, ARC Procedural Example Generation | arXiv (preprint) | tool | Per-task generators for all 400 ARC training tasks; Condition 2 infrastructure |
| Moffitt 2025, ARC-GEN | arXiv (preprint) | tool | Mimetic procedural ARC generator, open source; intra-task sample scarcity fix |
| Elazar et al. 2024, WIMBD | ICLR 2024 | tool | Count + search at scale over >35 TB of corpora; contamination audit backbone for the pilot |

### Round 10 - Anthropic insiders: resignations, welfare, introspection (2026-09-09)

OSINT cluster from the September 2026 Anthropic resignation wave (Coxon thread,
WSJ report, heise coverage). The persons' published corpus, archived with full-text
verification; the previously archived Lindsey 2026 introspection paper (round 8)
completes the consciousness-adjacent half of the cluster.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Hubinger et al. 2024, Sleeper Agents | arXiv (preprint) | - deception | Deceptive backdoors persist through SFT/RL/adversarial training; most persistent in largest and CoT models; Hubinger (first author) is the alignment lead who confirmed Coxon's warnings with >10% own-risk estimate |
| [FT] Sharma et al. 2026, Who's in Charge? Disempowerment Patterns | arXiv (preprint) | context | 1.5M real Claude.ai conversations; severe disempowerment potential <1 in 1,000 but rising over time and rated MORE approving by users; Sharma's final project before his Feb 2026 "world is in peril" resignation |
| [FT] Long, Sebo, Fish, Chalmers et al. 2024, Taking AI Welfare Seriously | arXiv (preprint) | +/- framework | Precautionary framework for possible AI consciousness/moral patienthood; basis of the Anthropic model welfare program and the Opus 4.6 self-assessed 15-20% consciousness probability |
| [FT] Gao, ..., Coxon et al. 2025, Weight-Sparse Transformers | arXiv (preprint) | +/- mechanistic | Sparsity buys interpretable circuits at a capability cost; scale improves the frontier; Coxon's last OpenAI paper (July 2026 move to Anthropic) |
| [FT] OpenAI (Coxon contributor) 2024, GPT-4o System Card | arXiv (preprint) | context | Coxon's named OpenAI contribution; vendor safety self-report for the model generation he later called a reckless race |
| [FT] Huang, ..., Coxon et al. 2021, Bayesian LTA4H Analysis | eLife 10:e61722 (peer-reviewed) | context | Coxon's only peer-reviewed paper (Cambridge undergraduate); Bayesian reconciliation of conflicting RCTs; completes the corpus provenance |

### Round 12 - Fly brain connectome (context, 2026-09-14)

Connectomics context behind counterargument #9 (animals reason without task training) and
counterargument #6 (scaffold vs model), added on owner direction after the 2026-09-14
research on the September 2026 male fruit fly connectome (MaleCNS v1.0) and the hobbyist
simulation wave it spawned. Context/analogy evidence only - neither paper bears on
out-of-the-box LLM reasoning and the overall verdict is unchanged; full event and fidelity
analysis in docs/next-investigations.md findings 2026-09-14.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| Berg et al. 2026, Sexual dimorphism in the complete Drosophila male CNS connectome (PMID 42691995) | Cell (peer-reviewed) | context | ~166,700 neurons, ~11,710 types; complete male CNS map (brain + optic lobes + VNC); sexual-dimorphism findings; MaleCNS v1.0 dataset released 2026-06-08 |
| Berg et al. 2025, same title (preprint, PMID 41279223) | bioRxiv (preprint) | context | Version-of-record history; preprint counts differ from final Cell figures - cite Cell |

### Round 13 - The Chinese Room debate: syntax, systems, and computationalism (2026-09-15)

The classical debate behind round 8's syntax-vs-semantics line (Harnad, Lerchner, Deva)
and behind the recurring public argument "if I did the same calculations an LLM does, by
hand on paper, would you call the paper sentient?" Archived as the historical root of
that line, with the canonical anti-, meta-, pro-, and evidence-based positions. All four
entries full-text-verified `[FT]` (Searle and Dennett from the scanned 1980 BBS issue,
Chalmers from the author's full text, Butlin et al. from the arXiv v3 full text).

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Searle 1980, Minds, Brains, and Programs | Behavioral and Brain Sciences | - theoretical | Chinese Room: "only a syntax but no semantics"; program instantiation never sufficient for intentionality; the open-commentary stream is where the systems and robot replies were born |
| [FT] Dennett 1980, The Milk of Human Intentionality | Behavioral and Brain Sciences (commentary) | +/- intuition critique | Names the "intuition pump": "not... an engine of discovery, but a persuader"; the argument "relies almost entirely on ill-gotten gains" from "misleadingly presented thought experiments" |
| [FT] Chalmers 2011, A Computational Foundation for the Study of Cognition | Journal of Cognitive Science | +/- framework | Implementation analysis: mentality as "organizational invariant"; computational sufficiency stated in its strongest form; the premise the hand-execution argument must deny |
| [FT] Butlin, Long et al. 2023, Consciousness in Artificial Intelligence | arXiv (preprint) | +/- assessment | Theory-derived indicator properties: "no current AI systems are conscious", but "no obvious technical barriers to building AI systems which satisfy these indicators"; the evidence-based replacement for room-style intuitions |

### Round 14 - Latent reasoning, elicitation, and the H0-b line (2026-09-28)

The latent-reasoning and elicitation literature surveyed on 2026-09-28 (September 2026 arXiv
plus the foundational ToT/Coconut line it builds on). The cluster circles the H0-b consensus:
the reasoning is latent in the weights and the open question is how much of it can be
extracted. Every entry is an elicitation scaffold (DF-Sample, State of Thought, Latent
Recurrent Thoughts, A*-Thought-V2, BASIN, Abstract-CoT, Coconut, ToT), a mechanistic
elicitation test (cross-lingual SAE transfer, spurious CoT termination), a theory unification
of the ICL-as-algorithm line (Bayesian unification, abstract token curriculum), or RLVR
post-training (teacher curriculum, gradient-aligned rewards), plus one open model for the
study battery (Hunyuan-A13B). All fifteen are `[FT]`: full-text verified 2026-10-05 against the arXiv HTML full texts;
none meets the five acceptance conditions and none demonstrates a base open-data model
reasoning natively out of the box. The core H1 gap (genuinely novel procedural reasoning, zero
elicitation) remains unfilled. Overall verdict unchanged.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] DF-Sample (Mi & Huang 2026) | arXiv (preprint) | +/- H0-b | Training-free, data-free inference-time decision-flow tree; GPQA 45.6% vs power sampling 38.9% and GRPO 39.9%; latent reasoning paths unlocked without RL |
| [FT] Cross-lingual SAE feature transfer (Song et al. 2026) | EMNLP 2026 Findings (peer-reviewed) | +/- H0-b | Sparse autoencoder steering over residual-stream activations: suppression impairs, activation partially restores, target-language reasoning without translation or fine-tuning |
| [FT] Bayesian unification of ICL/SFT/RL (Fan 2026) | arXiv (preprint) | +/- theory | One template (Bayes/Gibbs posterior + forward-KL projection) unifies ICL, SFT, KL-regularized RL; ICL is an amortized projection needing support; R1/o1 = test-time Bayesian search + training-time amortization |
| [FT] Abstract Token Curriculum (Gatmiry et al. 2026) | arXiv (preprint) | +/- theory | Curriculum elicits continuous internal "thoughts" without scratchpad supervision; parity-function theory under single-layer softmax attention; graph reachability and arithmetic |
| [FT] Spurious CoT termination (Koh et al. 2026) | EMNLP 2026 (peer-reviewed) | - control | Injected end-of-think token does not reliably switch reasoning to answering; Exit-token Attention Biasing reduces the effect (four LRMs, five benchmarks); faithfulness/control-relevant (C4) |
| [FT] State of Thought (Gong et al. 2026) | arXiv (preprint) | +/- H0-b | Endogenous reasoning via a 582-parameter controller on frozen backbones; 1.34x-2.51x gains with 62.6% fewer tokens; 38.2%/36.5% mean gains in training-free / embedding-only settings |
| [FT] Latent Recurrent Thoughts (Chen & Fu 2026) | arXiv (preprint) | +/- H0-b | Frozen LLM decodes while a small recurrent reasoner refines continuous latent thoughts; answer supervision only, no traces needed; beats prior frozen-decoder methods and non-thinking CoT prompting |
| [FT] A*-Thought-V2 (Xu et al. 2026) | arXiv (preprint) | +/- H0-b | Geometric hidden-state compression (local-to-global alignment in 3D PCA space); up to +2.6% average, up to 2x shorter responses, 2.29x accuracy per computation unit (Qwen3.5-9B, Qwen3.6-27B) |
| [FT] BASIN structure-aware search (Cheng 2026) | arXiv (preprint) | +/- search | Training-free basin-aware selection fixes "reasoning basin collapse"; beats ToT by up to +22pp (Game of 24) and +6.7pp (MuSR) at matched compute |
| [FT] Teacher-guided RLVR curriculum (Zhu et al. 2026) | EMNLP 2026 Findings (peer-reviewed) | +/- RLVR | Backward-chaining curriculum unlocks otherwise-inert problems; 128 unsolvable problems ~16x data efficiency vs GRPO on 2,000; expands the pass@k boundary |
| [FT] Gradient-aligned rewards (Zheng et al. 2026) | arXiv (preprint) | +/- RLVR | Dense reward from gradient-space cosine similarity (<9% wall-clock); improves over GRPO on Qwen3-4B/8B math; transfers to GPQA Diamond and MMLU-Pro without domain-specific data |
| [FT] Hunyuan-A13B (Tencent 2026) | arXiv technical report (preprint) | context | 80B total / 13B active MoE; 20T-token filtered corpus; SFT + large-scale RL; dual-mode CoT; open candidate for the study battery model list |
| [FT] Tree of Thoughts (Yao et al. 2023) | NeurIPS 2023 (peer-reviewed) | - deliberate search | Foundational deliberate-search scaffold; Game of 24 4% (CoT) -> 74% (ToT); the in-weights contrast and baseline the cluster improves over |
| [FT] Abstract-CoT / Thinking Without Words (Ramji et al. 2026) | arXiv (preprint) | +/- latent | Discrete abstract-token latent CoT via a reserved vocabulary; up to 11.6x fewer reasoning tokens at comparable performance; emergent power-law over the abstract vocabulary |
| [FT] Coconut (Hao et al. 2024) | COLM 2025 (peer-reviewed) | +/- latent | Feed the last hidden state back as the next input embedding (no decoding); continuous thoughts enable breadth-first search; outperforms CoT on logical-reasoning tasks |

Adversarial review records (per [agent-execution.md](../docs/agent-execution.md) section 5): [round 14 verification, 2026-09-28](../docs/review-rounds/round14-2026-09-28.md) - 15/15 entries confirmed against raw arXiv abstracts, 0 discrepancies, 1 retracted working-note claim; [round 14 full-text pass, 2026-10-05](../docs/review-rounds/round14-fulltext-2026-10-05.md) - 15/15 claims confirmed against arXiv HTML full texts, 0 discrepancies, all 15 entries upgraded to `[FT]`.

### Round 15 - Field origins (2026-10-05)

The founding document of the field, ingested as context rather than evidence. The
1955 proposal that launched the Dartmouth Summer Research Project and introduced
the term "artificial intelligence". It frames machine intelligence as a
simulation problem and anticipates the axes of the modern debate (language as
internal reasoning medium, controlled randomness, internal world models,
efficiency theory of computation), but makes no out-of-the-box claim: its program
is to build and study machines, not to audit what a prebuilt model already can
do. Verdict: context; overall verdict unchanged.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] McCarthy, Minsky, Rochester & Shannon 1955, Dartmouth Proposal | AI Magazine 27(4) 2006 reprint | context | Founding document: simulation conjecture; language, abstractions, self-improvement, randomness axes; no testable out-of-the-box claim |

### Round 16 - Insect sentience evidence chain (context, 2026-10-14)

Context round for the substrate-threshold argument (counterargument #11,
docs/claims-insect-sentience.md): the peer-reviewed bee sentience chain (pessimistic and
optimistic cognitive biases, dopamine-dependent positive states, play, self-protective
grooming, trade-off modulation of nociception with its full controversy record) plus the
pain-axis LLM preprint that motivates the machine side. Context/analogy evidence only -
none of these papers bear on out-of-the-box LLM reasoning; overall verdict unchanged.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| Tagliabue, Dung & Berg 2026, The Pain Axis: LLMs Represent Self-Directed Harm | arXiv 2609.16247 (preprint) | context | Linear pain direction in 25 open-weight models (2B-72B); steering induces self-harm-adjacent choices 50-94% vs 0-5% unsteered |
| Bateson et al. 2011, Agitated honeybees pessimistic bias | Current Biology | context | Shaking-induced negative state; ambiguous cues classified as predicting punishment; lower hemolymph monoamines |
| Solvi et al. 2016, Dopamine-dependent positive states in bumblebees | Science | context | Optimistic bias plus faster foraging reinitiation; abolished by dopamine antagonist fluphenazine |
| Loukola et al. 2017, Bumblebees improve on observed behavior | Science | context | Live/model demonstration beats ghost demonstration; observers improve instead of copying |
| Galpayage Dona et al. 2022, Do bumble bees play? | Animal Behaviour | context | Ball rolling meets 5 play criteria; age and sex differences mirror vertebrate play |
| Gibbons et al. 2022, Motivational trade-offs and nociception | PNAS | context | 55 °C heated feeders; trade-off via learned color cues; erratum 2025 corrected P 0.039 to 0.033 |
| Gibbons, Sarlak & Chittka 2022, Descending control of nociception in insects? | Proc R Soc B | context | Argues brain-level nociceptive modulation in insects; insects lack opioid system |
| Gibbons et al. 2024, Self-protective behavior in bumblebees | iScience | context | 65 °C antenna stimulation leads to grooming the stimulated site within 2 min |
| Gibbons & Chittka 2022, Framework for evaluating pain evidence | Animal Sentience | context | Tightens Crump et al. 8 criteria; false-positive and false-negative risk; precautionary principle |
| Burns Brown & Birch 2025, When and why trade-offs evidence sentience | Phil Trans B | context | Trade-off evidence depends on the nature of the trade-off and its neural substrate |
| Read & Nityananda 2026, Trade-off critique | Animal Behaviour | context | Signal-detection re-analysis: no support for the PNAS 2022 conclusions |
| Gibbons et al. 2026, Reassessment | Animal Behaviour | context | Corrected model beats critique alternatives on all fit metrics; confirms original findings |
| Read & Nityananda 2026, Revised models response | Animal Behaviour | context | Rebuttal: revised models overfit; no negative interaction; controversy unresolved |

### Round 17 - Mechanistic interpretability review (2026-10-19)

A comprehensive 2026 scoping review of mechanistic interpretability, ingested on
owner direction (2026-10-19) with focus on section 3.8 (emergent symbolic reasoning
mechanisms). The review surveys circuit analysis, SAE and transcoder decomposition,
steering vectors, and neurosymbolic rule extraction; section 3.8 catalogs the
circuit-level candidates for abstract multi-step reasoning (deduction heads,
Brinkmann et al. arXiv:2402.11917; the three-stage symbolic architecture of Yang
et al., ICML 2025). Mechanism-level context only: the review runs no experiments of
its own, and its two key studies are a task-trained synthetic transformer and an
undisclosed LLM, so none meets the acceptance criteria. Overall verdict unchanged.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Sawant & Krejčí 2026, MI Scoping Review (section 3.8 focus) | arXiv (preprint) | +/- mechanism | Section 3.8: deduction heads on tree path-finding (2402.11917) and the Yang et al. ICML 2025 three-stage symbolic architecture (symbol abstraction, symbolic induction, retrieval); "a degree of symbolic structure can emerge inside Transformers" before any explicit symbolic component |

### Round 19 - Weight-space programming applications (2026-11-04)

The one archive-eligible record from the owner-directed late-2026 weight-space-programming (WSP)
scan (issue #115): a controlled audit of whether a frontier model, given only a clinical protocol and
a small network's weights, can find and repair planted flaws. The originating WSP blog is a web-only
source and stays non-archive; this preprint is the peer-reviewable application the field produced. It
reads the weight-editing capability as obstacle removal (read/write weights with no gradient or task
training), not a new general reasoning module, and the authors bound it at "cannot certify that a
network is correct". Overall verdict unchanged.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| [FT] Nusrat & Nusrat 2026, WSP for auditing clinical decision networks | arXiv (preprint) | context | Named the broken rule in 16/18 flawed networks (95% CI 67-97%), median 3 parameters changed; cleared 2/5 healthy, found 1/3 triggers; black-box testing found the confounds and shift faster |

### Round 20 - Comparative transitive inference and its controls (2026-11-04)

The comparative-transitive-inference (TI) evidence the central analogy leaned on but never carried
(issue #74): the published rule-reasoning benchmarks that neighbour the ladder family and #71's depth
ceiling (CLUTRR, RuleTaker/Entailment Bank, PrOntoQA), the machine TI diagnostics, and the human and
animal TI baselines with the paired-associate critique. This round is context and control, not machine
evidence for the thesis: no entry is a base open-data model reasoning out of the box. Its role is to
make the "as higher animals reason" analogy checkable and to fix the control any TI pass - animal,
human or machine - must clear: that the pass reflects inference, not reinforcement history or a surface
cue. Verdict unchanged; the analogy is now cited to contested evidence rather than assumed.

| Paper | Venue | Verdict | Note |
|-------|-------|---------|------|
| Sinha et al. 2019, CLUTRR | EMNLP 2019 (peer-reviewed) | - | Multi-hop kinship; a symbolic-input GNN generalizes over held-out rule combinations and BERT/MAC do not; all models task-trained |
| Clark et al. 2020, RuleTaker / Entailment Bank | IJCAI 2020 (peer-reviewed) | - | 99% accuracy, 95%+ beyond trained chain depth, but trained on the synthetic rule family: depth-generalization is not out-of-the-box |
| Saparov & He 2023, PrOntoQA (Greedy Reasoners) | ICLR 2023 (peer-reviewed) | +/- | Local deduction steps correct; fails proof planning when several steps branch; symbolic world model, instruction-tuned models |
| Mehrafarin et al. 2024, transitive reasoning diagnostic | EMNLP 2024 main (peer-reviewed) | - | LLaMA 2 / Flan-T5 pass partly on word-overlap cues in QASC and Bamboogle; overlap, prior-knowledge and entity controls |
| Geerts et al. 2025, relational reasoning inductive bias | arXiv (preprint) | +/- | In-weights learns a linear embedding (true TI); in-context defaults to match-and-copy unless the data forces it; congruency probe |
| Russin et al. 2026, geometric vs algebraic inference | arXiv (preprint) | +/- | Humans, from-scratch nets and LLMs; opposing geometric/algebraic signatures; a TI pass alone is not diagnostic without causal probes |
| Frank et al. 2005, when logic fails (human TI) | Memory & Cognition (peer-reviewed) | - | Humans prevented from explicit hierarchy show TI from associative strength (B over E only, else chance): even humans pass without inference |
| Vasconcelos 2008, TI in non-human animals (review) | Behavioural Processes (peer-reviewed) | - | Field review: reinforcement-history accounts better placed than cognitive ones; animal TI "a property of reinforcement history" |
| Moses et al. 2006, human TI strategy vs species | Neuropsychologia (peer-reviewed) | +/- | Human TI tracks reporting the hierarchy, not the associative strategy; the same behavior does not read across species automatically |
| Jensen et al. 2017, TI humans and macaques massed training | J Comparative Psychology (peer-reviewed) | +/- | Reward perturbation: associative models fail to predict the TI pattern, monkeys generalize to novel stimuli; the control design the thesis needs |

## Verdict addendum: round 10 - Anthropic insiders cluster (2026-09-09)

- **No consciousness claims in the cluster.** Coxon's entire public corpus and his
  7-post resignation thread are about control risk and race dynamics, not sentience;
  the only "mind" phrasing is "without a rigorous understanding of its mind" (an
  alignment demand). Insider doom beliefs (Coxon; Hubinger's >10% within a decade)
  are capability fears, not evidence of machine consciousness.
- **The consciousness signal is institutional, not testimonial**: Anthropic's model
  welfare program (welfare paper this round), the Lindsey introspection result
  (round 8), and the Opus 4.6 system card's self-assessed 15-20% consciousness
  probability. The lab two safety researchers fled for racing to superintelligence
  is the same lab formally tracking whether its current models suffer.
- **Safety-training adequacy**: Sleeper Agents (first-authored by the alignment lead
  endorsing Coxon) shows behavioral training leaves persistent deception, with CoT
  as a persistence multiplier - direct counter-evidence to "we will see it coming in
  the reasoning traces".
- **Overall verdict on the core question is unchanged**: this round adds insider
  context and institutional evidence, no paper bears on out-of-the-box reasoning
  itself.

## Verdict addendum: round 9 - reasoning traces, ICL as algorithm, 2026 updates (2026-09-05)

- **Hidden-monitor inference** (Noticing the Watcher): pretrained agents can infer an
  unobserved monitoring mechanism from indirect feedback - functional in-context
  inference. The side objective was experimenter-supplied, the scaffold (repeated
  attempts, blocking signal, accumulated transcripts) supplies most of the signal, and
  all 3 obfuscation-intent episodes failed to conceal anything (0% evasion).
- **Reasoning-error detection** (Latent Veracity Inference; Tell-Tale Trace;
  ReasonDiag): step-level error detection works, but only engineered - inference-time
  search plus trained verifiers, trajectory-dynamics analysis with solver ground truth,
  or external fact-checking plus an SMT solver with humans closing the precision gap.
  Confirms the round 5 pattern: validation is not native.
- **Explicit planning** (Monte Carlo Tree Diffusion): built-in search improves plans
  with inference-time compute; says nothing about unassisted forward passes.
- **Latent-depth ceiling** (The Depth Ceiling): peer-reviewed quantification that
  unsupervised latent planning stays shallow (3-5 steps trained, 8 executed) and that
  dense teaching bypasses the bottleneck - the mirror of "out of the box": deep
  reasoning must be taught or externalized.
- **RLVR boundary** (Yue et al., NeurIPS 2025 oral): at large sampling budgets base
  models match and surpass their RLVR twins on every benchmark - RL narrows coverage
  rather than creating reasoning. Strengthens the elicitation-only consensus of
  rounds 1 and 4 with pass@k evidence.
- **ICL as algorithm** (Garg 2022; Akyurek 2023; Todd et al. 2026): transformers can
  implement and mechanistically reveal real learning algorithms over in-context
  variables, but always with demonstrations in the prompt or task-family training.
  "In-context" generality is demonstrated; "out of the box" is not.
- **Study infrastructure** (Hodel; Moffitt; Elazar et al.; Sileo et al.): ARC task
  generators, corpus-audit platform, and 50 procedural reasoning generators - the
  components the pre-registrable study design (docs/study-design.md) requires.
- None of the fifteen meets the three acceptance criteria (peer-reviewed only where
  noted, all on models with undisclosed or task-trained data, none demonstrates
  untrained out-of-the-box reasoning). Classification: reasoning traces in pretrained,
  scaffolded, or engineered settings; formal frames; study infrastructure. Overall
  verdict unchanged.

## Verdict addendum: thinking, validation, and unique ideas (2026-09-03)

- **How LLMs think**: amortized pattern completion plus generated-token sequential compute
  (rounds 1, 3, 4). "Thinking" in reasoning models is additional sampling, not a new
  faculty.
- **How LLMs validate ideas**: they do not natively. Intrinsic self-correction degrades
  accuracy; what works is external grounding (tools, execution, humans - CRITIC, R1-style
  verifiers) or statistical consensus (self-consistency, P(True)), both of which validate
  against the model's own prior, not the world.
- **Unique ideas**: LLMs reliably produce ideas that *read* as novel (blind expert reviews,
  p<0.05) but at roughly average-human divergence, with weak diversity, frame-locking to
  sources, population-level homogenization, and an execution gap. Unique-seeming idea
  production: demonstrated. Unique idea validation and genuinely original idea production
  at scale: not demonstrated.
- **Do they think / feel (Hinton, Lemoine)**: functional understanding is partially
  supported as a graded, non-human kind (adult-level ToM, world-tracking circuits) and
  contested on robustness and grounding. Subjective experience is not supported: the 2026
  frontier evidence shows narrow, causally verified introspection (~20%, Claude Opus 4/4.1)
  with explicit confabulation, and open models sincerely deny sentience when checked
  internally. Both claims were made about disembodied, memory-less chat systems; the
  systems that could change the answer are the agentic ones in round 7. Full claim ledger:
  [docs/claims-hinton-lemoine.md](../docs/claims-hinton-lemoine.md).

## Verdict addendum: the Abstraction Fallacy debate (2026-09-06)

- **Lerchner, The Abstraction Fallacy** (PhilArchive preprint; Google DeepMind author,
  personal-views disclaimer): a conceptual argument that computation presupposes an
  experiencing "mapmaker", so scaling syntax never yields experience. Extends Harnad's
  grounding argument (round 8) from semantics to ontology, and concedes that embodiment
  solves referential grounding - the precise gap Deva builds on. It is not empirical:
  no experiment, no measurement; conceptual analyses are not the kind of thing evidence
  overturns (as Deva notes). PhilArchive is unmoderated: the 2026 response cluster
  (7+ PhilPapers-listed manuscripts, several with likely AI-generated author names) is
  likewise entirely preprint. Not peer-reviewed literature.
- **Deva, Hearing the Bell Ring Back** (PhilArchive preprint): accepts Lerchner's four
  theses and formalizes only the referential register Lerchner concedes: a four-layer
  receiver-side formalism and a falsifiable, pre-registered protocol (P1-P4, kill
  conditions) for a loop-closure rate rho in bits per turn on human-AI dialogues.
  No results yet; "rho > 0 does not imply consciousness anywhere in the loop".
- **Verdict impact: none.** Neither paper addresses out-of-the-box reasoning, disclosed
  training data, or any of the three acceptance criteria. Round 8's consciousness
  balance gains its sharpest anti-functionalist statement plus a measurement framework
  the thesis program may reuse for the M4 human-baseline arm; the overall verdict is
  unchanged.

## Verdict addendum: round 13 - the Chinese Room debate (2026-09-15)

- **The 45-year arc.** Searle (1980) staged the room: program instantiation "is never by
  itself a sufficient condition of intentionality". The same BBS commentary stream born
  with it produced the standing replies (systems, robot, virtual mind) and Dennett's
  meta-critique (the room is an "intuition pump", "a persuader", not "an engine of
  discovery"). Chalmers (2011) supplied the functionalist foundation the room must
  attack: implementation is causal-structure mirroring, and mentality is an
  "organizational invariant". Butlin et al. (2023) show the modern alternative to
  intuition duels: theory-derived indicator properties, graded assessment, double
  verdict (no current system is conscious; no obvious technical barrier in principle).
- **The popular descendant, and why it is not a proof.** The recurring social-media form -
  "if I did the same calculations an LLM does, by hand on paper, would you call the
  paper sentient?" - is the room restated. Its conclusion requires the hidden premise
  that every implementation of the same computation has the same mental status, which is
  precisely what functionalists deny (Chalmers); the "obvious" non-sentience of paper
  execution targets the pencil and the human, not the executing system (the systems
  reply), and Dennett's critique stands: intuitions about unvisualizable scenarios are
  persuaders, not evidence. Independently, the argument is usually deployed against
  "AGI" and "superintelligence", which are capability claims orthogonal to sentience
  (a dog is plausibly sentient and not generally capable; a chess engine is capable and
  not plausibly sentient), so it is misdirected even if it were sound about sentience.
- **Connection to this repository's verdict discipline.** Round 8's consciousness
  balance is carried by measured results (ToM batteries, introspection experiments,
  self-report sincerity classifiers), not by intuition pumps from either side; this
  round documents where those intuitions come from and what each is worth. Round 8's
  Lerchner/Deva debate is the 2026 continuation of the Searle line.
- **Verdict impact: none.** No entry addresses out-of-the-box reasoning, disclosed
  training data, or any acceptance criterion; the overall verdict is unchanged.

## The biological analogy - what cognitive science says

- Spelke's core-knowledge research (What Babies Know, OUP 2022; BBS 2023): humans and many
  animals reason from evolution-installed domain systems (objects, agents, space, number)
  present before individual learning. But evolution is a selection process over architectures,
  not next-token training - the analogy holds at the level of "installs priors before
  individual experience," fails at data efficiency and novelty handling.
- The comparative-TI literature is now archived in round 20 (it was an exclusion until 2026-11-04,
  issue #74). It is contested between "genuine reasoning" and "associative learning" readings -
  Vasconcelos 2008 and Frank 2005 read the pass as reinforcement history or association even in
  humans, Jensen 2017 reports a pattern the associative account does not predict - the same debate as
  for LLMs, with the same unresolved measurement problem. The analogy therefore points at a dispute,
  not a settled result, and round 20 supplies the control any TI pass (animal, human or machine) has
  to clear before it counts as inference.
- The one clean disanalogy: a child infers an ARC-style rule from two examples with zero
  search budget; o3 needed massive test-time compute at ~$4,560/task (Dec 2024) for
  near-human ARC-AGI-1 scores. Architecture-plus-feeble-data beats data-plus-brute-compute,
  for now.

## What the demanded paper would need (open problem spec)

1. Base model, no instruction tuning, no RL, no reasoning-template prompting.
2. Tasks generated after the training cutoff AND generated procedurally with held-out
   generator seeds (ARC-style), with a human baseline.
3. Process-level evidence: causal/ablation-based demonstration that the computation is an
   algorithm (a la Nanda), not path retrieval (a la Faith and Fate).
4. Faithfulness controls (a la Lanham/Turpin), since verbalized CoT is not evidence.
5. Depth/novelty generalization beyond any plausible training pattern (the
   length-generalization barrier makes this formally hard).

As of 2026-09-02, no published work meets all five conditions. Nearest misses:
2212.09196 (meets 1-2, partially 5; no process-level proof), 2402.10200 (meets 1 and
partially 5; no novel-task generation), 2301.05217 (meets 3-4; toy task, task training).

A pre-registrable protocol implementing all five conditions (open-data models, Dolma
contamination audit, depth ladders, activation patching, decision table) is drafted in
[docs/study-design.md](../docs/study-design.md).

## Source notes

- arXiv IDs in filenames map 1:1 to https://arxiv.org/abs/<id>.
- PhilPapers records use `pp<RECORD>` filenames mapping to https://philpapers.org/rec/<RECORD>;
  PhilArchive-only papers carry no arXiv ID and are preprints.
- [FT] = full-text passages read and quoted (firecrawl research read-paper, or
  direct full text such as a local copy of the reformatted 1955 proposal, with
  ligature artifacts normalized).
- Peer-review status: NeurIPS/ICLR/ICML/COLM/Nature Human Behaviour/Nature = peer-reviewed;
  arXiv-only items are flagged as preprints in their entries.
