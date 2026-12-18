# Chunking Q&A

## Important scenario Q&A

**Q. A retrieved policy chunk omits the exception on the next page. What would you change?**

**A.** Preserve heading and exception context in the retrievable unit. Test cross-paragraph examples alongside short rules.

## [156. Why Chunking Matters](../../ai-engineer-notes/06-chunking/156-why-chunking-matters.md)

**Q. Tricky interview question**

**Q**: "Retrieval returns the right document every time, yet the LLM often answers incorrectly. Is chunking involved?"

**A.** Yes, probably. The right document is not the right chunk. If chunks are too big, the answer is diluted among irrelevant text; if too small, the chunk lacks context (pronouns like "it" or "the above" lose meaning, or an exception is cut off). Measure at chunk level, not document level: check whether the retrieved chunks actually contain the answer. Fixes: tune size/overlap, split on structure (headings, paragraphs), prepend section titles to each chunk, retrieve small chunks but pass the parent section to the LLM.

**Q1. What is a chunk?**

**A.** A small piece of a document, embedded and stored as one retrievable unit.

**Q2. Why not embed the whole document?**

**A.** Input limits, blurry vectors, poor precision, and sending it all to the LLM is slow and costly.

**Q3. What is chunk overlap?**

**A.** Repeated text at the boundary between two chunks, so a sentence cut at the border still appears whole in at least one chunk. Typical overlap is 10-20 percent.

**Q4. What happens when chunks are too small or too large?**

**A.** Too small: missing context and many noisy hits. Too large: diluted embeddings, more irrelevant tokens in the prompt, higher cost.

**Q5. How do you pick a chunking strategy for a new corpus?**

**A.** Inspect the documents (structured Markdown/HTML, legal text, code, chat). Start with structure-aware splitting; fall back to recursive splitting with 500-1000 characters and 10-20 percent overlap. Build 50-200 labelled questions, evaluate recall@k and answer correctness for a few candidates, and also compare cost (tokens per answer). Iterate with the evaluation numbers rather than opinions.

## [157. Fixed Size Chunking](../../ai-engineer-notes/06-chunking/157-fixed-size-chunking.md)

**Q. Tricky interview question**

**Q**: "You use fixed 500-character chunks with 50 overlap. A user asks about an exception clause and retrieval keeps returning the main rule only. Why, and how do you fix it without changing models?"

**A.** The window boundary separated the rule from its exception, and the overlap (50 chars, under 10 words) was too small to carry the full clause. Solutions: increase overlap (15-20 percent), switch to boundary-aware splitting (sentence, paragraph or heading), add neighbouring-chunk expansion at retrieval time (return chunk i-1, i, i+1), or index small chunks but pass their parent section to the LLM. Evaluate each change on exception-type questions.

**Q1. What is fixed-size chunking?**

**A.** Cutting text into equal-length pieces by characters or tokens, optionally with overlap.

**Q2. Why add overlap?**

**A.** So content near a boundary appears fully in at least one chunk; it reduces lost context.

**Q3. Characters vs tokens for size?**

**A.** Tokens match model limits and cost exactly; characters are simpler. English averages about 4 characters per token, but Hindi or code differ a lot.

**Q4. Main weakness?**

**A.** It ignores meaning: sentences, tables and lists are cut randomly, which hurts retrieval quality.

**Q5. When would you still choose fixed-size in production?**

**A.** For noisy text without structure (OCR, transcripts), as a baseline or fallback, when predictable cost matters most, or for very large corpora where speed is key. Combine with metadata and neighbour expansion to offset the weaknesses.

## [158. Recursive Character Splitting](../../ai-engineer-notes/06-chunking/158-recursive-character-splitting.md)

**Q. Tricky interview question**

**Q**: "You set chunk_size=1000 and chunk_overlap=200, but one chunk in your index has 1,150 characters. Is that a bug?"

**A.** Not necessarily. Possible reasons: (1) `chunk_size` in LangChain is measured by the length function, and a token-based length function means 1,150 characters can be under the token limit; (2) a single unbreakable piece (a long URL or string without separators) can exceed the limit when the last separator `""` was removed from the list; (3) your own post-processing (for example prepending headings) added characters. Check `length_function`, the separators list and any metadata prepending.

**Q1. What is the default separator order?**

**A.** Paragraph break `"\n\n"`, line break `"\n"`, space `" "`, then empty string (characters).

**Q2. Why is it called recursive?**

**A.** If a piece is still larger than `chunk_size`, it is split again using the next separator, recursively.

**Q3. What does `chunk_overlap` do here?**

**A.** Repeats the tail of one chunk at the start of the next to keep context across boundaries.

**Q4. How do you make it token-aware?**

**A.** Use `RecursiveCharacterTextSplitter.from_tiktoken_encoder(...)` so size and overlap are counted in tokens.

**Q5. How would you adapt it for legal documents with numbered clauses?**

**A.** Add clause patterns as separators (for example `"\n\n"`, `"\nArticle "`, `"\n(a) "`) with `is_separator_regex=True`, keep overlap around 10-15 percent, prepend the clause heading to each chunk, and validate with questions about exceptions and cross-references.

## [159. Semantic Chunking](../../ai-engineer-notes/06-chunking/159-semantic-chunking.md)

**Q. Tricky interview question**

**Q**: "Your semantic chunker works on English but produces random chunks for Hindi legal text. Why?"

**A.** Three likely causes: (1) the sentence splitter does not recognise Hindi punctuation (the danda "।"), so the 'sentences' are giant blocks; (2) the embedding model is weak for Hindi, so similarity does not reflect meaning; (3) legal text repeats boilerplate wording, so neighbouring sentences look similar and the distance curve is flat, making percentile thresholds noisy. Fixes: split on "।", use a multilingual embedding model, combine structure (clause numbers) with semantics, and evaluate on Hindi queries specifically.

**Q1. What is semantic chunking?**

**A.** Splitting where the meaning shifts, detected via embedding similarity between neighbouring sentences.

**Q2. What is a breakpoint threshold?**

**A.** The distance value above which a boundary is placed, often a percentile such as the 90th-95th of all neighbour distances in the document.

**Q3. Main drawback?**

**A.** Cost and latency: embeddings for every sentence at ingestion time, and variable chunk sizes that need min/max controls.

**Q4. Why add min and max sizes?**

**A.** To avoid tiny fragments and huge chunks, keeping embeddings and prompts well-behaved.

**Q5. How do you decide between semantic and recursive chunking?**

**A.** Build a labelled retrieval set, run both with tuned parameters, compare recall@k, answer accuracy and ingestion cost. Use semantic when documents jump between topics without clear structure; prefer recursive or structure-aware splitting when headings and paragraphs already mark topics, since it is cheaper and often equal.

## [160. Sentence Splitting](../../ai-engineer-notes/06-chunking/160-sentence-splitting.md)

**Q. Tricky interview question**

**Q**: "Your sentence chunker splits the sentence 'The duty is 12.5% ad valorem.' into two sentences. Why, and how to fix it generically?"

**A.** A naive regex treats "." as a terminator whenever it is followed by a digit or word. "12.5" has a dot between digits, and "% ad" may follow a dot in some patterns. Fix by requiring the boundary to be punctuation followed by whitespace and then an uppercase letter or opening quote, protecting digit-dot-digit patterns, and using a maintained segmenter (pysbd, spaCy, NLTK Punkt) for abbreviations. Then unit-test with a list of tricky cases from your own corpus (codes, currency, abbreviations, Hindi danda).

**Q1. Why not just split on periods?**

**A.** Periods also appear in abbreviations, decimals, codes and URLs, so you get broken fragments.

**Q2. What marks a sentence end in Hindi?**

**A.** The danda "।" (and "?" or "!"). Splitters must include it.

**Q3. Why group several sentences per chunk?**

**A.** Single sentences lack context and give too many tiny vectors; groups of 3-5 balance precision and context.

**Q4. Name tools for sentence segmentation.**

**A.** NLTK Punkt, spaCy, pysbd, and regex rules for simple cases.

**Q5. How would you evaluate a sentence splitter?**

**A.** Create a gold set of 100-200 tricky passages with manually marked boundaries, compute precision/recall of boundaries, and also run end-to-end retrieval recall@k, because perfect boundaries are only useful if retrieval improves.

## [161. Paragraph Splitting](../../ai-engineer-notes/06-chunking/161-paragraph-splitting.md)

**Q. Tricky interview question**

**Q**: "Your paragraph splitter produced one chunk of 40,000 characters for a scanned legal PDF. What happened and what do you do?"

**A.** OCR/PDF extraction typically yields single newlines inside text and no blank lines, so the "\n\n" separator never occurs and the entire page becomes one paragraph. Always enforce `max_chars` with a fallback (sentence split, then word split). Also fix the source: clean the extraction (join wrapped lines, detect headings by font size or layout), or use a layout-aware parser. Add a monitoring check that alerts when any chunk is larger than max_chars.

**Q1. Why use paragraphs as chunk boundaries?**

**A.** Authors place paragraph breaks where ideas change, so chunks are naturally coherent.

**Q2. Biggest risk?**

**A.** Uneven sizes, from one-liners to enormous blocks, and missing breaks in extracted text.

**Q3. How do you handle tiny paragraphs?**

**A.** Merge them with neighbours until a minimum size is reached.

**Q4. How do you handle huge paragraphs?**

**A.** Split by sentences, then words, to respect the max size.

**Q5. How would you combine paragraph splitting with context preservation?**

**A.** Prepend the section heading to each chunk, store paragraph ids and the parent section id, retrieve the matched paragraph but expand to neighbours (previous/next) or the parent section when passing to the LLM, and add 1-sentence overlap if answers span paragraph borders.

## [162. Markdown Splitting](../../ai-engineer-notes/06-chunking/162-markdown-splitting.md)

**Q. Tricky interview question**

**Q**: "Your Markdown docs have very long sections (5,000 words under one `##`) and very short ones (one line). Heading-based chunks give poor retrieval. What do you do?"

**A.** Use two-level logic. First split by headings (to get context and metadata), then apply a size-based splitter inside long sections (keeping the same heading metadata) and merge tiny sections into their parent or next sibling until a minimum size. Prefix each chunk with its heading path so even small chunks stay interpretable. Optionally keep the whole section as a "parent" document and retrieve small children but pass the parent to the LLM.

**Q1. What does MarkdownHeaderTextSplitter do?**

**A.** Splits Markdown at the headings you specify and stores the headings in each Document's metadata.

**Q2. Why is the heading path useful?**

**A.** It provides context for ambiguous text, enables metadata filters and gives precise citations.

**Q3. What if a section is too long?**

**A.** Sub-split with a recursive splitter, keeping the section's metadata.

**Q4. Does it work for HTML or PDF?**

**A.** Convert them to Markdown first (or use HTMLHeaderTextSplitter for HTML). Layout-aware PDF converters can produce Markdown with headings.

**Q5. How would you design retrieval so answers contain full context while searching small chunks?**

**A.** Index small child chunks (200-400 tokens) with a `parent_id` and heading path, retrieve top-k children, dedupe by parent, then fetch parent sections (capped at a token budget) for the LLM. LangChain's ParentDocumentRetriever implements the pattern.

## [163. Code Splitting](../../ai-engineer-notes/06-chunking/163-code-splitting.md)

**Q. Tricky interview question**

**Q**: "A developer asks the code assistant 'where is the VAT rate applied?'. Retrieval returns the function that defines `VAT_RATE = 0.18` but not the function that uses it. How do you improve it?"

**A.** Pure similarity finds the constant definition because the query words match it. Improve by (1) indexing both code and natural-language summaries per function (LLM-generated docstrings), (2) adding call-graph or import metadata so you can expand from a retrieved symbol to its callers and callees, (3) hybrid search with identifier matching (BM25 on symbol names), (4) retrieving small chunks but expanding to the enclosing function/class, and (5) evaluating with real developer questions rather than generic text queries.

**Q1. Why not use a normal text splitter for code?**

**A.** It ignores syntax and can separate a function signature from its body, producing meaningless chunks.

**Q2. What are two ways to split code by structure?**

**A.** Parse with ast or tree-sitter to extract functions/classes, or use language-specific separators (for example `\nclass `, `\ndef `) in a recursive splitter.

**Q3. What context should each code chunk carry?**

**A.** File path, symbol name, language, line range, and relevant imports or the class name for methods.

**Q4. How do you handle very large functions?**

**A.** Split inside at logical boundaries (blank lines, statements) and repeat the header with the signature in each part.

**Q5. How would you build a code-RAG system for a 2M-line monorepo?**

**A.** Parse with tree-sitter for all languages, chunk by symbol, store metadata (path, symbol, imports, git commit), embed code plus LLM summaries with a code-capable embedding model, use hybrid search, update incrementally by git diff and file hash, and respect permissions per repository. Evaluate using real developer questions with known answer locations.

## [164. HTML Splitting](../../ai-engineer-notes/06-chunking/164-html-splitting.md)

**Q. Tricky interview question**

**Q**: "Your HTML splitter gives perfect chunks in testing, but retrieval quality drops after a site redesign. Nothing in your code changed. Why, and how do you make it robust?"

**A.** The redesign changed tags (headings became `<div class="title">`), so the splitter found no `<h2>` and produced one giant section, then the size fallback cut it blindly. Make it robust by (1) detecting "no headings found" and alerting, (2) supporting CSS-selector-based heading rules per site, (3) adding a regression test with saved HTML snapshots, (4) monitoring average chunk size and chunks-per-page as health metrics.

**Q1. Why not split HTML with a plain character splitter?**

**A.** It can cut inside tags or tables, wastes tokens on markup, and loses the heading context. Structure-aware splitting keeps each topic together.

**Q2. What metadata should an HTML chunk carry?**

**A.** Heading path (h1 > h2), source URL, page title, crawl date, and optionally the CSS section id. This enables filtering and citations.

**Q3. How do you handle tables?**

**A.** Keep a table as one unit if it fits; otherwise split by rows and repeat the header row in each chunk, or convert rows to sentences ("HS 85171300: duty 10%").

**Q4. `HTMLHeaderTextSplitter` vs `RecursiveCharacterTextSplitter` - when use which?**

**A.** Header splitter follows document structure and adds header metadata but does not enforce a size limit. Recursive splitter enforces size but ignores structure. Use header splitter first, then recursive to cap size.

**Q5. (Hard) How would you ingest 1 million changing HTML pages cheaply?**

**A.** Hash each page's cleaned text; re-chunk and re-embed only if the hash changed. Store chunk ids as `hash(source + heading path + chunk text)` so unchanged chunks are never re-embedded. Run parsing in worker processes, batch embedding calls, and delete vectors of removed pages.

## [165. PDF Chunking](../../ai-engineer-notes/06-chunking/165-pdf-chunking.md)

**Q. Tricky interview question**

**Q**: "A two-column tariff PDF is indexed. Answers mix sentences from the left and right columns. Embedding model and chunk size are fine. What is wrong?"

**A.** The extractor reads lines across the full page width, interleaving columns, so chunks contain scrambled text. Fix at extraction, not at chunking: use a layout-aware tool (PyMuPDF blocks, pdfplumber with column crop, Unstructured, or a vision-LLM/document-AI parser) so reading order is correct. Then re-index. Tuning chunk size cannot repair garbled input - "garbage in, garbage out".

**Q1. Why is PDF harder than HTML or Markdown?**

**A.** PDF stores glyphs at positions, not structure. No headings, paragraphs or reading order are stored, so they must be inferred.

**Q2. How do you know a PDF is scanned?**

**A.** Extracted text is empty or tiny compared to the page count. Then use OCR (Tesseract, cloud OCR or a vision model).

**Q3. How do you keep page numbers on chunks?**

**A.** Keep page-level documents, split each with `split_documents` (metadata copied), or build a char-to-page map when joining pages, like in the advanced example.

**Q4. How should tables in PDFs be handled?**

**A.** Extract with pdfplumber/Camelot/a layout model, keep each table as one chunk, include the caption and header row, optionally convert to markdown or row sentences.

**Q5. (Hard) A sentence spans two pages and the answer is cut. How do you fix it?**

**A.** Join pages into one text stream before splitting (with a page map), use overlap, and fix hyphenation ("classi-\nfication"). Alternatively retrieve neighbour chunks (window retrieval) at query time.

## [166. chunk_size — How to Choose](../../ai-engineer-notes/06-chunking/166-chunk-size-how-to-choose.md)

**Q. Tricky interview question**

**Q**: "You doubled chunk_size from 256 to 512 tokens. Recall@5 went up, but answer quality went down and cost rose. How is that possible?"

**A.** Recall@5 measures whether the gold passage is somewhere in the top 5, and bigger chunks contain more text, so they "contain" the answer more often. But each chunk is now diluted: the LLM receives 5 x 512 tokens, with more irrelevant text, hitting "lost in the middle" and raising input tokens about 2x. Also embeddings of bigger chunks are less specific, so ranking gets worse. Evaluate end-to-end answer correctness and precision, not only recall; consider smaller chunks with parent expansion (small-to-big).

**Q1. What does chunk_size control?**

**A.** The maximum size of each chunk (characters or tokens). It balances retrieval precision against context completeness.

**Q2. What is a sensible default?**

**A.** Around 300-500 tokens with 10-15% overlap for prose. It is only a starting point.

**Q3. Why prefer token-based sizes?**

**A.** Models limit and bill by tokens, and tokens per character differ by language. Token-based sizes stay predictable.

**Q4. How do you pick chunk_size for mixed documents?**

**A.** Do not use one size. Choose per document type (FAQ small, legal notes large) or use hierarchical/parent-child chunking.

**Q5. (Hard) How would you pick chunk_size scientifically?**

**A.** Create a labelled eval set (question to gold chunk), sweep sizes with fixed overlap ratio and fixed top_k, measure recall@k, MRR, answer faithfulness, tokens per query and latency, and plot quality vs cost. Choose the knee; repeat when the embedding model or corpus changes; guard with a regression test in CI.

## [167. chunk_overlap — How to Choose](../../ai-engineer-notes/06-chunking/167-chunk-overlap-how-to-choose.md)

**Q. Tricky interview question**

**Q**: "After raising overlap from 50 to 200 tokens, your top-5 results contain 3 almost identical chunks and the LLM answer got worse. Why?"

**A.** With large overlap, neighbouring chunks share most of their text, so their embeddings are almost identical and they rank together. The top-k fills with near-duplicates and pushes out diverse, useful chunks. The LLM also pays for repeated text. Fix: reduce overlap to 10-15%, deduplicate at query time (MMR - maximal marginal relevance, or similarity threshold between results), and store chunk ids/neighbour links so you can merge adjacent chunks instead of duplicating.

**Q1. What is chunk_overlap?**

**A.** The amount of text shared between consecutive chunks, so information at the border is not lost.

**Q2. What overlap would you start with?**

**A.** 10-15% of chunk_size (for example 50-75 tokens for 500). Then evaluate.

**Q3. What are the downsides of high overlap?**

**A.** More chunks, more embedding and storage cost, near-duplicate retrieval results, and wasted prompt tokens.

**Q4. When is overlap unnecessary?**

**A.** When chunks follow natural boundaries (one FAQ, one tariff entry, one review) or when you split by headings.

**Q5. (Hard) Alternatives to overlap for keeping context at borders?**

**A.** Sentence-boundary splitting, parent-child (small-to-big) retrieval, window retrieval (fetch neighbour chunks by id), contextual chunk headers (prepend the heading path or an LLM-written context sentence), and late chunking. These often beat large overlap at lower cost.

## [168. Chunking for Different Doc Types](../../ai-engineer-notes/06-chunking/168-chunking-for-different-doc-types.md)

**Q. Tricky interview question**

**Q**: "Your support-chat index returns chunks like 'Yes, that works.' with no context. How do you chunk chat logs better?"

**A.** Chat turns are tiny and depend on earlier turns. Chunk by conversation window (for example 6-10 turns or a time gap of 10 minutes), keep speaker labels and timestamps, and slide the window by 2-3 turns for overlap. Optionally prepend an LLM-written summary or the ticket subject. Store the conversation id so neighbours can be fetched. Alternatively index per-resolution summaries instead of raw turns.

**Q1. Why not use one chunk size for all documents?**

**A.** Documents differ in structure and meaning units. Fixed size cuts meaningful units and mixes topics.

**Q2. How do you chunk source code?**

**A.** Split on functions/classes (AST or `Language`-aware splitter), include imports/signature context, little or no overlap.

**Q3. How do you chunk a table?**

**A.** Keep header with rows; chunk by row or small row groups; optionally convert rows into sentences. Never separate header from data.

**Q4. How do you pick a strategy automatically?**

**A.** Use extension/MIME type first; for unknown text use a heuristic (many `#` lines = Markdown, JSON parse success = records) or a small classifier; fall back to recursive splitting.

**Q5. (Hard) How do you evaluate that a doc-type-specific strategy is actually better?**

**A.** Build an eval set per doc type, compare retrieval metrics (recall@k, MRR) and answer correctness between the generic and the specific strategy, and track fallback rate in production. Keep the specific strategy only when the gain justifies the extra code.

## [169. Chunking for Tariff Documents](../../ai-engineer-notes/06-chunking/169-chunking-for-tariff-documents.md)

**Q. Tricky interview question**

**Q**: "A user types the HS code '8517.13.00' and the vector search returns 8517.18.00 first. Why, and what do you do?"

**A.** Embedding models see numbers as similar token patterns, so neighbouring codes have almost identical vectors; vectors are not good at exact identifiers. Add a keyword/exact-match path: detect code-like patterns with a regex, look up `hs_code` directly in metadata (or BM25), and merge with vector results (hybrid search / reciprocal rank fusion). For non-code queries use vector search. Also normalise code formats ("85171300" vs "8517.13.00") at ingest and query time.

**Q1. Why include the breadcrumb in each tariff chunk?**

**A.** Lines like "Other" are meaningless alone. The parent path supplies meaning and improves embedding quality and the LLM's reasoning.

**Q2. What is the chunk unit for a tariff schedule?**

**A.** One tariff line (8/10 digit) per chunk with its ancestors' text; headings are context, not separate chunks.

**Q3. How do you handle Chapter Notes?**

**A.** Chunk per numbered note, tag with chapter, and fetch them for the chapter of the top-ranked lines (they override line text during classification).

**Q4. How do you handle yearly tariff updates?**

**A.** Store effective-date metadata, version the index, never delete old versions needed for historical clearance, and filter by the date relevant to the shipment.

**Q5. (Hard) How would you evaluate tariff chunking quality?**

**A.** Build a golden set of (product description, correct HS code) pairs from past rulings. Measure recall@k of the correct line chunk, top-1 accuracy of the final classification, and note-retrieval hit rate. Compare variants (with/without breadcrumb, with/without notes, hybrid vs vector only).

## [170. Parent-Child Chunking](../../ai-engineer-notes/06-chunking/170-parent-child-chunking.md)

**Q. Tricky interview question**

**Q**: "With parent-child chunking, recall improved but your LLM bill doubled. What happened and how do you fix it without losing quality?"

**A.** Each retrieval now sends full parents (for example 3 x 1500 = 4500 tokens) rather than small chunks (3 x 200 = 600). Fixes: (1) rerank children, then expand only the top 1-2 parents; (2) shrink parents to section-sized ~800 tokens; (3) expand to the child plus its neighbours (window) instead of the full parent; (4) use a cheaper model for the first pass; (5) cache by parent_id and use prompt caching for frequent parents. Always track tokens per query as a metric next to recall.

**Q1. What is parent-child chunking?**

**A.** Index small child chunks for search, store bigger parent chunks, and return the parent of the matching child to the LLM.

**Q2. Which chunks do you embed?**

**A.** Only the children. Parents are stored in a docstore and fetched by id.

**Q3. How do child and parent sizes compare?**

**A.** Typical: child 100-300 tokens, parent 800-2000 tokens or one section. Ratio about 4-8x.

**Q4. Parent-child vs just using bigger chunks?**

**A.** Bigger chunks give blurry embeddings. Parent-child keeps precise search (small embedding) and rich context (large parent).

**Q5. (Hard) Trade-offs and failure modes?**

**A.** Higher prompt tokens, extra storage layer, and consistency risk (children and parents out of sync after updates). Mitigate with ids derived from content hashes, transactional updates, a parent token cap, and monitoring "parent fetch misses".

## [171. Hierarchical Chunking](../../ai-engineer-notes/06-chunking/171-hierarchical-chunking.md)

**Q. Tricky interview question**

**Q**: "Hierarchical retrieval is faster but accuracy on cross-chapter questions dropped. Why and what do you do?"

**A.** Top-down routing commits to a branch early. For questions that span branches (for example "duty on phone batteries" touches Chapter 85 twice or Chapters 85 and 87), a wrong or narrow choice at the top removes the right leaves. Fixes: keep top-k > 1 at each level, add a flat leaf-level search in parallel and merge (reciprocal rank fusion), use query decomposition for multi-topic questions, and measure routing accuracy per level separately.

**Q1. What is hierarchical chunking?**

**A.** A tree of chunks at several granularities (document, chapter, section, paragraph) with parent/child links and often summaries at internal nodes.

**Q2. How is it different from parent-child chunking?**

**A.** Parent-child is a special case with two levels. Hierarchical has more levels and supports top-down narrowing and summaries.

**Q3. What goes into internal nodes?**

**A.** A summary of children (LLM generated) or heading text plus key terms. They are the routing layer.

**Q4. What are the benefits?**

**A.** Faster search (smaller candidate sets), better precision, support for both broad and narrow questions, and natural breadcrumbs for citations.

**Q5. (Hard) How do you keep the tree correct when documents change?**

**A.** Use stable ids from content hashes; on change, rebuild only the affected branch and recompute summaries up to the root; version the tree; run integrity checks (every child has a parent, no orphan leaves).

## [172. Late Chunking](../../ai-engineer-notes/06-chunking/172-late-chunking.md)

**Q. Tricky interview question**

**Q**: "Your 200-page tariff PDF is much longer than the embedding model's 8K window. A teammate says 'just use late chunking on the whole PDF'. What do you say?"

**A.** Late chunking needs the full text inside the model's window in one pass. For 200 pages, split into long windows (for example 6-8K tokens, aligned with sections, with some overlap) and apply late chunking within each window. Chunks still see up to 8K tokens of context but not the whole book. For wider context combine with hierarchical/contextual methods (add title and chapter heading to each window). Also note that attention cost grows with window length, so latency and GPU memory matter.

**Q1. What is the difference between early and late chunking?**

**A.** Early: split text, then embed each chunk independently. Late: embed the whole text to token vectors, then split the token vectors and pool per chunk.

**Q2. What does late chunking improve?**

**A.** Chunks keep document-level context (pronouns, titles, topic), improving retrieval of ambiguous chunks.

**Q3. What model requirement does it have?**

**A.** A long-context model that exposes token-level (last hidden state) embeddings, and a window large enough for the document.

**Q4. Compared with contextual chunking (Anthropic), what is different?**

**A.** Contextual chunking pays for an LLM call per chunk to write a context sentence. Late chunking adds context inside the embedding model at no extra LLM cost, but needs a specific embedding model and works only in vector space (BM25 gets no benefit).

**Q5. (Hard) What are the limits?**

**A.** Window size, more compute per document (long sequences), model dependence, less transparent (context is implicit in vectors, cannot be inspected), nothing for keyword search, and re-embedding needed if any part of the document changes.

## [173. Contextual Chunking (Anthropic method)](../../ai-engineer-notes/06-chunking/173-contextual-chunking-anthropic-method.md)

**Q. Tricky interview question**

**Q**: "Contextual chunking improved retrieval, but your ingestion bill for 10,000 documents is huge. How do you cut it without losing the benefit?"

**A.** The cost comes from sending the full document with each chunk (documents x chunks x doc tokens). Options: (1) prompt caching - mark the document block as cacheable so chunk 2..N read it at a fraction of the price; (2) a small cheap model for context generation; (3) limit the context to 50-100 output tokens; (4) pass only the relevant section (not the whole document) for very long documents; (5) skip contextualising atomic chunks (FAQ) that are already self-contained; (6) content-hash cache so unchanged chunks are never regenerated; (7) use the Batch API for non-urgent ingestion (discounted).

**Q1. What problem does contextual chunking solve?**

**A.** Chunks lose the document context after splitting. Prepending an LLM-written context sentence restores it for both embeddings and BM25.

**Q2. What exactly do you embed?**

**A.** The contextual text: generated context sentence plus the original chunk.

**Q3. Why add contextual BM25 too?**

**A.** BM25 matches exact words (product names, HS codes). The context adds those words to chunks that lacked them, so keyword search benefits too.

**Q4. How do you control the cost?**

**A.** Prompt caching of the document, a small model, short outputs, batch processing, and caching generated contexts by content hash.

**Q5. (Hard) What are the failure modes?**

**A.** Hallucinated context (wrong facts get baked into the index - hard to detect), cost scaling with document length, stale context after document edits, and prompt-injection text in documents influencing the context. Mitigate with a strict prompt, spot-check evaluations, deterministic regeneration on change, and treating document text as data.

## [174. Agentic Chunking](../../ai-engineer-notes/06-chunking/174-agentic-chunking.md)

**Q. Tricky interview question**

**Q**: "Your agentic chunker produced great chunks in the demo, but running it twice on the same document gives different chunks, and your regression tests keep failing. What do you do?"

**A.** LLM decisions are non-deterministic. Set temperature to 0 and a fixed seed where supported, use structured outputs, and cache decisions by content hash so the same statement set gives the same chunks. Do not test for exact equality; test properties instead (every statement appears exactly once, no chunk above max size, topical purity measured on a labelled sample, retrieval metrics on an eval set). Version the chunker prompt and re-run evaluations whenever you change the model or prompt.

**Q1. What is agentic chunking?**

**A.** Using an LLM to decide chunk boundaries and group statements by meaning, often after converting text into standalone propositions.

**Q2. What is a proposition?**

**A.** A short self-contained statement with pronouns resolved, for example "Smartphones attract 10% duty" instead of "They attract 10%".

**Q3. What are its main drawbacks?**

**A.** Cost, latency, non-determinism, and sequential processing (each decision depends on earlier chunks).

**Q4. When is it worth it?**

**A.** Messy, unstructured, high-value text such as transcripts, emails and scraped pages, where rule-based splitters fail and retrieval quality matters.

**Q5. (Hard) How do you make it affordable at scale?**

**A.** Pre-filter candidate chunks with embeddings, use a small model with structured output, batch statements, run documents in parallel (but each document sequentially), cache decisions by hash, cap summary updates (refresh every N additions), and use agentic chunking only for sources that fail a cheap quality check.

## [175. Chunking Evaluation](../../ai-engineer-notes/06-chunking/175-chunking-evaluation.md)

**Q. Tricky interview question**

**Q**: "Strategy B has higher recall@5 than strategy A, but the end-to-end answer accuracy is lower. How?"

**A.** Recall only says the gold passage is somewhere in the top 5. B may use larger chunks that contain the gold passage but bury it in noise, making the LLM miss it (lost in the middle) or get distracted, while precision drops. Also the gold matching rule may be too lenient (substring in a huge chunk). Evaluate precision, chunk size, and answer correctness (LLM judge plus human spot checks), look at failed cases by category, and consider a reranker or smaller chunks. End-to-end metrics decide; retrieval metrics diagnose.

**Q1. What is recall@k?**

**A.** The fraction of questions for which at least one relevant chunk appears in the top k results.

**Q2. What is MRR?**

**A.** Mean Reciprocal Rank: average of 1/rank of the first relevant result. It rewards putting the right chunk near the top.

**Q3. How big should an eval set be?**

**A.** Start with 50-100 real questions covering all categories; grow to a few hundred. Even 50 shows large differences.

**Q4. How do you label gold passages cheaply?**

**A.** Use past support tickets or rulings with known answers; or generate synthetic questions from chunks with an LLM and manually review a sample (watch for leakage).

**Q5. (Hard) How do you evaluate chunking inside CI without large costs?**

**A.** Freeze the eval set, use a fixed embedding model (or cached embeddings), run retrieval-only metrics (cheap) on every PR, run LLM-judged end-to-end metrics nightly on a sample, and fail the build when recall@k drops more than a set threshold (for example 2 points) versus the main branch.

## [176. Chunk Size Impact on RAG](../../ai-engineer-notes/06-chunking/176-chunk-size-impact-on-rag.md)

**Q. Tricky interview question**

**Q**: "You halve the chunk size. Index size doubles, but latency barely changes and quality improves. Why is latency not worse?"

**A.** Vector search uses approximate nearest-neighbour indexes (HNSW/IVF) whose query time grows roughly with log of the number of vectors, so doubling vectors adds only a small cost. The dominant latency is usually the LLM call, which gets faster when the prompt shrinks (fewer input tokens, less time to first token). So smaller chunks can reduce total latency while raising precision; the costs you pay are storage, embedding calls at ingestion, and possibly incomplete answers, which parent expansion or rerankers can fix.

**Q1. What happens when chunks are too small?**

**A.** High precision but fragments: answers split across chunks, missing context, more vectors to store.

**Q2. What happens when chunks are too large?**

**A.** Blurry embeddings, noisy context, higher prompt cost and latency, risk of "lost in the middle".

**Q3. How does chunk size relate to top_k?**

**A.** Prompt tokens are about top_k x chunk_size. Bigger chunks usually need a smaller top_k to stay within budget.

**Q4. Does chunk size affect the vector database?**

**A.** Yes: number of vectors (storage, index build time), and metadata overhead per vector. Smaller chunks mean more of both.

**Q5. (Hard) A product team wants both precise search and complete answers. What do you propose?**

**A.** Decouple search size from answer size: parent-child (small-to-big) or window retrieval, plus a reranker for precision and a context budget manager that trims low-score chunks. Evaluate with recall@k, precision, answer correctness and tokens per query on a labelled set.

## [177. Chunk Overlap Impact](../../ai-engineer-notes/06-chunking/177-chunk-overlap-impact.md)

**Q. Tricky interview question**

**Q**: "You increased overlap and recall@5 went up, but the LLM's answers got longer and contradictory. Why?"

**A.** High overlap produces many near-identical chunks, so the top 5 are mostly the same passage with small shifts. The LLM sees repeated or slightly cut versions of one text and fewer distinct sources, so it over-weights it, repeats itself, and may mix partial sentences from different cuts. Recall@5 rose because the gold text appears in several chunks, which inflates the metric. Fix: deduplicate/MMR, lower overlap, return merged neighbouring chunks instead of overlapping ones, and evaluate with precision and answer quality.

**Q1. What is the benefit of overlap?**

**A.** Facts at chunk borders are kept whole in at least one chunk, which raises recall.

**Q2. What is its main cost?**

**A.** More stored and embedded tokens (size / (size - overlap)) and duplicate-looking results.

**Q3. How do you compute the extra storage for 500/50?**

**A.** 500 / (500 - 50) = 1.11, so about 11% more chunks and tokens.

**Q4. How do you remove duplicates in results?**

**A.** MMR (maximal marginal relevance), a similarity threshold between results, or merging adjacent chunks by id.

**Q5. (Hard) When would you set overlap to zero?**

**A.** For structure-based or atomic chunks (FAQ, tariff lines, reviews), or when you use parent-child, window retrieval or contextual headers that already restore border context.

## [178. Multi-level Chunking](../../ai-engineer-notes/06-chunking/178-multi-level-chunking.md)

**Q. Tricky interview question**

**Q**: "You added a large-chunk level and the answers for precise code questions got worse. Why?"

**A.** Large-chunk similarity scores are generally lower for narrow queries but the chunks cover many topics, and in a score-based merge they may crowd out small chunks, or RRF gives them equal weight to small chunks. The prompt fills with broad text, burying the precise line. Fix: route precise queries to the small level (or use weights), cap how many large chunks can enter the prompt, apply span de-nesting, and keep per-category metrics so you see the regression on "exact code" questions before shipping.

**Q1. What is multi-level chunking?**

**A.** Indexing the same text at multiple chunk sizes in parallel and merging results at query time.

**Q2. How is it different from hierarchical chunking?**

**A.** Hierarchical builds a linked tree with parent/child relations and summaries and searches top-down. Multi-level keeps independent indexes per size and fuses results.

**Q3. How do you merge results from several levels?**

**A.** Reciprocal Rank Fusion or weighted ensemble, then remove results nested inside better ones.

**Q4. What is the storage cost?**

**A.** About one extra copy of the text per level (plus overlap). Three levels = about 3x vectors' text volume.

**Q5. (Hard) How do you decide which level to search per query?**

**A.** Rule-based cues (exact codes, "explain"), a small classifier or LLM router, or search all levels and let fusion and reranking decide. Validate the router on an eval set with per-category metrics.

## [179. Chunking + Metadata](../../ai-engineer-notes/06-chunking/179-chunking-plus-metadata.md)

**Q. Tricky interview question**

**Q**: "A user asks for a 2023 rate. The vector search returns the 2025 chunk because it matches the text best, and the bot answers with the wrong rate with full confidence. How do you prevent this?"

**A.** Similarity does not understand dates. Extract the date constraint (from the question or from the request, such as shipment date) into a structured filter and apply it before ranking: `effective <= date < superseded`. Store validity ranges as metadata at ingestion. If no date is given, either default to "current" and say so in the answer, or ask. Add tests with questions per year and a guard that the answer cites the source version. Finally, surface the effective date in the answer text so humans can notice mistakes.

**Q1. Why attach metadata to chunks?**

**A.** For filtering (date, tenant, chapter), citations (source, page), updates/deletes per document, and access control.

**Q2. What are good minimum metadata fields?**

**A.** source, page or position, chunk_index, doc_type, language, created/effective date, and tenant or access level.

**Q3. Why use content-based chunk ids?**

**A.** Re-ingestion is idempotent (no duplicates), and you can detect unchanged chunks and skip re-embedding.

**Q4. Pre-filter vs post-filter?**

**A.** Pre-filter applies metadata conditions during search, so top-k comes from valid chunks. Post-filter may return too few results because top-k was already taken from invalid ones.

**Q5. (Hard) How do you design metadata for multi-tenant RAG securely?**

**A.** Store tenant/ACL in metadata, derive the tenant from verified auth (never from user input), enforce it in the database query as a mandatory filter (or separate collections/namespaces per tenant), test for cross-tenant leaks, and never include other tenants' text in prompts or logs.

## [180. Chunking Best Practices](../../ai-engineer-notes/06-chunking/180-chunking-best-practices.md)

**Q. Tricky interview question**

**Q**: "You have one week to improve a RAG system whose answers are poor. You suspect chunking. What do you do, in order?"

**A.** (1) Collect real failing questions and label the right source passage. (2) Read what is retrieved for each failure (top-5 chunks) and classify the cause: bad extraction, cut-off answer, missing context, wrong version, exact-code miss, or noise. (3) Fix by cause, cheapest first: clean boilerplate and extraction, switch to structure-based splitting, add heading-path prefixes, add metadata filters, add hybrid search, use parent-child expansion; only then tune sizes or consider contextual/agentic chunking. (4) Measure with a golden set before and after, change one thing at a time. (5) Add a lint gate and CI regression. Looking at data comes before any tuning.

**Q1. What is the first thing to do when designing chunking?**

**A.** Look at the documents and the real questions users ask; these decide the natural chunk unit.

**Q2. What chunk size and overlap would you start with?**

**A.** About 300-500 tokens with 10-15% overlap for prose; atomic records unsplit with no overlap; then evaluate.

**Q3. Why is metadata part of chunking?**

**A.** It enables filtering, citations, versioning, access control and idempotent updates; it is cheapest to add when chunks are created.

**Q4. How do you detect bad chunks automatically?**

**A.** Lint checks: empty, too short/long, duplicates, mid-sentence cuts, low text ratio, missing metadata; set a maximum bad-chunk ratio as a quality gate.

**Q5. (Hard) How do you keep chunking quality from regressing over time?**

**A.** Golden-set evaluation in CI, quality gate at ingestion, monitoring of chunk-size distribution and retrieval metrics, versioned chunking configs, snapshot tests for each source format, and alerts when the source structure changes.
