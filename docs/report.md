# AI eCommerce Operations Assistant Report

## Assignment Objective

The objective of this assignment is to design and prototype an AI-powered automation assistant for a practical business workflow. The selected use case is Shopify/eCommerce automation, focused on customer support and store operations.

The prototype demonstrates how an assistant can classify customer queries, retrieve relevant product/order/policy context, recommend an action, draft a support reply, explain its decision in a short `agent_decision_reason`, track lightweight metrics, and decide whether to escalate the case to a human.

This is a proof of concept, not a production deployment. Real Shopify API integration, authentication, monitoring, and compliance controls are future work.

## Selected Use Case: Shopify/eCommerce Automation

The use case was selected because eCommerce support teams repeatedly handle questions about:

- order status and tracking
- returns and refunds
- product availability
- shipping timelines
- store policies
- unclear or sensitive complaints

An AI assistant can reduce repetitive manual work while improving consistency. The important design principle is grounding: replies should be based on store data and policy context, not general guesses.

## Research Comparison

| Tool | Capabilities | Pricing Approach | Scalability | Ease of Integration | Limitations | Best Use Cases |
| --- | --- | --- | --- | --- | --- | --- |
| OpenAI | Strong general reasoning, tool calling, structured outputs, broad model ecosystem | API usage is generally token-based by input/output model usage | High, suitable for production APIs with rate limits and usage controls | Easy API integration with strong docs and SDK support | Cost can grow with high traffic; requires prompt and safety design | Customer support agents, classification, summarization, structured automation |
| Claude | Strong writing quality, long-context reasoning, careful instruction following | API usage is generally token-based; some platform/tool features may add costs | High for text-heavy workflows and long context tasks | Easy API integration through Anthropic SDK/API | Model choice and cost must be managed carefully | Support replies, policy reasoning, document-heavy workflows |
| Gemini | Multimodal LLM family with Google ecosystem support; suitable for optional reply generation in this POC | API usage is generally token/model based, with provider-specific tiers | High, especially when already using Google Cloud | Simple for this prototype via `google-generativeai` | API behavior, model names, and pricing can change; needs fallback handling | AI reply drafting, summarization, Google Cloud-aligned projects |
| LangChain | Framework for chains, agents, tools, retrieval, and orchestration | Open-source library is free; LangSmith/LangGraph hosted features use paid plans | Good for complex LLM applications with multiple tools and observability | Useful but can add abstraction overhead for small prototypes | Can be more complex than needed for a simple POC | Complex agent workflows, tracing, evaluation, multi-step orchestration |
| n8n | Workflow automation platform with many integrations, webhooks, and low-code flows | Hosted plans are subscription/execution based; self-hosting is possible | Scales well for workflow automation, especially event-based processes | Very easy for connecting SaaS tools and webhooks | Less suitable for custom retrieval/scoring logic than application code | Operational automations, notifications, CRM/helpdesk workflows |
| ChromaDB | Open-source vector database for embeddings and semantic search | Local/open-source use can be free; hosted Chroma Cloud is usage-based | Good for small to mid-scale RAG systems; production hosting needs planning | Easy Python integration | Requires embedding model, chunking strategy, and evaluation | Prototype RAG, local semantic search, document retrieval |
| Pinecone | Managed vector database with serverless and enterprise options | Usage/tier based, commonly tied to storage and read/write activity | Strong managed scalability and availability | Easy API integration, less infrastructure work | Vendor cost and data governance should be evaluated | Production vector search, high-scale RAG, managed retrieval infrastructure |

## Recommended Architecture

For the prototype:

```text
FastAPI backend
  -> rule-based classifier
  -> mock Shopify data
  -> keyword RAG over policy/FAQ files
  -> optional Gemini reply generation
  -> fallback reply generator
  -> lightweight decision explanation and in-memory metrics
  -> JSON response
```

For production:

```text
Shopify webhooks/API
  -> backend service
  -> customer/order/product store
  -> vector database for policies, FAQs, products, and past tickets
  -> LLM provider with fallback
  -> human review queue
  -> monitoring, logging, and cost controls
```

## Why These Tools Were Selected

- FastAPI: lightweight, readable, and fast to prototype with Python.
- Rule-based classifier: simple, explainable, and enough for an initial POC.
- File-based RAG: demonstrates grounding without adding database complexity too early.
- Keyword scoring with boosts: easy to inspect and tune during early development.
- Gemini: useful optional LLM layer while keeping the app functional without credentials.
- Mock Shopify data: keeps the prototype self-contained while showing where real API integration would fit.
- In-memory metrics: provide basic visibility into request volume, request types, and escalations without adding a database.
- `agent_decision_reason`: gives a simple explainability layer so a reviewer or support agent can see why the workflow made its decision.

LangChain, ChromaDB, Pinecone, and n8n are relevant for later stages, but they are not required for the first working prototype.

## Estimated Infrastructure Cost

Prototype:

- Local development: approximately $0 infrastructure cost.
- Optional Gemini usage: variable API cost depending on model and token usage.
- No database or hosted vector store required.
- If deployed to a small cloud VM or serverless platform, a low-traffic demo could often fit in a low monthly budget, roughly in the range of $5-$30/month before LLM usage.

Production:

- Backend hosting: depends on traffic and deployment platform.
- LLM usage: variable token-based cost; should be tracked per request.
- Vector database: free/local options may work early, while managed services add usage-based costs.
- Monitoring/logging: may add platform costs at higher volume, but is important for observability around latency, cost, failures, and escalation behavior.
- Human review tooling: may require helpdesk integration or internal dashboard development.

A realistic production estimate depends on ticket volume, average prompt size, model choice, retrieval architecture, retention requirements, and support workflow.

## Risks and Limitations

- The current classifier is rule-based and may misclassify ambiguous messages.
- Retrieval is keyword-based, so it can miss semantic matches.
- Gemini reply generation is optional and not guaranteed if the API key is missing or the provider call fails.
- The prototype uses mock Shopify data, not live store data.
- The app does not send real customer messages or modify real orders.
- Metrics are in-memory only and reset when the server restarts.
- No authentication, rate limiting, audit logging, or PII redaction has been added yet.
- Human approval should be required before sending AI-drafted replies in production.

## Scaling in Production

To scale this into a production-grade system:

- integrate Shopify Admin API and webhooks
- store normalized product, order, customer, and policy data
- use embeddings plus ChromaDB/Pinecone for semantic retrieval
- add model fallback across Gemini/OpenAI/Claude
- add human-in-the-loop review for risky cases
- log classifications, retrieved context, model outputs, and final actions
- expand observability for latency, cost, failed LLM calls, category distribution, escalation rate, and customer satisfaction
- add evaluation datasets for common customer support scenarios

## Business Impact

The expected business value is operational leverage, not full replacement of support staff. A system like this can:

- reduce repetitive support workload
- speed up first-response time
- improve consistency of policy-based replies
- help new support agents understand recommended actions
- make agent decisions easier to inspect through a short explanation field
- identify cases that need human attention earlier
- create a foundation for future Shopify automation

The strongest production version would combine AI drafting with human review, clear escalation rules, and direct integration into the store's support workflow.
