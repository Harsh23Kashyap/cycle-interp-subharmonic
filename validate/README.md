# validate

`validate_eval.py`: an independent check of results/eval/. It does not import the producer code. It regenerates each signal's parameters and original band levels from its seed, checks cohort order and membership, finiteness and key counts, recomputes every summary value within 1e-9, and confirms that planted corruptions are rejected.

```
environment/.venv/bin/python -B validate/validate_eval.py results/eval/rows.jsonl results/eval/summary.json "$(mktemp -d)/validation.json"
```

With no arguments it reads results/eval/ and writes results/extension-validation.json.
