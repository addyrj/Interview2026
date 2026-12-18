"""Offline retrieval and evidence checks for a fictional knowledge base."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Passage:
    source: str
    tenant: str
    groups: frozenset[str]
    version: int
    text: str


PASSAGES = (
    Passage("expenses#deadline", "acme", frozenset({"staff"}), 2,
            "Submit an expense claim within 30 days."),
    Passage("expenses#receipts", "acme", frozenset({"staff"}), 2,
            "Attach an itemized receipt for an expense claim."),
    Passage("finance#review", "acme", frozenset({"finance"}), 1,
            "The private finance review checklist is internal."),
    Passage("expenses#deadline", "other", frozenset({"staff"}), 1,
            "Submit an expense claim within 10 days."),
)
STOP_WORDS = {"a", "an", "the", "i", "do", "my", "how", "to", "is",
              "what", "can", "by", "for", "with", "me", "in", "should"}
ALIASES = {"reimbursement": "expense", "receipts": "receipt",
           "deadline": "within", "send": "submit"}


def terms(text: str) -> set[str]:
    return {ALIASES.get(word, word) for word in re.findall(r"[a-z]+", text.lower())
            if word not in STOP_WORDS}


def answer(question: str, tenant: str, groups: frozenset[str]) -> Passage | None:
    """Return one permitted passage when the fixture has an unambiguous match."""
    query = terms(question)
    allowed = [p for p in PASSAGES if p.tenant == tenant and p.groups & groups]
    scores = sorted(
        ((len(query & terms(p.text)), p) for p in allowed),
        key=lambda item: item[0], reverse=True,
    )
    if not scores or scores[0][0] < 2:
        return None
    if len(scores) > 1 and scores[0][0] == scores[1][0]:
        return None
    return scores[0][1]


def main() -> None:
    cases = (
        ("When should I submit my reimbursement?", "acme", {"staff"}, "expenses#deadline"),
        ("Do I need a receipt for an expense claim?", "acme", {"staff"}, "expenses#receipts"),
        ("Private finance review checklist", "acme", {"staff"}, None),
        ("Private finance review checklist", "acme", {"finance"}, "finance#review"),
        ("Helicopter travel", "acme", {"staff"}, None),
        ("When should I submit my reimbursement?", "other", {"staff"}, "expenses#deadline"),
    )
    for question, tenant, groups, expected in cases:
        result = answer(question, tenant, frozenset(groups))
        assert (result.source if result else None) == expected, question
        if result:
            assert result.tenant == tenant
            print(question, "=>", result.text, f"[{result.source}@{result.version}]")
        else:
            print(question, "=> clarification or abstention")
    assert answer("submit reimbursement", "acme", frozenset({"staff"})).text.endswith("30 days.")
    assert answer("submit reimbursement", "other", frozenset({"staff"})).text.endswith("10 days.")
    print(f"{len(cases)} fixture cases passed, including access and cross-tenant checks.")


if __name__ == "__main__":
    main()
