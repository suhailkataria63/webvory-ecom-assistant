# Architecture

## Overview

The AI eCommerce Operations Assistant is organized as a small FastAPI backend with clear module boundaries. Each module owns one part of the assistant workflow: routing, data models, classification, retrieval, agent coordination, optional LLM generation, and mock Shopify data.

This keeps the prototype easy to understand and makes it clear where production systems such as Shopify APIs, vector databases, and monitoring would be added later.

## Prototype Architecture Diagram

```text
Client or curl
    |
    v
FastAPI app
    |
    v
POST /assist
    |
    +--> classifier.py
    |       Classifies customer intent
    |
    +--> rag.py
    |       Retrieves relevant product, order, policy, and FAQ snippets
    |
    +--> agent.py
    |       Chooses recommended action
    |       Decides escalation
    |       Builds final response
    |
    +--> llm.py
    |       Optionally asks Gemini for a reply
    |       Falls back safely if no API key exists
    |
    v
Structured JSON response
```

## Request Flow

1. A client sends a customer message to `POST /assist`.
2. `main.py` validates the request using Pydantic models.
3. `classifier.py` assigns a category such as `returns_refunds`, `order_status`, or `product_question`.
4. `rag.py` retrieves mock products, matching mock orders, and relevant snippets from `policies.md` and `faqs.md`.
5. `agent.py` decides whether to escalate the case.
6. `agent.py` creates a recommended action.
7. `agent.py` summarizes the retrieved context.
8. `llm.py` tries to generate a Gemini reply if `GEMINI_API_KEY` is available.
9. If Gemini is unavailable, the rule-based fallback reply is used.
10. The API returns category, recommended action, draft reply, escalation decision, and retrieved context.

## Component Responsibilities

| Component | Responsibility |
| --- | --- |
| `main.py` | Defines FastAPI app and API endpoints |
| `models.py` | Defines request and response schemas |
| `classifier.py` | Performs simple rule-based intent classification |
| `rag.py` | Loads policy/FAQ files, splits markdown sections, scores snippets, and retrieves relevant notes |
| `agent.py` | Coordinates classification, retrieval, action recommendation, reply drafting, and escalation |
| `llm.py` | Optional Gemini integration with safe fallback behavior |
| `shopify_mock.py` | Provides mock Shopify-style product and order data |
| `data/` | Stores mock products, mock orders, policies, and FAQs |

## Retrieval Design

The current retrieval layer is intentionally lightweight. It:

- loads `policies.md` and `faqs.md`
- splits markdown by `##` headings
- normalizes keywords
- scores sections by keyword overlap
- applies simple intent boosts for refund, return, shipping, order, tracking, stock, and product queries
- returns only the most relevant snippets

This is not semantic search yet. In production, this layer should be replaced or extended with embeddings and a vector database.

## Production Version Diagram

```text
Shopify Store
  |        |
  |        +--> Shopify Admin API
  |        +--> Shopify Webhooks
  |
  v
Backend API
  |
  +--> Auth, rate limits, audit logs
  |
  +--> Data sync service
  |       Products, orders, customers, policies
  |
  +--> Vector database
  |       ChromaDB or Pinecone
  |       Semantic retrieval over policies, FAQs, products, and past tickets
  |
  +--> LLM provider
  |       Gemini, OpenAI, or Claude
  |       Provider fallback and cost controls
  |
  +--> Human review queue
  |       Escalations and approval before sending
  |
  +--> Monitoring
          Latency, cost, errors, escalations, quality metrics
```

## Production Considerations

- Real Shopify integration should use secure API credentials and webhook verification.
- Customer data should be treated as sensitive and logged carefully.
- AI-generated replies should be reviewed before sending, at least for early production rollout.
- Retrieval quality should be tested with real support examples.
- Prompt and output monitoring should track hallucinations, unsupported refund promises, and escalation accuracy.
- Model provider fallback should be considered to reduce outage risk.
