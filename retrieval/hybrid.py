"""Hybrid retrieval with Reciprocal Rank Fusion"""
from typing import List, Dict

class HybridRetriever:
    def __init__(self, bm25_retriever, dense_retriever, rrf_k: int = 60):
        self.bm25 = bm25_retriever
        self.dense = dense_retriever
        self.rrf_k = rrf_k
    
    def search(self, query: str, k: int = 100) -> List[Dict]:
        """Hybrid search with RRF fusion"""
        # Get results from both
        bm25_results = self.bm25.search(query, k=k)
        dense_results = self.dense.search(query, k=k)
        
        # RRF scoring
        scores = {}
        
        for rank, item in enumerate(bm25_results, 1):
            scores[item['id']] = scores.get(item['id'], 0) + 1 / (self.rrf_k + rank)
        
        for rank, item in enumerate(dense_results, 1):
            scores[item['id']] = scores.get(item['id'], 0) + 1 / (self.rrf_k + rank)
        
        # Merge items
        all_items = {item['id']: item for item in bm25_results + dense_results}
        
        # Sort by RRF score
        sorted_ids = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:k]
        
        results = []
        for item_id, rrf_score in sorted_ids:
            item = all_items[item_id].copy()
            item['hybrid_score'] = rrf_score
            results.append(item)
        
        return results
