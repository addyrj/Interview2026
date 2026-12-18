# Project C · Tariff Classification System · Part 01

**हिंदी में · उत्पाद वर्गीकरण सहायक की व्यावसायिक समस्या**

[All projects](../README.md) · [Python demo](code/candidate_baseline.py) · [Practice scorecard](../common/part-01-scorecard.md)

## Interview goal

Explain the value of retrieving and comparing classification candidates, which fields a reviewer needs, and when the system should ask for more information.

## Explanation in English

A reviewer gets a description such as “mounting bracket.” The description omits attributes such as material and intended use. A candidate assistant can organize the input, retrieve likely reference entries and show why each candidate appeared. The reviewer can request missing details and record the decision with the evidence and the reference version.

Start with exact lookup for known labels or identifiers. Test hybrid retrieval when descriptions vary and the reviewed baseline misses relevant candidates. An LLM can extract attributes or summarize reference passages for the reviewer. Missing or conflicting evidence should lead to review or clarification.

Measure how often the reviewed candidate appears in the shortlist, how often vague descriptions are correctly deferred, and how long reviewers take to reach a documented decision. The exercise uses invented `DEMO-*` identifiers and reference entries.

## हिंदी में समझें

Reviewer को “mounting bracket” जैसा छोटा description मिलता है। उससे material या उपयोग साफ़ नहीं होता। Assistant description से उपलब्ध attributes निकालेगा, संभावित entries और source दिखाएगा, और missing details पूछने में मदद करेगा। आखिरी निर्णय और उसका evidence reviewer दर्ज करेगा।

पहले exact lookup का baseline बनाएँ। अगर अलग wording के कारण सही candidate छूटता है, तो keyword और semantic retrieval को साथ में जाँचें। जहाँ evidence अधूरा हो, केस review या clarification में भेजें।

## Decision table

| Choice | When it fits | Advantage | Trade-off |
| --- | --- | --- | --- |
| Exact lookup | A known identifier or curated label is available | Deterministic, quick, and easy to inspect | Low coverage for variants and incomplete descriptions |
| Hybrid retrieval | Items have both exact identifiers and varied descriptions | Combines literal matches with similar meanings | Requires reviewed ranking data and index maintenance |
| Human review and clarification | Multiple candidates fit or critical attributes are missing | Captures missing evidence and a traceable decision | Adds review time and requires a clear queue and decision record |

## Data flow

```text
Product description -> Extract supplied attributes
    -> Retrieve candidates with evidence and reference version
    -> Candidate shortlist or request for more detail
    -> Human decision and evidence record
```

## Run the baseline

From the Interview repository root, run the Python 3.10+ fixture.

```bash
python3 Ai-engineer/project-scenarios/ai-projects-notes/project-c-tariff-system/code/candidate_baseline.py
```

Expect individual candidates for “Temperature probe” and “Steel bracket.” “Mounting bracket” produces two candidates and needs clarification. “Replacement unit” has no match and needs clarification. Every candidate printed includes its synthetic reference.

## Numbers to mention

| Metric | Practice result or target |
| --- | --- |
| Exact-match shortlist | **2 of 2** individually resolvable fixture descriptions returned their expected candidate |
| Deferral | **2 of 2** ambiguous or unmatched fixture descriptions requested clarification |
| Top-three recall | Example target **90%** on a reviewer-labeled set of resolvable records. Track shortlist coverage and deferral on separate denominators. |

## Failure story to practice

**Symptom.** “Mounting bracket” has both a metal and a polymer candidate in the fixture. Automatically taking the first result makes the outcome depend on catalog order.

**Diagnosis and fix.** Preserve both candidates and their evidence. Ask for the attribute that differentiates the rows. Verify that switching catalog order still returns the same candidates and review route. Add a fixture with the clarified attribute and verify that the correct candidate remains available.

## 30-second interview answer

**English.** “The goal is to reduce the time a reviewer spends gathering classification evidence. I’d establish an exact-lookup baseline and test broader retrieval on reviewed product descriptions. The system returns candidates with references or asks for the missing attribute. I’d track shortlist recall, justified deferrals and reviewer time.”

**हिंदी।** “मेरा लक्ष्य reviewer का evidence खोजने में लगने वाला समय कम करना है। पहले exact lookup बनाऊँगा, फिर reviewed descriptions पर बेहतर retrieval जाँचूँगा। सिस्टम source के साथ candidates दिखाएगा और ज़रूरी जानकारी गायब हो तो clarification माँगेगा।”

## Five follow-up questions

1. **Easy · Who uses the output?** The reviewer who needs a candidate shortlist, reference evidence, and a list of attributes to confirm.
2. **Medium · Why keep exact lookup?** Known codes and curated labels are deterministic lookup keys. They also provide a useful baseline for measuring retrieval changes.
3. **Medium · What should trigger clarification?** Missing required attributes, multiple candidates that depend on those attributes, or insufficient source evidence.
4. **Hard · How do you evaluate a retrieval change after a reference update?** Record the reference version for each decision, prepare reviewer-labeled examples for the updated version, and separate changed references from ranking errors.
5. **Trap · Does a high similarity score make a candidate correct?** Similarity orders results. The reviewer verifies the product attributes and evidence to determine whether the candidate fits.

## Checklist

- [ ] Explain which fields a reviewer needs and why.
- [ ] Compare exact lookup with hybrid retrieval and clarification.
- [ ] Explain how the demo handles zero, one, and multiple matches.

## Three-line recap

- **User need ·** Find defensible product candidates faster. **ज़रूरत ·** Evidence के साथ संभावित entries जल्दी ढूँढना।
- **Decision ·** Provide candidates with sources and ask for missing details. **फ़ैसला ·** Source दिखाएँ और missing details पूछें।
- **Evidence ·** Measure shortlist recall, deferral, and review time. **जाँच ·** Recall, deferral और review time मापें।

**Next lesson · Part 02, Requirements.** Define the input attributes, evidence output, and review triggers.
