"""Performance benchmarking"""
import time
import httpx
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import psutil
import os

class PerformanceBenchmark:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.process = psutil.Process(os.getpid())
    
    def index_items(self, items, num_items=None):
        """Index items in API"""
        if num_items:
            items = items[:num_items]
        
        print(f"Indexing {len(items)} items...")
        response = httpx.post(
            f"{self.base_url}/items/bulk",
            json={'items': items},
            timeout=120.0
        )
        response.raise_for_status()
        
        response = httpx.post(
            f"{self.base_url}/reindex",
            timeout=600.0
        )
        response.raise_for_status()
        print("✓ Indexing complete")
    
    def benchmark(self, queries, concurrency: int, duration: int = 30):
        """Run benchmark"""
        print(f"\nBenchmarking: concurrency={concurrency}, duration={duration}s")
        
        latencies = []
        errors = 0
        start_time = time.time()
        request_count = 0
        
        cpu_samples = []
        mem_samples = []
        
        def make_request(query):
            nonlocal errors
            try:
                req_start = time.time()
                response = httpx.get(
                    f"{self.base_url}/search",
                    params={'q': query, 'k': 20},
                    timeout=10.0
                )
                latency = (time.time() - req_start) * 1000
                
                if response.status_code == 200:
                    return latency
                else:
                    errors += 1
                    return None
            except:
                errors += 1
                return None
        
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            while time.time() - start_time < duration:
                batch_queries = [np.random.choice(queries) for _ in range(concurrency)]
                
                futures = [executor.submit(make_request, q) for q in batch_queries]
                
                for future in futures:
                    latency = future.result()
                    if latency:
                        latencies.append(latency)
                        request_count += 1
                
                cpu_samples.append(self.process.cpu_percent())
                mem_samples.append(self.process.memory_info().rss / 1024 / 1024)
        
        total_time = time.time() - start_time
        latencies = np.array(latencies) if latencies else np.array([0.0])
        
        return {
            'concurrency': concurrency,
            'duration': total_time,
            'total_requests': request_count,
            'errors': errors,
            'requests_per_second': request_count / total_time if total_time > 0 else 0,
            'latency_min_ms': float(np.min(latencies)) if len(latencies) > 0 else 0.0,
            'latency_mean_ms': float(np.mean(latencies)) if len(latencies) > 0 else 0.0,
            'latency_median_ms': float(np.median(latencies)) if len(latencies) > 0 else 0.0,
            'latency_p95_ms': float(np.percentile(latencies, 95)) if len(latencies) > 0 else 0.0,
            'latency_p99_ms': float(np.percentile(latencies, 99)) if len(latencies) > 0 else 0.0,
            'latency_max_ms': float(np.max(latencies)) if len(latencies) > 0 else 0.0,
            'cpu_mean': float(np.mean(cpu_samples)) if cpu_samples else 0.0,
            'cpu_max': float(np.max(cpu_samples)) if cpu_samples else 0.0,
            'mem_mean_mb': float(np.mean(mem_samples)) if mem_samples else 0.0,
            'mem_max_mb': float(np.max(mem_samples)) if mem_samples else 0.0
        }
    
    def run_full_benchmark(self, items, queries, index_sizes, concurrency_levels):
        """Run full benchmark matrix"""
        results = []
        
        for index_size in index_sizes:
            print(f"\n{'='*60}")
            print(f"Index size: {index_size}")
            print(f"{'='*60}")
            
            # Reindex with specified size
            self.index_items(items, num_items=index_size)
            
            for concurrency in concurrency_levels:
                result = self.benchmark(queries, concurrency, duration=30)
                result['index_size'] = index_size
                results.append(result)
                
                print(f"  {concurrency} concurrent: "
                      f"{result['requests_per_second']:.1f} req/s, "
                      f"P95: {result['latency_p95_ms']:.1f}ms")
        
        return results
