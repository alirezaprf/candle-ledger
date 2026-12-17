# Candle Ledger

**Python trading engine for simulation, order execution and recovery**

<img src="docs/icons/python.svg" width="22" height="22" alt=""> Python &nbsp; <img src="docs/icons/pandas.svg" width="22" height="22" alt=""> pandas &nbsp; <img src="docs/icons/numpy.svg" width="22" height="22" alt=""> NumPy &nbsp; <img src="docs/icons/mongodb.svg" width="22" height="22" alt=""> MongoDB &nbsp; <img src="docs/icons/flask.svg" width="22" height="22" alt=""> Flask &nbsp; <img src="docs/icons/binance.svg" width="22" height="22" alt=""> Binance

Original development · 27 July 2023 – 4 June 2024

What happens if a take-profit order fills while the trading process is down? How much cash is available when several positions share a wallet? We built Candle Ledger to handle both problems, from the first price signal to the last ledger entry.

[Run locally](#run-the-engine) · [Architecture](#architecture) · [Ledger replay](#trace-a-position) · [Restart recovery](#recover-after-a-restart) · [Operations](#operations) · [Tests](#tests)

### My contribution

I authored **242 of 376 non-merge commits** on the original development branch. My work included 23 of 26 commits to the [position engine](Strategy/CPosition.py), 20 of 24 to the [money manager](auxil/MoneyManagers/CMManager.py) and all eight to the [reloader](auxil/Reloader.py). I also set up structured JSON logging for Datadog. [Team credits and counting method](SOURCES.md#contributors)

## Run the engine

Use Python 3.11 in a virtual environment and run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python demo.py
```

The [demo](demo.py) sends 5,360 synthetic one-minute candles through the original [Runner](main.py#L364). It forces one entry after the first 5,200 candles so you can inspect a full position without an exchange account, database or network connection. The figures below illustrate accounting on fictional prices.

## Architecture

The [candle feed](Signal/Candler.py) reads local CSVs or retrieves candles over REST. Both modes use the same [position manager](auxil/PosManager.py) and accounting code. In live mode, [WebSockets](auxil/Binance/Event.py) deliver prices, order fills and funding updates. The [order adapter](auxil/Binance/Bot.py) submits and cancels orders.

```mermaid
flowchart LR
    csv["Local CSV"] --> feed["Candle feed"]
    api["Binance REST"] --> feed
    feed --> engine("Runner<br/>Signals and positions")
    ws["Binance WebSockets"] --> engine
    engine --> orders["Live orders"]
    engine --> wallet["Wallet and ledger"]
    engine --> db[("MongoDB")]

    classDef source fill:#edf3fa,stroke:#7796bc,color:#153353
    classDef core fill:#163452,stroke:#163452,color:#ffffff
    classDef output fill:#e7f6f1,stroke:#4a9585,color:#144d46
    class csv,api,feed,ws source
    class engine core
    class orders,wallet,db output
```

| Decision | How the engine makes it |
| --- | --- |
| When to open | The [signal model](Signal/SignalModels.py) compares a rolling measure of candle movement with a historical percentile. The threshold is shifted by one candle so the current observation stays out of its own baseline. |
| How much to reserve | The [money manager](auxil/MoneyManagers/CMManager.py#L144) checks that the level can cover the entry, estimated commission and a 0.1% buffer. |
| Where to set a target | The [optional adaptive target](auxil/TpLive/tplive_len10.py) matches historical windows by average candle range over ten bars. It uses subsequent 100-bar highs or lows from those historical windows to estimate a target. |
| How to exit | The [position engine](Strategy/CPosition.py#L390) tracks entry levels, price targets, stops and time limits. [Order states](Strategy/PositionStatus.py) distinguish market exits from limit fills. |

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

### What happens when a funding fee arrives?

The [Binance user stream](auxil/Binance/Event.py) collects funding updates. The [runner](main.py#L217) passes the accumulated amount to the [money manager](auxil/MoneyManagers/CMManager.py#L66). For a charge of **7 units**, the [offline test](test/test_operations.py) starts with 2 in the profit wallet and 3 in reserve. The manager draws the remaining 2 from level two and records a single `FUNDING_FEE` entry for −7.

## Recover after a restart

An order missing from the open list may have filled or been cancelled. The [reloader](auxil/Reloader.py) checks for a confirmed fill before applying the exit.

```mermaid
sequenceDiagram
    participant DB as MongoDB
    participant R as Reloader
    participant X as Binance
    R->>DB: Load unfinished positions
    DB-->>R: Positions 17 and 18
    R->>X: List open orders
    X-->>R: Target for 18 only
    R->>X: Check order history for 17
    X-->>R: Filled, with exchange update time
    R->>R: Process target for 17
    Note over R: Keep 18 open
```

The [client order ID](auxil/Binance/OrderName.py) encodes the position and the order’s purpose. In the [recovery test](test/test_recovery.py), position `17` closes at its stored target using the exchange update time. Position `18` remains open. Recovery depends on the fill being present in the returned order history.

### When the balances disagree

On restart with an open position, the [wallet check](main.py#L154) compares the exchange balance with available funds plus the estimated value of the open position after fees. A difference above **1.2%** triggers a balance adjustment, pauses new signals and alerts the operator.

The [two test cases](test/test_operations.py) start from the same internal estimate of 1,099.95 units. A 10-unit gap leaves signals enabled. A 20-unit gap triggers a `REALIGN` entry and pauses new signals.

## Operations

| Integration | What it does |
| --- | --- |
| <img src="docs/icons/datadog.svg" width="22" height="22" alt=""> Datadog | The original configuration directed [structured JSON logs](auxil/logist.py) to a file under `/var/log/datadog/`. Each record includes a [millisecond timestamp](auxil/fmt/logformatter.py), log level and source location. Position events can carry the position ID and price. The public configuration uses a local log file in live mode and skips file logging in simulation. |
| Flask | The [control API](auxil/API/api.py) reports candle freshness and signal status. Authenticated requests can pause and resume new signals without stopping the process. |
| MongoDB | The [persistence layer](db/mongo.py) saves unfinished positions, wallet state and transactions. The live runner also records balance snapshots every 30 minutes. |
| <img src="docs/icons/telegram.svg" width="22" height="22" alt=""> Telegram | A [background queue](auxil/tg/tg.py) sends topic-specific alerts and retries delivery. A separate [audit tool](live_test.py) compares closed positions with historical candles and flags discrepancies in prices, volumes or exit conditions. |

## Tests

```sh
python -m pip install -r requirements-test.txt
python -m pytest -q -rs
```

| Suite | Passing tests |
| --- | ---: |
| [Money management](test/test_MoneyManager.py) | 51 |
| Storage, replay, recovery and configuration | 7 |
| [Wallet checks, funding and JSON logging](test/test_operations.py) | 4 |
| Additional position, signal and take-profit cases with the original datasets | 36 |

<img src="docs/icons/pytest.svg" width="22" height="22" alt=""> pytest runs **62 tests** from a clean checkout. [<img src="docs/icons/githubactions.svg" width="22" height="22" alt=""> GitHub Actions](https://github.com/alirezaprf/candle-ledger/actions/workflows/test.yml) runs the suite and demo on Python 3.11. All **98 tests** passed locally with the original data. Three modules skip when those CSVs are absent. Storage tests use an in-memory MongoDB substitute.

## Release notes

All five [configurations](Configs/) default to simulation. Running `main.py` separately requires a matching candle file. **The live adapters can place real orders.** They require explicit live opt-in and separate credentials. The release tests use simulated exchange responses and do not connect to live services or a Datadog Agent.

The [notebooks](notebooks/) and [early experiment harness](test/test_xMain.py) document earlier interfaces. Credentials, account data, deployment settings and historical datasets stay private. The offline demo, recovery test and operations tests were added for publication.

[MIT license](LICENSE) · [Icon credits](docs/icons/README.md)
