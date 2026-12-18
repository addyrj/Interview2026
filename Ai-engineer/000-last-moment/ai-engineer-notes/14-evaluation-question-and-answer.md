# Evaluation Q&A

## Important scenario Q&A

**Q. The overall evaluation score rises while enterprise users report worse answers. What next?**

**A.** Slice by task, data and entitlement, reproduce the reports against the baseline, and gate the affected cases separately.

## [389. Why Evaluation Matters](../../ai-engineer-notes/14-evaluation/389-why-evaluation-matters.md)

**Q. Tricky interview question**

**Q**: "Your RAG bot scores 92% on your eval set but users complain about wrong answers. How is that possible?"

**A.** The eval set does not represent real traffic (selection bias, too easy, too clean), or it leaked into prompt tuning (overfitting), or the metric is weak (e.g. LLM judge that likes fluent text). Also production has drifting documents and new question types. Fix: sample real queries into the dataset regularly, add failure cases from user feedback, use held-out data, combine offline eval with online monitoring, and audit the judge against human labels.

**Q1. What is a golden dataset?**

**A.** A curated set of inputs with trusted expected outputs (and sometimes source documents), used as the fixed yardstick to compare system versions.

**Q2. Why can't we use normal unit tests for LLM apps?**

**A.** Outputs vary in wording, so exact equality fails. We still use unit tests for deterministic parts (parsers, routers), but need metrics and judges for free-text quality.

**Q3. What is the difference between offline and online evaluation?**

**A.** Offline: run on a fixed dataset before release (repeatable, safe). Online: measure on live traffic (thumbs, escalation rate, sampled LLM-judge scores). You need both: offline for gating, online for reality.

**Q4. What is a regression and how do you catch it?**

**A.** A regression is when a change makes previously good behaviour worse. Catch it by re-running the same dataset in CI and failing the build when scores drop beyond a tolerance.

Q5 (Hard): How do you evaluate a RAG system end to end and still know which component is at fault?
A5: Evaluate retrieval and generation separately. Retrieval: context precision/recall, hit-rate on gold chunks. Generation: faithfulness (grounded in context?) and answer relevancy/correctness. Then read the pattern: low recall means fix chunking/embeddings; low faithfulness with good context means fix prompt or model; low relevancy means the answer drifts from the question. This component-level view tells you where to spend effort.

## [390. RAG Evaluation Metrics](../../ai-engineer-notes/14-evaluation/390-rag-evaluation-metrics.md)

**Q. Tricky interview question**

**Q**: "Faithfulness is 0.98 but answer correctness is 0.40. What is happening?"

**A.** The model is faithfully repeating the context, but the context is wrong or incomplete (retrieval problem). Check context recall and precision: probably the retriever fetched outdated or irrelevant chunks, so a perfectly "grounded" answer is still wrong. High faithfulness only proves the model did not invent facts beyond the context.

**Q1. Which metrics evaluate retrieval and which evaluate generation?**

**A.** Retrieval: context precision, context recall (and context relevancy). Generation: faithfulness, answer relevancy. Answer correctness evaluates the final output against a reference.

**Q2. Do you always need a reference answer?**

**A.** No. Faithfulness, answer relevancy and context relevancy are reference-free. Context recall, reference-based precision and answer correctness need a ground-truth reference.

**Q3. What does a score of 0.7 mean?**

**A.** It is a relative number from a judge, not a probability of truth. Compare it across versions on the same dataset; do not treat 0.7 as absolute.

**Q4. Why do we use an LLM as the judge for these metrics?**

**A.** Text meaning cannot be checked by string match. A judge LLM can decompose an answer into claims and check each against context. The cost is tokens, latency and judge bias.

Q5 (Hard): Retrieval metrics look great but users still get bad answers. List possible causes.
A5: (1) Eval set unrepresentative of real queries. (2) Judge misses subtle errors (numbers, units). (3) The right chunk is retrieved but buried in a long context ("lost in the middle"). (4) Prompt allows the model to mix in outside knowledge. (5) Documents changed after the eval set was built. (6) Multi-hop questions need several chunks combined, while per-chunk metrics look fine. Investigate with failure sampling and human review of 30-50 failures.

## [391. Faithfulness Score](../../ai-engineer-notes/14-evaluation/391-faithfulness-score.md)

**Q. Tricky interview question**

**Q**: "The answer says 'I don't know'. What is its faithfulness score, and is that good?"

**A.** An abstention contains no factual claims, so many implementations return 0 or NaN/undefined, or 1 (no unsupported claims), depending on the library. Do not read it as good or bad. Handle abstentions separately: count abstention rate, and check with context recall whether abstaining was justified (context really lacked the info) or a retrieval miss. Otherwise a model that always says "I don't know" gets perfect faithfulness while being useless.

**Q1. Write the faithfulness formula.**

**A.** Faithfulness = (number of answer claims supported by context) / (total number of claims in the answer).

**Q2. Does faithfulness need a reference answer?**

**A.** No. It uses question-independent comparison of answer and context only, so it works on live production traffic.

**Q3. How is faithfulness different from answer correctness?**

**A.** Faithfulness compares answer to retrieved context (grounding). Correctness compares answer to the gold reference (truth). A grounded answer can be wrong if retrieval was wrong.

**Q4. What are weaknesses of LLM-judged faithfulness?**

**A.** Judge errors on numbers/units, claim-splitting differences, sensitivity to prompt wording, cost per sample, and bias toward fluent text. Mitigate with temperature 0, a stronger judge for audits, and human spot checks.

Q5 (Hard): Faithfulness dropped from 0.93 to 0.81 after switching to a cheaper generator model. What do you do?
A5: First segment: which question types dropped (numbers, multi-hop)? Read the unsupported claims; they show the failure pattern (e.g. adds outside facts). Try prompt fixes ("use only the context; say unknown otherwise"), lower temperature, and fewer but better chunks. Add a verification step (answer, then check, then regenerate). Then decide on trade-off: if the fix cannot recover quality, compute cost saved versus risk and keep the larger model for high-risk queries via routing.

## [392. Answer Relevancy Score](../../ai-engineer-notes/14-evaluation/392-answer-relevancy-score.md)

**Q. Tricky interview question**

**Q**: "Your bot returns 'I don't know' for 30 percent of questions. Faithfulness is 1.0. Relevancy is 0.5. Is the system healthy?"

**A.** No. Abstentions are faithful (no claims) but not useful, and relevancy correctly penalises them (noncommittal gets 0). Check context recall: if the info exists in the knowledge base but the retriever missed it, that is a retrieval defect. Track abstention rate as its own KPI and set a target. Also verify that abstentions are justified, because a safe-but-useless bot passes faithfulness trivially.

**Q1. What does answer relevancy measure?**

**A.** How well the answer addresses the question, penalising incomplete, redundant or off-topic content. It does not measure factual correctness.

**Q2. Does it need a reference answer?**

**A.** No. It only uses the question and the generated answer (plus embeddings), so it works on live traffic.

**Q3. Explain the Ragas computation.**

**A.** An LLM generates several questions from the answer; embeddings of those questions are compared to the embedding of the original question by cosine similarity, and the mean is the score.

**Q4. Why generate questions instead of directly asking the LLM "is this relevant?"**

**A.** Reverse-question generation is more objective and less prone to judge leniency: if the answer's implied questions match the real question, it is relevant. Direct yes/no scoring is more variable.

Q5 (Hard): A relevant, faithful answer gets low relevancy because it is very detailed. Is the metric wrong?
A5: Extra details create generated questions about side topics, reducing similarity. The metric is working as designed (it penalises unrequested content), but whether that is a defect depends on product needs. If detail is wanted, adjust the prompt/test set or use a rubric-based judge (G-Eval) with criteria such as "answers the question and gives needed detail". Always inspect examples before changing thresholds.

## [393. Context Precision Score](../../ai-engineer-notes/14-evaluation/393-context-precision-score.md)

**Q. Tricky interview question**

**Q**: "You reduce top_k from 10 to 3. Context precision rises from 0.55 to 0.85, but answer correctness drops. Why?"

**A.** With fewer chunks there is less noise (precision up), but you may have cut off a needed chunk (recall down). Precision looks only at the ordering of what is retrieved, not at what is missing. Check context recall. The right solution is to keep a larger candidate pool, rerank with a cross-encoder, and then pass the best 3-5 to the LLM, improving both precision and recall.

**Q1. What does high context precision tell you?**

**A.** Relevant chunks are ranked near the top, so the LLM sees little noise at the start of its context.

**Q2. Is context precision reference-free?**

**A.** The standard Ragas version uses the reference answer to judge relevance; a without-reference variant judges using the generated response instead (weaker signal).

**Q3. Compute precision for relevance [1,0,1].**

**A.** P@1 = 1, P@3 = 2/3. Average over relevant positions = (1 + 0.667)/2 = 0.833.

**Q4. How can you improve context precision?**

**A.** Reranker (cross-encoder), metadata filters, hybrid search (BM25 + vectors), better chunking, query rewriting, and lower top_k after reranking.

Q5 (Hard): Explain how context precision relates to Mean Average Precision (MAP) and why it is order-sensitive.
A5: Context precision is essentially Average Precision for one query: it averages Precision@k at each relevant rank. Because early positions count with a bigger denominator effect, a relevant item at rank 1 contributes 1.0 while at rank 5 contributes at most 0.2. MAP is the mean of this over many queries. Order-sensitivity matters because LLMs weigh early context more heavily and truncation removes late chunks, so ranking quality directly affects answer quality.

## [394. Context Recall Score](../../ai-engineer-notes/14-evaluation/394-context-recall-score.md)

**Q. Tricky interview question**

**Q**: "Context recall is 1.0 but answers are still wrong. How?"

**A.** Recall only says needed info was present somewhere in the context. The generator may still ignore it (low faithfulness/answer correctness), the right chunk may be buried in noise (low precision, lost in the middle), or the reference itself may be wrong. Check precision, faithfulness and answer correctness together.

**Q1. What does context recall measure? (Easy)**

**A.** Whether retrieved context covers everything in the ground-truth answer.

**Q2. Does it need ground truth? (Easy)**

**A.** Yes, a reference answer is required.

**Q3. Recall vs precision? (Medium)**

**A.** Recall: did we retrieve all needed info. Precision: is the retrieved info (and ranking) relevant, with little noise.

**Q4. How to raise a low recall? (Medium)**

**A.** Increase k, improve chunking and overlap, hybrid search, query rewriting, better embeddings, metadata filters.

**Q5. How do you build a trustworthy golden set? (Hard)**

**A.** Sample real queries, have domain experts write references, version the set, cover edge cases, re-run on each retriever change, and track confidence intervals because LLM judges are noisy.

## [395. Context Relevancy](../../ai-engineer-notes/14-evaluation/395-context-relevancy.md)

**Q. Tricky interview question**

**Q**: "You reduced k from 10 to 3 and relevancy rose from 0.3 to 0.7, but answer quality dropped. Why?"

**A.** Relevancy only measures noise, not completeness. Cutting k removed useful chunks too (recall fell). Always track relevancy/precision together with recall and answer correctness; better to rerank 10 then keep top 3.

**Q1. What is context relevancy? (Easy)**

**A.** Share of retrieved context that is relevant to the question.

**Q2. Does it need ground truth? (Easy)**

**A.** No, only question and contexts.

**Q3. How is it different from context precision? (Medium)**

**A.** Precision also considers ranking (relevant chunks should come first), usually using references; relevancy is a simpler share of relevant content.

**Q4. Why does low relevancy raise cost? (Medium)**

**A.** Irrelevant chunks are paid for as input tokens on every call and can distract the model.

**Q5. How would you improve it? (Hard)**

**A.** Reranker, smaller chunks, metadata filters, query rewriting, score threshold instead of fixed k, and a grader node that drops irrelevant docs; verify with recall so completeness does not suffer.

## [396. Answer Correctness](../../ai-engineer-notes/14-evaluation/396-answer-correctness.md)

**Q. Tricky interview question**

**Q**: "Your answer is correct but more detailed than the reference and scores 0.6. Is the metric broken?"

**A.** Extra true claims count as false positives, lowering F1. Either enrich the reference, use a recall-oriented mode (penalise only missing claims), or separate "correctness" from "completeness/verbosity" by reporting precision and recall of claims individually.

**Q1. What does answer correctness compare? (Easy)**

**A.** Generated answer versus ground-truth answer.

**Q2. Which two parts make the score? (Easy)**

**A.** Factual correctness (claim F1) and semantic similarity.

**Q3. Why include semantic similarity? (Medium)**

**A.** It rewards paraphrases and partial meaning match where claim extraction is imperfect.

**Q4. What are the limits of LLM-judged correctness? (Medium)**

**A.** Judge noise, bias to its own style, cost, sensitivity to claim extraction; mitigate with temperature 0, multiple runs, human spot checks.

**Q5. How do you use it in CI? (Hard)**

**A.** Version a golden set, run the pipeline offline on each change, compute mean and per-slice scores, set a threshold with tolerance for judge noise, block merges on significant regression, and store results for trend dashboards.

## [397. Ragas — Complete Guide](../../ai-engineer-notes/14-evaluation/397-ragas-complete-guide.md)

**Q. Tricky interview question**

**Q**: "Ragas scores improved after a prompt change but users are unhappy. How is that possible?"

**A.** Metrics are proxies. The golden set may not match real queries, the judge may favour verbose answers, and metrics may not capture tone, latency or safety. Fix: refresh the dataset from production traces, add human review samples, track user feedback, and include slice metrics (by query type/language).

**Q1. What is Ragas? (Easy)**

**A.** A library that scores RAG/LLM apps with LLM-judged metrics.

**Q2. Name four Ragas metrics. (Easy)**

**A.** Faithfulness, context recall, context precision, answer/response relevancy (also factual correctness).

**Q3. Which metrics need a reference? (Medium)**

**A.** Context recall, factual/answer correctness, reference-based context precision. Faithfulness and response relevancy do not.

**Q4. Why is the judge model important? (Medium)**

**A.** Scores depend on the judge's reasoning; a weak or changing judge makes results incomparable across runs.

**Q5. How to integrate Ragas into a release process? (Hard)**

**A.** Versioned golden dataset, deterministic judge config, nightly and pre-release runs, thresholds with tolerance, per-slice reports, storage of scores per git commit, and periodic human calibration of the judge.

## [398. Ragas Setup](../../ai-engineer-notes/14-evaluation/398-ragas-setup.md)

**Q. Tricky interview question**

**Q**: "Evaluation works on your laptop but hangs or times out in CI. Why?"

**A.** Usually rate limits and concurrency. Too many parallel judge calls hit 429s; defaults retry slowly; CI has no key or restricted network. Fix: set `RunConfig(max_workers, timeout, max_retries)`, lower concurrency, use a dedicated key with higher limits, run a small smoke subset on PRs and the full set nightly.

**Q1. What do you need to run Ragas? (Easy)**

**A.** The package, an LLM judge, (for some metrics) an embeddings model, and a dataset in the expected format.

**Q2. Where should API keys live? (Easy)**

**A.** Environment variables or a secret manager, never in code or git.

**Q3. What is RunConfig for? (Medium)**

**A.** Controls timeouts, retries and worker concurrency of judge calls so large runs are stable.

**Q4. Why a smoke test first? (Medium)**

**A.** Catches key, version and column problems cheaply before launching a costly full evaluation.

**Q5. How do you keep evaluation reproducible? (Hard)**

**A.** Pin library and judge model versions, temperature 0, version the dataset, log config with every score set, store raw per-row outputs, and avoid mixing results from different judges.

## [399. Ragas Dataset Creation](../../ai-engineer-notes/14-evaluation/399-ragas-dataset-creation.md)

**Q. Tricky interview question**

**Q**: "Your Ragas faithfulness is 0.95 but users complain about wrong answers. Dataset has 40 rows. What is likely wrong?"

**A.** The dataset is probably too small and not representative: it was built from easy, clean questions. Faithfulness only checks that the answer is supported by the retrieved context, not that the context is correct. If retrieval is wrong, faithfulness can still be high. Add real production questions, hard cases, and check context recall/precision with references.

**Q1. [Easy] What fields does a Ragas single-turn sample have?**

**A.** `user_input`, `retrieved_contexts`, `response`, and optionally `reference` (ground truth).

**Q2. [Easy] Why do we need a dataset before evaluating?**

**A.** Metrics are computed per row; a fixed dataset makes scores comparable across prompt/model/chunking changes.

**Q3. [Medium] Which metrics need `reference` and which do not?**

**A.** Faithfulness and answer relevancy need only question, contexts, response. Context recall and (reference-based) context precision need `reference`.

**Q4. [Medium] How many rows do you need?**

**A.** Start with 50-100 diverse rows for development signals; 200-500 for release decisions. Cover easy, hard, ambiguous, and out-of-scope questions.

**Q5. [Hard] How do you keep the dataset from going stale?**

**A.** Version it (git or DVC), refresh monthly with sampled production queries, add every reported bug as a new row, and re-run the baseline whenever the dataset changes so scores stay comparable.

## [400. Ragas Evaluation Pipeline](../../ai-engineer-notes/14-evaluation/400-ragas-evaluation-pipeline.md)

**Q. Tricky interview question**

**Q**: "Same code, same dataset, faithfulness changes 0.86 -> 0.82 between runs. Is the system worse?"

**A.** Not necessarily. LLM-judge metrics are stochastic and sensitive to the judge model version. Pin temperature 0 and the judge model, run 3 times and compare means with the standard deviation, and use a margin (e.g. fail only when drop > 0.03). Also check how many rows were NaN.

**Q1. [Easy] What does `evaluate()` return?**

**A.** A result object with aggregate scores; `to_pandas()` gives per-row scores.

**Q2. [Easy] Why set `temperature=0` for the judge?**

**A.** To reduce randomness so score changes reflect system changes, not judge noise.

**Q3. [Medium] Why do some metrics need embeddings?**

**A.** ResponseRelevancy generates questions from the answer and compares them to the original using embedding similarity.

**Q4. [Medium] How do you gate CI on Ragas?**

**A.** Compute mean per metric, compare to thresholds, return non-zero exit code on failure, and upload the per-row table as an artifact.

**Q5. [Hard] How do you reduce evaluation cost for 5,000 rows?**

**A.** Stratified sampling for PRs and full runs nightly, a cheaper judge for development, cached outputs, async concurrency limits (`RunConfig(max_workers=...)`), and skipping unchanged rows by hashing input+config.

## [401. Ragas with OpenAI](../../ai-engineer-notes/14-evaluation/401-ragas-with-openai.md)

**Q. Tricky interview question**

**Q**: "Your Ragas run on 500 rows returns 60 NaN values. The mean looks fine. Is it OK to ship?"

**A.** No. NaN rows are skipped by the mean, so the score only reflects rows that were easy enough to score (or that did not hit timeouts). Investigate causes: rate limits (429), context too long for the judge, JSON parse failures from the judge. Re-run only the failed rows with lower concurrency and report coverage (440/500 scored) along with the mean.

**Q1. [Easy] Which two models does Ragas need?**

**A.** A judge LLM and an embedding model.

**Q2. [Easy] Where should the OpenAI key live?**

**A.** In `OPENAI_API_KEY` environment variable or a secrets manager.

**Q3. [Medium] Why use a cheap judge in CI but a stronger one occasionally?**

**A.** Cost control. Periodically check the cheap judge's agreement with the strong one to confirm it is still reliable.

**Q4. [Medium] What does `RunConfig` control?**

**A.** Timeouts, retries and the number of parallel workers - the main levers against rate-limit errors.

**Q5. [Hard] How do you detect judge bias toward OpenAI outputs?**

**A.** Evaluate the same dataset with a judge from another family (e.g. Claude) and compare rankings of systems; if rankings flip, the judge has self-preference bias. Also use human-labelled calibration rows.

## [402. Ragas with Claude](../../ai-engineer-notes/14-evaluation/402-ragas-with-claude.md)

**Q. Tricky interview question**

**Q**: "You switched the judge from GPT to Claude and all scores dropped by 0.1. Did quality drop?"

**A.** No, the judge changed, not the system. Different judges have different strictness and calibration, so absolute scores are not comparable across judges. Re-baseline: run both judges on the old and new system, compare deltas and rankings. Keep the judge fixed for trend tracking.

**Q1. [Easy] How do you plug Claude into Ragas?**

**A.** Create `ChatAnthropic` from `langchain-anthropic` and wrap it with `LangchainLLMWrapper`.

**Q2. [Easy] Why still need OpenAI (or another) embeddings?**

**A.** Anthropic offers no embedding model; metrics like ResponseRelevancy need embeddings.

**Q3. [Medium] What is self-preference bias?**

**A.** LLM judges tend to rate outputs from their own model family higher; a different-family judge reduces it.

**Q4. [Medium] How do you validate a judge?**

**A.** Score human-labelled rows, measure agreement (correlation or Cohen's kappa), and review disagreement cases.

**Q5. [Hard] Design a multi-judge setup.**

**A.** Run two judges from different families, average their scores, flag rows with large disagreement for humans, store per-judge scores, and track agreement over time to detect judge drift.

## [403. LLM as Judge Pattern](../../ai-engineer-notes/14-evaluation/403-llm-as-judge-pattern.md)

**Q. Tricky interview question**

**Q**: "Your judge gives longer answers higher scores, and the model team starts making answers verbose. How do you fix this?"

**A.** This is verbosity bias, and optimisation against the judge (Goodhart's law) amplifies it. Fixes: put "do not reward length" and a conciseness criterion in the rubric, add length-controlled comparisons, include short-but-correct examples in the rubric, track answer length alongside the score, and spot-check with humans.

**Q1. [Easy] What is LLM-as-judge?**

**A.** Using an LLM to grade other outputs against a rubric.

**Q2. [Easy] Why temperature 0?**

**A.** Reduces randomness so scores are more reproducible.

**Q3. [Medium] Name three known judge biases.**

**A.** Position bias, verbosity bias, self-preference bias.

**Q4. [Medium] Pointwise vs pairwise judging?**

**A.** Pointwise gives an absolute score (easy to aggregate, less discriminative); pairwise picks the better of two (more reliable for ranking, needs order swapping).

**Q5. [Hard] How do you prove your judge is reliable?**

**A.** Build a human-labelled set, compute agreement (Spearman/kappa), check consistency across repeated runs, test bias with perturbations (shuffle order, pad length), and re-validate when the judge model version changes.

## [404. G-Eval Framework](../../ai-engineer-notes/14-evaluation/404-g-eval-framework.md)

**Q. Tricky interview question**

**Q**: "G-Eval gives 4.3 for system A and 4.1 for system B on 30 rows. Can you claim A is better?"

**A.** Not safely. Fine-grained scores look precise but judge noise and small samples make a 0.2 gap meaningless. Run more rows, compute confidence intervals (paired bootstrap), check agreement with humans on the criterion, and use pairwise comparison for close calls.

**Q1. [Easy] What are the main ingredients of G-Eval?**

**A.** Criteria, auto-generated CoT evaluation steps, a form-filling prompt, and probability-weighted scoring.

**Q2. [Easy] Why use probabilities rather than the printed score?**

**A.** They capture the judge's uncertainty and give continuous scores, reducing ties.

**Q3. [Medium] Which API features are needed?**

**A.** Logprobs for the output token (OpenAI `logprobs=True, top_logprobs=N`). Where unavailable, sample multiple times and average.

**Q4. [Medium] How does G-Eval differ from Ragas faithfulness?**

**A.** Ragas faithfulness is a fixed claim-by-claim procedure for RAG; G-Eval is a flexible, criteria-driven judge for any quality.

**Q5. [Hard] How would you validate G-Eval for a new criterion?**

**A.** Collect 100+ human-labelled examples, compute Spearman correlation with G-Eval scores, inspect worst disagreements, refine criteria wording, re-test, and track correlation after judge model upgrades.

## [405. DeepEval Library](../../ai-engineer-notes/14-evaluation/405-deepeval-library.md)

**Q. Tricky interview question**

**Q**: "Your DeepEval suite passes locally but is flaky in CI (random failures). Why and what to do?"

**A.** LLM-judged metrics are non-deterministic and rate limits cause timeouts. Pin judge model, use low concurrency, add retries, set thresholds with margin below baseline, and rerun failing cases once before failing the build. Separate fast deterministic tests from judge-based tests so the cheap suite always blocks merges and the expensive suite runs nightly.

**Q1. [Easy] What is an `LLMTestCase`?**

**A.** A container for input, actual output, optional expected output and retrieval context that metrics evaluate.

**Q2. [Easy] How do you run DeepEval tests?**

**A.** Write pytest-style tests with `assert_test` and run `deepeval test run file.py`.

**Q3. [Medium] Name some built-in metrics.**

**A.** Faithfulness, AnswerRelevancy, ContextualPrecision/Recall/Relevancy, Hallucination, Bias, Toxicity, GEval.

**Q4. [Medium] How can you use a non-OpenAI judge?**

**A.** Subclass `DeepEvalBaseLLM` (implement `generate`, `a_generate`, `get_model_name`) and pass it as `model`.

**Q5. [Hard] How do you control cost in a 1,000-case suite?**

**A.** Tiered suites (smoke 30 cases on PRs, full nightly), cheap judge, caching results by case hash, async with concurrency limits, and skipping unchanged cases.

## [406. TruLens Library](../../ai-engineer-notes/14-evaluation/406-trulens-library.md)

**Q. Tricky interview question**

**Q**: "Triad scores: context relevance 0.9, groundedness 0.4, answer relevance 0.85. What is wrong and what do you change?"

**A.** Retrieval is fine (context relevant) and the answer addresses the question, but the answer contains claims not supported by the context: hallucination or the model using parametric knowledge. Fix generation: tighter prompt ("answer only from context, say 'not found' otherwise"), lower temperature, citations, or a groundedness-check/regenerate loop. Do not touch the retriever.

**Q1. [Easy] What is the RAG Triad?**

**A.** Context relevance, groundedness, and answer relevance.

**Q2. [Easy] What is a feedback function?**

**A.** A function (often LLM-based) that scores a record on some quality, returning 0-1 and optionally a reason.

**Q3. [Medium] What does groundedness catch that answer relevance does not?**

**A.** Answers that sound on-topic but contain unsupported claims (hallucinations).

**Q4. [Medium] How does TruLens differ from Ragas?**

**A.** TruLens is trace-centric with a dashboard, app versioning and online monitoring; Ragas is dataset-centric batch evaluation with RAG-specific metrics. They are often used together.

**Q5. [Hard] How would you use TruLens for production monitoring cheaply?**

**A.** Record all traces, run feedbacks on a sample with a cheap judge, alert on rolling-mean drops, store low-scoring records, and send them to a human review queue and into the regression dataset.

## [407. Evaluation Dataset Creation](../../ai-engineer-notes/14-evaluation/407-evaluation-dataset-creation.md)

**Q. Tricky interview question**

**Q**: "Eval score is 92% but production thumbs-down rate is 25%. The dataset has 500 rows. What do you check?"

**A.** Dataset distribution mismatch. Compare the dataset's category/difficulty/language mix with production traffic; check for leakage (examples in few-shot prompt or training), duplicates inflating easy cases, and missing failure slices. Fix by sampling from production logs, adding hard rows for the thumbs-down clusters, and reporting per-slice scores rather than one average.

**Q1. [Easy] Why version an eval dataset?**

**A.** So score changes can be attributed to the system or to the dataset; old results stay reproducible.

**Q2. [Easy] Why remove duplicates?**

**A.** Duplicates over-weight some cases and can leak between dev and test splits.

**Q3. [Medium] What is a good size?**

**A.** 50-100 for early iteration, 200-500 for decisions; more important is coverage and slice sizes (30+ per important slice).

**Q4. [Medium] Best sources for rows?**

**A.** Real production queries (most representative), expert-written hard cases, bug reports, and carefully reviewed synthetic data.

**Q5. [Hard] How do you keep a dataset fresh without breaking comparability?**

**A.** Keep a frozen core set for long-term trends and a rolling set refreshed from production; always report both, bump the version on any change, and re-run the baseline on the new version.

## [408. Synthetic Test Data](../../ai-engineer-notes/14-evaluation/408-synthetic-test-data.md)

**Q. Tricky interview question**

**Q**: "Your RAG scores 95% on synthetic questions but 70% on real ones. Why?"

**A.** Synthetic questions are generated from the chunk, so they reuse its exact wording; the retriever finds them by lexical overlap (an easy lookup). Real users paraphrase, ask vaguely, combine topics, or ask things not in the KB. Fix: use persona and paraphrase prompts, generate multi-hop and out-of-scope questions, and weight real data more.

**Q1. [Easy] What is synthetic test data?**

**A.** Evaluation rows generated by an LLM or templates rather than collected from users.

**Q2. [Easy] Main benefit?**

**A.** Fast, cheap coverage when real data is unavailable.

**Q3. [Medium] Main risk?**

**A.** Rows are cleaner and easier than real queries, which inflates scores; also may contain wrong references.

**Q4. [Medium] How do you improve quality?**

**A.** Ground in chunks, vary personas/types, add answerability and dedupe filters, and human-review a sample.

**Q5. [Hard] How do you generate multi-hop questions?**

**A.** Link related chunks (shared entities or embedding neighbours), give the LLM both chunks and ask for a question needing both, then verify that neither chunk alone answers it.

## [409. Golden Dataset](../../ai-engineer-notes/14-evaluation/409-golden-dataset.md)

**Q. Tricky interview question**

**Q**: "Two experts disagree on 30% of golden cases. What do you do?"

**A.** Do not average or pick randomly. Low agreement means the task or guidelines are ambiguous. Hold a calibration session, write clearer labelling guidelines with examples, add an "ambiguous/multiple valid" label or accept a set of valid answers, re-label, and re-measure kappa. Also report that the system's achievable ceiling is limited by human disagreement.

**Q1. [Easy] What makes a dataset "golden"?**

**A.** Expert-verified labels, high agreement, locked and versioned.

**Q2. [Easy] Typical size?**

**A.** Small: 50-200 high-quality cases.

**Q3. [Medium] Why compute Cohen's kappa?**

**A.** It measures agreement beyond chance, revealing ambiguous guidelines or unreliable labels.

**Q4. [Medium] Golden vs synthetic dataset?**

**A.** Golden is small, expert-verified and trusted; synthetic is large, cheap, and may contain errors. Use golden for decisions and calibration, synthetic for breadth.

**Q5. [Hard] How do you keep a golden set useful as the product changes?**

**A.** Review quarterly, retire obsolete cases (e.g. rule changes) with a changelog, add new expert-reviewed cases from incidents, bump versions, and keep a frozen legacy subset to track long-term trends.

## [410. Human Evaluation](../../ai-engineer-notes/14-evaluation/410-human-evaluation.md)

**Q. Tricky interview question**

**Q**: "Your annotators agree 95% of the time, yet your model is clearly flawed on cases they approved. How is that possible?"

**A.** High agreement does not mean correctness: raters may share the same bias or not know the domain rule, or the rubric only checks surface qualities (fluent, on-topic). Also, with skewed labels (95% 'correct') raw agreement is misleading; use kappa. Fix with domain experts, adversarial test cases, and checking against objective ground truth where available.

**Q1. [Easy] Why is human evaluation still needed?**

**A.** It is the reference for correctness and nuance; automated metrics and judges must be calibrated against it.

**Q2. [Easy] What is a blind evaluation?**

**A.** Raters do not know which system produced an output, avoiding brand bias.

**Q3. [Medium] Pointwise vs pairwise human rating?**

**A.** Pointwise rates one output on a scale (noisy between raters); pairwise preference is easier and more consistent for ranking systems.

**Q4. [Medium] How many items and raters?**

**A.** 100-300 items for a system comparison and 2-3 raters each, enough for stable estimates and agreement metrics; more for small differences.

**Q5. [Hard] How do you scale human review in production?**

**A.** Sample smartly (random for unbiased estimate + low-confidence/flagged for efficiency), use LLM judges for broad coverage, route disagreements to humans, and recalibrate the judge periodically against fresh human labels.

## [411. A/B Testing RAG Systems](../../ai-engineer-notes/14-evaluation/411-ab-testing-rag-systems.md)

**Q. Tricky interview question**

**Q**: "B shows +4% thumbs-up, but only 3% of users leave feedback. Can you trust it?"

**A.** Not fully. Feedback is self-selected (non-response bias): B may change who gives feedback (e.g. more verbose answers prompt more thumbs). Check response rates per arm, use implicit metrics (follow-up rate, edit rate, task completion), and validate with an LLM-judge or human review on a random sample from both arms.

**Q1. [Easy] Why bucket by user_id hash?**

**A.** So each user consistently sees one version, and assignment is random but reproducible.

**Q2. [Easy] What is a guardrail metric?**

**A.** A metric that must not get worse (latency, cost, error rate) even if the primary metric improves.

**Q3. [Medium] Why not just trust offline eval?**

**A.** Offline data differs from live traffic and misses UX effects like latency and tone.

**Q4. [Medium] What is statistical power?**

**A.** Probability of detecting a real effect; low power (small samples) means real improvements are missed.

**Q5. [Hard] How do you A/B test when LLM outputs are non-deterministic and feedback is sparse?**

**A.** Use larger samples, implicit behavioural metrics, a calibrated LLM judge on a random sample, variance reduction (CUPED), and run sequential tests with pre-registered stopping rules.

## [412. Retrieval Evaluation](../../ai-engineer-notes/14-evaluation/412-retrieval-evaluation.md)

**Q. Tricky interview question**

**Q**: "Recall@10 is 0.95 but answers are still often wrong. Why?"

**A.** The right chunk is somewhere in the top 10 but the LLM sees noise: relevant chunks are buried at ranks 8-10 ('lost in the middle'), or top ranks are filled with near-duplicates. Check Recall@3/MRR/nDCG and context precision, add a reranker, reduce k, dedupe chunks, and order chunks sensibly. Also check whether the labelled chunk really contains the whole answer.

**Q1. [Easy] What does Recall@k mean?**

**A.** The fraction of all relevant chunks that appear in the top-k results.

**Q2. [Easy] What does MRR measure?**

**A.** Average of 1/rank of the first relevant result; rewards putting the answer first.

**Q3. [Medium] Recall@k vs Precision@k trade-off?**

**A.** Larger k raises recall but lowers precision and adds noise tokens (cost, distraction).

**Q4. [Medium] Why use nDCG?**

**A.** It handles graded relevance and position: relevant results lower in the list count less.

**Q5. [Hard] How do you evaluate retrieval without chunk-level labels?**

**A.** Use LLM-judged context relevance/recall (Ragas), synthetic queries generated from known chunks (the source chunk is the label), click/edit logs as weak labels, and periodically verify against a small human-labelled set.

## [413. Generation Evaluation](../../ai-engineer-notes/14-evaluation/413-generation-evaluation.md)

**Q. Tricky interview question**

**Q**: "Faithfulness is 0.97 but answers are wrong in production. Explain."

**A.** Faithfulness only checks that the answer is supported by the provided context, not that the context is right or the answer is correct. If retrieval supplies the wrong chunk, a faithful answer is still wrong. Pair faithfulness with reference-based correctness (golden set), retrieval metrics, and answer relevancy to see the full picture.

**Q1. [Easy] What is faithfulness?**

**A.** The share of claims in the answer that are supported by the retrieved context.

**Q2. [Easy] Why test generation with gold context?**

**A.** It removes retrieval errors, so failures are due to the prompt or model.

**Q3. [Medium] Name deterministic checks for generation.**

**A.** JSON/schema validity, regex formats, length limits, presence of citations, banned phrases, citation-in-context check.

**Q4. [Medium] Faithfulness vs correctness?**

**A.** Faithfulness is relative to the context; correctness is relative to ground truth. An answer can be faithful but wrong, or correct but unfaithful (from model memory).

**Q5. [Hard] How do you compare two models fairly?**

**A.** Same rows, same context, temperature 0, multiple runs for variance, paired statistical tests, a judge from a different family, per-dimension and per-slice results, and cost/latency alongside quality.

## [414. End-to-End Evaluation](../../ai-engineer-notes/14-evaluation/414-end-to-end-evaluation.md)

**Q. Tricky interview question**

**Q**: "Your RAG metrics (context precision 0.92, faithfulness 0.95) are excellent, but users say answers are wrong. What do you do?"

**A.** Component metrics can hide failures between components and measure the wrong thing (faithful to the wrong document is still wrong). Run E2E eval against a golden set built from real user questions with human-verified answers. Then compare E2E failures with component scores to find the gap: often it is query rewriting, outdated documents, parser bugs or a golden set that does not match real traffic. Fix, then keep both layers: component evals to diagnose, E2E eval as the release gate.

**Q1. What is end-to-end evaluation? (Easy)**

**A.** Scoring the full system output for a real input against an expected answer, treating the pipeline as a black box.

**Q2. Name one advantage and one disadvantage of E2E eval. (Easy)**

**A.** Advantage: matches user experience, catches integration bugs. Disadvantage: does not tell which component failed, and it is slower and costlier because every case calls the LLM.

**Q3. How do you build a good golden dataset? (Medium)**

**A.** Sample real production queries, cover each intent and edge case (typos, Hindi/English mixing, ambiguous items), get domain experts to label the answers, version the dataset, and keep a held-out part to avoid overfitting prompts to it.

**Q4. How do you score free-text answers where exact match fails? (Medium)**

**A.** Use layered scoring: rules first (format, required fields), then embedding similarity, then LLM-as-judge with a rubric and a fixed judge model at temperature 0. Calibrate the judge against 50-100 human labels.

**Q5. Your E2E eval takes 40 minutes and costs a lot. How do you make it CI-friendly? (Hard)**

**A.** Split into tiers: a 30-case smoke set on every PR (under 3 minutes, small model), the full set nightly or before release. Run cases concurrently with a semaphore, cache LLM outputs for unchanged inputs, use `temperature=0`, and track statistical noise (run flaky cases 3 times, use majority). Gate on a threshold plus "no regression versus main by more than 2 points".

## [415. Evaluation in CI/CD Pipeline](../../ai-engineer-notes/14-evaluation/415-evaluation-in-ci-cd-pipeline.md)

**Q. Tricky interview question**

**Q**: "Your eval passes in CI but production quality dropped last week. How is that possible?"

**A.** CI only protects against code/prompt changes covered by the golden set. Causes: (1) golden set is stale and does not reflect new user queries (data drift), (2) the provider silently updated a model alias (pin dated model versions), (3) source documents in the vector DB changed, which is not a code change, (4) the CI uses mocks or temperature 0 while production does not. Fix: refresh the golden set from production failures monthly, pin models, run scheduled nightly evals against production data, and monitor online metrics (user feedback, LLM-judge on sampled traces).

**Q1. Why run evals in CI? (Easy)**

**A.** To catch quality regressions from prompt, model or retrieval changes before they reach users, automatically and consistently.

**Q2. What makes an eval a "gate"? (Easy)**

**A.** A threshold check that returns a non-zero exit code so the pipeline fails and the merge is blocked.

**Q3. How do you keep CI evals fast and cheap? (Medium)**

**A.** Small smoke set per PR, concurrency with a semaphore, response caching keyed on prompt+model, a cheap model for judging, and a full suite only nightly or pre-release.

**Q4. How do you handle non-determinism? (Medium)**

**A.** `temperature=0`, fixed `seed`, metrics on aggregates rather than single cases, a tolerance band, and majority vote over 3 runs for flaky cases.

**Q5. Design the full CI/CD quality strategy for a production RAG system. (Hard)**

**A.** Layers: (a) pre-commit and unit tests for parsers/schemas, (b) PR smoke eval with thresholds and baseline diff, (c) nightly full E2E plus component evals on the main branch, (d) canary deploy where 5% of traffic is scored online by sampled LLM-judge and user feedback, (e) automatic rollback if online metrics drop, (f) failed production traces pushed back into the golden dataset. Version prompts and datasets, pin model versions, and store reports as artifacts for audit.

## [416. Evaluation Best Practices](../../ai-engineer-notes/14-evaluation/416-evaluation-best-practices.md)

**Q. Tricky interview question**

**Q**: "Your judge model gives your new prompt 92% vs 85% for the old one. Do you ship?"

**A.** Not yet. Check (1) is the 7-point gap larger than noise (bootstrap confidence interval, repeat runs)? (2) Is the judge biased toward longer answers (compare answer length distributions)? (3) Does the judge agree with humans on a sample (kappa)? (4) Was the new prompt tuned on this same set? (5) Do deterministic metrics (exact HS match) agree? If they all agree and the gain holds on a held-out set, ship with a canary and monitor online.

**Q1. Why use a held-out test set? (Easy)**

**A.** To measure real generalisation. If you tune on a set, its score becomes optimistic.

**Q2. Why prefer deterministic metrics over an LLM judge? (Easy)**

**A.** They are cheap, fast, repeatable and unbiased. Use a judge only for qualities that rules cannot check, like tone or explanation quality.

**Q3. How do you validate an LLM judge? (Medium)**

**A.** Label 50-100 examples by humans, compare judge vs human with accuracy and Cohen's kappa, inspect disagreements, refine the rubric, and re-check whenever the judge model changes.

**Q4. How big should a golden dataset be? (Medium)**

**A.** Start with 50-100 well-chosen cases, grow to a few hundred. What matters more than size is coverage of intents and failure modes. To detect a 3-point change reliably you need hundreds of cases, so use confidence intervals.

**Q5. How do you stop evals from becoming outdated? (Hard)**

**A.** Run the flywheel: log production traces, sample low-feedback and low-confidence ones, have humans label them, add to the dataset with a version bump. Monitor drift between production query distribution and the dataset (embedding clustering). Pin model versions, review the dataset quarterly, and retire cases that no longer match business rules.
