import os
import json
import numpy as np
from google import genai
from google.genai import types
from typing import List, Dict
import hashlib

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

class GeminiEmbeddingService:
    """
    Semantic embedding service using Gemini Embeddings API.
    Provides batching, caching, and high-quality text embeddings.
    """
    
    def __init__(self, cache_file="data/embedding_cache.json"):
        self.cache_file = cache_file
        self.cache = self._load_cache()
        self.model_name = "models/text-embedding-004"
        
    def _load_cache(self) -> Dict:
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f)
    
    def _get_cache_key(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()
    
    def encode_single(self, text: str) -> List[float]:
        cache_key = self._get_cache_key(text)
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            result = client.models.embed_content(
                model=self.model_name,
                contents=text
            )
            
            embedding = result.embeddings[0].values if hasattr(result, 'embeddings') else result['embedding']
            
            self.cache[cache_key] = embedding
            self._save_cache()
            
            return embedding
        except Exception as e:
            print(f"Embedding error: {e}")
            return [0.0] * 768  
    
    def encode_batch(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        for text in texts:
            embeddings.append(self.encode_single(text))
        return embeddings
    
    def get_embedding_dim(self) -> int:
        return 768  

embedding_service = GeminiEmbeddingService()
