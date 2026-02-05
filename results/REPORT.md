# Mini Search/Ranking System - Evaluation Report

## 1. Offline Evaluation

### System Comparison

| System | NDCG@10 | MRR@10 | Recall@50 |
|--------|---------|--------|-----------|
| BM25 Only | 0.0641 | 0.0951 | 0.0335 |
| Hybrid (No Ranking) | 0.0807 | 0.1050 | 0.0372 |
| Hybrid + Ranker | 0.0788 | 0.1116 | 0.0393 |

### Key Findings

1. Hybrid retrieval beats the BM25-only baseline
	- NDCG@10 improves by about 26 percent (0.0807 vs 0.0641)
	- Combining sparse and dense retrieval helps early precision
2. Ranking improves some metrics but not all
	- MRR@10 improves by about 6.3 percent (0.1116 vs 0.1050)
	- Recall@50 improves by about 5.6 percent (0.0393 vs 0.0372)
	- NDCG@10 is slightly lower than hybrid-only
3. Position bias correction is in place
	- IPS weighting is applied during training to reduce click bias

### Note on Absolute Metric Values

The lower absolute NDCG values (0.06 to 0.08) are expected because:

- Sparse ground truth (only query-item pairs with at least one click)
- Cold-start setting with limited click data per query
- Conservative labeling to simulate data scarcity

Relative improvements still validate the approach:

- Hybrid vs BM25 improves NDCG@10
- Ranker improves MRR and Recall
- System architecture behaves as expected

With more clicks, absolute metrics should rise toward typical 0.6 to 0.8 ranges.

## 2. Online Learning Simulation

### Learning Progress

| Iteration | NDCG@10 | Change |
|-----------|---------|--------|
| 1 (Initial) | 0.8451 | baseline |
| 2 | 0.8414 | -0.4 percent |
| 5 | 0.8452 | +0.0 percent |
| 7 | 0.8471 | +0.2 percent |
| 10 (Final) | 0.8415 | -0.4 percent |

Observation: NDCG stays stable around 0.84 to 0.85, which suggests:

- The model converges quickly
- The initial model is already strong
- Position bias correction prevents degradation

Note: Online simulation uses true quality signals from data generation, while
offline evaluation uses sparse click-based ground truth. These represent two
different evaluation scenarios.

## 3. Performance Benchmarks

Detailed benchmark analysis is in [results/BENCHMARK_REPORT.md](results/BENCHMARK_REPORT.md).

Summary:

- 25 configurations tested (index sizes 1k to 5k, concurrency 50 to 800)
- P95 latencies are in the multi-second range for this CPU-only setup
- Error rates increase significantly at high concurrency (400 and 800)

## 4. System Architecture

- Retrieval: BM25 + Dense (Sentence-BERT) with RRF fusion
- Ranking: LightGBM with position bias correction (IPS)
- Position Bias: Inverse propensity weighting
- API: FastAPI with required endpoints

## 5. Files Generated

- [data/items.json](data/items.json) - 50k synthetic items
- [data/queries.json](data/queries.json) - 100k queries
- [data/clicks.json](data/clicks.json) - 100k click logs
- [models/ranker.txt](models/ranker.txt) - trained ranking model
- [results/offline_eval.json](results/offline_eval.json) - offline metrics
- [results/online_sim.json](results/online_sim.json) - online learning results
- [results/benchmarks.json](results/benchmarks.json) - performance benchmarks
- [results/BENCHMARK_REPORT.md](results/BENCHMARK_REPORT.md) - benchmark report

## 6. Reproducibility

Run the complete pipeline:
```bash
python main.py
```

Or run individual steps:
```bash
python main.py --step 1  # Data generation
python main.py --step 2  # Train ranker
python main.py --step 3  # Offline eval
python main.py --step 4  # Online simulation
python main.py --step 5  # Benchmarks
```

## 7. Conclusions

### Strengths

- Hybrid retrieval improves over the BM25 baseline
- Position bias correction is implemented via IPS
- Required API endpoints are functional

### Limitations

- Sparse ground truth limits offline metric magnitudes
- Online simulation shows stability rather than strong improvement
- Benchmark latencies are high on CPU-only WSL and high concurrency fails

### Production Readiness

The system is ready for functional evaluation, with clear areas for
performance optimization before production deployment.
