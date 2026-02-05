# Performance Benchmark Report

## Executive Summary
This run covers 25 configurations (5 index sizes x 5 concurrency levels) to
understand how the API behaves under load on a CPU-only WSL setup.

Plain takeaways:
- P95 latency is measured in seconds, not milliseconds.
- Error rates jump at 400 and 800 concurrent requests.
- Throughput tops out around the mid-teens to mid-twenties req/s.

## Test Configuration

### Index Sizes Tested
- 1,000 items
- 2,000 items
- 3,000 items
- 4,000 items
- 5,000 items

### Concurrency Levels
- 50 concurrent requests
- 100 concurrent requests
- 200 concurrent requests
- 400 concurrent requests
- 800 concurrent requests

### Test Parameters
- Duration per configuration: 30 seconds
- Total configurations: 25 (5 x 5 matrix)
- Query pool: 100 unique queries

## Key Results

### Baseline Performance (5k items, 200 concurrent)

```
Metric                Value
---------------------------
Throughput           15.5 req/s
Mean Latency         7129.8 ms
Median Latency       7274.1 ms
P95 Latency          9628.8 ms
P99 Latency          10035.3 ms
CPU Usage (mean)     52.0%
CPU Usage (max)      71.9%
Memory Usage (mean)  805.9 MB
Memory Usage (max)   805.9 MB
```

### Scalability Analysis

Throughput vs Index Size (200 concurrent)
- 1k items: 0.0 req/s (errors: 600)
- 2k items: 14.9 req/s (errors: 222)
- 3k items: 8.5 req/s (errors: 238)
- 4k items: 14.5 req/s (errors: 200)
- 5k items: 15.5 req/s (errors: 106)

Latency vs Concurrency (5k items, P95)
- 50 concurrent: 4063.7 ms (errors: 0)
- 100 concurrent: 10746.4 ms (errors: 0)
- 200 concurrent: 9628.8 ms (errors: 106)
- 400 concurrent: no successful requests (errors: 800)
- 800 concurrent: no successful requests (errors: 1600)

## Performance vs Accuracy Trade-off

Benchmarks measure end-to-end API latency only. Accuracy metrics come from
offline evaluation on the same dataset.

Accuracy metrics (offline)

| System | NDCG@10 | MRR@10 | Recall@50 |
|--------|---------|--------|-----------|
| BM25 Only | 0.0641 | 0.0951 | 0.0335 |
| Hybrid (No Ranking) | 0.0807 | 0.1050 | 0.0372 |
| Hybrid + Ranker | 0.0788 | 0.1116 | 0.0393 |

Latency metrics are listed in the sections above. Together, they show the
expected trade-off: hybrid and ranking improve quality but keep latency high
on CPU-only hardware.

## Bottleneck Analysis

No internal timing breakdown was recorded. Given the design and CPU-only
execution, dense retrieval and feature extraction are the most likely
bottlenecks.

## Resource Utilization

### CPU Usage Pattern (5k items)
- 50 concurrent: 52.1 percent (mean), 211.1 percent (max)
- 200 concurrent: 52.0 percent (mean), 71.9 percent (max)
- 800 concurrent: 268.9 percent (mean), 421.8 percent (max)

### Memory Usage (5k items)
- 50 concurrent: 803.4 MB
- 200 concurrent: 805.9 MB
- 800 concurrent: 822.5 MB

Observation: Memory rises modestly with concurrency, while CPU saturation
lines up with higher error rates at 400 and 800 concurrent requests.

## Detailed Results

See [results/benchmarks.json](results/benchmarks.json) for the full set of
per-configuration results, including latency distributions, error counts, and
resource samples.

## Conclusions

1. Scalability is constrained by CPU-only inference and dense retrieval.
2. High concurrency (400 to 800) produces many failed requests.
3. For stable responses on this machine, stay at or below 200 concurrency.

## Recommendations

Immediate:
- Cache frequent queries
- Reduce dense retrieval load by shrinking the candidate set
- Add stricter timeouts and backpressure

For scale:
- Move embedding and retrieval to GPU
- Add horizontal scaling with a load balancer
- Instrument per-component latency to target the slowest steps

---

Test Date: 2026-02-05
System: WSL on Windows (hardware specs not recorded)
Software: Python 3.8, FastAPI, LightGBM, Sentence-Transformers
