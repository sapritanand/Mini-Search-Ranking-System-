"""Online learning simulation"""
import random
import numpy as np
from typing import List, Dict
from collections import defaultdict

class OnlineSimulator:
    def __init__(self, system, items):
        self.system = system
        self.items = items
        self.items_dict = {item['id']: item for item in items}
    
    def simulate_click(self, query: str, item: Dict, position: int) -> bool:
        """Simulate if user clicks on item"""
        # Relevance based on query match
        query_terms = set(query.lower().split())
        item_terms = set((item['title'] + ' ' + item['description']).lower().split())
        relevance = len(query_terms & item_terms) / len(query_terms) if query_terms else 0
        
        # Quality from hidden signal
        quality = item.get('_quality', 0.5)
        
        # Position bias
        position_ctr = 1.0 / (1 + 0.3 * (position - 1))
        
        # Click probability
        click_prob = relevance * quality * position_ctr
        
        return random.random() < click_prob
    
    def simulate_session(self, query: str) -> List[Dict]:
        """Simulate a search session"""
        results = self.system.search(query, k=20)
        
        clicks = []
        for position, item in enumerate(results['items'], 1):
            if self.simulate_click(query, item, position):
                clicks.append({
                    'query': query,
                    'item_id': item['id'],
                    'position': position,
                    'clicked': True
                })
                # Stop after first click (70% of time)
                if random.random() < 0.7:
                    break
        
        return clicks
    
    def run_simulation(self, queries: List[str], n_iterations: int = 10, 
                      sessions_per_iter: int = 1000):
        """Run online learning simulation"""
        from evaluation.metrics import RankingMetrics
        
        ndcg_history = []
        
        for iteration in range(n_iterations):
            print(f"\nIteration {iteration + 1}/{n_iterations}")
            
            iteration_ndcg = []
            
            # Simulate sessions
            for _ in range(sessions_per_iter):
                query = random.choice(queries)
                clicks = self.simulate_session(query)
                
                # Log clicks
                for click in clicks:
                    self.system.click_logs.append(click)
                
                # Compute NDCG for evaluation
                if clicks:
                    # Get true relevances
                    results = self.system.search(query, k=20)
                    relevances = []
                    for item in results['items']:
                        item_obj = self.items_dict.get(item['id'], {})
                        # Use hidden quality as ground truth
                        relevances.append(item_obj.get('_quality', 0))
                    
                    ndcg = RankingMetrics.ndcg_at_k(relevances, 10)
                    iteration_ndcg.append(ndcg)
            
            avg_ndcg = np.mean(iteration_ndcg) if iteration_ndcg else 0
            ndcg_history.append(avg_ndcg)
            
            print(f"  NDCG@10: {avg_ndcg:.4f}")
            print(f"  Total clicks: {len(self.system.click_logs)}")
            
            # Retrain every iteration
            if len(self.system.click_logs) >= 100:
                print("  Retraining model...")
                self._retrain()
        
        return {'ndcg_history': ndcg_history}
    
    def _retrain(self):
        """Retrain ranking model"""
        from ranking.features import FeatureExtractor
        from ranking.ranker import LightGBMRanker
        
        clicks = list(self.system.click_logs)
        if len(clicks) < 100:
            return
        
        feature_extractor = FeatureExtractor()
        
        X_list = []
        y_list = []
        positions_list = []
        queries_list = []
        
        query_to_id = {}
        current_id = 0
        
        for click in clicks:
            query = click['query']
            item = self.items_dict.get(click['item_id'])
            if not item:
                continue
            
            features = feature_extractor.extract(query, item, click['position'])
            X_list.append(list(features.values()))
            y_list.append(1.0)
            positions_list.append(click['position'])
            
            if query not in query_to_id:
                query_to_id[query] = current_id
                current_id += 1
            queries_list.append(query_to_id[query])
        
        if len(X_list) < 50:
            return
        
        X = np.array(X_list)
        y = np.array(y_list)
        positions = np.array(positions_list)
        queries = np.array(queries_list)
        
        # Train new model
        ranker = LightGBMRanker()
        ranker.train(X, y, positions, queries)
        
        # Update system
        self.system.ranker = ranker
