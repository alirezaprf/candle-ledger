from pathlib import Path

import pytest


for dataset in ('Data/FMatic_2022_09_13__2023_10_19.csv',):
    if not Path(dataset).is_file():
        pytest.skip(f"Original dataset absent: {dataset}", allow_module_level=True)


from pytest import approx
import pandas as pd
from datetime import datetime
import numpy as np
from init_db import init_db

from pprint import pprint
from Strategy.CPosition import PositionBasic
from auxil.MagManagers.Mag import MagManager
from auxil.MoneyManagers.CMManager import CMManager
from Configs.CompoundConfig import CompoundConfig as Config
from Strategy.PositionStatus import CloseStatus, OpenStatus
from random import randint


candles = pd.read_csv('Data/FMatic_2022_09_13__2023_10_19.csv', parse_dates=['date'])

candle_values = candles.values


def to_dt(date: str):
    return pd.to_datetime(date)


def pos_maker(config, money_manager, mag_manager, test_case):
    start_idx = candles[candles.date == test_case["open_dates"][0]].index[0]
    i = candle_values[start_idx]
    d, o, h, l, c = i[1], i[2], i[3], i[4], i[5]
    return PositionBasic(
        start_idx, o, config, money_manager, mag_manager, initial_dollar=10, simulation=True, current_date=d, is_long=True, candles=candles
    )


# ----------------------------------------------------- #
# ---------------------- mag proc ---------------------- #
# ----------------------------------------------------- #

def test_mag_proc1():
    test_cases = [
        #  "MAG-SL2" before time enable
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 2, "open_dates": [to_dt('2022-10-22 07:30:00')], "coin_volumes": [134, 80, 150],
         "close_date": to_dt('2023-08-07 10:43:00'), "current_date": to_dt('2022-10-22 08:30:00'), "current_price": 0.52, "open_prices": [0.8206, 0.776, 0.75],
         "exp_status": [OpenStatus.InitialOpen, CloseStatus.MAG_SL2], "exp_close_price": 0.75 * (1 - 0.299), "exp_available": True, "exp_on_Te": True, "last_mag_date": to_dt('2022-10-22 08:30:00'), "tp_var": False},
    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': tc["tp_var"], 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p._K = tc["_K"]
        p.mag_open_date = to_dt('2022-10-22 09:30:00')
        p.open_prices = tc["open_prices"]
        p.coin_volumes = tc["coin_volumes"]
        p.mag_proc(tc["current_price"], tc["current_date"])
        result = [p.status, p.close_price, p.mag_manager.available, p.on_Te, p.mag_manager.last_mag_close_date]
        for i, expected_value in enumerate([tc["exp_status"], tc["exp_close_price"], tc["exp_available"], tc["exp_on_Te"], tc["last_mag_date"]]):
            assert result[i] == expected_value


def test_mag_proc2():
    test_cases = [
        #  "MAG-SL" after time enable
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 2, "open_dates": [to_dt('2022-10-22 07:30:00')], "coin_volumes": [134, 80, 150],
         "close_date": to_dt('2023-08-07 10:43:00'), "current_date": to_dt('2022-10-24 08:30:00'), "current_price": 0.68, "open_prices": [0.8206, 0.776, 0.75],
         "exp_status": [OpenStatus.InitialOpen, CloseStatus.MAG_SL1_AfterTimeEn], "exp_close_price": 0.75 * (1 - 0.0848), "exp_available": True, "exp_on_Te": True, "last_mag_date": to_dt('2022-10-24 08:30:00'), "tp_var": False},
    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': tc["tp_var"], 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p._K = tc["_K"]
        p.mag_open_date = to_dt('2022-10-22 09:30:00')
        p.open_prices = tc["open_prices"]
        p.coin_volumes = tc["coin_volumes"]
        p.mag_proc(tc["current_price"], tc["current_date"])
        result = [p.status, p.close_price, p.mag_manager.available, p.on_Te, p.mag_manager.last_mag_close_date]
        for i, expected_value in enumerate([tc["exp_status"], tc["exp_close_price"], tc["exp_available"], tc["exp_on_Te"], tc["last_mag_date"]]):
            assert result[i] == expected_value


def test_mag_proc3():
    test_cases = [
        #  "MAG-SL" ON time enable
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2820, "mag_tl": 11000, "_K": 2, "open_dates": [to_dt('2022-10-22 07:30:00')], "coin_volumes": [134, 80, 150],
         "current_date": to_dt('2022-10-24 08:30:00'), "current_price": 0.68, "open_prices": [0.8206, 0.776, 0.75],
         "exp_status": [OpenStatus.InitialOpen, CloseStatus.MAG_SL1_On_TimeEn], "exp_close_price": 0.68, "exp_available": True, "exp_on_Te": False, "last_mag_date": to_dt('2022-10-24 08:30:00'), "tp_var": False},

    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': tc["tp_var"], 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p._K = tc["_K"]
        p.mag_open_date = to_dt('2022-10-22 09:30:00')
        p.open_prices = tc["open_prices"]
        p.coin_volumes = tc["coin_volumes"]
        p.mag_proc(tc["current_price"], tc["current_date"])
        result = [p.status, p.close_price, p.mag_manager.available, p.on_Te, p.mag_manager.last_mag_close_date]
        for i, expected_value in enumerate([tc["exp_status"], tc["exp_close_price"], tc["exp_available"], tc["exp_on_Te"], tc["last_mag_date"]]):
            assert result[i] == expected_value


def test_mag_proc5():
    test_cases = [
        # mag tp hit
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.02, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 2, "open_dates": [to_dt('2022-10-22 07:30:00')], "coin_volumes": [134, 80, 150],
         "close_date": to_dt('2023-08-07 10:43:00'), "current_date": to_dt('2022-10-27 08:30:00'), "current_price": 0.785, "open_prices": [0.8206, 0.776, 0.75], "tp_price": 0.7832,
         "exp_status": [OpenStatus.InitialOpen, CloseStatus.MagTP], "exp_close_price": approx(0.7832,abs=0.0005), "exp_available": True, "exp_on_Te": True, "last_mag_date": to_dt('2022-10-27 08:30:00'), "tp_var": True},
    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': tc["tp_var"], 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p._K = tc["_K"]
        p.mag_open_date = to_dt('2022-10-22 09:30:00')
        p.open_prices = tc["open_prices"]
        p.coin_volumes = tc["coin_volumes"]
        p.tp_price = tc["tp_price"]
        p.mag_proc(tc["current_price"], tc["current_date"])
        result = [p.status, p.close_price, p.mag_manager.available, p.on_Te, p.mag_manager.last_mag_close_date]
        for i, expected_value in enumerate([tc["exp_status"], tc["exp_close_price"], tc["exp_available"], tc["exp_on_Te"], tc["last_mag_date"]]):
            assert result[i] == expected_value


def test_mag_proc6():
    test_cases = [
        # set mag tp, in the last 2/3 of TE length
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.02, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 2, "open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 08:30:00'), to_dt('2022-10-22 09:30:00')], "coin_volumes": [134, 80, 150],
         "close_date": to_dt('2023-08-07 10:43:00'), "current_date": to_dt('2022-10-27 08:30:00'), "current_price": 0.785, "open_prices": [0.8206, 0.776, 0.75],
         "exp_status": [OpenStatus.InitialOpen], "exp_tp_price": approx(0.7822518624147238,abs=0.0005), "exp_available": True, "exp_on_Te": True, "last_mag_date": to_dt('2022-10-27 08:30:00'), "tp_var": True},
    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': tc["tp_var"], 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p._K = tc["_K"]
        p.mag_open_date = to_dt('2022-10-22 09:30:00')
        p.open_prices = tc["open_prices"]
        p.coin_volumes = tc["coin_volumes"]
        p.mag_open_date = tc["open_dates"][-1]
        p.mag_proc(tc["current_price"], tc["current_date"])
        result = [p.status, p.tp_price, p.mag_manager.available, p.on_Te]
        for i, expected_value in enumerate([tc["exp_status"], tc["exp_tp_price"], tc["exp_available"], tc["exp_on_Te"]]):
            assert result[i] == expected_value


def test_mag_proc7():
    test_cases = [
        # set mag tp, in the first 1/3 of TE length
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.02, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 2, "open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 08:30:00'), to_dt('2022-10-22 09:30:00')], "coin_volumes": [134, 80, 150],
         "close_date": to_dt('2023-08-07 10:43:00'), "current_date": to_dt('2022-10-24 08:30:00'), "current_price": 0.795, "open_prices": [0.8206, 0.776, 0.75],
         "exp_status": [OpenStatus.InitialOpen], "exp_tp_price": approx(0.7822518624147238 * (1+(1 - 960/(11000-2500)) * 0.015), abs=0.0005), "exp_available": True, "exp_on_Te": True, "last_mag_date": to_dt('2022-10-24 08:30:00'), "tp_var": True},

    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': tc["tp_var"], 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p._K = tc["_K"]
        p.mag_open_date = to_dt('2022-10-22 09:30:00')
        p.open_prices = tc["open_prices"]
        p.coin_volumes = tc["coin_volumes"]
        p.mag_open_date = tc["open_dates"][-1]
        p.mag_proc(tc["current_price"], tc["current_date"])
        result = [p.status, p.tp_price, p.mag_manager.available, p.on_Te]
        for i, expected_value in enumerate([tc["exp_status"], tc["exp_tp_price"], tc["exp_available"], tc["exp_on_Te"]]):
            assert result[i] == expected_value



# ----------------------------------------------------- #
# ---------------------- get prof ---------------------- #
# ----------------------------------------------------- #

def test_get_prof():
    test_cases = [
        # is long
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "open_dates": [to_dt('2022-10-22 07:30:00')], "price": 0.8206, "volumes": [10, 50], "coin_volumes": [14, 80],
         "exp_profit": approx(77.1364 - 60 - 13 * 0.8206 * 0.0005, rel=1e-14)},
    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p.volumes = tc["volumes"]
        p.coin_volumes = tc["coin_volumes"]
        assert p.al_fee == approx(13 * 0.8206 * 0.0005)
        result = p.get_prof(tc["price"], False)
        assert result == tc["exp_profit"]


# ----------------------------------------------------- #
# ------------------ get mean price ------------------- #
# ----------------------------------------------------- #

def test_get_mean_price():
    test_cases = [
        # mag (long)
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.02, "G1": 0.015, "mag_tp": 0.01, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "open_prices": [0.7333, 0.65, 0.6], "coin_volumes": [14, 80, 150],
         "open_dates": [to_dt('2022-09-22 07:30:00')], "close_date": to_dt('2022-10-22 21:30:00'),
         "exp_mean_price": approx(((0.7333*(14/244) + 0.65*(80/244) + 0.6*(150/244))*1.0005) * (1/(1-0.0002)), rel=1e-15)},
    ]
    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p.coin_volumes = tc["coin_volumes"]
        p.open_prices.extend(tc["open_prices"][1:])
        result = p.get_mean_price()
        assert result == tc["exp_mean_price"]


# ----------------------------------------------------- #
# ------------------ get mag sl price ----------------- #
# ----------------------------------------------------- #

def test_get_Mag_SL_price():
    test_cases = [
        # mag (long)
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.02, "G1": 0.015, "mag_tp": 0.01, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "close_event": "TP", "open_prices": [0.7333, 0.65, 0.6], "coin_volumes": [14, 80, 150],
         "open_dates": [to_dt('2022-09-22 07:30:00')], "close_date": to_dt('2022-10-22 21:30:00'),
         "exp_sl_price": approx(.6*(1-0.0848), rel=1e-15)},

    ]
    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)

        p.open_prices.extend(tc["open_prices"][1:])
        result = p.get_Mag_SL_price()
        assert result == tc["exp_sl_price"]


# ----------------------------------------------------- #
# --------------------- get mag tp price -------------- #
# ----------------------------------------------------- #

def test_get_mag_tp_price():
    test_cases = [
        # mag (long)
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.02, "G1": 0.015, "mag_tp": 0.01, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "close_event": "TP", "open_prices": [0.7333, 0.65, .6], "coin_volumes": [14, 80, 150],
         "open_dates": [to_dt('2022-09-22 07:30:00')], "close_date": to_dt('2022-10-22 21:30:00'), "tpl": False,
         "exp_tp_gamma": approx((1 + 0.01) * ((0.7333*(14/244) + 0.65*(80/244) + 0.6*(150/244))*1.0005) * (1/(1-0.0002)), abs=0.0005)},

    ]
    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p.coin_volumes = tc["coin_volumes"]
        p.open_prices.extend(tc["open_prices"][1:])
        result = p.get_mag_tp_price(tc["mag_tp"])
        assert result == tc["exp_tp_gamma"]


# ----------------------------------------------------- #
# -------------------- get tp price ------------------- #
# ----------------------------------------------------- #

def test_get_tp_price1():
    test_cases = [
        # level 0, gmma price > fee price (mean price)
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.02, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "close_event": "TP", "open_prices": [0.7333],
         "open_dates": [to_dt('2022-09-22 07:30:00')], "close_date": to_dt('2022-10-22 21:30:00'),
         "exp_tp": round(0.7333 * (1 + 0.02 + 0.001), 4)},
    ]
    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        try:
            p.coin_volumes = tc["coin_volumes"]
            p.open_prices.extend(tc["open_prices"][1:])
            if len(tc["open_prices"]) == 2:
                p.Gammai = tc["G1"]
            elif len(tc["open_prices"]) == 3:
                p.Gammai = tc["mag_tp"]
        except:
            print('tried, tp')
        result = p.get_tp_price()
        assert result == tc['exp_tp']


def test_get_tp_price2():
    test_cases = [
        # level 1, gmma price > fee price (mean price)
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.002, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "close_event": "TP", "open_prices": [0.8206, 0.75], "coin_volumes": [14, 80],
         "open_dates": [to_dt('2022-10-22 07:30:00')], "close_date": to_dt('2022-10-22 21:30:00'),
         "exp_tp": round(0.75*(1.001 + 0.015), 4)},
    ]
    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        try:
            p.coin_volumes = tc["coin_volumes"]
            p.open_prices.extend(tc["open_prices"][1:])
            if len(tc["open_prices"]) == 2:
                p.Gammai = tc["G1"]
            elif len(tc["open_prices"]) == 3:
                p.Gammai = tc["mag_tp"]
        except:
            print('tried, tp')
        result = p.get_tp_price()
        assert result == tc['exp_tp']


def test_get_tp_price3():
    test_cases = [
        # level 1, gmma price < fee price (mean price)
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.002, "G1": 0.015, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "close_event": "TP", "open_prices": [0.8206, 0.6], "coin_volumes": [14, 80],
         "open_dates": [to_dt('2022-10-22 07:30:00')], "close_date": to_dt('2022-10-22 21:30:00'),
         "exp_tp": round(((0.8206*(14/94) + 0.6*(80/94))*1.0005) * (1/(1-0.0002)), 4)},
    ]
    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        try:
            p.coin_volumes = tc["coin_volumes"]
            p.open_prices.extend(tc["open_prices"][1:])
            if len(tc["open_prices"]) == 2:
                p.Gammai = tc["G1"]
            elif len(tc["open_prices"]) == 3:
                p.Gammai = tc["mag_tp"]
        except:
            print('tried, tp')
        result = p.get_tp_price()
        assert result == tc['exp_tp']


# ----------------------------------------------------- #
# ---------------------- new level -------------------- #
# ----------------------------------------------------- #

def test_new_level1():
    test_cases = [
        # const tp
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.012345678912345, "G1": 0.005, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "open_price": 0.666, "open_dates": [to_dt('2022-10-22 07:30:00')], "_K": 0,
         "g0_percentile": 40, "g1_percentile": 50,
         "exp_Li": 0.666*(1-0.0983), "exp_Fi": 0.666*(1-0.0721), "exp_Ti": 155, "exp_Gammai": 0.012345678912345, "tpl0": False, "tpl1": False},
    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': tc['tpl0'], 'Use_tp_live_lvl1': tc['tpl1'],
                       'g0_percentile': tc["g0_percentile"], 'g1_percentile': tc["g1_percentile"]}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        if tc["tpl0"]:
            p.candles = candles[candles.date <= tc["open_dates"][0]]
        if tc["tpl1"]:
            p.candles = candles[candles.date <= tc["open_dates"][0]]
        p._K = tc["_K"]
        p.new_level(price=tc["open_price"], K=tc["_K"])
        result = [p.Li, p.Fi, p.Ti, p.Gammai]
        for i, expected_value in enumerate([tc["exp_Li"], tc["exp_Fi"], tc["exp_Ti"], tc["exp_Gammai"]]):
            assert result[i] == expected_value


def test_new_level2():
    test_cases = [
        # variable tp level 0
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.005, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "open_price": 0.666, "open_dates": [to_dt('2022-10-20 09:39:00')], "_K": 0,
         "g0_percentile": 40, "g1_percentile": 50,
         "exp_Li": 0.666*(1-0.0983), "exp_Fi": 0.666*(1-0.0721), "exp_Ti": 155, "exp_Gammai": approx(0.0065895810021, rel=1e-13), "tpl0": True, "tpl1": False},

    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': tc['tpl0'], 'Use_tp_live_lvl1': tc['tpl1'],
                       'g0_percentile': tc["g0_percentile"], 'g1_percentile': tc["g1_percentile"]}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        if tc["tpl0"]:
            p.candles = candles[candles.date <= tc["open_dates"][0]]
        if tc["tpl1"]:
            p.candles = candles[candles.date <= tc["open_dates"][0]]
        p._K = tc["_K"]
        p.new_level(price=tc["open_price"], K=tc["_K"])
        result = [p.Li, p.Fi, p.Ti, p.Gammai]
        for i, expected_value in enumerate([tc["exp_Li"], tc["exp_Fi"], tc["exp_Ti"], tc["exp_Gammai"]]):
            assert result[i] == expected_value


def test_new_level3():
    test_cases = [
        # variable tp level 1
        {"L0": 0.0983, "F0": 0.0721, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.005, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "open_price": 0.666, "open_dates": [to_dt('2022-10-20 10:54:00')], "_K": 1,
         "g0_percentile": 40, "g1_percentile": 50,
         "exp_Li": 0.666*(1-100), "exp_Fi": 0.666*(1-0.101), "exp_Ti": 230, "exp_Gammai": approx(0.00618389638370, rel=1e-13), "tpl0": True, "tpl1": True},

    ]

    for tc in test_cases:
        mag_manager = MagManager(quelimit=300)
        money_manager = CMManager(**{
            "levels_limit": [0.25, 0.5, 0.1, 0.15],
            "initial_balance": 10000,
            "simulation": True,
            "initial_dollar_rate": 0.001,
            "aux_fill_rate": 0.7,
            "profit_wallet_extra": 1.4,
            "cal_initial_withMean_Th1": 0.5,
            "cal_initial_withMean_Th2": 0.5,
            "release_type": "new"})

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': tc['tpl0'], 'Use_tp_live_lvl1': tc['tpl1'],
                       'g0_percentile': tc["g0_percentile"], 'g1_percentile': tc["g1_percentile"]}

        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        if tc["tpl0"]:
            p.candles = candles[candles.date <= tc["open_dates"][0]]
        if tc["tpl1"]:
            p.candles = candles[candles.date <= tc["open_dates"][0]]
        p._K = tc["_K"]
        p.new_level(price=tc["open_price"], K=tc["_K"])
        result = [p.Li, p.Fi, p.Ti, p.Gammai]
        for i, expected_value in enumerate([tc["exp_Li"], tc["exp_Fi"], tc["exp_Ti"], tc["exp_Gammai"]]):
            assert result[i] == expected_value


# ----------------------------------------------------- #
# ------------------------ proc ----------------------- #
# ----------------------------------------------------- #

def test_proc5():
    test_cases = [
        # k = 1 (non mag == False), after timelimit
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')],
         "current_date": to_dt('2022-10-23 11:59:00'), "current_price": 0.74, "close_event": '-', "limits": [0.35, 0.50, 0, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [round(13 * 0.8206, 10), 48.55],
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')],
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F], "exp_open_trades": 2, "exp_tp_price": round((1 + 0.01 + 0.001)*0.8206, 4), "exp_K": 1},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


def test_proc7():
    test_cases = [
        # k = 1 , hits F1, enters mag, open_price == Fi
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')],
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": '-', "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79, 0.79*(1 - 0.101)], "exp_volumes": [round(13 * 0.8206, 10), 48.55, round(94*(10//0.8206 + 1)*0.71021, 8)],
         "coin_volumes": [13, 66, -1], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00'), to_dt('2022-10-24 06:00:00')],
         "exp_status": [OpenStatus.InitialOpen, "F", OpenStatus.MagOpen], "exp_open_trades": 3, "exp_tp_price": round((1 + 0.015)*0.715861817829745,4), "exp_K": 2, "in_mag": True},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


# The fee-adjusted target is 0.70731856. Long orders round up to the next tick.
def test_proc8():
    test_cases = [
        # k = 1 , hits F1, enters mag, open_price == current price (because of jump)
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')],
         "current_date": to_dt('2022-10-22 07:31:00'), "current_price": 0.69, "close_event": '-', "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79, 0.69], "exp_volumes": [round(13 * 0.8206, 10), 48.55, approx(94*(10//0.8206 + 1)*0.69, rel=1e-6)],
         "coin_volumes": [13, 66, -1], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00'), to_dt('2022-10-22 07:31:00')],
         "exp_status": [OpenStatus.InitialOpen, "F", OpenStatus.MagOpen], "exp_open_trades": 3, "exp_tp_price": 0.7074, "exp_K": 2, "in_mag": True},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


def test_proc9():
    test_cases = [
        # k = 1 , hits F1, enters mag, open_price == current price (because of was_in_que)
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')], "was_in_que": 1,
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": '-', "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79, 0.69], "exp_volumes": [round(13 * 0.8206, 10), 48.55, approx(94*(10//0.8206 + 1)*0.69, rel=1e-6)],
         "coin_volumes": [13, 66, -1], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00'), to_dt('2022-10-24 06:00:00')],
         "exp_status": [OpenStatus.InitialOpen, "F", OpenStatus.MagOpen], "exp_open_trades": 3, "exp_tp_price": 0.7074, "exp_K": 2, "in_mag": True},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


def test_proc10():
    test_cases = [
        # k = 1 , hits F1, doesn't enter mag (empty wallet)
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')],
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": '-', "limits": [0.34, 0.50, 0.01, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [round(13 * 0.8206, 10), 54.531804],
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')],
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F], "exp_open_trades": 2, "exp_tp_price": round((1.001 + 0.025)*0.79, 4), "exp_K": 1, "in_mag": False},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


def test_proc11():
    test_cases = [
        # k = 1 , hits F1, doesn't enter mag (self.mag_manager.last_mag_close_date == d)
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')],
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": '-', "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [round(13 * 0.8206, 10), 54.531804], "last_mag_close_date": True,
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')],
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F], "exp_open_trades": 2, "exp_tp_price": round((1.001 + 0.025)*0.79, 4), "exp_K": 1, "in_mag": False},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


def test_proc12():
    test_cases = [
        # k = 1 , hits F1, doesn't enter mag (mag not available)
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')], "not_available": True,
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": '-', "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [round(13 * 0.8206, 10), 54.531804], "last_mag_close_date": True,
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')],
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F], "exp_open_trades": 2, "exp_tp_price": round((1.001 + 0.025)*0.79, 4), "exp_K": 1, "in_mag": False},
    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300


def test_proc13():
    test_cases = [
        # k = 1 , hits F1, doesn't enter mag (mag not available), mag queue full
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')], "not_available": True,
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": CloseStatus.MAG_QUE_FULL, "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [round(13 * 0.8206, 10), 54.531804], "last_mag_close_date": True,
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')], "q_full": True,
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F, CloseStatus.MAG_QUE_FULL], "exp_open_trades": 2, "exp_tp_price": ((1.001 + 0.025)*0.79), "exp_K": 1, "in_mag": False},

    ]

    for tc in test_cases:
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]

        print("p.mag_manager", p.mag_manager.was_in_que)
        p.proc(tc["current_price"], tc["current_date"])
        result = [p.open_dates, p.volumes, p.open_prices, p.tp_price, p.open_trades, p.status, p._K, p.current_date, p.close_event]
        for i, expected_value in enumerate([tc["exp_open_dates"], tc["exp_volumes"], tc["exp_open_prices"],
                                            tc["exp_tp_price"], tc["exp_open_trades"], tc["exp_status"], tc["exp_K"]]):
            assert result[i] == expected_value
        if tc["close_event"] != "-":
            assert result[-2] == tc["current_date"]
            assert result[-1] == tc["close_event"]
        if tc["exp_K"] == 2:
            assert p.in_mag == tc["in_mag"]
        if tc.get("q_full"):
            assert p.mag_manager.at_que == 300



def test_db_save():
    init_db()
    test_cases = [
        # k = 1 , hits F1, doesn't enter mag (mag not available), mag queue full
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')], "not_available": True,
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": CloseStatus.MAG_QUE_FULL, "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [((10//0.8206 + 1)*0.8206)*1.0004, 54.531804], "last_mag_close_date": True,
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')], "q_full": True,
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F, CloseStatus.MAG_QUE_FULL], "exp_open_trades": 2, "exp_tp_price": ((1.001 + 0.025)*0.79), "exp_K": 1, "in_mag": False},

    ]

    for tc in test_cases:
        
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}
        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)
        p._K = tc["_K"]
        if p._K == 1:
            # changing attributes manually :/
            p.open_trades += 1
            p.status.append(tc["exp_status"][1])
            p.open_prices.append(tc["exp_open_prices"][1])
            p.open_dates.append(tc["exp_open_dates"][1])
            p.volumes.append(tc["exp_volumes"][1])
            p.coin_volumes.append(tc["coin_volumes"][1])
            p.tp_price = tc["exp_tp_price"]
            p.Fi = tc["exp_open_prices"][1] * (1-tc["F1"])

            if tc.get("last_mag_close_date"):
                p.mag_manager.last_mag_close_date = tc["current_date"]
            if tc.get("not_available"):
                p.mag_manager.available = False
            if tc.get("q_full"):
                p.mag_manager.at_que = 300
            if tc.get("was_in_que"):
                p.mag_manager.was_in_que = tc["was_in_que"]


        p.proc(tc["current_price"], tc["current_date"])
        pprint(p.get_info())
        pprint({k : type(v) for k , v in p.get_info().items() })

        p.mongo_save(force_save=True)

        


def test_position_reload():
    test_cases = [
        # k = 1 , hits F1, doesn't enter mag (mag not available), mag queue full
        {"L0": 0.09883, "F0": 0.03, "F1": 0.101, "T0": 155, "G0": 0.01, "G1": 0.025, "mag_tp": 0.015, "mag_sl1": 0.0848,
         "mag_sl2": 0.299, "mag_te": 2500, "mag_tl": 11000, "_K": 1, "open_dates": [to_dt('2022-10-22 07:30:00')], "not_available": True,
         "current_date": to_dt('2022-10-24 06:00:00'), "current_price": 0.69, "close_event": CloseStatus.MAG_QUE_FULL, "limits": [0.25, 0.50, 0.1, 0.15],
         "exp_open_prices": [0.8206, 0.79], "exp_volumes": [((10//0.8206 + 1)*0.8206)*1.0004, 54.531804], "last_mag_close_date": True,
         "coin_volumes": [13, 66], "exp_open_dates": [to_dt('2022-10-22 07:30:00'), to_dt('2022-10-22 11:59:00')], "q_full": True,
         "exp_status": [OpenStatus.InitialOpen, OpenStatus.F, CloseStatus.MAG_QUE_FULL], "exp_open_trades": 2, "exp_tp_price": ((1.001 + 0.025)*0.79), "exp_K": 1,
        "in_mag": False},

    ]

    for tc in test_cases:
        
        result = []
        mag_manager = MagManager(quelimit=300)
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

        configs_3_2 = {'symbol': 'MATIC', 'L': [tc["L0"], 100], 'F': [tc["F0"], tc["F1"]], 'T': [tc["T0"], 230], 'G': [tc["G0"], tc["G1"]], 'M': [5], 'Mag_TP': tc["mag_tp"],
                       'Mag_SL': tc["mag_sl1"], 'Mag_SL2': tc["mag_sl2"], 'MagTimeEnable': tc["mag_te"], 'MAG_Multiplier': 94, 'MagTimeLimit': tc["mag_tl"],
                       'mag_tl_var': False, 'mag_tp_var': False, 'mag_te': False, 'Use_tp_live_lvl0': False, 'Use_tp_live_lvl1': False}


        p = pos_maker(configs_3_2, money_manager, mag_manager, tc)


        reloaded_p = PositionBasic(-1 , -1 , configs_3_2 , money_manager , mag_manager , None , None , None , None , True , p.get_info() )
    
        assert reloaded_p.is_long == p.is_long
        assert reloaded_p._K == p._K
        
        assert reloaded_p.open_prices == p.open_prices
        assert reloaded_p.volumes == p.volumes
        assert reloaded_p.coin_volumes == p.coin_volumes
        assert reloaded_p.open_dates == p.open_dates
        assert reloaded_p.status == p.status
        assert reloaded_p.in_mag == p.in_mag
        assert reloaded_p.signal_date == p.signal_date
        assert approx(reloaded_p.Li , rel=5) == approx(p.Li,rel=5)
        assert approx(reloaded_p.Fi , rel = 5) == approx(p.Fi , rel = 5)
        assert reloaded_p.Ti == p.Ti
        assert reloaded_p.Gammai == p.Gammai
        assert reloaded_p.tp_price == p.tp_price
        assert reloaded_p.initial_dollar == p.initial_dollar

        assert reloaded_p.configs.Mag_TP == p.configs.Mag_TP
        assert reloaded_p.configs == p.configs