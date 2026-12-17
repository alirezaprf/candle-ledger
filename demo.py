"""Run one deterministic position through the original simulation loop."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from tabulate import tabulate

from argsparse import parser
from main import Runner


def sample_candles():
    x = np.arange(5360)
    close = 0.80 + 0.013 * np.sin(x / 17) + 0.006 * np.cos(x / 31)
    return pd.DataFrame({
        "date": pd.date_range("2024-01-01", periods=len(x), freq="min"),
        "open": np.r_[close[0], close[:-1]],
        "high": close + 0.002,
        "low": close - 0.002,
        "close": close,
        "volume": 100 + x % 7,
    })


def replay():
    template = Path(__file__).parent / "Configs" / "Config1000.json"
    config = json.loads(template.read_text(encoding="utf-8"))
    config["simulation"] = True
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        config["Candler"].update(symbol="DEMO", back_window=5200,
                                 data_path=folder.as_posix() + "/")
        sample_candles().to_csv(folder / "FDEMO_1m.csv", index=False)
        path = folder / "simulation.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        # The existing --rs switch forces a V3_2 entry on the first window.
        args = parser.parse_args(["--simulation", "--rs", "-c", str(path)])
        runner = Runner(str(path), tqdm_verbose=False, cli_args=args)
        return runner.moneymanager_obj.auditor.get_transactions()


if __name__ == "__main__":
    rows = [(tx["incomeType"], tx["income"], tx["wc"], tx["total"]) for tx in replay()]
    print(tabulate(rows, headers=["Event", "Income", "Wallet change", "Recorded total"],
                   floatfmt=".6f"))
