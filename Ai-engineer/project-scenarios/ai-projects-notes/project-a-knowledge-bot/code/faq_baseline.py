"""Replay four synthetic questions against an exact-match FAQ."""

FAQ = {
    "how long do i have to submit an expense claim": (
        "Submit the claim within 30 days.",
        "demo-expenses-v1#submission-deadline",
    ),
    "do i need a receipt for an expense claim": (
        "Attach an itemized receipt to the claim.",
        "demo-expenses-v1#receipts",
    ),
}

QUESTIONS = (
    ("How long do I have to submit an expense claim?", True),
    ("Do I need a receipt for an expense claim?", True),
    ("By when should I send in my reimbursement?", True),
    ("Does the company reimburse helicopter travel?", False),
)


def answer(question: str) -> tuple[str, str] | None:
    """Return the curated answer and its source, or abstain."""
    normalized = " ".join(question.casefold().split()).rstrip(" ?.!")
    return FAQ.get(normalized)


def main() -> None:
    for question, answerable in QUESTIONS:
        result = answer(question)
        expected = "answerable" if answerable else "unsupported"
        print(f"{expected} | {question}")
        if result is None:
            print("  No supported answer found.")
        else:
            reply, source = result
            print(f"  {reply} [{source}]")


if __name__ == "__main__":
    main()
