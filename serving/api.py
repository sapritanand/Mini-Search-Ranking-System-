"""FastAPI service for search system"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from collections import defaultdict, deque
import time
import json
import numpy as np

from retrieval.bm25 import BM25Retriever
from retrieval.dense import DenseRetriever
from retrieval.hybrid import HybridRetriever
from ranking.features import FeatureExtractor
from ranking.ranker import LightGBMRanker

app = FastAPI(title="Mini Search/Ranking System")

# Global state
class SearchSystem:
    def __init__(self):
        self.items = {}
        self.bm25 = BM25Retriever()
        self.dense = DenseRetriever()
        self.hybrid = None
        self.ranker = LightGBMRanker()
        self.feature_extractor = FeatureExtractor()
        self.indexed = False
        
        # Feedback tracking
        self.click_logs = deque(maxlen=100000)
        self.query_counts = defaultdict(int)
        self.query_times = defaultdict(list)
    
    def load_items(self, items_list):
        """Load items"""
        self.items = {item['id']: item for item in items_list}
    
    def index(self):
        """Build indices"""
        items_list = list(self.items.values())
        self.bm25.index(items_list)
        self.dense.index(items_list)
        self.hybrid = HybridRetriever(self.bm25, self.dense)
        self.indexed = True
    
    def search(self, query: str, k: int = 20, use_ranker: bool = True):
        """Search with optional ranking"""
        start = time.time()
        
        # Retrieval
        candidates = self.hybrid.search(query, k=100)
        
        if use_ranker and self.ranker.model:
            # Ranking
            X, _ = self.feature_extractor.batch_extract(query, candidates)
            scores = self.ranker.predict(X)
            ranked_indices = np.argsort(-scores)[:k]
            
            results = []
            for idx in ranked_indices:
                item = candidates[idx].copy()
                item['rank_score'] = float(scores[idx])
                results.append(item)
        else:
            results = candidates[:k]
        
        latency = (time.time() - start) * 1000
        
        return {
            'items': results,
            'total': len(results),
            'query': query,
            'latency_ms': latency
        }

system = SearchSystem()

# Pydantic models
class Item(BaseModel):
    id: str
    title: str
    category: str
    brand: str
    price: float
    description: str
    rating: float = 0.0
    num_reviews: int = 0

class BulkItemsRequest(BaseModel):
    items: List[Item]

class ClickFeedback(BaseModel):
    user_id: str
    query: str
    item_id: str
    position: int
    timestamp: Optional[datetime] = None

# Endpoints
@app.post("/items/bulk")
async def bulk_index(request: BulkItemsRequest):
    """Bulk index items"""
    items_list = [item.dict() for item in request.items]
    system.load_items(items_list)
    return {"status": "success", "total_items": len(system.items)}

@app.post("/reindex")
async def reindex():
    """Rebuild search indices"""
    if not system.items:
        raise HTTPException(400, "No items to index")
    
    system.index()
    return {"status": "success", "indexed": True}

@app.get("/search")
async def search(q: str, k: int = 20, user_id: Optional[str] = None):
    """Search for items"""
    if not system.indexed:
        raise HTTPException(400, "System not indexed")
    
    result = system.search(q, k)
    return result

@app.post("/feedback/click")
async def log_click(feedback: ClickFeedback):
    """Log click feedback"""
    click_data = feedback.dict()
    click_data['clicked'] = True
    system.click_logs.append(click_data)
    
    system.query_counts[feedback.query] += 1
    system.query_times[feedback.query].append(feedback.timestamp or datetime.now())
    
    return {"status": "success", "total_clicks": len(system.click_logs)}

@app.get("/top_queries")
async def top_queries(window: str = "5m"):
    """Get top queries in time window"""
    from datetime import timedelta
    
    # Parse window
    minutes = 5
    if window.endswith('m'):
        minutes = int(window[:-1])
    elif window.endswith('h'):
        minutes = int(window[:-1]) * 60
    
    cutoff = datetime.now() - timedelta(minutes=minutes)
    
    # Count queries in window
    query_counts = defaultdict(int)
    for query, times in system.query_times.items():
        count = sum(1 for t in times if t >= cutoff)
        if count > 0:
            query_counts[query] = count
    
    # Get top 20
    top = sorted(query_counts.items(), key=lambda x: x[1], reverse=True)[:20]
    
    return {
        "queries": [{"query": q, "count": c} for q, c in top],
        "window": window,
        "total_queries": len(top)
    }

@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "indexed": system.indexed,
        "total_items": len(system.items),
        "total_clicks": len(system.click_logs)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Mini Search/Ranking System API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
