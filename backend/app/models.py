from pydantic import BaseModel


class AssistantRequest(BaseModel):
    customer_id: str | None = None
    order_id: str | None = None
    message: str


class RetrievedContext(BaseModel):
    products: list[dict] = []
    orders: list[dict] = []
    policy_notes: list[str] = []


class AssistantResponse(BaseModel):
    category: str
    recommended_action: str
    draft_reply: str
    escalate: bool
    agent_decision_reason: str
    context: RetrievedContext
