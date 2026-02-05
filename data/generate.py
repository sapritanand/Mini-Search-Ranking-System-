"""Data generation module - creates synthetic items, queries, and click logs"""
import random
import json
from typing import List, Dict
from datetime import datetime, timedelta

# Product catalog
CATEGORIES = ["Electronics", "Fashion", "Home", "Books", "Sports", "Beauty", "Toys"]
BRANDS = {
    "premium": ["Apple", "Sony", "Samsung", "Nike", "Dyson"],
    "mid": ["HP", "Dell", "Adidas", "Philips", "LG"],
    "budget": ["BasicTech", "ValueBrand", "Generic"]
}
ADJECTIVES = ["Premium", "Professional", "Compact", "Wireless", "Smart", "Ultra", "Pro"]

def generate_items(n: int = 50000) -> List[Dict]:
    """Generate synthetic items with realistic patterns"""
    print(f"Generating {n} items...")
    items = []
    
    for i in range(n):
        # Assign brand tier
        tier = random.choices(["premium", "mid", "budget"], weights=[0.2, 0.5, 0.3])[0]
        brand = random.choice(BRANDS[tier])
        category = random.choice(CATEGORIES)
        
        # Quality score (hidden signal)
        base_quality = {"premium": 0.85, "mid": 0.65, "budget": 0.45}[tier]
        quality = max(0, min(1, base_quality + random.gauss(0, 0.1)))
        
        # Price correlates with quality
        base_price = {"premium": 500, "mid": 200, "budget": 50}[tier]
        price = int(base_price * (0.7 + 0.6 * quality) * random.uniform(0.8, 1.2))
        
        # Create title
        product = random.choice(["Laptop", "Phone", "Headphones", "Watch", "Speaker", "Camera"])
        title = f"{brand} {random.choice(ADJECTIVES)} {product}"
        
        items.append({
            "id": f"item_{i:06d}",
            "title": title,
            "category": category,
            "brand": brand,
            "price": price,
            "description": f"High quality {product.lower()} from {brand}. Perfect for {category.lower()}.",
            "rating": round(quality * 4 + 1, 1),  # 1-5 scale
            "num_reviews": int(random.expovariate(0.01) * quality * 100),
            "_quality": quality  # Hidden ground truth
        })
        
        if (i + 1) % 10000 == 0:
            print(f"  Generated {i + 1} items")
    
    return items

def generate_queries(n: int = 100000) -> List[Dict]:
    """Generate queries following Zipfian distribution"""
    print(f"Generating {n} queries...")
    
    # Base query templates
    templates = [
        "{brand} {product}",
        "best {product}",
        "cheap {product}",
        "{product} for {use}",
        "buy {product}",
        "{adjective} {product}"
    ]
    
    products = ["laptop", "phone", "headphones", "watch", "camera", "speaker", "tablet", "monitor", "keyboard", "mouse"]
    uses = ["work", "gaming", "travel", "students", "home", "office", "kids", "gym"]
    all_brands = [b for tier in BRANDS.values() for b in tier]
    
    # Generate unique queries (limit to avoid infinite loop)
    unique_queries = set()
    max_unique = min(1000, n)  # Limit unique queries
    attempts = 0
    while len(unique_queries) < max_unique and attempts < max_unique * 3:
        attempts += 1
        template = random.choice(templates)
        query = template.format(
            brand=random.choice(all_brands).lower(),
            product=random.choice(products),
            use=random.choice(uses),
            adjective=random.choice(ADJECTIVES).lower()
        )
        unique_queries.add(query)
    
    unique_queries = list(unique_queries)
    print(f"  Generated {len(unique_queries)} unique queries")
    
    # Sample with Zipfian distribution
    import numpy as np
    ranks = np.arange(1, len(unique_queries) + 1)
    frequencies = 1.0 / ranks
    frequencies = frequencies / frequencies.sum()
    
    queries = np.random.choice(unique_queries, size=n, p=frequencies).tolist()
    return [{"query": q} for q in queries]

def generate_clicks(items: List[Dict], queries: List[Dict], n_sessions: int = 100000) -> List[Dict]:
    """Generate click logs with position bias (fast version)"""
    print(f"Generating {n_sessions} click sessions...")
    
    clicks = []
    
    # Position bias (CTR decreases with position)
    position_ctr = {i: 1.0 / (1 + 0.3 * (i - 1)) for i in range(1, 21)}
    
    for session_id in range(n_sessions):
        query = random.choice(queries)['query']
        query_tokens = set(query.lower().split())
        
        # Simple keyword matching (much faster than BM25)
        candidates = []
        for item in items:
            item_text = (item['title'] + ' ' + item['description'] + ' ' + item['brand']).lower()
            item_tokens = set(item_text.split())
            
            # Calculate overlap
            overlap = len(query_tokens & item_tokens)
            if overlap > 0:
                relevance = overlap / len(query_tokens)
                score = relevance * item['_quality'] * random.uniform(0.8, 1.2)
                candidates.append((item, relevance, score))
        
        # Sort by score and take top 20
        candidates.sort(key=lambda x: x[2], reverse=True)
        top_candidates = candidates[:20]
        
        # Simulate clicks
        for position, (item, relevance, _) in enumerate(top_candidates, 1):
            # Click probability = relevance * quality * position_bias
            click_prob = min(0.9, relevance * item['_quality'] * position_ctr[position])
            
            if random.random() < click_prob:
                clicks.append({
                    "user_id": f"user_{random.randint(0, 10000)}",
                    "query": query,
                    "item_id": item['id'],
                    "position": position,
                    "clicked": True,
                    "timestamp": (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat(),
                    "_relevance": relevance  # Ground truth
                })
                
                # Most users stop after first click
                if random.random() < 0.7:
                    break
        
        if (session_id + 1) % 2000 == 0:
            print(f"  Generated {session_id + 1} sessions, {len(clicks)} clicks")
    
    print(f"Total clicks: {len(clicks)}")
    return clicks

if __name__ == "__main__":
    import sys
    
    # Generate all data
    items = generate_items(50000)
    queries = generate_queries(100000)
    clicks = generate_clicks(items, queries, 100000)
    
    # Save
    with open('data/items.json', 'w') as f:
        json.dump(items, f)
    with open('data/queries.json', 'w') as f:
        json.dump(queries, f)
    with open('data/clicks.json', 'w') as f:
        json.dump(clicks, f)
    
    print("\n✓ Data generation complete!")
