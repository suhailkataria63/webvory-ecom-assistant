from fastapi import FastAPI

from app.agent import build_assistant_response
from app.metrics import get_metrics
from app.models import AssistantRequest, AssistantResponse

app = FastAPI(title="AI eCommerce Operations Assistant")


@app.get("/health")
def health_check() -> dict[str, str]:
    """Simple service health check."""
    return {"status": "ok"}


@app.post("/assist", response_model=AssistantResponse)
def assist(request: AssistantRequest) -> AssistantResponse:
    """Run the prototype assistant flow for a customer query."""
    return build_assistant_response(request)


@app.get("/metrics")
def metrics() -> dict[str, int]:
    """Return lightweight in-memory prototype metrics."""
    return get_metrics()
