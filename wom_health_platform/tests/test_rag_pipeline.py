import os
import shutil

# Mocking OpenAI for those running this without a paid API Key
# If you have a key, put it in .env and remove the mocking lines below.
from langchain_community.embeddings import FakeEmbeddings
from backend.services.llm_agent.core import vector_store as vs_module

# --- 1. MOCK SETUP (Remove if using Real Key) ---
print("⚠️ Using FAKE Embeddings for Testbed cost-saving...")
mock_embeddings = FakeEmbeddings(size=1536)
# Monkey-patch the singleton instance's embedding function
vs_module.vector_store.db._embedding_function = mock_embeddings
vs_module.vector_store.embedding_fn = mock_embeddings
# -----------------------------------------------

from backend.services.llm_agent.scripts.ingest_guidelines import ingest_docs
from backend.services.llm_agent.core.rag import RAGRetriever

def run_test():
    print("--- Testing RAG Pipeline ---")
    
    # 1. Run Ingestion
    ingest_docs()
    
    # 2. Test Retrieval
    query = "Is it normal to have a 40 day cycle?"
    print(f"\n🔎 Searching for: '{query}'")
    
    rag = RAGRetriever()
    
    # Since we use FakeEmbeddings, semantic search won't actually work 'intelligently'.
    # It will just return documents based on random vector math or simpler indexing.
    # However, this proves the *pipeline* (Ingest -> Store -> Retrieve) executes without crashing.
    
    results = rag.retrieve_context(query)
    
    print(f"\n✅ Retrieved {len(results)} context chunks.")
    for i, res in enumerate(results):
        print(f"   [{i+1}] {res[:100]}...")
        
    if len(results) > 0:
        print("\n✅ RAG System Functional: Pipeline is connected.")
    else:
        print("\n❌ RAG Failed: No documents returned.")

if __name__ == "__main__":
    # Clean up old DB for fresh test
    db_path = "backend/services/llm_agent/data/chroma_db"
    if os.path.exists(db_path):
        shutil.rmtree(db_path)
        
    run_test()