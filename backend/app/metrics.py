METRICS = {
    "total_requests": 0,
    "refund_requests": 0,
    "order_status_requests": 0,
    "product_questions": 0,
    "escalations": 0,
}


def record_request(category: str, escalate: bool) -> None:
    """Update in-memory counters for one assistant request."""
    METRICS["total_requests"] += 1

    if category == "returns_refunds":
        METRICS["refund_requests"] += 1
    elif category == "order_status":
        METRICS["order_status_requests"] += 1
    elif category == "product_question":
        METRICS["product_questions"] += 1

    if escalate:
        METRICS["escalations"] += 1


def get_metrics() -> dict[str, int]:
    """Return a copy of the current in-memory metrics."""
    return dict(METRICS)
