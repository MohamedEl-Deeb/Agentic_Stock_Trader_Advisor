# Agentic_Stock_Trader_Advisor

An agentic system that uses quant and traditional strategies to advise users with risk-aware trade recommendations.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install pytest
pytest
```

## Run a sample query

```bash
python - <<'PY'
from trader_advisor.app import handle_query
print(handle_query("What should I do with SPY?", symbol="SPY"))
PY
```

## Documentation website (wiki style)

The project includes a MkDocs-based documentation site.

```bash
pip install mkdocs mkdocs-material
mkdocs serve
```

- Local URL: `http://127.0.0.1:8000`
- Static build output: `site/` via `mkdocs build`

Primary onboarding docs:

- `docs/GETTING_STARTED.md`
- `docs/RUN_AND_TEST.md`
- `docs/CODEBASE_GUIDE.md`
- `docs/DEPLOY_DOCS_WEBSITE.md`
