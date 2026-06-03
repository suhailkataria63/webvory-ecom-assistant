import os


def generate_ai_reply(
    customer_message: str,
    category: str,
    recommended_action: str,
    context_summary: str,
    escalate: bool,
) -> str | None:
    """Generate a customer reply with Gemini when credentials are available.

    Gemini can be replaced by OpenAI, Claude, or another production LLM provider
    behind this function without changing the rest of the assistant flow.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    try:
        import google.generativeai as genai
    except ImportError:
        return None

    prompt = f"""
You are an eCommerce customer support assistant.

Use only the provided context. Do not invent order, product, shipping, refund,
or policy details. Do not promise a refund unless the policy and order context
clearly support it.

Write a polite, concise, and professional customer support reply.
If escalate is true, say the issue is being forwarded to a human support team.

Customer message:
{customer_message}

Category:
{category}

Recommended action:
{recommended_action}

Escalate:
{escalate}

Context:
{context_summary}
""".strip()

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
        response = model.generate_content(prompt)
    except Exception:
        return None

    reply = getattr(response, "text", None)
    if not reply:
        return None

    return reply.strip() or None
