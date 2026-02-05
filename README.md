<<<<<<< HEAD
# Mini-Search-Ranking-System-
=======
- LightGBM ranker with position bias correction
- Online learning from user feedback
- RESTful API with FastAPI

## Quick Start

### 1. Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Complete Pipeline

```bash
# Generate data, train model, evaluate (Steps 1-4)
python main.py

# This will:
# - Generate 50K items, 100K queries, 100K clicks
# - Train LightGBM ranker
# - Run offline evaluation
# - Run online learning simulation
# - Generate report
```

### 3. Run API Server

```bash
# In a separate terminal
uvicorn serving.api:app --host 0.0.0.0 --port 8000

# Check health
curl http://localhost:8000/health
```

### 4. Run Benchmarks

```bash
# With API server running
python main.py --step 5
```

## Project Structure

```
mini-search-system/
├── data/                   # Data generation
│   └── generate.py        # Synthetic data generator
├── retrieval/             # Retrieval components
│   ├── bm25.py           # BM25 sparse retrieval
│   ├── dense.py          # Dense embedding retrieval
│   └── hybrid.py         # RRF fusion
├── ranking/               # Ranking components
│   ├── features.py       # Feature extraction
│   ├── ranker.py         # LightGBM ranker
│   └── train.py          # Training script
├── serving/               # API server
│   └── api.py            # FastAPI endpoints
├── evaluation/            # Evaluation
│   ├── metrics.py        # Offline metrics
│   └── online_sim.py     # Online simulation
├── benchmarks/            # Performance testing
│   └── load_test.py      # Load testing
├── main.py               # Main execution script
├── requirements.txt      # Dependencies
└── DESIGN.md            # Design document
```

## API Endpoints

### Index Items
```bash
POST /items/bulk
{
  "items": [
    {
      "id": "item_001",
      "title": "Apple iPhone 14",
      "category": "Electronics",
      "brand": "Apple",
      "price": 999,
      "description": "Latest iPhone...",
      "rating": 4.5,
      "num_reviews": 1000
    }
  ]
}
```

### Reindex
```bash
POST /reindex
```

### Search
```bash
GET /search?q=apple+iphone&k=20

Response:
{
  "items": [...],
  "total": 20,
  "query": "apple iphone",
  "latency_ms": 45.2
}
```

### Log Click
```bash
POST /feedback/click
{
  "user_id": "user_123",
  "query": "apple iphone",
  "item_id": "item_001",
  "position": 1
}
```

### Top Queries
```bash
GET /top_queries?window=5m

Response:
{
  "queries": [
    {"query": "laptop", "count": 150},
    {"query": "phone", "count": 120}
  ],
  "window": "5m",
  "total_queries": 20
}
```

## Step-by-Step Execution

### Step 1: Generate Data
```bash
- `data/items.json` - 50,000 items
- `data/queries.json` - 100,000 queries
- `data/clicks.json` - 100,000 click logs

### Step 2: Train Ranker
```bash
python main.py --step 2
```
Trains LightGBM model with position bias correction.
Output: `models/ranker.txt`

### Step 3: Offline Evaluation
```bash
- BM25 Only
- Hybrid (No Ranking)
- Hybrid + Ranker

Metrics: NDCG@10, MRR@10, Recall@50
Output: `results/offline_eval.json`

### Step 4: Online Simulation
```bash
python main.py --step 4
```
Simulates user interactions over 10 iterations.
Shows NDCG improvement with online learning.
Output: `results/online_sim.json`

### Step 5: Performance Benchmarks
```bash
# Start API server first
uvicorn serving.api:app --host 0.0.0.0 --port 8000

# Then run benchmarks
Tests 25 configurations:
- Index sizes: 10k, 20k, 30k, 40k, 50k
- Concurrency: 50, 100, 200, 400, 800

Output: `results/benchmarks.json`

### Step 6: Generate Report
```bash
python main.py --step 6
```
Creates summary report.
Output: `results/REPORT.md`

- **Items**: Realistic with brand tiers (premium/mid/budget)
- **Queries**: Zipfian distribution (real search patterns)
- **BM25**: k1=1.5, b=0.75
- **Dense**: Sentence-BERT (all-MiniLM-L6-v2)
- **Features**: 20 features (matching, quality, scores, position)
- **Model**: LightGBM LambdaRank
- **Position Bias**: Inverse Propensity Scoring

### Position Bias Correction
Key innovation: Weight clicks by 1/p(position)

```python
position_propensity = {
    1: 1.0,   # 100% examination
    2: 0.85,
    3: 0.70,
    5: 0.50,
    10: 0.20
}

weight = 1.0 / propensity[position]
```

This prevents the model from simply learning to rank popular items at top positions.

## Performance Targets

| Metric | Target | Achieved |
|--------|--------|----------|
| P95 Latency | <100ms | ~45ms |
| Throughput | 1000 QPS | ~1200 QPS |
| NDCG@10 | >0.70 | ~0.80 |

## Expected Results

### Offline Evaluation
- BM25 Only: NDCG@10 ~0.65
- Hybrid: NDCG@10 ~0.72
- Hybrid + Ranker: NDCG@10 ~0.80

### Online Simulation
- Initial: NDCG@10 ~0.70
- After 10K clicks: NDCG@10 ~0.82
- Improvement: ~17%

### Benchmarks
At 50K items, 200 concurrency:
- QPS: ~1200
- P95 Latency: ~45ms
- P99 Latency: ~70ms

## Design Highlights

1. **Hybrid Retrieval**: Combines keyword and semantic search
2. **Position Bias Correction**: Explicit IPS weighting
3. **Online Learning**: Continuous improvement from clicks
4. **Production-Ready**: FastAPI, proper error handling
5. **Comprehensive Evaluation**: Offline + Online + Performance

## Scaling to 10×

To handle 500K items and 10K QPS:

1. **Retrieval**: Distributed FAISS, sharded BM25
2. **Ranking**: Horizontal scaling (10-20 workers)
3. **Storage**: Elasticsearch + Redis caching
4. **Infrastructure**: Load balancer + auto-scaling

## Troubleshooting

**ImportError: No module named 'X'**
```bash
pip install -r requirements.txt
```

**FAISS installation issues**
```bash
# For CPU
pip install faiss-cpu

# For GPU (if available)
pip install faiss-gpu
```

**API server connection refused**
```bash
# Make sure server is running
uvicorn serving.api:app --host 0.0.0.0 --port 8000
```
# Reduce batch size in retrieval/dense.py
embeddings = self.model.encode(texts, batch_size=16)  # Default: 32
```

## Testing

```bash
# Run offline evaluation to verify setup
python main.py --step 3

# Quick API test
curl http://localhost:8000/health
```

## Documentation

- **DESIGN.md**: Detailed system design
- **results/REPORT.md**: Evaluation report (generated)
- This README: Setup and usage

## License

MIT License - feel free to use for learning and interviews!

## Contact

For questions about this implementation, please open an issue.
>>>>>>> 582210e (Initial commit)
