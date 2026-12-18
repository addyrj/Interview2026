"""Fictional product candidate matching with explicit evidence and deferral."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    code: str
    material: str
    use: str
    source: str
    version: str


CATALOG = (
    Entry("DEMO-10", "steel", "mounting", "catalog#steel-mount", "fixture-v2"),
    Entry("DEMO-11", "polymer", "mounting", "catalog#polymer-mount", "fixture-v2"),
    Entry("DEMO-12", "steel", "temperature", "catalog#steel-probe", "fixture-v2"),
)


def review_pack(material: str | None, use: str | None,
                version: str) -> tuple[str, tuple[Entry, ...]]:
    """Filter a single reference version and preserve ambiguous candidates."""
    entries = tuple(
        e for e in CATALOG if e.version == version
        and (material is None or e.material == material)
        and (use is None or e.use == use)
    )
    if not material or not use or len(entries) != 1:
        return "needs_review", entries
    return "candidate_for_review", entries


def main() -> None:
    cases = (
        ("steel", "mounting", "fixture-v2", "candidate_for_review", {"DEMO-10"}),
        ("polymer", "mounting", "fixture-v2", "candidate_for_review", {"DEMO-11"}),
        (None, "mounting", "fixture-v2", "needs_review", {"DEMO-10", "DEMO-11"}),
        ("wood", "mounting", "fixture-v2", "needs_review", set()),
        ("steel", "mounting", "fixture-v1", "needs_review", set()),
    )
    for material, use, version, expected_state, expected_codes in cases:
        state, entries = review_pack(material, use, version)
        assert state == expected_state
        assert {e.code for e in entries} == expected_codes
        print(material, use, version, state, [e.code for e in entries])
    print("Five fictional candidate fixtures passed, including ambiguity and version isolation.")


if __name__ == "__main__":
    main()
