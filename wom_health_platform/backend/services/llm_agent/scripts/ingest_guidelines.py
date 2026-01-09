import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.services.llm_agent.core.vector_store import vector_store

# Path to the dummy guideline created in scaffolding
DOC_PATH = "backend/services/llm_agent/data/clinical_docs/acog_guidelines.txt"

def ingest_docs():
    print(f"📄 Loading Clinical Guidelines from {DOC_PATH}...")
    
    if not os.path.exists(DOC_PATH):
        print(f"❌ Error: File not found at {DOC_PATH}")
        return

    # 1. Load Text
    loader = TextLoader(DOC_PATH)
    documents = loader.load()
    
    # 2. Split Text (Chunking)
    # Critical for RAG: We want small, relevant snippets, not whole books.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = text_splitter.split_documents(documents)
    
    print(f"🧩 Split into {len(chunks)} chunks.")
    
    # 3. Store in Vector DB
    print("💾 Embedding and storing in ChromaDB...")
    vector_store.db.add_documents(chunks)
    
    # 4. Persist
    # Chroma 0.4+ persists automatically, but good practice to verify count
    count = vector_store.db._collection.count()
    print(f"✅ Ingestion Complete. Total Documents in DB: {count}")

if __name__ == "__main__":
    ingest_docs()