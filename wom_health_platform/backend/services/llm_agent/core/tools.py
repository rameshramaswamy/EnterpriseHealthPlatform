from langchain_core.tools import tool
import asyncio
from backend.services.llm_agent.core.rag import rag


@tool
async def lookup_clinical_guidelines(query: str) -> str:
    """
    Look up clinical guidelines using Advanced RAG (Expansion + Reranking).
    """
    # Call the new optimized method
    results = await rag.retrieve_context_optimized(query)
    
    if not results:
        return "No specific guidelines found."
    
    # Format nicely for the LLM
    return "\n\n".join([f"[Source {i+1}]: {txt}" for i, txt in enumerate(results)])
@tool
async def get_user_cycle_history(user_id: str) -> str: # <--- Make Async
    """
    Fetches cycle history.
    """
    # Simulate network latency of 500ms
    await asyncio.sleep(0.5) 
    return """
    {
        "current_phase": "Luteal",
        "days_until_period": 2,
        "prediction_confidence": "High"
    }
    """

@tool
async def get_recent_health_metrics(user_id: str) -> str: # <--- Make Async
    """
    Fetches wearables data.
    """
    # Simulate network latency of 500ms
    await asyncio.sleep(0.5)
    return """
    {
        "avg_hrv_7d": 45,
        "yesterday_sleep": 6.5
    }
    """