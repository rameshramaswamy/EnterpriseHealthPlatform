import os
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from backend.services.llm_agent.app.config import settings

class VectorStoreManager:
    _instance = None
    
    def __init__(self):
        # Ensure directory exists
        os.makedirs(settings.VECTOR_DB_PATH, exist_ok=True)
        
        # Initialize Embedding Function
        # In Enterprise, you might use AzureOpenAIEmbeddings here for privacy
        self.embedding_fn = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
        
        # Initialize ChromaDB (Local Persisted)
        self.db = Chroma(
            persist_directory=settings.VECTOR_DB_PATH,
            embedding_function=self.embedding_fn,
            collection_name=settings.COLLECTION_NAME
        )

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = VectorStoreManager()
        return cls._instance
    
    def get_retriever(self, k=3):
        """Returns a LangChain retriever object"""
        return self.db.as_retriever(search_kwargs={"k": k})

# Global Instance
vector_store = VectorStoreManager.get_instance()    