from pytest import approx
from datetime import datetime
from auxil.MagManagers.Mag import MagManager
from auxil.MoneyManagers.CMManager import CMManager

EVENT_TIME = datetime(2023, 10, 1)

def to_dt(date: str):
    return datetime.strptime(date, '%Y-%m-%d %H:%M:%S')


# ----------------------------------------------------- #
# -------------------- fee_calculator ----------------- #
# ----------------------------------------------------- #

def test_fee_calculator1():
    test_cases = [
        # market
        { "volume": 100 , "type": True, "exp_fee":100*0.0005},
        ]
    
    for test_case in test_cases:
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

        output = money_manager.fee_calculator(volume=test_case['volume'],is_market=test_case["type"])
        result = [output]
        for i, expected_value in enumerate([test_case["exp_fee"]]):
            assert result[i] == expected_value

def test_fee_calculator2():
    test_cases = [
         # limit
        { "volume": 100 , "type": False, "exp_fee":100*0.0002},
        ]
    
    for test_case in test_cases:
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

        output = money_manager.fee_calculator(volume=test_case['volume'],is_market=test_case["type"])
        result = [output]
        for i, expected_value in enumerate([test_case["exp_fee"]]):
            assert result[i] == expected_value

# ----------------------------------------------------- #
# ---------------------- allocate ---------------------- #
# ----------------------------------------------------- #

def test_allocate_lvl0():
    test_cases = [
        # level 0
        { "time": to_dt('2020-10-22 07:40:00'), "DV": 2, "lvl": 0, "lv0": 2500, "lv1": 5000, "mag": 1000, 
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 1000, "alloc": True, "lv0_SL": False},      
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        output = money_manager.pre_allocate(None, current_date=test_case['time'], dollar_volume=test_case["DV"], level=test_case["lvl"])
        result = [output, money_manager.limits[0], money_manager.limits[1], money_manager.limits[2]]
        for i, expected_value in enumerate([test_case["alloc"], test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"]]):
            assert result[i] == expected_value

def test_allocate_mag():
    test_cases = [
        # mag
        { "time": to_dt('2020-10-22 07:54:00'), "DV": 70, "lvl": 2, "lv0": 2500, "lv1": 5000, "mag": 1000, 
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 930 - 70*0.0005, "lv0_SL": False},      
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        output = money_manager.allocate(None, current_date=test_case['time'], dollar_volume=test_case["DV"], level=test_case["lvl"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"]]):
            assert result[i] == expected_value

def test_allocate_lv1_ignore():
    test_cases = [
        # level 1 ignore
        { "time": to_dt('2020-10-22 07:54:00'), "DV": 70, "lvl": 1, "lv0": 2500, "lv1": 10, "mag": 1000, 
          "exp_lv0": 2500, "exp_lv1": 10, "exp_mag": 1000, "alloc": False, "lv0_SL": False},         
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        output = money_manager.pre_allocate(None, current_date=test_case['time'], dollar_volume=test_case["DV"], level=test_case["lvl"])
        result = [output, money_manager.limits[0], money_manager.limits[1], money_manager.limits[2]]
        for i, expected_value in enumerate([test_case["alloc"], test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"]]):
            assert result[i] == expected_value

def test_allocate_lvl0_ignore_fee():
    test_cases = [        
        # level 0 ignore (ignore because of fee)
        { "time": to_dt('2020-10-22 07:54:00'), "DV": 10, "lvl": 0, "lv0": 10, "lv1": 10, "mag": 1000, 
          "exp_lv0": 10, "exp_lv1": 10, "exp_mag": 1000, "alloc": False, "lv0_SL": False},        
       
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        output = money_manager.pre_allocate(None, current_date=test_case['time'], dollar_volume=test_case["DV"], level=test_case["lvl"])
        result = [output, money_manager.limits[0], money_manager.limits[1], money_manager.limits[2]]
        for i, expected_value in enumerate([test_case["alloc"], test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"]]):
            assert result[i] == expected_value

def test_allocate_lvl2_ignore_fee():
    test_cases = [      
        # level 2 ignore (ignore because of fee)
        { "time": to_dt('2020-10-22 07:54:00'), "DV": 956, "lvl": 2, "lv0": 2500, "lv1": 10, "mag": 956.3, 
          "exp_lv0": 2500, "exp_lv1": 10, "exp_mag": 956.3, "alloc": False, "lv0_SL": False},        
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        output = money_manager.pre_allocate(None, current_date=test_case['time'], dollar_volume=test_case["DV"], level=test_case["lvl"])
        result = [output, money_manager.limits[0], money_manager.limits[1], money_manager.limits[2]]
        for i, expected_value in enumerate([test_case["alloc"], test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"]]):
            assert result[i] == expected_value


# ----------------------------------------------------- #
# ---------------------- release ---------------------- #
# ----------------------------------------------------- #

def test_release_lvl2_loss():
    test_cases = [
        # level 2, loss
          {"OV": [0.5, 2.5, 47], "end_volume":48 , "lv0": 2500-0.5, "lv1": 5000-2.5, "mag": 100-47, "aux": 300, "prof_wal": 100, "fee_method": True, 
          "exp_lv0": 2500 - 0.01*(2+48*0.0005), "exp_lv1": 5000 - 2.5/50*(2+48*0.0005), "exp_mag": 100-47/50*(2+48*0.0005), "exp_aux": 300, "exp_prof_wal": 100},   
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == expected_value

def test_release_lvl1_win_all_full():
    test_cases = [
        # level 1 win, all levels full
          {"OV": [0.5, 2.5], "end_volume": 4, "lv0": 2500-0.5, "lv1": 5000-2.5, "mag": 100, "aux": 1500, "prof_wal": 100, "fee_method": False,  
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 100, "exp_aux": 1500, "exp_prof_wal": approx(101-(0.0002*4), rel=1e-13)},
    
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == expected_value

def test_release_lvl1Win_limitsFull_auxNotFull():
    test_cases = [
        # level 1 win, limits full, aux not full
          {"OV": [1, 4.5], "end_volume": 7, "lv0": 2500-1, "lv1": 5000-4.5, "mag": 100, "aux": 500, "prof_wal": 300, "fee_method": False,  
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 100, "exp_aux": approx(501.5-(0.0002*7), rel=1e-13), "exp_prof_wal": 300},     
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == expected_value

def test_release_limitsNotFull_auxNotFull():
    test_cases = [
        # level 1 win, limits not full, aux not full
          {"OV": [1, 4.5], "end_volume": 7, "lv0": 2000-1, "lv1": 1000-4.5, "mag": 100, "aux": 500, "prof_wal": 300, "fee_method": False,  
          "exp_lv0": 2000 + (1.5-0.0002*7)*1/5.5, "exp_lv1": 1000 + (1.5-0.0002*7)*4.5/5.5, "exp_mag": 100, "exp_aux": 500, "exp_prof_wal": 300},
     
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == approx(expected_value, rel=0, abs=1e-10)

def test_release_magWin_auxNotFull_auxOverflows():
    test_cases = [
        # mag win, aux is not full but overflows after adding profit
          {"OV": [1, 4.5, 37.5], "end_volume": 70, "lv0": 2500-1, "lv1": 5000-4.5, "mag": 1000 - 37.5, "aux": 1499, "prof_wal": 20,  "fee_method": False, 
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 1500, "exp_prof_wal": approx(46-(0.0002*70), rel=1e-13)},      
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == expected_value

def test_release_magWin_auxAndLimitsNotFull_auxOverflows():
    test_cases = [
        # mag win, aux and limits are not full but overflow after adding profit
          {"OV": [3, 5, 44], "end_volume": 100, "lv0": 2498-3, "lv1": 4996-5, "mag": 990 - 44, "aux": 1499, "prof_wal": 10,  "fee_method": False, 
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 1500, "exp_prof_wal": approx(41-(0.0002*100), rel=1e-13)},       
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == expected_value

def test_release_noOpenVolumes():
    test_cases = [
        # No open_volumes
           {"OV": [], "end_volume": 0, "lv0": 2498, "lv1": 4996, "mag": 990, "aux": 1499, "prof_wal": 10,  "fee_method": True, 
          "exp_lv0": 2498, "exp_lv1": 4996, "exp_mag": 990, "exp_aux": 1499, "exp_prof_wal": approx(10, rel=1e-13)},       
        ]
    
    for test_case in test_cases:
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

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]

        money_manager.release(open_volumes=test_case["OV"], end_volume=test_case["end_volume"], current_date=EVENT_TIME, is_makret_fee=test_case["fee_method"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"]]):
            assert result[i] == expected_value

# ----------------------------------------------------- #
# ----------------------- dist ------------------------ #
# ----------------------------------------------------- #

def test_dist1():
    test_cases = [
        # first if True, aux is adequate to make up for mag 
        {"no_of_pos": 200, "available": True, "lv0": 2500, "lv1": 5000, "mag": 900, "aux": 1500, "mag_sl2": 200,
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 1400, "exp_mag_sl2": 200},

        ]
    
    for test_case in test_cases:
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
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value
def test_dist2():
    test_cases = [
        # first if True, aux can't make up for mag, level 0 is needed, then third if is True (no. of positions)
        { "no_of_pos": 190, "available": True, "lv0": 2500, "lv1": 5000, "mag": 500, "aux": 100, "mag_sl2": None,
          "exp_lv0": 2500-400/3, "exp_lv1": 5000-800/3, "exp_mag": 1000, "exp_aux": 0, "exp_mag_sl2": None},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist3():
    test_cases = [
        # first if True, aux can't make up for mag, level 0 is needed, then third if is False (no. of positions)
        { "no_of_pos": 390, "available": True, "lv0": 2500, "lv1": 5000, "mag": 500, "aux": 100, "mag_sl2": None,
          "exp_lv0": 2500-400, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 0, "exp_mag_sl2": None},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist4():
    test_cases = [
        # first if True, aux can't make up for mag, level 0 & level 1 are needed, then third if is True (no. of positions)
        { "no_of_pos": 200, "available": True, "lv0": 300, "lv1": 2500, "mag": 100, "aux": 200, "mag_sl2": None,
          "exp_lv0": 700, "exp_lv1": 1400, "exp_mag": 1000, "exp_aux": 0, "exp_mag_sl2": None},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist5():
    test_cases = [
        # first if True, aux can't make up for mag, level 0 & level 1 are needed, then third if is False (no. of positions)
        { "no_of_pos": 400, "available": True, "lv0": 300, "lv1": 2500, "mag": 100, "aux": 200, "mag_sl2": None,
          "exp_lv0": 0, "exp_lv1": 2100, "exp_mag": 1000, "exp_aux": 0, "exp_mag_sl2": None},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist6():
    test_cases = [
        # first if True, aux can't make up for mag, level 0 & level 1 are needed, stil not enough
        { "no_of_pos": 200, "available": True, "lv0": 200, "lv1": 300, "mag": 0, "aux": 100, "mag_sl2": 230,
          "exp_lv0": 0, "exp_lv1": 0, "exp_mag": 600, "exp_aux": 0, "exp_mag_sl2": 230},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist7():
    test_cases = [
        # first if True, but mag is full, only the third if works
        { "no_of_pos": 310, "available": True, "lv0": 2290, "lv1": 5000, "mag": 1000, "aux": 1400, "mag_sl2": 200,
          "exp_lv0": 2430, "exp_lv1": 4860, "exp_mag": 1000, "exp_aux": 1400, "exp_mag_sl2": 200},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 350,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist8():
    test_cases = [
        # first if True, but mag is full, third if is False
        { "no_of_pos": 400, "available": True, "lv0": 2290, "lv1": 5000, "mag": 1000, "aux": 1400, "mag_sl2": 200,
          "exp_lv0": 2290, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 1400, "exp_mag_sl2": 200},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist9():
    test_cases = [
        # first if False, aux can't make up for mag_sl2, level 0 & level 1 are needed, then third if is True (no. of positions)
        { "no_of_pos": 200, "available": False, "lv0": 300, "lv1": 2500, "mag": 0, "aux": 200, "mag_sl2": 900,
          "exp_lv0": 700, "exp_lv1": 1400, "exp_mag": 900, "exp_aux": 0, "exp_mag_sl2": 0},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist10():
    test_cases = [
        # first if False, aux makes up for mag_sl2
        { "no_of_pos": 200, "available": False, "lv0": 2500, "lv1": 5000, "mag": 0, "aux": 1500, "mag_sl2": 200,
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 200, "exp_aux": 1300, "exp_mag_sl2": 0},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist11():
    test_cases = [
        # first if False, aux makes up for mag_sl2, third if False (no balancing)
        { "no_of_pos": 370, "available": False, "lv0": 2000, "lv1": 5000, "mag": 500, "aux": 1000, "mag_sl2": 350,
          "exp_lv0": 2000, "exp_lv1": 5000, "exp_mag": 850, "exp_aux": 650, "exp_mag_sl2": 0},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist12():
    test_cases = [
        # first if False, aux, level 1 and level 0 can't make up for mag_sl2, third if False (no balancing)
        { "no_of_pos": 370, "available": False, "lv0": 50, "lv1": 50, "mag": 500, "aux": 100, "mag_sl2": 350,
          "exp_lv0": 0, "exp_lv1": 0, "exp_mag": 700, "exp_aux": 0, "exp_mag_sl2": 150},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value

def test_dist13():
    test_cases = [
        # first if False, aux, level 1 and level 0 can't make up for mag_sl2, third if True
        { "no_of_pos": 220, "available": False, "lv0": 50, "lv1": 50, "mag": 500, "aux": 100, "mag_sl2": 350,
          "exp_lv0": 0, "exp_lv1": 0, "exp_mag": 700, "exp_aux": 0, "exp_mag_sl2": 150},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 221,
                            "release_type": "new"})
        mag_manager = MagManager(quelimit =  300)
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        mag_manager.available = test_case["available"]
        money_manager.mag_sl2 = test_case["mag_sl2"]

        money_manager.new_distribution(mag_manager, EVENT_TIME, test_case["no_of_pos"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.mag_sl2]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_mag_sl2"]]):
            assert result[i] == expected_value


# ----------------------------------------------------- #
# ---------------------- balance ---------------------- #
# ----------------------------------------------------- #

def test_balance1():
    test_cases = [
        # PW = 0 & AW = 0.6, all 3 levels are will not be full completely
        { "PWR": 0.0, "AWR": 0.6, "lv0": 1000, "lv1": 3000, "mag": 500, "aux": 1000, "prof": 450 ,
          "exp_lv0": 1000 + 600*25/85, "exp_lv1": 3000 + 600*50/85, "exp_mag": 500 + 600*10/85, "exp_aux": 400, "exp_prof": 450}]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

def test_balance2():
    test_cases = [
      # PW = 0.2 & AW = 0.6, all 3 levels are will not be full completely
        { "PWR": 0.5, "AWR": 0.6, "lv0": 1000, "lv1": 3000, "mag": 500, "aux": 1000, "prof": 100,
          "exp_lv0": 1000 + 650*25/85, "exp_lv1": 3000 + 650*50/85, "exp_mag": 500 + 650*10/85, "exp_aux": approx(400, rel=1e-13), "exp_prof": approx(50, rel=1e-13)},
      ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

def test_balance3():
    test_cases = [
        # PW = 0 & AW = 0.6, level0 overflow
        { "PWR": 0.0, "AWR": 0.6, "lv0": 2480, "lv1": 3000, "mag": 500, "aux": 1000, "prof": 0, 
          "exp_lv0": 2500, "exp_lv1": 3000 + 600*50/85, "exp_mag": 500 + 600*10/85, "exp_aux": 400 + 600*25/85 - 20, "exp_prof": 0},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

def test_balance4():
    test_cases = [
        # PW = 0.5 & AW = 0.6, level0 & level1 overflow
        { "PWR": 0.5, "AWR": 0.6, "lv0": 2400, "lv1": 4900, "mag": 800, "aux": 1400, "prof": 200,
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 800 + 940*10/85, "exp_aux": approx(1400-200*84/94-840*10/85, rel=1e-13), "exp_prof": approx(200 - 2000/94 - 1000/85, rel=1e-13)},
        
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

def test_balance5():
    test_cases = [
        # PW = 0.2 & AW = 0.6, aux overflow
        { "PWR": 0.2, "AWR": 0.6, "lv0": 3000, "lv1": 5000, "mag": 1000, "aux": 1400, "prof": 300, 
          "exp_lv0": 2500, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 1500, "exp_prof": 700},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

def test_balance6():
    test_cases = [
        { "PWR": 0.5, "AWR": 0.6, "lv0": 1000, "lv1": 3000, "mag": 500, "aux": 1000, "prof": 100 ,
          "exp_lv0": 1000 + (600+50)*25/85, "exp_lv1": 3000 + (600+50)*50/85, "exp_mag": 500 + (600+50)*10/85, "exp_aux": approx(400, rel=1e-5), "exp_prof": approx(50, rel=1e-5)},

        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

def test_balance7():
    test_cases = [
        { "PWR": 0.5, "AWR": 0.6, "lv0": 2400, "lv1": 3000, "mag": 500, "aux": 1000, "prof": 1000 ,
          "exp_lv0": 2500, "exp_lv1": 3000 + (600+500)*50/85, "exp_mag": 500 + (600+500)*10/85, "exp_aux": approx(400+121.92, rel=1e-2), "exp_prof": approx(601.6, rel=1e-2)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof"]

        money_manager.balance(EVENT_TIME, pw_rate=test_case["PWR"], aux_rate=test_case["AWR"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet ]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof"]]):
            assert result[i] == expected_value

# ----------------------------------------------------- #
# ---------------------- compound --------------------- #
# ----------------------------------------------------- #

def test_compound1():
    test_cases = [
        { "available": True, "comp_rate": 0.0, "tot_rate": 0.3, "lv0": 2000, "lv1": 5000, "mag": 50, "aux": 100, "prof_wal": 800, 
          "exp_lv0": 2000, "exp_lv1": 5000, "exp_mag": 850, "exp_aux": 100, "exp_prof_wal": 0, "exp_init": 10},        
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound2():
    test_cases = [
        { "available": True, "comp_rate": 0.0, "tot_rate": 0.3, "lv0": 2000, "lv1": 5000, "mag": 50, "aux": 100, "prof_wal": 1500, 
          "exp_lv0": 2000, "exp_lv1": 5000, "exp_mag": 1000, "exp_aux": 100, "exp_prof_wal": 550, "exp_init": 10},        
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound3():
    test_cases = [
        { "available": True, "comp_rate": 0.5, "tot_rate": 0.3, "lv0": 2000, "lv1": 5000, "mag": 50, "aux": 900, "prof_wal": 1500, 
          "exp_lv0": 2050, "exp_lv1": 5100, "exp_mag": 1020, "exp_aux": 1080, "exp_prof_wal": 200, "exp_init": approx(10.2, rel=1e-7)},       
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound4():
    test_cases = [    
        { "available": True, "comp_rate": 0.5, "tot_rate": 0.3, "lv0": 2000, "lv1": 5000, "mag": 50, "aux": 1050, "prof_wal": 1500, 
          "exp_lv0": 2187.5, "exp_lv1": 5375, "exp_mag": 125, "exp_aux": 1162.5, "exp_prof_wal": 750, "exp_init": 10.75},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound5():
    test_cases = [
        # comp_rate = 1, first if: True & True
        { "available": True, "comp_rate": 1, "tot_rate": 0.3, "lv0": 2000, "lv1": 5000, "mag": 100, "aux": 50, "prof_wal": 400, 
          "exp_lv0": 2000, "exp_lv1": 5000, "exp_mag": 500, "exp_aux": 50, "exp_prof_wal": 0, "exp_init": 10},        
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound6():
    test_cases = [
        # comp_rate = 1, first if: True & False
        { "available": False, "comp_rate": 1, "tot_rate": 0.3, "lv0": 500, "lv1": 500, "mag": 500, "aux": 50, "prof_wal": 400, 
          "exp_lv0": 500, "exp_lv1": 500, "exp_mag": 500, "exp_aux": 50, "exp_prof_wal": 400, "exp_init": 10},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound7():
    test_cases = [
        # comp_rate = 1, first if: False & True
        { "available": True, "comp_rate": 1, "tot_rate": 0.3, "lv0": 2000, "lv1": 5000, "mag": 800, "aux": 600, "prof_wal": 620, 
          "exp_lv0": 2000, "exp_lv1": 5000, "exp_mag": 800, "exp_aux": 600, "exp_prof_wal": 620, "exp_init": 10},
        ]
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound8():
    test_cases = [
        # comp_rate = 1, first if: False & False
        { "available": False, "comp_rate": 1, "tot_rate": 0.3, "lv0": 2000, "lv1": 3000, "mag": 500, "aux": 1050, "prof_wal": 620, 
          "exp_lv0": 2155, "exp_lv1": 3310, "exp_mag": 562, "exp_aux": 1143, "exp_prof_wal": 0, "exp_init": approx(10.62, rel=1e-13)},
        
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound9():
    test_cases = [       
        # comp_rate = 0, does not compound when comp_rate is 0
        { "available": True, "comp_rate": 0, "tot_rate": 0.3, "lv0": 2000, "lv1": 3000, "mag": 400, "aux": 500, "prof_wal": 1380, 
          "exp_lv0": 2000, "exp_lv1": 3000, "exp_mag": 1000, "exp_aux": 1050, "exp_prof_wal": 230, "exp_init": approx(10, rel=1e-13)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound10():
    test_cases = [
        # second if: False & True
        { "available": True, "comp_rate": 0.5, "tot_rate": 0.3, "lv0": 2000, "lv1": 3000, "mag": 1000, "aux": 1051, "prof_wal": 100, 
          "exp_lv0": 2012.5, "exp_lv1": 3025, "exp_mag": 1005, "exp_aux": 1058.5, "exp_prof_wal": 50, "exp_init": approx(10.05, rel=1e-13)},        
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound11():
    test_cases = [
        # second if: False & False
        { "available": True, "comp_rate": 0.5, "tot_rate": 0.3, "lv0": 100, "lv1": 100, "mag": 1000, "aux": 1200, "prof_wal": 50, 
          "exp_lv0": 100, "exp_lv1": 100, "exp_mag": 1000, "exp_aux": 1200, "exp_prof_wal": 50, "exp_init": approx(10, rel=1e-13)},
        # second if: True & True ---> checked before
        ]

    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound12():
    test_cases = [
        # third if: True
        { "available": True, "comp_rate": 0.5, "tot_rate": 0.3, "lv0": 2000, "lv1": 3000, "mag": 1000, "aux": 950, "prof_wal": 141, 
          "exp_lv0": 2005.125, "exp_lv1": 3010.25, "exp_mag": 1002.05, "exp_aux": 1053.075, "exp_prof_wal": 20.5, "exp_init": approx(10.0205, rel=1e-13)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

def test_compound13():
    test_cases = [
        # last elif: True
        { "available": True, "comp_rate": 0.5, "tot_rate": 0.3, "lv0": 2000, "lv1": 3000, "mag": 1000, "aux": 1500, "prof_wal": 100, 
          "exp_lv0": 2012.5, "exp_lv1": 3025, "exp_mag": 1005, "exp_aux": 1507.5, "exp_prof_wal": 50, "exp_init": approx(10.05, rel=1e-13)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})

        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.profit_wallet = test_case["prof_wal"]
        mag_manager = MagManager(quelimit =  300)
        mag_manager.available = test_case["available"]

        money_manager.compound(mag=mag_manager, date=EVENT_TIME, compound_rate=test_case["comp_rate"], total_rate=test_case["tot_rate"])
        result = [money_manager.limits[0], money_manager.limits[1], money_manager.limits[2], money_manager.auxiliary_wallet, money_manager.profit_wallet, money_manager.initial_dollar[-1]]
        for i, expected_value in enumerate([test_case["exp_lv0"], test_case["exp_lv1"], test_case["exp_mag"], test_case["exp_aux"], test_case["exp_prof_wal"], test_case["exp_init"]]):
            assert result[i] == expected_value

# ----------------------------------------------------- #
# ---------------- cal_initial_withMean  -------------- #
# ----------------------------------------------------- #

def test_cal_initial_withMean1():
    test_cases = [
        # coef1 < 0.5 & coef2 < 0.5
        { "lv0": 1000, "lv1": 3000, "mag": 1000, "aux": 2000, "prof_wal": 1000,
         "init_balance": 15000, "init_dollar": [10, 15], "exp_init_dollar": approx(10+13/6, rel=1e-13)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.initial_balance = test_case["init_balance"]
        money_manager.initial_dollar = test_case["init_dollar"]

        result = money_manager.cal_initial_withMean()
        assert result == test_case["exp_init_dollar"]

def test_cal_initial_withMean2():
    test_cases = [
        # coef1 > 0.5 & coef2 > 0.5
        { "lv0": 2000, "lv1": 3000, "mag": 1000, "aux": 1700, "prof_wal": 100,
         "init_balance": 15000, "init_dollar": [10, 15], "exp_init_dollar": approx(15, rel=1e-13)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.initial_balance = test_case["init_balance"]
        money_manager.initial_dollar = test_case["init_dollar"]

        result = money_manager.cal_initial_withMean()
        assert result == test_case["exp_init_dollar"]

def test_cal_initial_withMean3():
    test_cases = [
        # coef1 < 0.5 & coef2 > 0.5
        { "lv0": 2000, "lv1": 3000, "mag": 0, "aux": 1000, "prof_wal": 250,
         "init_balance": 15000, "init_dollar": [10, 15], "exp_init_dollar": approx(13, rel=1e-13)},
        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.initial_balance = test_case["init_balance"]
        money_manager.initial_dollar = test_case["init_dollar"]

        result = money_manager.cal_initial_withMean()
        assert result == test_case["exp_init_dollar"]

def test_cal_initial_withMean4():
    test_cases = [
        # coef1 > 0.5 & coef2 < 0.5
        { "lv0": 1000, "lv1": 3500, "mag": 1500, "aux": 2000, "prof_wal": 780,
         "init_balance": 15000, "init_dollar": [10, 15], "exp_init_dollar": approx(10+7/3, rel=1e-13)},

        ]
    
    for test_case in test_cases:
        money_manager = CMManager(**{
                            "levels_limit": [0.25, 0.5, 0.1, 0.15],
                            "initial_balance": 10000,
                            "simulation": True,
                            "initial_dollar_rate": 0.001,
                            "aux_fill_rate": 0.7,
                            "profit_wallet_extra": 1.4,
                            "cal_initial_withMean_Th1": 0.5,
                            "cal_initial_withMean_Th2": 0.5,
                            "n_position": 201,
                            "release_type": "new"})
        
        money_manager.limits[0:3] = [test_case["lv0"], test_case["lv1"], test_case["mag"]]
        money_manager.auxiliary_wallet = test_case["aux"]
        money_manager.initial_balance = test_case["init_balance"]
        money_manager.initial_dollar = test_case["init_dollar"]

        result = money_manager.cal_initial_withMean()
        assert result == test_case["exp_init_dollar"]
