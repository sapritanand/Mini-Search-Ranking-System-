"""Offline evaluation metrics"""
import numpy as np
from typing import List, Dict
from collections import defaultdict

class RankingMetrics:
    @staticmethod
    def dcg_at_k(relevances: List[float], k: int) -> float:
        """DCG@k"""
        relevances = np.array(relevances[:k])
        if len(relevances) == 0:
            return 0.0
        positions = np.arange(1, len(relevances) + 1)
        return np.sum(relevances / np.log2(positions + 1))
    
    @staticmethod
    def ndcg_at_k(relevances: List[float], k: int) -> float:
        """NDCG@k"""
        dcg = RankingMetrics.dcg_at_k(relevances, k)
        ideal = sorted(relevances, reverse=True)
        idcg = RankingMetrics.dcg_at_k(ideal, k)
        return dcg / idcg if idcg > 0 else 0.0
    
    @staticmethod
    def mrr(relevances: List[float], threshold: float = 0.5) -> float:
        """Mean Reciprocal Rank"""
        for i, rel in enumerate(relevances, 1):
            if rel >= threshold:
                return 1.0 / i
        return 0.0
    
    @staticmethod
    def recall_at_k(relevances: List[float], k: int, total_relevant: int) -> float:
        """Recall@k"""
        if total_relevant == 0:
            return 0.0
        relevant = sum(1 for r in relevances[:k] if r >= 0.5)
        return relevant / total_relevant

def evaluate_system(system, test_queries: List[str], ground_truth: Dict, k: int = 10):
    """Evaluate a system"""
    metrics = defaultdict(list)
    
    for query in test_queries:
        # Get ranking
        results = system.search(query, k=50)
        ranked_ids = [item['id'] for item in results['items']]
        
        # Get ground truth
        gt = ground_truth.get(query, {})
        relevances = [gt.get(item_id, 0.0) for item_id in ranked_ids]
        
        # Compute metrics
        metrics['NDCG@10'].append(RankingMetrics.ndcg_at_k(relevances, 10))
        metrics['MRR@10'].append(RankingMetrics.mrr(relevances))
        
        total_rel = sum(1 for r in gt.values() if r >= 0.5)
        metrics['Recall@50'].append(RankingMetrics.recall_at_k(relevances, 50, total_rel))
    
    # Aggregate
    results = {}
    for metric, values in metrics.items():
        results[metric] = {
            'mean': float(np.mean(values)),
            'std': float(np.std(values))
        }
    
    return results

def create_ground_truth(clicks: List[Dict]) -> Dict:
    """Create ground truth from clicks"""
    impressions = defaultdict(lambda: defaultdict(int))
    click_counts = defaultdict(lambda: defaultdict(int))
    
    for click in clicks:
        query = click['query']
        item_id = click['item_id']
        clicked = click.get('clicked', False)
        
        impressions[query][item_id] += 1
        if clicked:
            click_counts[query][item_id] += 1
    
    # CTR as relevance
    ground_truth = {}
    for query in impressions:
        ground_truth[query] = {}
        for item_id in impressions[query]:
            if click_counts[query][item_id] >= 1:  # Min 1 click
                ctr = click_counts[query][item_id] / impressions[query][item_id]
                ground_truth[query][item_id] = ctr
    
    return ground_truth
