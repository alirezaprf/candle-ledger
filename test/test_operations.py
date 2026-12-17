"""Check the operating controls without connecting to an exchange or a log collector."""

import json
import logging
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

import pytest

from auxil.fmt.logformatter import MillisecondJsonFormatter
from auxil.logist import LOGGING_CONFIG
from auxil.MoneyManagers.CMManager import CMManager
from main import Runner


@pytest.fixture
def wallet():
    path = Path(__file__).resolve().parents[1] / "Configs" / "Config1000.json"
    settings = json.loads(path.read_text(encoding="utf-8"))
    return CMManager(simulation=True, **settings["Money_Manager"])


@pytest.mark.parametrize("gap, should_pause", [(10, False), (20, True)])
def test_wallet_check_on_restart(wallet, gap, should_pause, monkeypatch):
    # Skip Runner.__init__, which starts the event loop and external services.
    runner = Runner.__new__(Runner)
    runner.simulation = False
    runner.moneymanager_obj = wallet
    runner.Configs = {"signal_allowed": True}
    runner.posManager = Mock()
    runner.posManager.all_coins.return_value = 1
    runner.binance = Mock()
    runner.binance.get_current_price.return_value = 100
    # 1,000 in the wallet plus one coin valued at 100 less a 0.05% market fee.
    runner.binance.get_futures_wallet_balance.return_value = 1099.95 - gap
    notify = Mock()
    monkeypatch.setattr("main.tg.msg", notify)

    runner.wlt_realign(in_reload=True)

    assert runner.Configs["signal_allowed"] is (not should_pause)
    events = wallet.auditor.get_transactions()
    if should_pause:
        assert [event["incomeType"] for event in events] == ["REALIGN"]
        assert wallet.get_current_money() == pytest.approx(1000 - gap)
        assert any("Signal OFF" in call.args[0] for call in notify.call_args_list)
    else:
        assert not events
        assert wallet.get_current_money() == 1000
        notify.assert_not_called()


def test_funding_charge_uses_profit_then_reserve_then_level_two(wallet):
    wallet.profit_wallet = 2
    wallet.auxiliary_wallet = 3
    before = wallet.get_current_money()
    levels = wallet.limits.copy()

    wallet.funding_fee_allocate(datetime(2024, 1, 1), funding_fee=7)

    assert wallet.profit_wallet == wallet.auxiliary_wallet == 0
    assert wallet.limits == [levels[0], levels[1], levels[2] - 2]
    event, = wallet.auditor.get_transactions()
    assert event["incomeType"] == "FUNDING_FEE"
    assert float(event["wc"]) == -7
    assert event["total"] == pytest.approx(before - 7)


def test_json_event_keeps_millisecond_time_and_position_id():
    config = LOGGING_CONFIG["formatters"]["json_formatter"]
    formatter = MillisecondJsonFormatter(config["format"])
    record = logging.LogRecord("ledger", logging.INFO, "engine.py", 42, "open_new", (), None)
    record.created = 1704067200.125
    record.pid = "17"

    event = json.loads(formatter.format(record))

    assert event["timestamp"] == 1704067200125
    assert event["message"] == "open_new"
    assert event["pid"] == "17"
