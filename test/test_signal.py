from pathlib import Path

import pytest


for dataset in ('Data/FMatic_2020_10_22__2022_09_13.csv',):
    if not Path(dataset).is_file():
        pytest.skip(f"Original dataset absent: {dataset}", allow_module_level=True)


from auxil.MoneyManagers.CMManager import CMManager
from Signal.SignalModels import Signal
from pytest import approx
import pandas as pd
candles = pd.read_csv("Data/FMatic_2020_10_22__2022_09_13.csv", parse_dates=['date'])


def test_signal1():
    test_cases = [
        # sig 3-2 both, is sig and is not sig
        {"limits": [0.25, 0.5, 0.1, 0.15], "is_signal": [('NO', 17148), ('NO', 17149), ('NO', 17150), ('NO', 17151), ('NO', 17152), ('V3_2', 17153), ('NO', 17154)],
            "for": [17148, 17155], "last": False},
    ]

    for tc in test_cases:
        money_manager = CMManager(**{
            "levels_limit": tc["limits"],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})
        try:
            money_manager.limits[0] = tc["lvl0"]
        except KeyError:
            pass
        sig = Signal(80, 400, 2000, 1.01, 1.2, 720, 1440*3, 0.99, 180, 2/3)
        sign = []
        for i in range(tc["for"][0], tc["for"][1]):
            tmp = candles[i-5041: i]
            sign.append((sig.detect(tmp, money_manager), i))
        print(sign)
        if tc["last"]:
            assert sign[-7:] == tc["is_signal"]
        else:
            assert sign == tc["is_signal"]


def test_signal2():
    test_cases = [
        # sig stt, without checking ignore
        {"limits": [0.25, 0.5, 0.1, 0.15], "is_signal": [('NO', 37312), ('NO', 37313), ('NO', 37314), ('NO', 37315), ('NO', 37316), ('NO', 37317), ('STT', 37318), ("STT", 37319)],
            "for": [37312, 37320], "last": False},

    ]

    for tc in test_cases:
        money_manager = CMManager(**{
            "levels_limit": tc["limits"],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})
        try:
            money_manager.limits[0] = tc["lvl0"]
        except KeyError:
            pass
        sig = Signal(80, 400, 2000, 1.01, 1.2, 720, 1440*3, 0.99, 180, 2/3)
        sign = []
        for i in range(tc["for"][0], tc["for"][1]):
            tmp = candles[i-5041: i]
            sign.append((sig.detect(tmp, money_manager), i))
        if tc["last"]:
            assert sign[-7:] == tc["is_signal"]
        else:
            assert sign == tc["is_signal"]


def test_signal3():
    test_cases = [
        # sig stt, with checking ignore, 2/3 lvl
        {"limits": [0.75, 0.25, 0.1, 0.15], "is_signal": [('NO', 37312), ('NO', 37313), ('NO', 37314), ('NO', 37315), ('NO', 37316), ('NO', 37317), ('NO', 37318), ('NO', 37319)],
            "for": [37312, 37320], "lvl0": 1000, "last": False},
    ]

    for tc in test_cases:
        money_manager = CMManager(**{
            "levels_limit": tc["limits"],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})
        try:
            money_manager.limits[0] = tc["lvl0"]
        except KeyError:
            pass
        sig = Signal(80, 400, 2000, 1.01, 1.2, 720, 1440*3, 0.99, 180, 2/3)
        sign = []
        for i in range(tc["for"][0], tc["for"][1]):
            tmp = candles[i-5041: i]
            sign.append((sig.detect(tmp, money_manager), i))
        if tc["last"]:
            assert sign[-7:] == tc["is_signal"]
        else:
            assert sign == tc["is_signal"]


def test_signal4():
    test_cases = [
        # sig stt, with checking ignore, 180
        {"limits": [0.25, 0.5, 0.1, 0.15], "is_signal": [('NO', 21118), ('NO', 21119), ('NO', 21120), ('NO', 21121), ('NO', 21122), ('NO', 21123), ('NO', 21124)],
            "for": [21088, 21125], "last": True},
    ]

    for tc in test_cases:
        money_manager = CMManager(**{
            "levels_limit": tc["limits"],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})
        try:
            money_manager.limits[0] = tc["lvl0"]
        except KeyError:
            pass
        sig = Signal(80, 400, 2000, 1.01, 1.2, 720, 1440*3, 0.99, 180, 2/3)
        sign = []
        for i in range(tc["for"][0], tc["for"][1]):
            tmp = candles[i-5041: i]
            sign.append((sig.detect(tmp, money_manager), i))
        if tc["last"]:
            assert sign[-7:] == tc["is_signal"]
        else:
            assert sign == tc["is_signal"]


def test_signal5():
    test_cases = [
        # sig stt, with checking ignore,
        {"limits": [0.25, 0.5, 0.1, 0.15], "is_signal": [('NO', 21118), ('NO', 21119), ('NO', 21120), ('NO', 21121), ('STT', 21122), ('STT', 21123), ('STT', 21124)],
            "for": [21089, 21125], "last": True},

    ]

    for tc in test_cases:
        money_manager = CMManager(**{
            "levels_limit": tc["limits"],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})
        try:
            money_manager.limits[0] = tc["lvl0"]
        except KeyError:
            pass
        sig = Signal(80, 400, 2000, 1.01, 1.2, 720, 1440*3, 0.99, 180, 2/3)
        sign = []
        for i in range(tc["for"][0], tc["for"][1]):
            tmp = candles[i-5041: i]
            sign.append((sig.detect(tmp, money_manager), i))
        if tc["last"]:
            assert sign[-7:] == tc["is_signal"]
        else:
            assert sign == tc["is_signal"]


def test_signal6():
    test_cases = [
        # both are signal, except the last one
        {"limits": [0.25, 0.5, 0.1, 0.15], "is_signal": [('V3_2', 159282), ('V3_2', 159283), ('V3_2', 159284), ('V3_2', 159285), ('V3_2', 159286)],
            "for": [159282, 159287], "last": False},

    ]

    for tc in test_cases:
        money_manager = CMManager(**{
            "levels_limit": tc["limits"],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})
        try:
            money_manager.limits[0] = tc["lvl0"]
        except KeyError:
            pass
        sig = Signal(80, 400, 2000, 1.01, 1.2, 720, 1440*3, 0.99, 180, 2/3)
        sign = []
        for i in range(tc["for"][0], tc["for"][1]):
            tmp = candles[i-5041: i]
            sign.append((sig.detect(tmp, money_manager), i))
        if tc["last"]:
            assert sign[-7:] == tc["is_signal"]
        else:
            assert sign == tc["is_signal"]
