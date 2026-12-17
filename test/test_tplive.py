from pathlib import Path

import pytest


for dataset in ('Data/FMatic_2020_10_22__2022_09_13.csv', 'Data/TP_Matic40.csv', 'Data/TP_Matic50.csv', 'Data/TP_Matic60.csv'):
    if not Path(dataset).is_file():
        pytest.skip(f"Original dataset absent: {dataset}", allow_module_level=True)


from auxil.TpLive.tplive_len10 import tplive_len10 as tplive
from pytest import approx
import pandas as pd
candles = pd.read_csv("Data/FMatic_2020_10_22__2022_09_13.csv", parse_dates=['date'])
tp40 = pd.read_csv("Data/TP_Matic40.csv")
tp50 = pd.read_csv("Data/TP_Matic50.csv")
tp60 = pd.read_csv("Data/TP_Matic60.csv")

percentile_to_source = {
    40 : tp40,
    50 : tp50,
    60 : tp60,
}

def test_tp1():
    test_case = {"train_period": 14400, "is_long": True, "percentile": 40, "date": "5/1/2022 4:35"}

    d = test_case["date"]
    can = candles[candles.date<=d]
    tpl = tplive(is_long=test_case["is_long"], dataframe=can, train_period=test_case["train_period"])
    G = tpl.get_tp(test_case["percentile"])

    source_tp = percentile_to_source[test_case["percentile"]]

    assert G == approx(source_tp[source_tp.date==test_case["date"]].tp.values[0],rel=1e-5)

def test_tp2():
    test_case = {"train_period": 14400, "is_long": True, "percentile": 50, "date": "5/1/2022 4:35"}

    d = test_case["date"]
    can = candles[candles.date<=d]
    tpl = tplive(is_long=test_case["is_long"], dataframe=can, train_period=test_case["train_period"])
    G = tpl.get_tp(test_case["percentile"])

    source_tp = percentile_to_source[test_case["percentile"]]

    assert G == approx(source_tp[source_tp.date==test_case["date"]].tp.values[0],rel=1e-5)

def test_tp3():
    test_case = {"train_period": 14400, "is_long": True, "percentile": 60, "date": "11/3/2020 4:35"}

    d = test_case["date"]
    can = candles[candles.date<=d]
    tpl = tplive(is_long=test_case["is_long"], dataframe=can, train_period=test_case["train_period"])
    G = tpl.get_tp(test_case["percentile"])

    source_tp = percentile_to_source[test_case["percentile"]]

    assert G == approx(source_tp[source_tp.date==test_case["date"]].tp.values[0],rel=1e-5)

def test_tp4():
    test_case = {"train_period": 14400, "is_long": True, "percentile": 40, "date": "5/2/2022 10:35"}

    d = test_case["date"]
    can = candles[candles.date<=d]
    tpl = tplive(is_long=test_case["is_long"], dataframe=can, train_period=test_case["train_period"])
    G = tpl.get_tp(test_case["percentile"])

    source_tp = percentile_to_source[test_case["percentile"]]

    assert G == approx(source_tp[source_tp.date==test_case["date"]].tp.values[0],rel=1e-5)