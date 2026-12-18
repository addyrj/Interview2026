# Aws Ai Q&A

## Important scenario Q&A

**Q. An AWS-hosted AI endpoint misses its latency budget despite a fast model call. Where else do you measure?**

**A.** Measure retrieval, queueing, streaming setup and tool calls independently. Optimize the actual critical path and compare p95 on the same cases.

## [166. Bedrock — Managed LLMs](../../cloud-notes/08-aws-ai/166-bedrock-managed-llms.md)

**Q1. [Easy] What is Bedrock?**

**A.** Serverless API for foundation models with IAM, VPC endpoints and pay-per-token.

**Q2. [Medium] Converse vs InvokeModel?**

**A.** Converse is a uniform message API across models; InvokeModel takes the model-specific request body.

**Q3. [Hard] How would you build a private RAG chatbot?**

**A.** Documents in S3 -> Knowledge Base (embeddings into a vector store) -> RetrieveAndGenerate or own retrieval + Converse, Guardrails for PII, VPC endpoint, IAM least privilege, logging to CloudWatch.

## [167. SageMaker Basics](../../cloud-notes/08-aws-ai/167-sagemaker-basics.md)

**Q1. [Easy] Training job vs endpoint?**

**A.** Training job is temporary and produces model artifacts; endpoint is a long-running hosted model.

**Q2. [Medium] Real-time vs async vs batch?**

**A.** Real-time = low-latency; async = large payloads/queued; batch transform = offline over S3 dataset.

**Q3. [Hard] How do you cut inference cost?**

**A.** Right-size instances, autoscale, serverless for spiky traffic, multi-model endpoints, Savings Plans, quantised models.

## [168. Rekognition (Image AI)](../../cloud-notes/08-aws-ai/168-rekognition-image-ai.md)

**Q1. [Easy] What can Rekognition detect?**

**A.** Labels, faces, celebrities, text, unsafe content, PPE, video activity.

**Q2. [Medium] Sync vs async for video?**

**A.** Video uses async Start* APIs with SNS completion notifications; images are synchronous.

**Q3. [Hard] Build a moderation pipeline for uploads.**

**A.** Presigned upload to S3 -> event to Lambda/SQS -> detect_moderation_labels -> approve/quarantine tag -> notify; DLQ for failures.

## [169. Textract (Document AI)](../../cloud-notes/08-aws-ai/169-textract-document-ai.md)

**Q1. [Easy] Textract vs plain OCR?**

**A.** Textract understands tables and forms, not just text lines.

**Q2. [Medium] How to process 10k PDFs?**

**A.** S3 event -> SQS -> worker starts async job -> SNS completion -> store JSON; throttle to service quotas.

**Q3. [Hard] Build invoice automation.**

**A.** Textract AnalyzeExpense -> normalise fields -> validate against PO in DB -> low confidence to human review -> post to ERP; encrypt S3, audit logs.

## [170. Comprehend (NLP)](../../cloud-notes/08-aws-ai/170-comprehend-nlp.md)

**Q1. [Easy] What does sentiment return?**

**A.** POSITIVE, NEGATIVE, NEUTRAL or MIXED with scores.

**Q2. [Medium] Comprehend vs LLM on Bedrock?**

**A.** Comprehend is cheaper, deterministic and fixed-output; an LLM is flexible but costlier and variable.

**Q3. [Hard] Redact PII before storing chats.**

**A.** Stream -> detect_pii_entities offsets -> mask spans -> store redacted text; keep originals encrypted with strict access or discard.

## [171. Polly (Text to Speech)](../../cloud-notes/08-aws-ai/171-polly-text-to-speech.md)

**Q1. [Easy] What is SSML?**

**A.** XML markup to control pauses, pitch, pronunciation.

**Q2. [Medium] Standard vs neural engine?**

**A.** Neural sounds more natural and costs more; not every voice supports it.

**Q3. [Hard] Design scalable voice notifications.**

**A.** Event -> SQS -> Lambda synthesises (cache by hash) -> S3 -> presigned URL or telephony integration; handle text length limits via async tasks.

## [172. Transcribe (Speech to Text)](../../cloud-notes/08-aws-ai/172-transcribe-speech-to-text.md)

**Q1. [Easy] Batch vs streaming?**

**A.** Batch handles stored files; streaming gives live partial results.

**Q2. [Medium] How to improve accuracy for product names?**

**A.** Custom vocabulary or custom language model.

**Q3. [Hard] Pipeline for call analytics.**

**A.** S3 upload -> Transcribe job (speaker labels, PII redaction) -> EventBridge -> Lambda -> Comprehend sentiment -> store in OpenSearch/DB.

## [173. Translate](../../cloud-notes/08-aws-ai/173-translate.md)

**Q1. [Easy] Real-time vs batch?**

**A.** Real-time for short text per request; batch for many documents in S3.

**Q2. [Medium] Keep product names untranslated?**

**A.** Custom terminology.

**Q3. [Hard] i18n strategy for a SaaS app.**

**A.** Translate UI strings at build time, cache runtime content, human-review critical text, fall back to English, store language per user.

## [174. Personalize](../../cloud-notes/08-aws-ai/174-personalize.md)

**Q1. [Easy] What data is needed?**

**A.** User-item interactions with timestamps; items and users optional.

**Q2. [Medium] Campaign vs batch?**

**A.** Campaign = real-time API; batch = precompute recommendations to S3.

**Q3. [Hard] Handle cold-start and freshness.**

**A.** Item metadata and the user-personalization recipe, send live events via PutEvents, retrain on a schedule, fall back to popular items.

## [175. Forecast](../../cloud-notes/08-aws-ai/175-forecast.md)

**Q1. [Easy] What is a time series?**

**A.** Values recorded over time, like daily sales.

**Q2. [Medium] Why quantile forecasts?**

**A.** They express uncertainty so you can plan service levels.

**Q3. [Hard] Evaluate forecast quality.**

**A.** Backtest on holdout windows, compare WAPE/RMSE/wQL vs a naive baseline, monitor drift and retrain.
