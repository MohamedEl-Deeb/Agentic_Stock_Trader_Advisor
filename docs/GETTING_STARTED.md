# Setup Guide

This guide explains how to set up a local development environment for `Agentic_Stock_Trader_Advisor`.

## 1) Prerequisites

- Python **3.10+**
- `pip`
- `git`

## 2) Clone and enter the repo

```bash
git clone <your-repo-url>
cd Agentic_Stock_Trader_Advisor
```

## 3) Create and activate a virtual environment

### macOS/Linux

```bash
python -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

## 4) Install package in editable mode

```bash
pip install -e .
```

## 5) Install developer/documentation dependencies

```bash
pip install pytest mkdocs mkdocs-material
```

## 6) Verify installation

```bash
python -c "import trader_advisor; print('ok')"
pytest
```

## 7) Runtime configuration via environment variables

The runtime config loader supports these environment variables:

- `MAX_WATCHLIST_SIZE` (default: `30`)
- `SCANNER_DAILY_ADD_LIMIT` (default: `2`)
- `MAX_REQUERY_ROUNDS` (default: `3`)
- `FULL_REFRESH_PHRASE` (default: `Refresh!!`)
- `IBKR_ENABLE_TRADING` (default: `false`)

Example:

```bash
export MAX_WATCHLIST_SIZE=30
export SCANNER_DAILY_ADD_LIMIT=2
export MAX_REQUERY_ROUNDS=3
export FULL_REFRESH_PHRASE="Refresh!!"
export IBKR_ENABLE_TRADING=false
```
