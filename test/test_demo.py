import json
from pathlib import Path

import pytest

from argsparse import parser
from auxil.API.api import FlaskAPIServer
from demo import replay
from main import Runner


def test_replay_reconciles_without_network(monkeypatch):
    def offline(*args, **kwargs):
        pytest.fail("The demo attempted a network connection")

    monkeypatch.setattr("socket.socket.connect", offline)
    monkeypatch.setattr("socket.getaddrinfo", offline)
    events = replay()
    assert [tx["incomeType"] for tx in events] == [
        "ALLOCATE", "COMMISSION", "REALIZED_PNL", "COMMISSION", "RELEASED"
    ]
    assert float(events[0]["wc"]) == -float(events[-1]["wc"])
    income = sum(float(tx["income"]) for tx in events)
    change = sum(float(tx["wc"]) for tx in events)
    assert income == pytest.approx(change, abs=1e-9)
    assert 1000 + change == pytest.approx(events[-1]["total"], abs=1e-9)


def test_all_examples_use_simulation():
    configs = list(Path("Configs").glob("Config*.json"))
    assert configs
    for path in configs:
        if path.name.endswith(".local.json"):
            continue
        config = json.loads(path.read_text())
        assert config["simulation"] is True
        assert not config["DB"]["connection_str"]


def test_live_config_requires_opt_in(tmp_path):
    path = tmp_path / "live.json"
    path.write_text('{"simulation":false}')
    with pytest.raises(ValueError, match="--live"):
        Runner(path, cli_args=parser.parse_args([]))


def test_api_requires_authentication():
    server = FlaskAPIServer()
    assert server.host == "127.0.0.1"
    with server.app.test_client() as client:
        for route in ["/signaloff", "/signalon", "/config", "/moneymanagerconfig"]:
            assert client.put(route, json={}).status_code == 401
