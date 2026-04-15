# Agentic Stock Trader Advisor Documentation

Welcome to the project documentation site. This wiki-style site is organized for both new contributors and maintainers.

## Start here

- **New to the repo?** Read [Setup Guide](GETTING_STARTED.md).
- **Want to run code quickly?** Read [Run and Test Guide](RUN_AND_TEST.md).
- **Want a full map of modules and responsibilities?** Read [Codebase Guide](CODEBASE_GUIDE.md).
- **Want to publish this docs site?** Read [Deploy Docs Website](DEPLOY_DOCS_WEBSITE.md).

## Documentation map

### Onboarding and operations

1. [Setup Guide](GETTING_STARTED.md)
2. [Run and Test Guide](RUN_AND_TEST.md)
3. [Deploy Docs Website](DEPLOY_DOCS_WEBSITE.md)

### System and architecture references

- [Architecture](ARCHITECTURE.md)
- [Agent Components](AGENT_COMPONENTS.md)
- [Strategy and Risk](STRATEGY_AND_RISK.md)
- [Operations Runbook](OPERATIONS.md)
- [Event Memory](EVENT_MEMORY.md)
- [IBKR Integration](IBKR_INTEGRATION.md)
- [Evaluation](EVALUATION.md)
- [Implementation Master Plan](IMPLEMENTATION_MASTER_PLAN.md)

## Project constraints enforced in code

- Max watchlist size: **30**
- Daily scanner add limit: **2 symbols/day**
- Max deep-dive re-query loop: **3 rounds/symbol**
- Exact full recompute trigger phrase: **`Refresh!!`**

## Recommendation policy

Every recommendation must include:

- Recommendation class (`Buy / Sell / Hold / Wait / Hedge`)
- Confidence score
- Key drivers
- Invalidation condition
