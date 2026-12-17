from auxil.MoneyManagers.CMManager import CMManager
from init_db import init_db
import db.mongo
from datetime import datetime


def to_dt(date: str):
    return datetime.strptime(date, '%Y-%m-%d %H:%M:%S')


def test_save():
    init_db()
    test_case = { "aloc_time": to_dt('2020-10-22 07:54:00'), "balance_time": to_dt('2020-10-22 08:54:00'), "release_time": to_dt('2020-10-22 08:54:00'), "DV": 70, "lvl": 2, "lv0": 2500, "lv1": 5000, "mag": 1000, 
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 930 - 70*0.0004, "alloc": True, "lv0_SL": False}
        
    money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": False,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "release_type": "new"})
    money_manager.allocate(None, current_date=test_case["aloc_time"], dollar_volume=test_case["DV"], level=test_case["lvl"])
    money_manager.balance(current_date=test_case["balance_time"])
    money_manager.release(open_volumes=[test_case["DV"]], end_volume=test_case["DV"]+2, current_date=test_case["release_time"])
