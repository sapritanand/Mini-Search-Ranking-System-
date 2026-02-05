"""Dense retrieval using sentence embeddings"""
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from typing import List, Dict

class DenseRetriever:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.faiss_index = None
        self.items = None
        
    def index(self, items: List[Dict]):
        """Index items with dense embeddings"""
        self.items = items
        
        texts = [f"{item['title']} {item['category']} {item['brand']}" for item in items]
        
        print(f"Encoding {len(texts)} items...")
        embeddings = self.model.encode(texts, show_progress_bar=True, batch_size=32)
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dimension)  # Inner product
        
        faiss.normalize_L2(embeddings)
        self.faiss_index.add(embeddings.astype('float32'))
        
        print(f"✓ Indexed {len(items)} items with FAISS")
    
    def search(self, query: str, k: int = 20) -> List[Dict]:
        """Search using dense retrieval"""
        query_embedding = self.model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        scores, indices = self.faiss_index.search(query_embedding.astype('float32'), k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            item = self.items[idx].copy()
            item['dense_score'] = float(score)
            results.append(item)
        
        return results
