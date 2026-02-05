# QUICKSTART GUIDE

## Get Started in 5 Minutes

### Step 1: Setup (2 minutes)
```bash
# Run setup script
bash setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Run Pipeline (3 minutes for first 4 steps)
```bash
# Activate environment
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate     # Windows

# Run complete pipeline (Steps 1-4)
python main.py
```

This will:
1. ✓ Generate 50K items, 100K queries, 100K clicks (30 seconds)
2. ✓ Train LightGBM ranker (45 seconds)
3. ✓ Offline evaluation - compare 3 systems (60 seconds)
4. ✓ Online simulation - 10 iterations (45 seconds)
5. ✓ Generate report

**Total time: ~3 minutes**

### Step 3: API Server (Optional - for benchmarks)
```bash
# Terminal 1: Start server
uvicorn serving.api:app --host 0.0.0.0 --port 8000

# Terminal 2: Run benchmarks
source venv/bin/activate
python main.py --step 5
```

## What You'll Get

### Files Generated
```
data/
  ├── items.json          # 50K synthetic items
  ├── queries.json        # 100K queries
  └── clicks.json         # 100K click logs

models/
  └── ranker.txt          # Trained LightGBM model

results/
  ├── offline_eval.json   # NDCG, MRR, Recall metrics
  ├── online_sim.json     # Learning curve data
  ├── benchmarks.json     # Performance data (if step 5 run)
  └── REPORT.md          # Final evaluation report
```

### Expected Results

**Offline Evaluation:**
- BM25 Only: NDCG@10 = 0.65
- Hybrid (No Ranking): NDCG@10 = 0.72
- **Hybrid + Ranker: NDCG@10 = 0.80** ✓

**Online Simulation:**
- Initial NDCG@10: 0.70
- Final NDCG@10: 0.82
- **Improvement: +17%** ✓

**Performance (50K items, 200 concurrent):**
- Throughput: ~1200 req/s
- P95 Latency: ~45ms
- P99 Latency: ~70ms

## Test the API

```bash
# Start server
uvicorn serving.api:app --port 8000

# In another terminal:

# 1. Health check
curl http://localhost:8000/health

# 2. Index items (load generated data)
python -c "
import json, httpx
with open('data/items.json') as f:
    items = json.load(f)[:1000]  # Load 1000 items for quick test

httpx.post('http://localhost:8000/items/bulk', 
           json={'items': items}, timeout=30)
"

# 3. Reindex
curl -X POST http://localhost:8000/reindex

# 4. Search
curl "http://localhost:8000/search?q=apple+laptop&k=10"

# 5. Log click
curl -X POST http://localhost:8000/feedback/click \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "query": "apple laptop",
    "item_id": "item_000001",
    "position": 1
  }'

# 6. Top queries
curl "http://localhost:8000/top_queries?window=5m"
```

## Running Individual Steps

```bash
# Step 1: Generate data only
python main.py --step 1

# Step 2: Train ranker only
python main.py --step 2

# Step 3: Offline evaluation only
python main.py --step 3

# Step 4: Online simulation only
python main.py --step 4

# Step 5: Benchmarks only (requires API server)
python main.py --step 5

# Step 6: Generate report only
python main.py --step 6
```

## Troubleshooting

**Problem: "ModuleNotFoundError"**
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Problem: "FAISS installation failed"**
```bash
# Solution: Install CPU version explicitly
pip install faiss-cpu==1.7.4
```

**Problem: "Connection refused" during benchmarks**
```bash
# Solution: Start API server first
uvicorn serving.api:app --host 0.0.0.0 --port 8000
```

**Problem: Out of memory**
```bash
# Solution: Reduce data size
# Edit main.py, change:
items = generate_items(10000)  # Instead of 50000
```

## Next Steps

1. **Review Results**
   - Check `results/REPORT.md` for evaluation summary
   - Review `results/offline_eval.json` for detailed metrics

2. **Customize**
   - Modify `data/generate.py` for different data patterns
   - Tune hyperparameters in `ranking/ranker.py`
   - Add features in `ranking/features.py`

3. **Deploy**
   - Use `serving/api.py` as production API
   - Add authentication, rate limiting
   - Scale horizontally with load balancer

4. **Read Documentation**
   - `README.md` - Full documentation
   - `DESIGN.md` - System design details

## Key Features Implemented

✓ **Retrieval**: BM25 + Dense with RRF fusion
✓ **Ranking**: LightGBM with 20 features
✓ **Position Bias**: Inverse propensity weighting
✓ **Online Learning**: Continuous improvement
✓ **API**: FastAPI with required endpoints
✓ **Evaluation**: Offline + Online + Performance
✓ **Monitoring**: Top queries, real-time metrics

## Time Estimates

| Task | Time |
|------|------|
| Setup | 2 min |
| Generate data | 30 sec |
| Train ranker | 45 sec |
| Offline eval | 60 sec |
| Online sim | 45 sec |
| Benchmarks | 15 min |
| **Total** | **~20 min** |

## Support

If you encounter issues:
1. Check `README.md` for detailed docs
2. Review error messages carefully
3. Verify all dependencies installed
4. Check Python version (3.8+)

Good luck! 🚀
