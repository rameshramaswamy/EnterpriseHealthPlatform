from typing import Annotated, List, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from backend.services.llm_agent.app.schemas import AgentResponse

from backend.services.llm_agent.core.llm import get_chat_model
from backend.services.llm_agent.core.tools import (
    lookup_clinical_guidelines, 
    get_user_cycle_history, 
    get_recent_health_metrics
)


def summarize_node(state: AgentState):
    """
    Background node: Checks if history is too long. 
    If > 6 messages, summarizes the oldest ones into a System Message.
    """
    messages = state["messages"]
    
    if len(messages) > 6:
        last_summary = ""
        # Find existing summary if we have one
        if isinstance(messages[0], SystemMessage) and "Summary of conversation:" in messages[0].content:
            last_summary = messages[0].content
            # We will replace this summary
        
        # Summarize the oldest 2-3 exchanges
        model = get_chat_model()
        summary_prompt = f"""Distill the following conversation into a concise summary. 
        Include key health facts mentioned (e.g., cycle days, symptoms).
        Existing Summary: {last_summary}
        New Lines: {messages[1:3]}""" # Skip 0 (Old Summary)
        
        response = model.invoke(summary_prompt)
        new_summary = f"Summary of conversation: {response.content}"
        
        # Return operations:
        # 1. Update the Summary (Index 0)
        # 2. Delete the summarized messages to free context
        delete_ids = [m.id for m in messages[1:3] if m.id] # Assuming messages have IDs
        
        # For prototype simplicity without IDs, we just replace the list logic
        # In LangGraph, we typically return the Modified State
        # This is complex to implement perfectly without a persistence layer (Postgres),
        # so for this file we will implement a "Sliding Window" prune.
        
        return {"messages": [SystemMessage(content=new_summary)] + messages[3:]}
    
    return {} # No change


# 1. Define State
class AgentState(TypedDict):
    messages: List[BaseMessage]

# 2. Setup Tools & Model
tools = [lookup_clinical_guidelines, get_user_cycle_history, get_recent_health_metrics]
llm = get_chat_model()
llm_with_tools = llm.bind_tools(tools)
llm_structured = llm.with_structured_output(AgentResponse)

# 3. Define Nodes
def agent_node(state: AgentState):
    messages = state["messages"]
    
    # Optimization: Sliding Window Context
    # Only keep System Prompt + Last 10 messages
    if len(messages) > 10:
        # Keep msg 0 (System) and last 10
        messages = [messages[0]] + messages[-10:]
    # System Prompt Injection
    if not isinstance(messages[0], SystemMessage):
        sys_msg = SystemMessage(content="""
        You are an empathetic women's health assistant. 

        CRITICAL INSTRUCTIONS:
        1. When using the 'lookup_clinical_guidelines' tool, you MUST cite the source number provided in the tool output (e.g., "According to ACOG guidelines [Source 1]...").
        2. Do not invent guidelines.
        3. If the tool returns "No guidelines found", state that clearly.
        4. Keep answers short (under 3 sentences) unless asked for detail.
        """)
        messages = [sys_msg] + messages
        
    response = llm_with_tools.invoke(messages)
    return {"messages": [AIMessage(content=response.json())]}

# 4. Build Graph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))

# Define Edges
workflow.set_entry_point("agent")

# Conditional Edge: If LLM wants to call tool -> 'tools', else -> END
workflow.add_conditional_edges(
    "agent",
    tools_condition,
)

# Loop back: After tool execution, go back to agent to synthesize answer
workflow.add_edge("tools", "agent")

# Compile
health_agent = workflow.compile()