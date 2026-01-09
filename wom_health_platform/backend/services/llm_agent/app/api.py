import asyncio
import logging
import orjson
import tiktoken
from typing import AsyncGenerator

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

# --- Project Imports ---
from backend.services.llm_agent.app.schemas import ChatRequest
from backend.services.llm_agent.core.orchestrator import health_agent
from backend.services.llm_agent.core.guardrails import guardrails
from backend.services.llm_agent.core.cache import semantic_cache
from backend.services.llm_agent.core.privacy import sanitizer
from backend.services.llm_agent.core.evaluator import evaluate_faithfulness

# --- Logging Setup ---
logger = logging.getLogger("llm_api")
usage_logger = logging.getLogger("token_usage")
usage_logger.setLevel(logging.INFO)
# Ensure a handler exists for usage logger (e.g., stdout or file)
if not usage_logger.handlers:
    usage_handler = logging.StreamHandler()
    usage_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(message)s'))
    usage_logger.addHandler(usage_handler)

router = APIRouter()

# --- Helpers ---

def count_tokens(text: str, model: str = "gpt-4") -> int:
    """
    Estimates token count for cost tracking.
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        # Fallback for unknown models or encoding errors
        return len(text) // 4

async def run_background_tasks(
    user_input: str, 
    full_response: str, 
    context: str, 
    user_id: str
):
    """
    Fire-and-forget tasks to run AFTER the response is sent to the user.
    1. Update Semantic Cache.
    2. Run Faithfulness/Hallucination Eval.
    3. Log Token Usage.
    """
    # 1. Store in Cache
    try:
        semantic_cache.store(user_input, full_response)
    except Exception as e:
        logger.error(f"Cache Store Failed: {e}")

    # 2. Run Eval (LLM-as-a-Judge)
    if context: # Only eval if we actually retrieved data
        try:
            await evaluate_faithfulness(user_input, context, full_response)
        except Exception as e:
            logger.error(f"Eval Failed: {e}")

    # 3. FinOps Logging
    try:
        input_tokens = count_tokens(user_input)
        output_tokens = count_tokens(full_response)
        
        usage_log = {
            "user_id": user_id,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "model": "gpt-4-turbo", # Or dynamic based on config
            "timestamp": "now" # In real app use isoformat
        }
        usage_logger.info(orjson.dumps(usage_log).decode())
    except Exception as e:
        logger.error(f"Usage Logging Failed: {e}")

# --- Core Generator ---

async def generate_chat_stream(
    user_input: str, 
    user_id: str, 
    background_tasks: BackgroundTasks
) -> AsyncGenerator[str, None]:
    """
    The main logic pipeline:
    Sanitize -> Cache Check -> Guardrails -> Agent -> Stream -> Background Ops
    """
    
    # 1. PRIVACY: PII Scrubbing (Egress Filter)
    # We scrub BEFORE sending to any LLM or Cache
    clean_input, was_scrubbed = sanitizer.scrub(user_input)
    if was_scrubbed:
        logger.info(f"🔒 Scrubbed PII from user {user_id} query.")

    # 2. PERFORMANCE: Semantic Cache Lookup
    cached_response = semantic_cache.lookup(clean_input)
    if cached_response:
        # Cache Hit: Stream the cached response instantly
        yield f"data: {orjson.dumps({'type': 'token', 'content': cached_response}).decode('utf-8')}\n\n"
        yield f"data: {orjson.dumps({'type': 'status', 'content': 'Served from Cache'}).decode('utf-8')}\n\n"
        yield "data: [DONE]\n\n"
        return

    # 3. SAFETY: Guardrails Check
    # Check if the scrubbed input is safe (e.g., no bomb making instructions)
    refusal = await guardrails.validate_input(clean_input)
    if refusal:
        yield f"data: {orjson.dumps({'type': 'token', 'content': refusal}).decode('utf-8')}\n\n"
        yield "data: [DONE]\n\n"
        return

    # 4. INTELLIGENCE: Run LangGraph Agent
    inputs = {"messages": [HumanMessage(content=clean_input)]}
    
    full_response_buffer = ""
    retrieved_context_buffer = ""

    try:
        # Stream events from the graph
        async for event in health_agent.astream_events(inputs, version="v1"):
            kind = event["event"]
            
            # A. Stream Tokens (The actual text)
            if kind == "on_chat_model_stream":
                content = event["data"]["chunk"].content
                if content:
                    full_response_buffer += content
                    # SSE Format
                    yield f"data: {orjson.dumps({'type': 'token', 'content': content}).decode('utf-8')}\n\n"
            
            # B. Stream Status Updates (UX)
            elif kind == "on_tool_start":
                tool_name = event["name"]
                yield f"data: {orjson.dumps({'type': 'status', 'content': f'Consulting {tool_name}...'}).decode('utf-8')}\n\n"
            
            # C. Capture Tool Output (For Hallucination Eval)
            elif kind == "on_tool_end":
                # Only capture knowledge-based tools for context checking
                if event["name"] == "lookup_clinical_guidelines":
                    output = str(event["data"].get("output", ""))
                    retrieved_context_buffer += output + "\n"

    except Exception as e:
        logger.error(f"Agent Execution Failed: {e}")
        error_msg = "I encountered an internal error while processing your request."
        yield f"data: {orjson.dumps({'type': 'error', 'content': error_msg}).decode('utf-8')}\n\n"
        return

    # 5. FINALIZE
    yield "data: [DONE]\n\n"

    # 6. POST-PROCESSING (Background Tasks)
    # We schedule these to run AFTER the response closes, so UI latency is unaffected
    background_tasks.add_task(
        run_background_tasks,
        user_input=clean_input,
        full_response=full_response_buffer,
        context=retrieved_context_buffer,
        user_id=user_id
    )

# --- Endpoint ---

@router.post("/chat/stream")
async def chat_stream(request: ChatRequest, background_tasks: BackgroundTasks):
    """
    SSE Endpoint for Real-Time GenAI Chat.
    """
    return StreamingResponse(
        generate_chat_stream(request.message, request.user_id, background_tasks),
        media_type="text/event-stream"
    )