"""Exercise restart reconciliation with synthetic exchange responses."""
from datetime import datetime
from unittest.mock import Mock

from auxil.Binance.OrderName import OrderName
from auxil.Reloader import Reloader
from Strategy.PositionStatus import CloseStatus


def test_recover_a_fill_while_another_position_stays_open():
    exchange = Mock()
    first = Mock(bot=exchange, tp_price=1.25)
    second = Mock(bot=exchange, tp_price=1.30)
    positions = {"17": first, "18": second}

    def target(position_id):
        return OrderName(position_id, CloseStatus.TP.status).encode()

    exchange.get_open_orders.return_value = [{"clientOrderId": target("18")}]
    exchange.get_all_orders.return_value = [
        {"clientOrderId": target("17"), "status": "FILLED", "updateTime": 1704067200000},
        {"clientOrderId": target("18"), "status": "NEW"},
    ]

    reloader = Reloader(False, {}, {}, {}, None)
    reloader.check_for_tp_filleds(positions)

    first.limit_got_filled.assert_called_once_with(CloseStatus.TP)
    first.proc.assert_called_once_with(1.25, datetime(2024, 1, 1))
    second.proc.assert_not_called()
    assert positions == {"18": second}
