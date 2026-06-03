from app.classifier import classify_query
from app.llm import generate_ai_reply
from app.metrics import record_request
from app.models import AssistantRequest, AssistantResponse
from app.rag import retrieve_context


def build_assistant_response(request: AssistantRequest) -> AssistantResponse:
    """Coordinate classification, retrieval, action selection, and reply drafting."""
    category = classify_query(request.message)
    context = retrieve_context(request.message, request.order_id)
    escalate = should_escalate(request.message, category)
    recommended_action = recommend_action(category, escalate)
    agent_decision_reason = explain_agent_decision(category, context, escalate)
    ai_reply = generate_ai_reply(
        customer_message=request.message,
        category=category,
        recommended_action=recommended_action,
        context_summary=summarize_context(context),
        escalate=escalate,
    )

    response = AssistantResponse(
        category=category,
        recommended_action=recommended_action,
        draft_reply=ai_reply or draft_customer_reply(category, escalate),
        escalate=escalate,
        agent_decision_reason=agent_decision_reason,
        context=context,
    )
    record_request(category, escalate)
    return response


def explain_agent_decision(category: str, context, escalate: bool) -> str:
    """Explain category choice, retrieved context, and escalation decision."""
    category_reasons = {
        "returns_refunds": "refund or return keywords matched the message",
        "order_status": "order, shipping, tracking, or delivery keywords matched the message",
        "product_question": "product, stock, size, color, or availability keywords matched the message",
        "general_support": "the message did not clearly match a supported intent",
    }

    retrieved_parts = []
    if context.products:
        retrieved_parts.append(f"{len(context.products)} product record(s)")
    if context.orders:
        retrieved_parts.append(f"{len(context.orders)} matching order record(s)")
    if context.policy_notes:
        retrieved_parts.append(f"{len(context.policy_notes)} policy/FAQ snippet(s)")

    retrieved_summary = ", ".join(retrieved_parts) if retrieved_parts else "no supporting context"
    escalation_summary = (
        "Escalation was triggered because the case is sensitive or unclear."
        if escalate
        else "Escalation was not triggered because the request matched a supported low-risk workflow."
    )

    return (
        f"Category '{category}' was selected because "
        f"{category_reasons.get(category, 'it best matched the message')}. "
        f"Retrieved {retrieved_summary}. {escalation_summary}"
    )


def summarize_context(context) -> str:
    """Convert retrieved context into plain text for the LLM prompt."""
    sections = []

    if context.products:
        product_lines = [
            f"- {product.get('title', 'Unknown product')} "
            f"(id: {product.get('id', 'unknown')}, in_stock: {product.get('in_stock', 'unknown')})"
            for product in context.products
        ]
        sections.append("Products:\n" + "\n".join(product_lines))

    if context.orders:
        order_lines = [
            f"- Order {order.get('id', 'unknown')}: status={order.get('status', 'unknown')}, "
            f"tracking={order.get('tracking_number') or 'not available'}"
            for order in context.orders
        ]
        sections.append("Orders:\n" + "\n".join(order_lines))

    if context.policy_notes:
        sections.append("Policies and FAQs:\n" + "\n\n".join(context.policy_notes))

    return "\n\n".join(sections) if sections else "No retrieved context available."


def should_escalate(message: str, category: str) -> bool:
    """Escalate sensitive or unclear requests to a human operator."""
    text = message.lower()
    sensitive_terms = ["chargeback", "legal", "fraud", "angry", "complaint"]
    return category == "general_support" or any(term in text for term in sensitive_terms)


def recommend_action(category: str, escalate: bool) -> str:
    if escalate:
        return "Escalate to a human support agent with retrieved context."

    actions = {
        "returns_refunds": "Check return eligibility and provide return instructions.",
        "order_status": "Look up tracking details and share the latest shipping status.",
        "product_question": "Answer using product catalog details and suggest alternatives if needed.",
    }
    return actions.get(category, "Ask a clarifying question.")


def draft_customer_reply(category: str, escalate: bool) -> str:
    if escalate:
        return "Thanks for reaching out. I am forwarding this to our support team so they can review it carefully."

    replies = {
        "returns_refunds": "Thanks for your message. Your item may be eligible for return if it is unused and within the return window.",
        "order_status": "Thanks for checking in. I can help review the latest order and tracking information for you.",
        "product_question": "Thanks for your interest. I can help confirm product details such as availability, size, and color.",
    }
    return replies.get(category, "Thanks for your message. Could you share a little more detail so I can help?")
