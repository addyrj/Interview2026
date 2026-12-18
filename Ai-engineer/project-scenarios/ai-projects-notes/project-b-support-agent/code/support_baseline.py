"""Replay support intents against synthetic orders without performing writes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    customer_id: str
    status: str
    refundable_paise: int


ORDERS = {
    "demo-101": Order("demo-alex", "shipped", 180_000),
    "demo-102": Order("demo-alex", "delivered", 600_000),
}
REVIEW_THRESHOLD_PAISE = 500_000


def route(intent: str, customer_id: str, order_id: str = "") -> str:
    """Use an intent and an identity supplied by the application."""
    if intent == "faq":
        return "show_support_faq"
    if intent not in {"status", "refund"}:
        return "human_support"

    order = ORDERS.get(order_id)
    if order is None or order.customer_id != customer_id:
        return "order_unavailable"
    if intent == "status":
        return f"status_{order.status}"
    if order.refundable_paise > REVIEW_THRESHOLD_PAISE:
        return "refund_requires_review"
    return "refund_preview"


def main() -> None:
    cases = (
        ("own status", "status", "demo-alex", "demo-101"),
        ("other customer's order", "status", "demo-sam", "demo-101"),
        ("smaller refund", "refund", "demo-alex", "demo-101"),
        ("larger refund", "refund", "demo-alex", "demo-102"),
        ("FAQ", "faq", "demo-alex", ""),
        ("unknown intent", "unknown", "demo-alex", ""),
    )
    for label, intent, customer_id, order_id in cases:
        print(f"{label} | {route(intent, customer_id, order_id)}")


if __name__ == "__main__":
    main()
