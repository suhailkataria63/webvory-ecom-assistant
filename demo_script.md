# Demo Script

## 3-5 Minute Video Walkthrough

### 1. Opening: What This Project Solves

"This project is an AI eCommerce Operations Assistant for Shopify-style stores. It is a prototype that helps with common support and operations questions, such as order status, returns, refunds, shipping, and product availability."

"The problem is that many eCommerce support messages are repetitive, but replies still need to be grounded in real store context. The assistant should not guess. It should classify the message, retrieve relevant information, recommend an action, draft a reply, and escalate risky cases to a human."

### 2. Show the Project Structure

Show the folders:

```text
backend/app
data
docs
README.md
demo_script.md
```

Explain briefly:

"The backend is built with FastAPI. The data folder contains mock Shopify-style products and orders, plus store policies and FAQs. The docs folder contains the report and architecture notes for the assignment."

### 3. Explain the Backend Flow

Open `backend/app/main.py`.

"The API exposes a health endpoint and a `/assist` endpoint. The `/assist` endpoint receives a customer message and returns a structured response."

Open `backend/app/agent.py`.

"The agent coordinates the flow: classification, retrieval, escalation, recommended action, decision explanation, and reply generation. If Gemini is configured, it can generate an AI reply. If not, it uses a safe fallback reply."

Open `backend/app/rag.py`.

"The retrieval layer loads policies and FAQs from markdown files, splits them into sections, scores them against the customer message, and returns only the most relevant snippets. This is a lightweight RAG-style approach. A production version could replace this with embeddings and ChromaDB or Pinecone."

Open `backend/app/metrics.py`.

"This file tracks simple in-memory metrics such as total requests, refund requests, order status requests, product questions, and escalations. These metrics reset when the server restarts, so they are only for prototype visibility."

### 4. Run the Backend

In the terminal:

```bash
cd webvory-ai-ecommerce-assistant/backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

If a virtual environment has not been created yet:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Mention:

"This demo uses Python 3.11-3.13. The dependencies are pinned for a stable prototype environment."

### 5. Test the Health Endpoint

Run:

```bash
curl http://127.0.0.1:8000/health
```

Explain:

"The health endpoint confirms that the API is running. The expected response is `{\"status\":\"ok\"}`."

### 6. Test `/assist`

Run:

```bash
curl -X POST http://127.0.0.1:8000/assist \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "cust_001",
    "order_id": "order_1001",
    "message": "My order is delayed and I want a refund"
  }'
```

Explain the output:

"The response includes the detected category, the recommended action, a draft reply, whether the case should be escalated, an `agent_decision_reason`, and the retrieved context. The reason field explains why the category was selected, what context was retrieved, and why escalation was or was not triggered. For this message, the assistant should retrieve return, refund, and shipping-related snippets rather than returning the entire policy file."

### 7. Check `/metrics`

Run:

```bash
curl http://127.0.0.1:8000/metrics
```

Explain:

"The metrics endpoint shows basic monitoring signals for the prototype: total requests, refund requests, order status requests, product questions, and escalations. This is intentionally in-memory for now. In production, these metrics could be expanded and sent to a monitoring system."

### 8. Explain Optional Gemini

"Gemini is optional in this prototype. If `GEMINI_API_KEY` is set, the assistant tries to generate a more natural AI reply using the retrieved context. If the key is missing or the API call fails, the system still works and uses the fallback reply."

Optional command:

```bash
export GEMINI_API_KEY="your-api-key"
uvicorn app.main:app --reload
```

### 9. Conclude with Production Scaling

"This is a proof of concept, not a production deployment. The next production steps would be real Shopify API integration, authenticated access, better evaluation, durable observability, and semantic retrieval using embeddings with ChromaDB or Pinecone."

"The business value is reducing repetitive support work while keeping human review for sensitive or unclear cases. The goal is not to fully replace support agents, but to give them faster, grounded drafts and recommended next actions."
