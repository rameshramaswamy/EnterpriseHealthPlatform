import redis
import orjson
import numpy as np
import logging
from typing import Optional
from backend.services.llm_agent.app.config import settings
from backend.services.llm_agent.core.vector_store import vector_store

logger = logging.getLogger("semantic_cache")

class SemanticCache:
    def __init__(self, threshold=0.9):
        # In production, connect to Elasticache/Redis
        # We wrap in try/except to allow local dev without Redis
        try:
            self.redis = redis.Redis(host='localhost', port=6379, db=0)
            self.redis.ping()
            self.enabled = True
        except redis.ConnectionError:
            logger.warning("⚠️ Redis not found. Semantic Caching DISABLED.")
            self.enabled = False
            
        self.threshold = threshold # Cosine similarity threshold

    def _get_embedding(self, text: str) -> np.ndarray:
        # Re-use the embedding function from our Vector Store wrapper
        return np.array(vector_store.embedding_fn.embed_query(text))

    def lookup(self, query: str) -> Optional[str]:
        if not self.enabled:
            return None

        try:
            query_vec = self._get_embedding(query)
            
            # Enterprise optimization: Use Redis Vector Search (RediSearch) module.
            # For this python implementation, we simulate a scan (not efficient for >10k items, 
            # but functional for a prototype).
            # In real scale, use Pinecone/Weaviate for the cache layer too.
            
            keys = self.redis.keys("cache:*")
            best_score = -1
            best_response = None
            
            for key in keys:
                cached_data = orjson.loads(self.redis.get(key))
                cached_vec = np.array(cached_data["vector"])
                
                # Cosine Similarity
                score = np.dot(query_vec, cached_vec) / (np.linalg.norm(query_vec) * np.linalg.norm(cached_vec))
                
                if score > best_score:
                    best_score = score
                    best_response = cached_data["response"]

            if best_score >= self.threshold:
                logger.info(f"✅ Semantic Cache Hit! (Score: {best_score:.2f})")
                return best_response
                
        except Exception as e:
            logger.error(f"Cache Lookup Failed: {e}")
            
        return None

    def store(self, query: str, response: str):
        if not self.enabled:
            return

        try:
            vec = self._get_embedding(query).tolist()
            data = {
                "vector": vec,
                "response": response
            }
            # Expiration: 24 hours
            self.redis.setex(f"cache:{hash(query)}", 86400, orjson.dumps(data))
        except Exception as e:
            logger.error(f"Cache Store Failed: {e}")

semantic_cache = SemanticCache()