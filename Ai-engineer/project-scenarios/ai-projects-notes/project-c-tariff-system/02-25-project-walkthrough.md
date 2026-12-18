# Project C · Classification Review Assistant · Parts 02–25

[Part 01](01-problem.md) · [Coach index](../README.md) · [Runnable review-pack exercise](code/review_candidates.py)

The practice project helps reviewers identify candidate entries and gather evidence. It uses fictional DEMO codes and reference versions. A product deployment would use the jurisdiction-specific, effective official reference catalog and qualified reviewer decisions.

## Part 02 · Requirements

Accept product description and available attributes, return a ranked shortlist with evidence, ask for missing attributes, and retain review history. The output contains candidate ID, source, reference version and review state. The qualified reviewer records the final decision. Goal examples are 90% top-three recall on reviewed resolvable examples and correct deferral on ambiguous descriptions.

हिंदी में। Product description से संभावित entries और उनका source निकालें। Material/use जैसी जानकारी अधूरी होने पर clarification माँगें और reviewer decision सुरक्षित रखें।

## Part 03 · Scale and capacity

Assume 5,000 reviews/day and 50,000 reference passages. At 768 float32 dimensions, raw vectors occupy about 153.6 MB before database/index overhead. At peak 10 requests/s and 4-second average execution, roughly 40 simultaneous runs are expected. If 20% go to review, about 1,000 reviews/day enter that queue. Measure actual throughput, reviewer effort and token cost separately.

**हिंदी में।** Reference count, vector bytes, peak requests और human review queue की capacity estimate करें।

## Part 04 · Architecture

```text
React submission/review UI -> FastAPI -> validated extraction
                              |                |
                        PostgreSQL runs   hybrid retrieval
                                               |
reference catalog -> versioned ingestion -> pgvector + SQL filters
                                               |
                                     rerank and evidence check
                                               |
                              shortlist / request clarification
                                               |
                                   reviewer decision + audit
```

Keep reference ingestion and runtime separate. Store raw user input, extracted attributes, retrieval snapshot, reference version, candidate evidence and reviewer outcome.

**हिंदी में।** Input extraction से shortlist, evidence और reviewer decision तक data flow समझाएँ।

## Part 05 · Technology choices

| Choice | Benefit | Alternative / trade-off |
| --- | --- | --- |
| Exact code lookup plus hybrid search | Handles identifiers and natural product descriptions | Rules alone need manual synonym/attribute upkeep |
| PostgreSQL + pgvector | Relational hierarchy, versioned records and vector ranking | Dedicated search service can scale retrieval separately |
| Pydantic output schema | Stable candidate and review response contracts | Flexible free text is harder to evaluate and integrate |
| LangGraph for clarification/review | Durable explicit state transitions | Sequential Python fits a narrower one-shot candidate search |
| MCP reference tool | Reusable read access to approved reference entries | In-process query layer is simpler for one client |

**हिंदी में।** Exact lookup, hybrid retrieval, typed schema और review workflow के trade-offs समझाएँ।

## Part 06 · Ingestion

Load an approved catalog snapshot, preserve source identifiers, hierarchy, source revision, effective interval and applicable jurisdiction. Validate uniqueness and references during staging. Activate the full snapshot only after completeness checks. Retain the version used by historical reviews.

**हिंदी में।** Catalog version, hierarchy और effective dates सुरक्षित रखें। पूरा snapshot verify करके activate करें।

## Part 07 · Chunking

Represent hierarchical boundaries explicitly, preserving parent heading, candidate description and relevant notes. Keep exclusions with their associated candidate. A large parent passage may be useful for context but consumes more tokens. Evaluate queries that distinguish nearby sibling candidates.

**हिंदी में।** Heading, exclusions और parent-child context बचाकर chunks बनाएँ।

## Part 08 · Embeddings

Embed normalized descriptive fields and reviewed aliases. Keep exact identifiers and structured attributes separate for filtering. Record model and dimensions. During migration generate additional versioned vectors and compare candidate recall before switching.

**हिंदी में।** Reference description embed करें और exact codes तथा structured attributes searchable रखें।

## Part 09 · Database model

Use `catalog_versions`, `catalog_entries`, `entry_passages`, `review_cases`, `candidate_evidence` and `review_decisions`. Candidate IDs are unique within a catalog version. Decisions refer to the specific version and source evidence. Index version, hierarchy, applicable attributes and vector search according to the measured access pattern.

```sql
SELECT entry_id, source_ref, catalog_version
FROM entry_passages
WHERE catalog_version = :version AND jurisdiction = :jurisdiction
ORDER BY embedding <=> :query_vector
LIMIT 30;
```

In the actual schema, bind values and use the effective catalog version. Filter required attributes where supplied and leave uncertainty explicit.

**हिंदी में।** Candidate IDs को version से जोड़ें। Historical review के evidence की relation सुरक्षित रखें।

## Part 10 · Retrieval

Try exact identifier lookup when an identifier is supplied, lexical search for meaningful product terms, and dense retrieval for descriptions. Merge and deduplicate by versioned candidate ID. Preserve unknown attributes and contradictory entries for review.

**हिंदी में।** Exact और semantic candidates deduplicate करें। Unknown attributes को unknown ही रखें।

## Part 11 · Reranking

Score the shortlist against supported supplied attributes and source evidence. Compare with a lexical/exact baseline using reviewed labels. A model's similarity score ranks evidence and is not calibrated classification certainty by itself. Use reviewer-labeled calibration data for any confidence policy.

**हिंदी में।** Reviewed labels से reranking evaluate करें। Similarity score को calibrated confidence मानने से पहले जाँच करें।

## Part 12 · Prompt design

Example prompt: “Extract attributes explicitly supported by the input. Mark absent attributes unknown. Suggest only available candidate IDs and their reference passages. Ask for clarification when evidence is incomplete. Return a reviewable structured result.” Separate extraction, candidate search and reviewer decision.

**हिंदी में।** Prompt missing facts को invent करने से रोके और clarification माँगे।

## Part 13 · Generation and structured output

Validate response fields such as `case_id`, `reference_version`, `candidates`, `missing_attributes` and `state`. Verify IDs and sources against the retrieved catalog. Never infer actual regulatory duty from synthetic exercise data. The application sets the final decision record from an authenticated reviewer.

**हिंदी में।** Response schema में IDs और sources validate करें। Reviewer final record बनाए।

## Part 14 · Backend API

Expose authenticated case creation, shortlist results, clarification submission and review decision endpoints. Track case version, reject stale updates and return machine-readable conflict errors. Run long retrieval/evaluation work in a durable job where appropriate. Use a read-only MCP tool for reference lookup; guard its version and resource scope. [LangChain and MCP patterns](../../../ai-engineer-notes/08-langchain/langchain-v1-agents-middleware.md)

**हिंदी में।** Case API में auth, versioned updates और conflict handling लागू करें।

## Part 15 · Memory

Retain original description and structured attributes, with source of each attribute and clarification history. A conversation summary cannot silently overwrite verified fields. Persist reviewer and decision state independently from model messages.

**हिंदी में।** Original input और clarification history preserve करें। Model summary verified fields न बदले।

## Part 16 · Evaluation

Create a reviewed dataset containing known references, similar siblings, vague attributes and historical-version changes. Measure top-one and top-three recall on resolvable records, deferral precision/recall for unclear records, source validity and reviewer handling time. Review discrepancies by taxonomy level and attributes.

**हिंदी में।** Top-k recall, correct deferral और source validity अलग मापें।

## Part 17 · Observability

Log case/run ID, retrieval/index version, stage timings, shortlist size, missing-attribute count, reviewer outcome and model usage. Keep protected product/customer information out of ordinary logs. Trace retrieval or evidence failures separately from model formatting errors.

**हिंदी में।** Run ID, catalog version, shortlist और reviewer outcome trace करें।

## Part 18 · Caching

Cache public reference content by version and entry ID. Cache query results only with reference version, supplied attributes, access scope and model settings in the key. Invalidate when catalog versions change. A previous decision is useful history, with its original version and reviewer recorded.

**हिंदी में।** Cache key में reference version और supplied attributes रखें।

## Part 19 · Guardrails

Constrain tools to authorized reference access, validate IDs and output schema, require sufficient evidence or clarification, and prevent model text from finalizing a decision. Maintain a review history and allow correction with authorised user identity and reason.

**हिंदी में।** Model output validate करें। Review permission और decision audit backend में रखें।

## Part 20 · Failure and recovery

| Symptom | Diagnosis | Fix and verification |
| --- | --- | --- |
| Generic bracket maps to one arbitrary sibling | Check missing material and rank ties | Preserve both candidates and ask for material; shuffle catalog order in test |
| Old reference after update | Inspect case/index version and cache | Query intended version and invalidate new-case cache; preserve historical decision |
| Fabricated candidate code | Compare output against shortlist IDs | Reject unsupported IDs and repair or defer |
| Two reviewers overwrite outcome | Compare row version and actor history | Optimistic concurrency, explicit correction event and conflict response |
| Slow shortlist search | Trace filter selectivity and candidate counts | Tune measured index/query, rerun reviewed accuracy and latency cases |

हिंदी में। Conflicting candidates को review में रखें। Catalog version और evidence record से पुराने decisions reproduce करें। Concurrent review में version check करें।

## Part 21 · Build and deployment

Run `python3 code/candidate_baseline.py` and `python3 code/review_candidates.py` from this directory. The second script checks two uniquely matching fictional descriptions, an ambiguous material case, an unmatched case and a version mismatch. The fixture outputs candidates for human review.

Build the intended service using FastAPI, private versioned catalog storage, PostgreSQL/pgvector, an ingestion worker and controlled review UI. Evaluate a catalog/model update before activating it. Deploy compatible database migrations and retain historic reference snapshots.

**हिंदी में।** Fictional fixture चलाकर zero, one और multiple matches verify करें।

## Part 22 · Scaling

Measure catalog and embedding storage by version, query volume and clarification/review backlog. Partition or archive historical variants where justified, tune indexes and maintain version constraints. Scale ingestion separately, cap concurrent model runs and prioritize review queue based on agreed business requirements.

**हिंदी में।** Versioned storage, ingestion workers और review backlog अलग-अलग scale करें।

## Part 23 · Challenges and lessons

The practice catalog makes “mounting” ambiguous without a material. The simple matcher returns both entries. This demonstrates controlled uncertainty. In production, collect reviewer labels and evaluate hybrid retrieval, extraction errors and evidence validity. Compare review time and error categories using the same case mix.

**हिंदी में।** Ambiguity और wrong version failures reproduce करें। Reviewer labels से improvement मापें।

## Part 24 · Interview pitch

“I designed a review assistant that retrieves candidate classification entries with versioned evidence. I start from exact lookup and use hybrid search for variable descriptions. Missing attributes become explicit clarification requests, and the reviewer records the final outcome. I built a deterministic fictional catalog exercise to verify ambiguity and reference-version checks. I would measure top-k recall, justified deferrals, evidence validity and reviewer time for the actual product.”

**हिंदी में।** Product attributes से candidate shortlist और versioned source मिलेगा। Evidence अधूरा होने पर reviewer clarification करेगा। Exact lookup, hybrid retrieval, recall और review time की तुलना करूँगा।

## Part 25 · 25 interview cross-questions

1. **What user pain are you solving?** Reduce reviewer time gathering likely entries, attributes and supporting evidence.
2. **Why keep a human decision?** Evidence and product attributes can be incomplete and decisions have downstream consequences.
3. **What is the data grain?** Candidate ID within a specific catalog version, with source passages.
4. **What attributes extract?** Supplied material, use and other relevant product details, leaving unknowns explicit.
5. **How handle exact codes?** Validate and look up the exact code in the intended reference version.
6. **Why hybrid retrieval?** Identifier/keyword matching and semantic descriptions have different strengths.
7. **Why hierarchy-aware chunking?** Preserve context and distinguish similar sibling entries.
8. **How handle a catalog update?** Stage and validate a full version, then atomically activate it.
9. **Why store historic versions?** Reproduce the evidence and rules available at a previous review.
10. **What is top-k recall?** Fraction of resolvable examples where a reviewed relevant candidate appears in the top k.
11. **What is top-one accuracy?** Fraction of resolved reviewed examples with the expected top-ranking candidate.
12. **Is similarity a confidence probability?** Calibrate any confidence policy against reviewed examples.
13. **How handle missing material?** Preserve plausible candidates and ask for the attribute that distinguishes them.
14. **What if only one candidate appears?** Validate its required fields and evidence before showing it for review.
15. **What if the LLM invents a code?** Verify against the retrieved permitted identifiers, then repair or defer.
16. **Why structured output?** Predictable API fields, easier validation and evaluation.
17. **How use MCP?** Expose controlled versioned reference lookup, with caller and resource scope enforced.
18. **When use LangGraph?** Explicit clarification, review pause, resume and terminal decisions need observable state.
19. **Why PostgreSQL?** Relational links and transactional review history fit the data model, plus optional pgvector.
20. **How avoid race conditions in review?** Row versions and conditional updates, followed by append-only review history.
21. **How estimate cost?** Track retrieval latency, model tokens and reviewer effort per completed case.
22. **How handle upstream timeouts?** Preserve case state, bound retries and offer a reviewable incomplete result.
23. **How compare an index change?** Use a stable reviewed dataset, inspect top-k recall per category and measure latency.
24. **How secure the service?** Authenticated case ownership, permitted reference access, controlled reviewer privilege and audit.
25. **What did you implement?** A fictional exact-attribute review exercise and tests for ambiguity and version isolation.
