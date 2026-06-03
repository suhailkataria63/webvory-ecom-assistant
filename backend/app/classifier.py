def classify_query(message: str) -> str:
    """Classify a customer message with a small rule-based placeholder."""
    text = message.lower()

    if any(word in text for word in ["refund", "return", "exchange"]):
        return "returns_refunds"
    if any(word in text for word in ["where", "tracking", "delivered", "shipping"]):
        return "order_status"
    if any(word in text for word in ["size", "color", "available", "stock"]):
        return "product_question"

    return "general_support"
