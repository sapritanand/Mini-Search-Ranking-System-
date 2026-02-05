"""BM25 sparse retrieval"""
from rank_bm25 import BM25Okapi
import numpy as np
from typing import List, Dict

class BM25Retriever:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.bm25 = None
        self.items = None
        
    def index(self, items: List[Dict]):
        """Index items for BM25 search"""
        self.items = items
        corpus = [(item['title'] + ' ' + item['description']).lower().split() for item in items]
        self.bm25 = BM25Okapi(corpus, k1=self.k1, b=self.b)
        print(f"✓ Indexed {len(items)} items with BM25")
    
    def search(self, query: str, k: int = 20) -> List[Dict]:
        """Search and return top-k items"""
        query_tokens = query.lower().split()
        scores = self.bm25.get_scores(query_tokens)
        top_indices = np.argsort(scores)[::-1][:k]
        
        results = []
        for idx in top_indices:
            item = self.items[idx].copy()
            item['bm25_score'] = float(scores[idx])
            results.append(item)
        
        return results
