# Fine Tuning Q&A

## Important scenario Q&A

**Q. A fine-tune improves formatting but fabricates new product facts. What now?**

**A.** Measure formatting and grounding separately. Retrieve current product facts at inference and retest on recent unseen examples.

## [486. Fine Tuning — What + Why](../../ai-engineer-notes/18-fine-tuning/486-fine-tuning-what-why.md)

**Q. Tricky interview question**

**Q**: "A manager says: fine tune GPT on our 10,000 policy PDFs so it knows our policies. Good idea?"

**A.** Usually no. Fine tuning is poor at injecting factual knowledge, it can still hallucinate, and policies change so you would retrain again and again. Use RAG for the knowledge. Fine tune only if you also need a special tone, a strict format or a narrow classification skill. Often the best answer is RAG plus a small fine tune for style.

**Q1. What is fine tuning? (Easy)**

**A.** Further training a pre-trained model on task specific examples so its weights adapt to your task, style or format.

**Q2. Does fine tuning change the model weights? (Easy)**

**A.** Yes in full fine tuning. With LoRA/QLoRA only small adapter weights are trained, and the base weights stay frozen.

**Q3. Why does fine tuning reduce cost? (Medium)**

**A.** Behaviour moves from the prompt into weights, so you drop long instructions and few-shot examples. Fewer input tokens per call, and often a smaller model can replace a bigger one.

**Q4. Fine tuning vs prompt engineering? (Medium)**

**A.** Prompting is fast, free to iterate and needs no data. Fine tuning needs data and training but gives consistency, lower per-call cost and shorter prompts. Start with prompting.

**Q5. What risks come with fine tuning? (Hard)**

**A.** Overfitting on small data, catastrophic forgetting of general skills, bad labels being learned as truth, model version lock-in (when the base model is retired you must retrain), and no live knowledge updates. Mitigate with a held-out eval set, fewer epochs, clean data and a retraining pipeline.

## [487. Fine Tuning vs RAG](../../ai-engineer-notes/18-fine-tuning/487-fine-tuning-vs-rag.md)

**Q. Tricky interview question**

**Q**: "Our support bot must answer from 5,000 internal docs and always reply in our brand tone with a fixed JSON schema. RAG or fine tuning?"

**A.** Both, for different jobs. RAG supplies the facts, with source citations and easy updates. Fine tuning (or structured outputs) handles tone and JSON. If JSON can be enforced by structured output features, you may not need fine tuning at all. Test it before paying for training.

**Q1. One line difference between RAG and fine tuning? (Easy)**

**A.** RAG changes the input (adds retrieved facts); fine tuning changes the model (weights).

**Q2. Which one is better for fresh data? (Easy)**

**A.** RAG, because you just update the documents.

**Q3. Which has the higher upfront cost? (Medium)**

**A.** Fine tuning needs data prep and training. RAG needs an index and retrieval infrastructure but no training; its cost is per call (extra context tokens).

**Q4. Can they be combined? (Medium)**

**A.** Yes. A common pattern is a small fine tuned model for format and tone, with RAG supplying facts. This is often called RAFT-style or hybrid setup.

**Q5. How do you decide with evidence? (Hard)**

**A.** Build an eval set of real questions with graded answers. Measure baseline prompt, prompt plus RAG, fine tuned model, and fine tuned plus RAG. Compare quality, latency and cost per 1000 calls. Choose the cheapest option meeting the bar, and re-evaluate when data or traffic changes.

## [488. When to Fine Tune](../../ai-engineer-notes/18-fine-tuning/488-when-to-fine-tune.md)

**Q. Tricky interview question**

**Q**: "Volume is only 2,000 calls a month but quality is poor. Fine tune?"

**A.** Cost savings will not justify it, but quality might. Low volume means the token savings argument is weak; the only reason to tune is a quality gap prompting cannot close. First improve prompts, add few-shot and structured output, maybe use a stronger model. Tune only if quality is still short and you have clean data.

**Q1. Name two good reasons to fine tune. (Easy)**

**A.** Consistent output format/tone, and reducing prompt size (cost and latency) at high volume.

**Q2. How many examples do you need? (Easy)**

**A.** Providers set a small minimum (OpenAI requires at least 10), but practical quality usually needs hundreds. Start with 50 to 100 clean examples, then scale if the eval improves.

**Q3. Why does latency improve after tuning? (Medium)**

**A.** Shorter prompts mean fewer input tokens to process, and a smaller tuned model often replaces a larger one.

**Q4. How do you detect it is time to fine tune? (Medium)**

**A.** Eval shows persistent errors in format or labels despite good prompts, token bills are dominated by long instructions, and you have stable, labelled data.

**Q5. How would you justify fine tuning to a CFO? (Hard)**

**A.** Show break-even: training cost divided by monthly savings (prompt tokens saved times volume, plus model downgrade savings). Add quality gains in business terms like fewer manual reviews. Include retraining cost when base models are retired.

## [489. When NOT to Fine Tune](../../ai-engineer-notes/18-fine-tuning/489-when-not-to-fine-tune.md)

**Q. Tricky interview question**

**Q**: "We fine tuned and accuracy on our test set jumped to 99 percent, but production complaints rose. What happened?"

**A.** Likely data leakage or overfitting: the test set overlapped with training data (duplicates, near-duplicates), so 99 percent is fake. Production inputs differ from the curated set. Fix by deduplicating, splitting by source/time, and building an eval from real production traffic.

**Q1. Why not fine tune to add facts? (Easy)**

**A.** Tuning adjusts behaviour and patterns; facts learned this way are unreliable, can't be cited and go stale.

**Q2. What is catastrophic forgetting? (Easy)**

**A.** After training on a narrow task the model loses some general abilities it had before.

**Q3. What is model lock-in? (Medium)**

**A.** A tuned model belongs to one base version. When that base is deprecated you must retrain, so keep your dataset and pipeline reusable.

**Q4. How does bad data hurt? (Medium)**

**A.** The model copies errors, inconsistencies and biases. Small noisy sets can make it worse than the base model.

**Q5. A regulated client needs explainable answers. Tune or not? (Hard)**

**A.** Prefer RAG with citations so every answer is traceable to a source document. Use tuning only for style, and keep logs, versions and eval records for audit.

## [490. OpenAI Fine Tuning](../../ai-engineer-notes/18-fine-tuning/490-openai-fine-tuning.md)

**Q. Tricky interview question**

**Q**: "The job succeeded but the tuned model answers worse than the base model with a good prompt. Why?"

**A.** Common causes: too few or noisy examples, train data format different from how you call it at inference (for example you trained with a system prompt but now omit it), too many epochs (overfitting), or no validation set to spot it. Compare training vs validation loss, call the model with the same message format used in training, and evaluate on a held-out set.

**Q1. What is the output of a fine tuning job? (Easy)**

**A.** A new model id starting with `ft:` that you use in the normal chat completions API.

**Q2. What file format is needed? (Easy)**

**A.** JSONL where each line has a `messages` list in chat format.

**Q3. Why add a validation file? (Medium)**

**A.** It reports validation loss during training, so you can detect overfitting.

**Q4. Which hyperparameters can you set? (Medium)**

**A.** `n_epochs`, `batch_size` and `learning_rate_multiplier` (defaults are chosen automatically if not set).

**Q5. How do you roll out a tuned model safely? (Hard)**

**A.** Evaluate on held-out data, shadow test against production traffic, canary a small percent with the model id in config, monitor quality and cost, and keep the old id for instant rollback.

## [491. Fine Tuning Data Format (JSONL)](../../ai-engineer-notes/18-fine-tuning/491-fine-tuning-data-format-jsonl.md)

**Q. Tricky interview question**

**Q**: "Upload fails with an invalid file error but your file opens fine in an editor. What do you check?"

**A.** Check each line is valid JSON on its own (not a pretty-printed multi-line array), no blank trailing lines in the middle, UTF-8 encoding, every row has `messages`, valid roles, non-empty content, last turn is assistant, and the file meets the minimum example count and size limits. A line-by-line validator finds the exact line.

**Q1. What does JSONL stand for? (Easy)**

**A.** JSON Lines: one JSON object per line.

**Q2. Which role holds the training target? (Easy)**

**A.** The `assistant` message.

**Q3. Why is the system prompt in training important? (Medium)**

**A.** The model learns behaviour conditioned on the prompt layout. Mismatch between training and serving prompts reduces quality.

**Q4. Can multi-turn chats be used? (Medium)**

**A.** Yes: include several user/assistant turns in one `messages` list. The `weight` field on assistant messages can mark which turns to learn from (0 means ignore).

**Q5. How do you handle data from production logs safely? (Hard)**

**A.** Filter by quality signals (thumbs up, human review), remove PII, dedupe, balance classes, split train/validation by time or customer, and version the dataset with a hash for reproducibility.

## [492. Training Data Preparation](../../ai-engineer-notes/18-fine-tuning/492-training-data-preparation.md)

**Q. Tricky interview question**

**Q**: "Your eval accuracy is 97 percent but real accuracy is 80 percent. The data was shuffled randomly. What went wrong?"

**A.** Data leakage. Near-duplicate or same-source examples appeared in both train and eval, so the model effectively memorised the test. Fix by deduplicating (including near duplicates), splitting by source or time, and building a fresh test set from recent production traffic.

**Q1. Quality or quantity? (Easy)**

**A.** Quality first. Hundreds of clean, consistent examples usually beat thousands of noisy ones.

**Q2. Why split train/validation/test? (Easy)**

**A.** Train to learn, validation to tune (epochs, stop early), test for a final unbiased score.

**Q3. How do you fix class imbalance? (Medium)**

**A.** Cap majority classes, collect or synthesise more for rare ones, and report per-class metrics not just overall accuracy.

**Q4. Is synthetic data OK? (Medium)**

**A.** Yes if reviewed. A stronger LLM can generate examples, but sample-check them, check diversity and keep real data in the test set.

**Q5. How do you make runs reproducible? (Hard)**

**A.** Fix random seeds, store the dataset with a content hash, log the cleaning code version, keep the split definition (group keys) and record the hash with each model id.

## [493. Fine Tuning Hyperparameters](../../ai-engineer-notes/18-fine-tuning/493-fine-tuning-hyperparameters.md)

**Q. Tricky interview question**

**Q**: "More epochs always means better results, right?"

**A.** No. After a point training loss keeps falling but validation loss rises: the model memorises. More epochs also cost more. On small datasets 2 to 4 epochs is common (illustrative); pick the epoch where validation loss is lowest, and prefer more clean data over more epochs.

**Q1. What is an epoch? (Easy)**

**A.** One full pass through the training dataset.

**Q2. What is learning rate? (Easy)**

**A.** The step size of weight updates. Too big is unstable, too small is slow or does nothing.

**Q3. What does batch size change? (Medium)**

**A.** Number of examples per weight update. Larger batches give smoother gradients but need more memory; smaller are noisier. Batch size interacts with learning rate.

**Q4. How do you spot overfitting? (Medium)**

**A.** Training loss keeps going down while validation loss goes up, and held-out accuracy drops.

**Q5. Which hyperparameters matter most in LoRA? (Hard)**

**A.** Rank `r`, `lora_alpha`, target modules, dropout, learning rate (often higher than full tuning, e.g. around 1e-4 to 2e-4, illustrative) and epochs. Rank controls capacity; alpha/r scales adapter influence.

## [494. Fine Tuning Cost Estimation](../../ai-engineer-notes/18-fine-tuning/494-fine-tuning-cost-estimation.md)

**Q. Tricky interview question**

**Q**: "The tuned model has a higher per-token price than the base model. How can the total bill go down?"

**A.** The bill is tokens x price. Fine tuning removes long instructions and few-shot examples, so input tokens per call drop sharply, and a small tuned model can replace a much larger one. If tokens drop 20x while price rises 2x, cost falls about 10x. Always compare cost per request, not price per token, and include the one time training cost.

**Q1. Formula for training cost? (Easy)**

**A.** Dataset tokens x epochs x price per training token.

**Q2. Why do system prompts matter for training cost? (Easy)**

**A.** The same system prompt is counted in every row and every epoch.

**Q3. What is break-even? (Medium)**

**A.** Training cost divided by monthly savings; the time to repay the investment.

**Q4. What hidden costs exist? (Medium)**

**A.** Data labelling, evaluation runs, retraining when base models retire or data drifts, engineering time, and hosting costs for self-hosted models.

**Q5. How would you cut cost without losing quality? (Hard)**

**A.** Dedupe data, shorten system prompt, pick the smallest viable base model, use LoRA/QLoRA for open models, early stop by validation loss, and route easy requests to the tuned small model with hard ones to a bigger model.

## [495. Fine Tuning Evaluation](../../ai-engineer-notes/18-fine-tuning/495-fine-tuning-evaluation.md)

**Q. Tricky interview question**

**Q**: "Tuned model beats baseline by 2 points on 100 test examples. Do you ship?"

**A.** Not yet. With 100 examples, a 2 point difference is within noise (confidence interval is several points wide). Enlarge the test set, run a bootstrap or paired significance test, check per-class and failure types, and consider cost and latency. Ship only when improvement is statistically and practically meaningful.

**Q1. Why a separate test set? (Easy)**

**A.** To measure performance on unseen data; train data scores are inflated.

**Q2. What baseline should you compare against? (Easy)**

**A.** The base model with the best prompt (and RAG if used), not a lazy prompt.

**Q3. How do you evaluate free-text outputs? (Medium)**

**A.** Human review, rubric-based LLM-as-judge (validated against human labels), and task-specific checks like schema validity or key-fact presence.

**Q4. What is a regression set? (Medium)**

**A.** A small set of general tasks and safety prompts to confirm tuning did not hurt unrelated abilities.

**Q5. How to evaluate continuously in production? (Hard)**

**A.** Sample live traffic, log inputs/outputs, run automated checks and judges, collect user feedback, monitor drift in input distribution, and re-run the offline eval for each candidate model before rollout (canary and rollback).

## [496. LoRA — What + Why](../../ai-engineer-notes/18-fine-tuning/496-lora-what-why.md)

**Q. Tricky interview question**

**Q**: "LoRA trains only 0.5% of the parameters. Why does it still work, and when does it fail?"

**A.** Research on fine-tuning suggests the weight change needed to adapt to a task has low intrinsic rank, so a low-rank product B·A can approximate it. It works well for style, format and domain vocabulary. It struggles when you need to inject lots of new knowledge or a big behaviour shift (for example a new language), where the update is not low-rank. Then you need higher rank, more target layers, or continued pre-training.

**Q1. What does LoRA stand for and what is its main idea?**

**A.** Low-Rank Adaptation. Freeze the base weights and learn a low-rank update B·A for chosen layers.

**Q2. What are `r` and `alpha`?**

**A.** `r` is the rank (size of the bottleneck, controls capacity). `alpha` scales the update by alpha/r. Common start: r=16, alpha=32.

**Q3. Why is B initialised to zeros?**

**A.** So that at step 0 the adapter output is zero and the model behaves exactly like the base model. Training then moves smoothly away from that point.

**Q4. How can LoRA add no inference latency?**

**A.** After training you merge: W' = W + (alpha/r)·B·A and ship a normal model. Keeping the adapter separate costs a small extra matmul but allows hot-swapping adapters.

**Q5. You serve 200 customers, each with a custom tariff style. How do you design it?**

**A.** One base model on GPU, 200 small adapters stored in object storage, loaded on demand into an adapter cache (multi-LoRA serving, for example in vLLM). Route by customer id, batch requests across adapters, version adapters with the base revision, and monitor per-adapter quality. This is much cheaper than 200 full model copies.

## [497. QLoRA — What + Why](../../ai-engineer-notes/18-fine-tuning/497-qlora-what-why.md)

**Q. Tricky interview question**

**Q**: "You trained with QLoRA. Can you just merge the adapter into the 4-bit weights and ship?"

**A.** Not cleanly. Merging into quantized weights causes rounding error because the 4-bit grid cannot represent the exact sum. Common approaches: (1) load the base in 16-bit, merge the adapter, then (optionally) re-quantize for serving; (2) keep the adapter separate and serve base + adapter. Always re-run your eval after merging or re-quantizing.

**Q1. What is the difference between LoRA and QLoRA?**

**A.** LoRA trains adapters over a 16-bit frozen base. QLoRA does the same over a 4-bit quantized base, so memory is much lower.

**Q2. What is NF4?**

**A.** NormalFloat 4-bit, a data type designed for weights that are roughly normally distributed, giving better accuracy than plain 4-bit integers.

**Q3. What is double quantization?**

**A.** Quantizing the quantization constants themselves, saving a further fraction of a bit per parameter.

**Q4. What are paged optimizers?**

**A.** Optimizer states are allocated in unified memory and paged to CPU RAM when GPU memory spikes, preventing out-of-memory crashes.

**Q5. When would you choose LoRA over QLoRA?**

**A.** If GPU memory is sufficient, 16-bit LoRA is faster and avoids quantization error, so it is simpler to merge and evaluate. QLoRA is for memory-bound situations. In production I would compare both on my eval set and pick by quality, time and cost.

## [498. Hugging Face Fine Tuning](../../ai-engineer-notes/18-fine-tuning/498-hugging-face-fine-tuning.md)

**Q. Tricky interview question**

**Q**: "Training loss keeps falling, but production accuracy on new HS codes is worse than the base model with a prompt. What happened?"

**A.** Overfitting or data leakage/skew: the model memorised training rows (or duplicates leaked into eval), and fine-tuning may have caused forgetting of general ability. Check dedup between train/eval, use a time-based or product-family split, lower epochs or learning rate, lower LoRA rank, mix in general instruction data, and compare against the prompt baseline on the same held-out set before shipping.

**Q1. Which Hugging Face libraries are used for fine-tuning?**

**A.** `transformers` (models, Trainer), `datasets`, `peft` (LoRA/QLoRA), `trl` (SFT/DPO trainers), `accelerate` (multi-GPU), plus the Hub for storage.

**Q2. What is a chat template?**

**A.** A per-model format that turns a list of messages into the exact token string with special tokens. Training and inference must use the same one.

**Q3. Why use gradient accumulation?**

**A.** To get a large effective batch size on limited memory by summing gradients over several small batches before updating.

**Q4. How do you save and reuse a LoRA result?**

**A.** `save_pretrained` saves the adapter; load with `PeftModel.from_pretrained(base, path)`, or merge with `merge_and_unload()` for a standalone model.

**Q5. How would you decide between hosted fine-tuning and Hugging Face open models?**

**A.** Compare data-privacy needs, quality on my eval set, per-token and GPU costs at expected volume, ops skill, and latency. Hosted is faster to start; open models give control, privacy and lower unit cost at scale but need MLOps.

## [499. Supervised Fine Tuning (SFT)](../../ai-engineer-notes/18-fine-tuning/499-supervised-fine-tuning-sft.md)

**Q. Tricky interview question**

**Q**: "After SFT your model follows the format perfectly but invents HS codes confidently. Did SFT fail?"

**A.** No, SFT taught form, not facts. It makes the model imitate the answer style, and imitation of confident answers can increase hallucination if the data does not include "I don't know" cases or if the facts are not in the model. Fix with RAG (ground answers on the tariff schedule), include refusal/uncertain examples in the SFT data, and add validators that check codes against the official code list.

**Q1. What is SFT?**

**A.** Fine-tuning on (input, ideal output) pairs with next-token cross-entropy loss.

**Q2. Why mask the prompt tokens?**

**A.** So the model is trained to produce answers, not to reproduce the questions; loss is computed only on the response tokens.

**Q3. SFT vs RLHF?**

**A.** SFT imitates fixed demonstrations. RLHF/DPO optimises against preference signals (which of two answers is better), shaping behaviour beyond imitation.

**Q4. How much data do I need?**

**A.** Often hundreds to a few thousand high-quality examples for style/format tasks; more for complex reasoning. Quality and diversity matter more than count.

**Q5. How would you measure whether SFT was worth it?**

**A.** Build a held-out eval set, compare SFT model vs best prompt (and RAG) baseline on accuracy, format validity, latency and cost per request. Include a regression set of general tasks to detect forgetting. Ship only if the gain beats the added maintenance.

## [500. RLHF Basics](../../ai-engineer-notes/18-fine-tuning/500-rlhf-basics.md)

**Q. Tricky interview question**

**Q**: "Your RLHF model's reward score keeps rising but human raters say it is getting worse. Why?"

**A.** Reward hacking (Goodhart's law). The reward model is only a proxy; the policy found outputs that score high but humans dislike (for example verbose, flattering answers). Fixes: stronger KL penalty, early stopping, refresh the reward model with new human comparisons on the policy's current outputs, ensembles of reward models, and always judge by held-out human or strong LLM-judge evals rather than the training reward.

**Q1. What are the three stages of RLHF?**

**A.** SFT, reward model training from human comparisons, then RL optimisation (PPO) with a KL penalty.

**Q2. What does a reward model output?**

**A.** A single scalar score for a (prompt, response) pair; higher means more preferred by humans.

**Q3. Why is a KL penalty used?**

**A.** To keep the policy close to the reference SFT model, preventing reward hacking and loss of fluency.

**Q4. How does DPO relate to RLHF?**

**A.** DPO (topic 501) trains directly on preference pairs with a simple loss and no separate reward model or RL loop, so it is simpler and cheaper, though RLHF-with-PPO can still be useful at large scale.

**Q5. Would you use RLHF for a small tariff product team?**

**A.** Rarely. It needs rater workforce, reward modelling and unstable RL training. I would first try better prompts, RAG, SFT and then DPO on collected preference pairs. Use RLHF only if simpler methods plateau and I have the budget and infra.

## [501. DPO — Direct Preference Optimization](../../ai-engineer-notes/18-fine-tuning/501-dpo-direct-preference-optimization.md)

**Q. Tricky interview question**

**Q**: "After DPO your tariff model's answers got longer and the accuracy did not improve. Why, and what do you do?"

**A.** DPO optimises the *relative* likelihood of chosen vs rejected. If chosen answers were systematically longer or more polite, the model learns that shortcut (length bias) instead of correctness. Fix: balance lengths, build pairs where only correctness differs, add a length-normalised variant or filter, raise beta to stay near the reference, and judge success with an accuracy eval on held-out HS codes, not with loss.

**Q1. What does DPO stand for and what is its input?**

**A.** Direct Preference Optimization. Input is triples of (prompt, preferred answer, non-preferred answer).

**Q2. Do you need a reward model for DPO?**

**A.** No. The reward is implicit in the log-probability ratio between the policy and a frozen reference. That is the main simplification over RLHF.

**Q3. What does beta do?**

**A.** It scales the implicit reward margin and acts like a leash to the reference model. Higher beta keeps the model closer to the reference; lower beta lets it move further and risks over-fitting or degraded fluency.

**Q4. When would you choose DPO over SFT?**

**A.** When the goal is to change preferences (tone, safety, calibration, refusing to overclaim) and you can get ranked pairs. Use SFT to teach a new format or knowledge; DPO to refine behaviour after SFT.

**Q5. How do you know DPO helped and did not just game the loss?**

**A.** Track held-out preference accuracy, but mostly run a task eval (HS-code exact match, hallucination rate, refusal calibration) and a regression set for old abilities. Also inspect length distribution and sample outputs by hand. Compare to a prompt-engineering baseline, which is often cheaper.

## [502. Continued Pre-training](../../ai-engineer-notes/18-fine-tuning/502-continued-pre-training.md)

**Q. Tricky interview question**

**Q**: "After CPT on tariff text, your model scores better on tariff perplexity but now refuses to follow instructions and writes poor JSON. What happened?"

**A.** CPT used raw text, so the model drifted away from chat/instruction behaviour (forgetting) or you started from an instruct model whose alignment got overwritten. Raw text teaches continuation, not obeying. Fix: start CPT from a base model, include replay data, lower the learning rate, and then run SFT with instruction/JSON examples (and optionally DPO). Perplexity is not an end-task metric; evaluate on classification accuracy and format validity.

**Q1. What data does continued pre-training use?**

**A.** Large amounts of raw, unlabelled domain text with the same next-token prediction loss as original pre-training.

**Q2. How is CPT different from SFT?**

**A.** CPT adds knowledge/vocabulary from raw text; SFT teaches behaviour and format from labelled instruction-answer pairs. Usually CPT comes first, then SFT.

**Q3. Why mix in general data?**

**A.** To prevent catastrophic forgetting, where the model loses general abilities while specialising.

**Q4. When is CPT better than RAG?**

**A.** When the language is highly specialised, low-resource, or must work offline with low latency, and the knowledge is stable. RAG is better for fast-changing facts and for citing sources.

**Q5. How would you evaluate a CPT run?**

**A.** Domain perplexity on a held-out set, general benchmarks for regression, and, after SFT, task accuracy (HS-code exact match). Also check data contamination so the eval set was not in the corpus.

## [503. Domain Adaptation](../../ai-engineer-notes/18-fine-tuning/503-domain-adaptation.md)

**Q. Tricky interview question**

**Q**: "Management says: fine-tune GPT on our 3,000 tariff PDFs so it 'knows' them. Do you agree?"

**A.** Not as a first step. Fine-tuning on documents teaches style and weakly encodes facts; it hallucinates details and cannot cite. Rules also change. I would use RAG for knowledge and, if format or tone issues remain, SFT on labelled Q&A examples. Only if the language itself is alien and stable, and we have a big corpus, would I consider continued pre-training. Decide with an eval set, not opinion.

**Q1. What is domain adaptation in LLM work?**

**A.** Making a general model perform well in a specific field using prompting, RAG, fine-tuning, continued pre-training or preference tuning.

**Q2. RAG or fine-tuning for fresh facts?**

**A.** RAG. Weights are slow and costly to update; retrieval is instant and can cite sources.

**Q3. What does SFT fix that RAG cannot?**

**A.** Output format, style, task behaviour, shorter prompts and lower latency. RAG supplies knowledge but does not reliably change behaviour.

**Q4. How do you decide the order of techniques?**

**A.** Cheapest and most reversible first: prompt, then RAG, then SFT/LoRA, then DPO, then continued pre-training. Move on only when an eval shows the remaining gap.

**Q5. How do you handle drift after deployment?**

**A.** Log inputs/outputs, sample for human review, track accuracy and cost metrics, refresh RAG data continuously, and retrain adapters on a schedule using new labelled failures, always re-checking the regression set.

## [504. Fine Tuning for Tariff System](../../ai-engineer-notes/18-fine-tuning/504-fine-tuning-for-tariff-system.md)

**Q. Tricky interview question**

**Q**: "Validation loss fell nicely but production accuracy on new products dropped versus the RAG baseline. Why?"

**A.** Loss measures imitation of training labels, not correctness on new items. Likely causes: near-duplicate leakage making validation easy, the tariff schedule changed after the training snapshot (fine-tuned weights are stale), or the model memorised frequent headings. Fix: group split, a time-based test set of newest products, combine with RAG so current rules are injected, and track exact-match on a golden set rather than loss.

**Q1. What format does chat fine-tuning data use?**

**A.** JSONL where each line has `messages` with system, user and assistant roles; the assistant message is the target.

**Q2. Why include ambiguous examples?**

**A.** To teach abstention (`needs_review`), reducing confident wrong codes.

**Q3. Why keep temperature at 0 for classification?**

**A.** It makes outputs deterministic and reproducible for audits.

**Q4. How many examples are needed?**

**A.** Small improvements often show with tens to a few hundred, but robust classification typically needs hundreds to a few thousand clean examples. Quality beats quantity; check the provider docs for minimums.

**Q5. Design the full production architecture and a retraining policy.**

**A.** Retrieval of current tariff text feeds a tuned small model, with JSON validation and a human review queue. Log every request with model version. Each month, add newly verified classifications, retrain, evaluate on a frozen golden set plus a newest-products set, and only promote via shadow traffic and canary if exact match improves and abstain rate stays in range. Keep rollback to the previous model id.

## [505. Fine Tuning Best Practices](../../ai-engineer-notes/18-fine-tuning/505-fine-tuning-best-practices.md)

**Q. Tricky interview question**

**Q**: "Your fine-tuned model reaches 99% training accuracy and 70% golden accuracy. A teammate says train longer. What do you say?"

**A.** That gap shows over-fitting (memorising), so more epochs makes it worse. Reduce epochs or learning-rate multiplier, add more diverse and cleaner data, remove near-duplicates, use a validation file for early stopping, and consider a smaller adapter (LoRA) or a simpler task. Also check label noise: a model that learns inconsistent labels will memorise them.

**Q1. Why start with prompting and RAG?**

**A.** They are cheap, fast to iterate and reversible. Fine-tuning is only needed for the gap they cannot close.

**Q2. Why is a frozen golden set important?**

**A.** It gives a fair, repeatable score across all experiments and prevents fooling yourself with data leakage.

**Q3. What signs show over-fitting?**

**A.** Training loss keeps falling while validation loss rises, and the golden score is far below training accuracy.

**Q4. Data quality or quantity?**

**A.** Quality first. A few hundred consistent examples often beat thousands of noisy ones; scale after labels agree.

**Q5. Describe a safe rollout and rollback plan.**

**A.** Version data/config/model, run offline gate metrics, shadow the candidate on live traffic, canary to 5%, monitor accuracy proxies, latency, cost and escalations, then promote gradually. Keep the previous model id deployable and make routing a config flag so rollback takes seconds.
