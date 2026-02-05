"""Train the ranking model"""
import json
import numpy as np
from collections import defaultdict
from ranking.features import FeatureExtractor
from ranking.ranker import LightGBMRanker

def prepare_training_data(clicks, items_dict, feature_extractor):
    """Prepare training data from click logs"""
    X_list = []
    y_list = []
    queries_list = []
    positions_list = []
    
    query_to_id = {}
    current_id = 0
    
    for click in clicks:
        query = click['query']
        item_id = click['item_id']
        position = click['position']
        clicked = click['clicked']
        
        # Get item
        item = items_dict.get(item_id)
        if not item:
            continue
        
        # Extract features
        features = feature_extractor.extract(query, item, position)
        X_list.append(list(features.values()))
        
        # Label (1 if clicked, 0 otherwise)
        y_list.append(1.0 if clicked else 0.0)
        
        # Position
        positions_list.append(position)
        
        # Query ID
        if query not in query_to_id:
            query_to_id[query] = current_id
            current_id += 1
        queries_list.append(query_to_id[query])
    
    X = np.array(X_list)
    y = np.array(y_list)
    queries = np.array(queries_list)
    positions = np.array(positions_list)
    
    return X, y, positions, queries

def train_ranker(clicks_file, items_file, output_model):
    """Train and save ranker"""
    print("Loading data...")
    with open(items_file) as f:
        items = json.load(f)
        items_dict = {item['id']: item for item in items}
    
    with open(clicks_file) as f:
        clicks = json.load(f)
    
    print(f"Loaded {len(items)} items and {len(clicks)} clicks")
    
    # Prepare training data
    print("Preparing training data...")
    feature_extractor = FeatureExtractor()
    X, y, positions, queries = prepare_training_data(clicks, items_dict, feature_extractor)
    
    print(f"Training data: {X.shape[0]} samples, {X.shape[1]} features")

    # LightGBM enforces a hard cap on rows per query group.
    # Cap per-query samples to keep groups <= 10000.
    max_per_query = 10000
    if X.shape[0] > 0:
        rng = np.random.default_rng(42)
        selected_indices = []
        for qid in np.unique(queries):
            q_indices = np.where(queries == qid)[0]
            if q_indices.size > max_per_query:
                q_indices = rng.choice(q_indices, size=max_per_query, replace=False)
            selected_indices.append(q_indices)
        selected_indices = np.concatenate(selected_indices)
        X = X[selected_indices]
        y = y[selected_indices]
        positions = positions[selected_indices]
        queries = queries[selected_indices]
        print(f"Capped training data: {X.shape[0]} samples after per-query limit")
    
    # Train
    ranker = LightGBMRanker()
    ranker.train(X, y, positions, queries)
    
    # Save
    ranker.save(output_model)
    print(f"✓ Model saved to {output_model}")
    
    return ranker

if __name__ == "__main__":
    train_ranker('data/clicks.json', 'data/items.json', 'models/ranker.txt')
