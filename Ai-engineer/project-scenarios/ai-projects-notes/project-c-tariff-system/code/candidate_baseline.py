"""Match product descriptions against a fictional reference catalog."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reference:
    code: str
    source: str
    aliases: tuple[str, ...]


CATALOG = (
    Reference("DEMO-001", "fixture-catalog#temperature", ("temperature probe",)),
    Reference("DEMO-002", "fixture-catalog#metal", ("steel bracket", "mounting bracket")),
    Reference("DEMO-003", "fixture-catalog#polymer", ("polymer bracket", "mounting bracket")),
)


def find_candidates(description: str) -> tuple[Reference, ...]:
    """Match a normalized label against all catalog aliases."""
    normalized = " ".join(description.casefold().split())
    return tuple(entry for entry in CATALOG if normalized in entry.aliases)


def main() -> None:
    descriptions = (
        "Temperature probe",
        "Steel bracket",
        "Mounting bracket",
        "Replacement unit",
    )
    for description in descriptions:
        candidates = find_candidates(description)
        decision = "candidate_for_review" if len(candidates) == 1 else "needs_more_detail"
        evidence = ", ".join(f"{entry.code} [{entry.source}]" for entry in candidates)
        print(f"{description} | {decision} | {evidence or 'no evidence available'}")


if __name__ == "__main__":
    main()
