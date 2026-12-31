# Benchmarks

The benchmark harness runs small, deterministic scenarios against the Python application and reports mean, median, minimum, and maximum latency.

```bash
python benchmarks/comparison.py --iterations 100 --output benchmarks/results/current.json
python benchmarks/report.py benchmarks/results/current.json
```

Scenarios live in `scenarios/`; reusable inputs live in `datasets/`. Results are written to `benchmarks/results/` and are intentionally ignored by Git.
