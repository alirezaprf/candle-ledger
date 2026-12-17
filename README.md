# Candle Ledger

**Python trading engine for simulation, order execution and recovery**

Original development · 27 July 2023 – 4 June 2024

What happens if a take-profit order fills while the trading process is down? How much cash is actually available when several positions share a wallet? We built Candle Ledger to handle these questions across the full life of a trade, from the first price signal to the last ledger entry.

**[Run the engine](#run-the-engine) · [Trace a position](#trace-a-position) · [Recover after a restart](#recover-after-a-restart) · [Tests](#tests)**

### My contribution

I worked on the position lifecycle, capital allocation, transaction accounting and recovery. I authored **242 of the 376 non-merge commits** on the original development branch. That includes 23 of 26 commits to the [position engine](Strategy/CPosition.py), 20 of 24 to the [money manager](auxil/MoneyManagers/CMManager.py) and all eight to the [reloader](auxil/Reloader.py). [Source history and team credits](SOURCES.md#contributors)

## Run the engine

Use Python 3.11 in a virtual environment. From the repository root, run

```sh
python -m pip install -r requirements.txt
python demo.py
```

The [demo](demo.py) sends 5,360 synthetic one-minute candles through the original [Runner](main.py). It forces one entry after the first 5,200 candles so you can inspect a complete position without exchange credentials, MongoDB or network access. The prices are fictional and the result is an accounting example.

## Trace a position

The wallet starts with **1,000 units**. Opening a position reserves 6.290680 units. Closing it returns that capital. The ledger records the transfer separately from income so the released capital never counts as profit.

| Event | Income | Wallet change | Recorded total |
| --- | ---: | ---: | ---: |
| Allocate | 0.000000 | −6.290680 | 993.706175 |
| Opening commission | −0.003145 | −0.003145 | 993.706175 |
| Realized P&L | +0.018920 | +0.018920 | 1000.015775 |
| Closing commission | −0.001262 | −0.001262 | 1000.014513 |
| Release | 0.000000 | +6.290680 | 1000.014513 |

The wallet ends at **1,000.014513**. Rows can share a total because a single balance update can produce several entries. The [reconciliation test](test/test_demo.py) checks that the allocation and release cancel, then compares total income, wallet changes and the closing balance before rounding.

## Recover after a restart

Consider two positions, `17` and `18`. MongoDB still lists both as open. The exchange only lists an open take-profit order for `18`.

1. The [reloader](auxil/Reloader.py) restores unfinished positions and looks for missing orders.
2. It checks exchange order history for a confirmed fill. The [client order ID](auxil/Binance/OrderName.py) encodes the position and the order’s purpose.
3. For the confirmed fill on `17`, the engine processes the stored target price at the exchange update time. Position `18` stays open.

The [recovery test](test/test_recovery.py) recreates this case with simulated exchange responses. Recovery depends on the fill being present in the order history returned by the exchange.

## Inside the engine

| Component | Responsibility |
| --- | --- |
| [Candle feed](Signal/Candler.py) and [signals](Signal/SignalModels.py) | Feed rolling price windows from a local CSV or the Binance market data client into signal evaluation. |
| [Position manager](auxil/PosManager.py) and [position state](Strategy/CPosition.py) | Advance multiple positions on each update, track entry levels and handle targets, stops and time limits. |
| [Capital allocation](auxil/MoneyManagers/CMManager.py) and [transactions](auxil/MoneyManagers/Transactions.py) | Check available funds by level, apply market and limit fees, distribute balances and record wallet movements. |
| [Exchange events](auxil/Binance/Event.py) and [orders](auxil/Binance/Bot.py) | Submit and cancel orders, receive fill notifications and track funding fees. |
| [Persistence](db/mongo.py) and [recovery](auxil/Reloader.py) | Store positions, manager state and transactions, then reconcile outstanding orders on startup. |
| [Flask API](auxil/API/api.py) and [Telegram](auxil/tg/) | Inspect candle freshness, pause new signals and deliver operational notifications. |

## Tests

```sh
python -m pip install -r requirements-test.txt
python -m pytest -q -rs
```

| Suite | Passing tests |
| --- | ---: |
| [Money management](test/test_MoneyManager.py) | 51 |
| Storage, replay, recovery and configuration checks | 7 |
| Additional position, signal and take-profit cases with the original datasets | 36 |

**58 tests run from a clean checkout.** [GitHub Actions](https://github.com/alirezaprf/candle-ledger/actions/workflows/test.yml) runs them and the demo on Python 3.11. All **94 tests** passed locally with the original data. Three modules skip when those CSVs are absent. Storage tests use an in-memory MongoDB substitute.

## Release notes

All five [configurations](Configs/) default to simulation. Running `main.py` separately requires a matching candle file. **The live adapters can place real orders.** They require explicit live opt-in and separate credentials. Live services were outside the release tests.

The [notebooks](notebooks/) and [early experiment harness](test/test_xMain.py) document earlier interfaces. Credentials, account data, deployment settings and historical datasets stay private. The offline demo and recovery test were added for publication.

[MIT license](LICENSE)
