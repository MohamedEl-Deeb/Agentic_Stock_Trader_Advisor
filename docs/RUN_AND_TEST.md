# Run and Test Guide

This project currently exposes a Python entrypoint-style function rather than a full CLI daemon.

## 1) Run a sample advisor query

```bash
python - <<'PY'
from trader_advisor.app import handle_query

result = handle_query("What should I do with SPY?", symbol="SPY")
print(result)
PY
```

## 2) Trigger full recompute path

The exact phrase `Refresh!!` routes the pipeline to full recompute mode.

```bash
python - <<'PY'
from trader_advisor.app import handle_query

result = handle_query("Refresh!!", symbol="SPY")
print(result["mode"])  # full_recompute
PY
```

## 3) Run tests

```bash
pytest
```

## 4) Build and run the docs website locally

```bash
mkdocs serve
```

Open the local docs site at `http://127.0.0.1:8000`.

## 5) Build static docs site for hosting

```bash
mkdocs build
```

Generated output is placed under `site/`.
