# Source snapshots

The development branch contains work from July 2023 to June 2024. The table gives the last source change for each imported file. A name here identifies the author of that change. Many files have multiple contributors.

| Source date | Git author | Files |
|---|---|---|
| 2023-10-12 | Alireza Prf | `version.py` |
| 2023-10-15 | Benji | `Strategy/read_me.txt` |
| 2023-11-01 | s.a.hashemi | `auxil/TpLive/tplive_len10.py` |
| 2023-12-14 | Alireza Prf | `test/test_tplive.py` |
| 2024-01-28 | alirezaprf | `Signal/SignalModels.py`, `auxil/Binance/OrderName.py` |
| 2024-02-09 | alirezaprf | `notebooks/base_code_final.ipynb`, `notebooks/ph1.ipynb`, `notebooks/ph2.ipynb`, `notebooks/sim_main.ipynb` |
| 2024-02-16 | alirezaprf | `Strategy/PositionStatus.py` |
| 2024-02-20 | Benji | `test/test_xMain.py` |
| 2024-02-28 | alirezaprf | `Configs/CompoundConfig.py` |
| 2024-02-29 | alirezaprf | `test/test_MoenyManager_save.py`, `test/test_signal.py` |
| 2024-03-04 | alirezaprf | `auxil/MoneyManagers/Basic.py` |
| 2024-03-07 | alirezaprf | `auxil/__init__.py`, `auxil/fmt/logformatter.py` |
| 2024-03-07 | alirezaprf | `auxil/MoneyManagers/Transactions.py` |
| 2024-03-07 | alirezaprf | `auxil/tg/__init__.py` |
| 2024-03-07 | alirezaprf | `requirements.txt` |
| 2024-03-07 | alirezaprf | `auxil/MagManagers/Mag.py`, `test/test_MagManager_save.py`, `test/test_MoneyManager.py`, `test/test_Position.py` |
| 2024-03-09 | alirezaprf | `Signal/Candler.py` |
| 2024-03-23 | alirezaprf | `Configs/Config1000.json` |
| 2024-03-23 | alirezaprf | `auxil/tg/Mtemplates.py` |
| 2024-03-23 | alirezaprf | `auxil/API/api.py` |
| 2024-03-24 | alirezaprf | `auxil/MoneyManagers/CMManager.py` |
| 2024-04-07 | alirezaprf | `db/MongoClinetFT.py` |
| 2024-04-07 | alirezaprf | `db/mongo.py` |
| 2024-04-07 | alirezaprf | `Configs/Config3000.json` |
| 2024-04-07 | alirezaprf | `auxil/decorators.py` |
| 2024-04-25 | s.a.hashemi | `auxil/utils.py` |
| 2024-04-27 | s.a.hashemi | `Configs/Config100_ProcTest.json` |
| 2024-04-29 | alirezaprf | `auxil/Reloader.py` |
| 2024-05-01 | Alireza Prf | `Strategy/CPosition.py` |
| 2024-05-01 | Alireza Prf | `auxil/Binance/Bot.py`, `auxil/Binance/Event.py`, `auxil/logist.py` |
| 2024-05-06 | s.a.hashemi | `auxil/PosManager.py`, `main.py` |
| 2024-05-06 | s.a.hashemi | `Configs/Config_ProcOFFLiveTest.json` |
| 2024-05-21 | s.a.hashemi | `Configs/Config_9000.json` |
| 2024-05-21 | s.a.hashemi | `auxil/tg/tg.py` |
| 2024-06-03 | s.a.hashemi | `auxil/live_check.py` |
| 2024-06-03 | s.a.hashemi | `live_test.py` |
| 2024-06-04 | ali_hashemi3877 | `argsparse.py` |

## How the dates were recovered

The original development history spans 27 July 2023 to 4 June 2024. The table covers the files present at the chosen branch tip. Each import uses the author date of the source change that supplied that file. The Git committer date records the later import. These commits reconstruct the final snapshot. Earlier intermediate versions remain private because the original history included sensitive settings.

The original Git author names include alirezaprf, Alireza Prf, s.a.hashemi, Fatemeh, Benji, Ali, ali_hashemi3877, Fatemeh Rafiee, samet and seyed ali hashemi. Some contributors used more than one name.

## Contribution counts

The README counts non-merge commits on the original development branch through 4 June 2024. The two author names alirezaprf and Alireza Prf account for 242 of 376 commits. File-level counts use the same filter for each path. A commit can touch several files. The counts describe authorship of changes, not exclusive ownership of the modules.

## Publication changes

- Removed embedded credentials and account event examples, cleared notebook outputs and replaced machine-specific paths.
- Set the example configurations to simulation and moved optional credentials to environment variables. Replaced the original CI workflow and database test setup.
- Added a synthetic replay and checks for ledger reconciliation, live opt-in and API authentication.
- Updated older test inputs for the transaction timestamp and scalar opening balance. Adjusted the affected position assertions for separately recorded opening fees and upward rounding of long targets. The accounting formulas were left intact.
- Left out the database deletion utility, a credentials-related scratch script, historical input files and private deployment settings.
