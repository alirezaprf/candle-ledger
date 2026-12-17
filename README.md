# Candle Ledger

**Original development · 27 July 2023 – 4 June 2024**

A Python trading system we built to process candles, manage positions and track where the balance goes. The same runner handles simulation and live integrations. The quickest way to see it work is to follow one position through the ledger.

## Run locally

Use Python 3.11 in a virtual environment. The demo builds 5,360 synthetic one-minute candles in a temporary directory. It needs no exchange account, API keys, database or downloads after installation.

```sh
python -m pip install -r requirements.txt
python demo.py
```

[demo.py](demo.py) passes the candles through the original [Runner](main.py). It forces one entry at the first full window so the position and fee logic run every time. This example tests accounting on fictional prices. It does not measure strategy performance.

| Event | Income | Wallet change | Recorded total |
| --- | ---: | ---: | ---: |
| Allocate | 0.000000 | −6.290680 | 993.706175 |
| Opening commission | −0.003145 | −0.003145 | 993.706175 |
| Realized P&L | +0.018920 | +0.018920 | 1000.015775 |
| Closing commission | −0.001262 | −0.001262 | 1000.014513 |
| Release | 0.000000 | +6.290680 | 1000.014513 |

The allocation returns in full on release. The remaining change is the realized P&L minus both commissions. Some rows share a total because the manager records several events for one balance update. [The replay test](test/test_demo.py) checks that the wallet changes reconcile with the final balance before rounding.

## Follow the code

| Stage | Source |
| --- | --- |
| Read each candle window and evaluate signals | [Candler](Signal/Candler.py) · [Signal models](Signal/SignalModels.py) |
| Track entries, levels, targets and closure | [Position](Strategy/CPosition.py) · [Status](Strategy/PositionStatus.py) |
| Allocate funds, charge fees and release balances | [Money manager](auxil/MoneyManagers/CMManager.py) · [Transactions](auxil/MoneyManagers/Transactions.py) |
| Save state and reload positions | [MongoDB](db/mongo.py) · [Reloader](auxil/Reloader.py) |
| Connect external services | [Binance](auxil/Binance/) · [Flask API](auxil/API/api.py) · [Telegram](auxil/tg/) |

## Tests

```sh
python -m pip install -r requirements-test.txt
python -m pytest -q -rs
```

The public suite runs **57 tests**. Storage tests use an in-memory MongoDB substitute. Three modules skip when the original CSVs are absent. Those modules add 36 tests for positions, signals and take-profit calculations. The historical [experiment harness](test/test_xMain.py) and [notebooks](notebooks/) reference earlier interfaces and are kept for context.

## Scope of this release

All five [configurations](Configs/) default to simulation. The demo supplies its own input. Running the main application separately requires a matching candle file. The live adapters can place real orders and were **not tested against live services**. They require separate configuration and an explicit live opt-in in the runner. The local API binds to loopback by default.

This is a team project. The [source record](SOURCES.md) lists the original file dates and contributors. The public import excludes account data, credentials, historical datasets and deployment settings. The demo and offline test setup were added for publication.

[MIT license](LICENSE)
