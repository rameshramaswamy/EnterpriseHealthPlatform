import asyncio
from backend.services.llm_agent.core.rag import rag

async def test_expansion():
    print("--- Testing Advanced RAG ---")
    
    query = "Why does my tummy hurt?" # Vague query
    print(f"Original: {query}")
    
    # 1. Test Query Generation
    print("\n1️⃣ Generating Variations...")
    queries = await rag.generate_queries(query)
    for q in queries:
        print(f"   - {q}")
        
    # 2. Test Full Retrieval
    print("\n2️⃣ Running Full Reranking Pipeline...")
    # Mocking retrieval results for the test if DB is empty
    # In real run, this hits Chroma + FlashRank
    try:
        results = await rag.retrieve_context_optimized(query)
        print(f"✅ Final Selected Chunks: {len(results)}")
        if len(results) > 0:
            print(f"   Top Result: {results[0][:50]}...")
    except Exception as e:
        print(f"Error (Check if ChromaDB has data): {e}")

if __name__ == "__main__":
    asyncio.run(test_expansion())