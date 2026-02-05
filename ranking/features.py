"""Feature extraction for ranking"""
import numpy as np
from typing import List, Dict

class FeatureExtractor:
    def extract(self, query: str, item: Dict, position: int = None) -> Dict:
        """Extract features for a query-item pair"""
        query_tokens = set(query.lower().split())
        title_tokens = set(item['title'].lower().split())
        
        # Text matching
        title_overlap = len(query_tokens & title_tokens)
        title_jaccard = title_overlap / len(query_tokens | title_tokens) if (query_tokens | title_tokens) else 0
        exact_match = all(t in item['title'].lower() for t in query_tokens)
        brand_match = item['brand'].lower() in query.lower()
        
        features = {
            # Query-item matching
            'title_overlap': title_overlap,
            'title_jaccard': title_jaccard,
            'exact_match': float(exact_match),
            'brand_match': float(brand_match),
            'query_len': len(query_tokens),
            
            # Item features
            'price': item['price'],
            'price_log': np.log1p(item['price']),
            'rating': item.get('rating', 0),
            'num_reviews': item.get('num_reviews', 0),
            'num_reviews_log': np.log1p(item.get('num_reviews', 0)),
            
            # Retrieval scores
            'bm25_score': item.get('bm25_score', 0),
            'bm25_score_log': np.log1p(item.get('bm25_score', 0)),
            'dense_score': item.get('dense_score', 0),
            'hybrid_score': item.get('hybrid_score', 0),
            
            # Position
            'position': position if position else 0,
            'position_log': np.log1p(position) if position else 0,
        }
        
        # Interaction features
        features['price_x_rating'] = features['price'] * features['rating']
        features['bm25_x_rating'] = features['bm25_score'] * features['rating']
        
        return features
    
    def batch_extract(self, query: str, items: List[Dict]) -> np.ndarray:
        """Extract features for multiple items"""
        feature_dicts = []
        
        for i, item in enumerate(items, 1):
            feats = self.extract(query, item, position=i)
            feature_dicts.append(feats)
        
        # Get feature names from first item
        feature_names = sorted(feature_dicts[0].keys())
        
        # Convert to matrix
        X = np.array([[f[k] for k in feature_names] for f in feature_dicts])
        
        return X, feature_names
