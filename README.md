# AI eCommerce Operations Assistant

A FastAPI prototype for an AI-powered Shopify/eCommerce operations assistant.

This project is a proof of concept for automating common customer support and operations tasks in an online store. It classifies customer messages, retrieves relevant store context, recommends an action, drafts a support reply, and decides whether the case should be escalated to a human.

## Problem Statement

Small eCommerce teams often spend time answering repeated questions about orders, returns, refunds, shipping, stock, and store policies. The challenge is not only generating a reply, but grounding that reply in the correct product, order, and policy information.

This prototype demonstrates how an AI assistant could support that workflow while keeping risky cases, unclear requests, and sensitive issues routed to a human.

## Features

- FastAPI backend with `/health`, `/assist`, and `/metrics` endpoints
- Rule-based customer intent classification
- Mock Shopify-style product and order data
- File-based RAG-style retrieval from `policies.md` and `faqs.md`
- Relevant snippet retrieval using keyword scoring and intent boosts
- Recommended action generation
- Lightweight agent-style decision explanation with `agent_decision_reason`
- Customer reply drafting
- Optional Gemini AI reply generation using `GEMINI_API_KEY`
- Safe fallback reply generation when no API key is configured
- Escalation logic for sensitive or unclear cases
- In-memory metrics for requests, categories, and escalations

## Architecture Overview

```text
Customer message
      |
      v
FastAPI /assist endpoint
      |
      v
Intent classifier
      |
      v
Retrieval layer
  - mock products
  - mock orders
  - relevant policy/FAQ snippets
      |
      v
Agent coordinator
  - recommended action
  - escalation decision
  - decision explanation
  - Gemini reply or fallback reply
      |
      v
Structured JSON response
```

## Setup

Use Python 3.11-3.13 for this prototype. The pinned `pydantic` version used by FastAPI may not install cleanly on newer pre-release or bleeding-edge Python versions.

```bash
cd webvory-ai-ecommerce-assistant/backend
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

By default, the API runs at:

```text
http://127.0.0.1:8000
```

## Health Check

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Assist Example

```bash
curl -X POST http://127.0.0.1:8000/assist \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "cust_001",
    "order_id": "order_1001",
    "message": "My order is delayed and I want a refund"
  }'
```

## Sample Output

```json
{
  "category": "returns_refunds",
  "recommended_action": "Check return eligibility and provide return instructions.",
  "draft_reply": "Thanks for your message. Your item may be eligible for return if it is unused and within the return window.",
  "escalate": false,
  "agent_decision_reason": "Category 'returns_refunds' was selected because refund or return keywords matched the message. Retrieved 2 product record(s), 1 matching order record(s), 3 policy/FAQ snippet(s). Escalation was not triggered because the request matched a supported low-risk workflow.",
  "context": {
    "products": [
      {
        "id": "prod_001",
        "title": "Everyday Cotton T-Shirt",
        "price": 24.99,
        "in_stock": true
      },
      {
        "id": "prod_002",
        "title": "Lightweight Travel Hoodie",
        "price": 59.99,
        "in_stock": true
      }
    ],
    "orders": [
      {
        "id": "order_1001",
        "customer_id": "cust_001",
        "status": "fulfilled",
        "tracking_number": "TRACK123"
      }
    ],
    "policy_notes": [
      "## Returns\n\nCustomers can request a return within 30 days of delivery if the item is unused and in original condition.",
      "## Refunds\n\nRefunds are issued after returned items are received and inspected.",
      "## Shipping\n\nTracking information is shared after an order has been fulfilled."
    ]
  }
}
```

Actual output may vary slightly depending on the message and whether Gemini is enabled.

## Metrics Example

```bash
curl http://127.0.0.1:8000/metrics
```

Sample response:

```json
{
  "total_requests": 1,
  "refund_requests": 1,
  "order_status_requests": 0,
  "product_questions": 0,
  "escalations": 0
}
```

Metrics are kept in memory for the prototype and reset when the server restarts. A production version would store operational metrics in a durable monitoring system.

## Optional Gemini Setup

The app works without an LLM API key. If `GEMINI_API_KEY` is missing, the assistant uses the built-in fallback reply generator.

To enable Gemini:

```bash
export GEMINI_API_KEY="your-api-key"
uvicorn app.main:app --reload
```

The Gemini integration is intentionally isolated in `backend/app/llm.py`, so it can later be replaced with OpenAI, Claude, or another provider without changing the API contract.

## Future Improvements

- Connect to the real Shopify Admin API for products, orders, customers, and refunds
- Replace keyword retrieval with embeddings and a vector database such as ChromaDB or Pinecone
- Add authentication and request logging
- Add test cases for classification, retrieval quality, and escalation behavior
- Expand monitoring for latency, cost, failed LLM calls, category accuracy, and escalation rates
- Add a small frontend dashboard for support agents
- Add human review workflow before sending replies to customers
