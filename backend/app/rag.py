import string
from pathlib import Path

from app.models import RetrievedContext
from app.shopify_mock import get_mock_orders, get_mock_products

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
STOP_WORDS = {"the", "is", "and", "a", "an", "to", "for", "of", "in", "my", "i"}
WORD_NORMALIZATION = {
    "refund": "refund",
    "refunds": "refund",
    "refunded": "refund",
    "return": "return",
    "returns": "return",
    "returned": "return",
    "ship": "shipping",
    "shipping": "shipping",
    "shipped": "shipping",
    "delay": "delay",
    "delayed": "delay",
    "late": "delay",
    "fulfill": "fulfillment",
    "fulfilled": "fulfillment",
    "fulfillment": "fulfillment",
    "stock": "stock",
    "available": "stock",
    "availability": "stock",
}
INTENT_BOOSTS = [
    ({"refund"}, {"refund", "return"}, 5),
    ({"return"}, {"return"}, 5),
    ({"shipping", "delay", "order", "tracking"}, {"shipping", "tracking", "fulfillment", "delivery"}, 3),
    ({"stock", "product", "size", "color"}, {"stock", "product", "available", "size", "color"}, 3),
]


def _load_markdown_file(file_path: Path) -> list[str]:
    """Load markdown content as a single context item.

    Missing files return an empty list so retrieval can fail safely.
    """
    if not file_path.exists():
        return []

    try:
        content = file_path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return []

    return [content] if content else []


def load_policies() -> list[str]:
    """Load store policy content from the data folder."""
    return _load_markdown_file(DATA_DIR / "policies.md")


def load_faqs() -> list[str]:
    """Load FAQ content from the data folder."""
    return _load_markdown_file(DATA_DIR / "faqs.md")


def split_markdown_sections(text: str) -> list[str]:
    """Split markdown into useful sections starting at level-two headings."""
    sections = []
    current_lines = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current_lines:
                sections.append("\n".join(current_lines).strip())
            current_lines = [line]
        elif current_lines:
            current_lines.append(line)

    if current_lines:
        sections.append("\n".join(current_lines).strip())

    return [section for section in sections if section]


def _normalize_word(word: str) -> str:
    return WORD_NORMALIZATION.get(word, word)


def _keywords(text: str) -> set[str]:
    translator = str.maketrans("", "", string.punctuation)
    words = text.lower().translate(translator).split()
    return {
        _normalize_word(word)
        for word in words
        if word and word not in STOP_WORDS
    }


def score_section(query: str, section: str) -> int:
    """Score a section by simple keyword overlap with the customer query."""
    query_words = _keywords(query)
    section_words = _keywords(section)
    score = len(query_words & section_words)

    for query_terms, section_terms, boost in INTENT_BOOSTS:
        if query_words & query_terms and section_words & section_terms:
            score += boost

    return score


def retrieve_relevant_notes(message: str, max_notes: int = 3) -> list[str]:
    """Retrieve the most relevant policy and FAQ snippets for a message."""
    markdown_documents = load_policies() + load_faqs()
    sections = []

    for document in markdown_documents:
        sections.extend(split_markdown_sections(document))

    if not sections:
        return []

    # Lightweight prototype retrieval: keyword scoring over markdown sections.
    # In production, replace this with embeddings and vector search using
    # ChromaDB, Pinecone, or another vector database.
    scored_sections = [
        (score_section(message, section), index, section)
        for index, section in enumerate(sections)
    ]
    matches = [
        section
        for score, _, section in sorted(scored_sections, key=lambda item: (-item[0], item[1]))
        if score > 0
    ]

    if matches:
        return matches[:max_notes]

    return sections[:2]


def retrieve_context(message: str, order_id: str | None = None) -> RetrievedContext:
    """Return simple mock context for the assistant.

    This will later be expanded with vector search and Shopify API lookups.
    """
    orders = get_mock_orders()
    products = get_mock_products()

    matched_orders = [order for order in orders if order_id and order["id"] == order_id]

    policy_notes = retrieve_relevant_notes(message)

    return RetrievedContext(
        products=products[:2],
        orders=matched_orders,
        policy_notes=policy_notes,
    )
