import asyncio
from typing import List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from flashrank import Ranker, RerankRequest # <--- Optimization
from backend.services.llm_agent.core.vector_store import vector_store
from backend.services.llm_agent.core.llm import get_chat_model

class AdvancedRAGRetriever:
    def __init__(self):
        self.retriever = vector_store.get_retriever(k=10) # Fetch MORE initially (Broad Recall)
        self.llm = get_chat_model()
        # Nano-sized reranker (runs fast on CPU)
        self.reranker = Ranker(model_name="ms-marco-TinyBERT-L-2-v2", cache_dir="opt")

    async def generate_queries(self, original_query: str) -> List[str]:
        """
        Multi-Query Expansion: Generates synonyms to cover more vector space.
        """
        # Cheap/Fast Prompt
        template = """You are an AI assistant. Generate 3 different versions of the given user question 
        to retrieve relevant documents from a vector database. 
        By generating multiple perspectives on the user question, your goal is to help
        the user overcome some of the limitations of the distance-based similarity search. 
        Provide these alternative questions separated by newlines.
        Original question: {question}"""
        
        prompt = ChatPromptTemplate.from_template(template)
        chain = prompt | self.llm | StrOutputParser()
        
        response = await chain.ainvoke({"question": original_query})
        queries = response.strip().split("\n")
        return queries + [original_query] # Include original

    async def retrieve_context_optimized(self, query: str) -> List[str]:
        """
        1. Expand Query -> 2. Retrieve Many -> 3. Rerank -> 4. Return Top 3
        """
        # 1. Generate Variations
        queries = await self.generate_queries(query)
        print(f"🔍 Generated Queries: {queries}")
        
        # 2. Parallel Retrieval
        # Retrieve docs for ALL query variations
        results = []
        for q in queries:
            docs = await self.retriever.ainvoke(q)
            results.extend(docs)
            
        # Deduplicate by content
        unique_docs = {doc.page_content: doc for doc in results}
        deduped_docs = list(unique_docs.values())
        
        if not deduped_docs:
            return []

        # 3. Re-ranking (Cross-Encoder)
        # This sorts documents by how well they specifically answer the *Original* query
        passages = [
            {"id": str(i), "text": doc.page_content} 
            for i, doc in enumerate(deduped_docs)
        ]
        
        rerank_request = RerankRequest(query=query, passages=passages)
        ranked_results = self.reranker.rerank(rerank_request)
        
        # 4. Return Top 3 High-Quality Chunks
        top_chunks = [r['text'] for r in ranked_results[:3]]
        
        print(f"📉 Reranked: Kept top {len(top_chunks)} out of {len(deduped_docs)} retrieved.")
        return top_chunks

# Singleton replacement
rag = AdvancedRAGRetriever()