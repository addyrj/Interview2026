# Project A · Knowledge Base RAG Chatbot · Part 01

**हिंदी में · कंपनी के नॉलेज बेस की व्यावसायिक समस्या**

[All projects](../README.md) · [Python demo](code/faq_baseline.py) · [Practice scorecard](../common/part-01-scorecard.md)

## Interview goal

Explain who needs the chatbot, where the current process fails, what a simpler search can already do, and how you would decide whether RAG improves it.

## Explanation in English

Employees ask questions such as “By when should I send in my reimbursement?” The answer may be in a policy PDF under “expense claim submission deadline.” Employees spend time finding the right section or ask HR for help. The practice project turns an employee question into a short answer with a citation to the policy version and section used.

Begin with a curated FAQ and compare it with keyword search. If those approaches struggle with paraphrased questions, try retrieval-augmented generation. Retrieval finds relevant passages in documents the employee can access. Generation writes a short answer using those passages. When the evidence is missing, stale, or conflicting, the application should abstain or send the employee to the policy owner.

The practice scope covers HR policy questions and citations. Measure time to find a correct answer, answer and citation accuracy, and behavior on questions the document set cannot support.

## हिंदी में समझें

कर्मचारी पूछ सकता है, “मुझे reimbursement कब तक जमा करना है?” पॉलिसी PDF में यही जानकारी “expense claim submission deadline” के नाम से लिखी हो सकती है। सही पॉलिसी और उसका सही version ढूँढने में समय लगता है।

पहले FAQ और keyword search की तुलना करें। अगर अलग शब्दों में पूछे गए सवालों पर सही passage कम मिलता है, तो RAG आजमाएँ। Retrieval कर्मचारी की अनुमति वाले दस्तावेज़ों से सही अंश खोजता है। Generation उसी अंश से छोटा जवाब और citation देता है। पक्का evidence न मिले तो सिस्टम बताए कि जवाब उपलब्ध नहीं है या सही टीम तक पहुँचाए।

## Decision table

| Choice | When it fits | Advantage | Trade-off |
| --- | --- | --- | --- |
| Curated FAQ | A small set of stable questions | Fast, cheap, and easy to audit | Manual upkeep and limited coverage of wording variations |
| Keyword search | Users know policy terms or IDs | Straightforward ranking and direct links | Users still read passages and synonyms may lower recall |
| RAG with citations | Users ask varied questions across many passages | Combines retrieved evidence into a short answer | More latency and cost, plus evaluation for retrieval, grounding and authorization |

## Data flow

```text
Employee question + signed-in identity
    -> Retrieve permitted, current policy passages
    -> Draft an evidence-backed answer
    -> Answer with citation, or abstain and offer a support path
```

## Run the baseline

From the Interview repository root, run the dependency-free FAQ demo with Python 3.10 or later.

```bash
python3 Ai-engineer/project-scenarios/ai-projects-notes/project-a-knowledge-bot/code/faq_baseline.py
```

The demo returns two cited answers, misses one answerable paraphrase, and abstains on one unsupported question. The fixture supplies the answerability labels. In a larger evaluation, check that the actual answer and its cited passage are also correct.

## Numbers to mention

| Metric | Practice result or target |
| --- | --- |
| Baseline coverage on answerable questions | **2 of 3** fixture questions got an answer |
| Baseline abstention on unsupported questions | **1 of 1** fixture questions got no answer |
| Time to find a correct answer | Example pilot target **under 60 seconds**. Time users on the same task with manual search and the chatbot. |

## Failure story to practice

**Symptom.** The FAQ answers “How long do I have to submit an expense claim?” and misses “By when should I send in my reimbursement?”

**Diagnosis and fix.** The baseline matches normalized text exactly. Add a retrieval baseline that can match synonyms, then rerun the original question, several held-out paraphrases, and unsupported questions. Verify each returned citation against the current policy. A higher coverage score is only useful if unsupported questions still abstain.

## 30-second interview answer

**English.** “The problem is the time employees spend finding the right policy section. I’d start with FAQ and keyword search, then test RAG where users ask the same thing in different words. The answer should cite an accessible, current passage and abstain when evidence is weak. I’d compare coverage, citation accuracy, and time to a correct answer.”

**हिंदी।** “कर्मचारियों का समय सही पॉलिसी खोजने में जाता है। पहले FAQ और keyword search का baseline बनाऊँगा। अलग शब्दों में पूछे गए सवालों पर RAG की जाँच करूँगा। जवाब में सही और accessible पॉलिसी का citation होगा। Evidence कम होने पर सिस्टम जवाब देने से रुकेगा।”

## Five follow-up questions

1. **Easy · Who is the first user?** Employees with routine HR policy questions. Start with one policy collection so coverage and ownership are clear.
2. **Medium · When would you keep keyword search?** When users find correct passages quickly and adding generation offers little measurable improvement.
3. **Medium · What makes a citation valid?** It points to an accessible passage in the correct policy version and supports the actual claim.
4. **Hard · How would you tell whether retrieval or generation failed?** Inspect the evidence first. If a supporting passage is missing, investigate retrieval. If the passage is present, compare the generated claim to the passage.
5. **Trap · Users like the answer. Can we count it as correct?** Compare the answer and citation with a reviewed reference. User satisfaction captures a different outcome.

## Checklist

- [ ] Explain the user problem and why the FAQ is the first baseline.
- [ ] Draw the data flow and name where access is checked.
- [ ] State both fixture counts and explain the paraphrase miss.

## Three-line recap

- **User need ·** Find the right policy quickly. **ज़रूरत ·** सही पॉलिसी जल्दी ढूँढना।
- **Decision ·** Compare FAQ, search, and RAG. **फ़ैसला ·** FAQ, search और RAG की तुलना करें।
- **Evidence ·** Score the answer, citation, and abstention. **जाँच ·** जवाब, citation और abstention तीनों मापें।

**Next lesson · Part 02, Requirements.** Define supported questions, document access, and acceptance criteria.
