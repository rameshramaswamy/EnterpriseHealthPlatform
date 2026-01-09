import asyncio
from langchain_core.messages import HumanMessage
from backend.services.llm_agent.core.orchestrator import health_agent

# Run this to test the logic without spinning up the server
async def run_cli_test():
    print("--- Testing LangGraph Agent Flow ---")
    
    user_query = "My period is due in 2 days and I'm sleeping poorly. Is this normal?"
    print(f"👤 User: {user_query}")
    
    inputs = {"messages": [HumanMessage(content=user_query)]}
    
    print("\n🤖 Agent Thinking...")
    async for event in health_agent.astream(inputs):
        for node_name, values in event.items():
            print(f"   📍 Node Reached: {node_name}")
            
            # If it's the agent node, check if it decided to call tools
            if node_name == "agent":
                last_msg = values["messages"][-1]
                if last_msg.tool_calls:
                    print(f"      🛠️  Decided to call: {[t['name'] for t in last_msg.tool_calls]}")
                else:
                    print(f"      💬 Final Answer: {last_msg.content[:100]}...")
            
            # If it's the tool node, show output
            if node_name == "tools":
                last_msg = values["messages"][-1]
                print(f"      ✅ Tool Output Received (Length: {len(last_msg.content)})")

if __name__ == "__main__":
    asyncio.run(run_cli_test())