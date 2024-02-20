import pandas as pd
import numpy as np
import json
from auxil.utils import to_m
from main import run
from pytest import approx
pd.set_option('display.max_columns',None)

candles = pd.read_csv('./Data/FMatic_2020_10_22__2022_09_13.csv', parse_dates=['date'])
candles = candles.iloc[84562:]
symbol = 'matic_test'

def create_data(df: pd.DataFrame, sig_date: str, prices, time):
    close = np.array([prices[0]])
    for i in range(len(prices)-1):
        if i == 0:
            rand_price = np.random.uniform(min(prices[i],prices[i+1]), max(prices[i],prices[i+1]), size=time[i+1]-time[i]-2)
        else:
            rand_price = np.random.uniform(min(prices[i],prices[i+1]), max(prices[i],prices[i+1]), size=time[i+1]-time[i]-1)
        close = np.append(close, rand_price[np.arange(len(rand_price))])
        if prices[i+1] > prices[i]:
            close = np.append(close, prices[i+1])
        else:
            close = np.append(close, prices[i+1]-np.finfo(float).eps)
    sig_date = pd.to_datetime(sig_date)
    df1 = df[df.date > sig_date].iloc[:len(close)]
    df1['open'] = close
    df1['high'] = close
    df1['low'] = close
    df1['close'] = close
    return pd.concat([df[df.date <= sig_date], df1])

def test1():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_al_fee": 0.00500797, "exp_rel_fee":0.002025223, "exp_g": 0.01, "exp_close_price": 0.0174,
                 "exp_close_date": '2020-12-23 12:30:00', "exp_profit": 0.1212268069}

    df = create_data(candles, test_case['exp_d1'], [test_case["exp_p1"], test_case["exp_close_price"]], [0, to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0], pos.gamma.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), test_case["exp_p1"], approx(test_case["exp_v1"],abs=0.0005), test_case["exp_cv1"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.000005), test_case["exp_g"],
                  test_case["exp_close_price"], pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value
        
def test2():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:30:00', "exp_p2": 0.016657728, "exp_v2": 48.58155576, "exp_cv2": 2915,
                 "exp_al_fee": 0.02928660856, "exp_rel_fee": 0.011746976, "exp_g": 0.007, "exp_close_price": 0.0168,
                 "exp_close_date": '2020-12-23 14:35:00', "exp_profit": 0.152149295}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])), to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],pos.gamma.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), test_case["exp_p1"], approx(test_case["exp_v1"],abs=0.0005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), test_case["exp_p2"], approx(test_case["exp_v2"],abs=0.0005), test_case["exp_cv2"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005), test_case["exp_g"],
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test3():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 13:00:00', "exp_p2": 0.015291918, "exp_v2": 44.59822894, "exp_cv2": 2915,
                 "exp_al_fee": 0.02729594049, "exp_rel_fee": 0.010924929, "exp_g": 0.007, "exp_close_price": 0.0156,
                 "exp_close_date": '2020-12-23 13:05:00', "exp_profit": -0.06130183902}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])), to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],pos.gamma.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00005), approx(test_case["exp_v1"],abs=0.00005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00005), approx(test_case["exp_v2"],abs=0.00005), test_case["exp_cv2"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005), test_case["exp_g"],
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test4():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:29:00', "exp_p2": 0.0159774, "exp_v2": 46.59740806, "exp_cv2": 2915,
                 "exp_al_fee": 0.0282950305, "exp_rel_fee": 0.011324804, "exp_g": 0.007, "exp_close_price": 0.0162,
                 "exp_close_date": '2020-12-23 14:35:00', "exp_profit": 0.03791916513}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])), to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],pos.gamma.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00005), approx(test_case["exp_v1"],abs=0.00005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00005), approx(test_case["exp_v2"],abs=0.00005), test_case["exp_cv2"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005), test_case["exp_g"],
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test5():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:30:00', "exp_p2": 0.016657728, "exp_v2": 48.58155576, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.015083572, "exp_v3": 827.0232015, "exp_cv3": 54802,
                 "exp_al_fee": 0.4425915568, "exp_rel_fee": 0.178398, "exp_g": 0.01, "exp_close_price": 0.0153,
                 "exp_close_date": '2020-12-23 14:40:00', "exp_profit": 6.185896801}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            print(p.open_dates[0] ,p._K)
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test6():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:30:00', "exp_p2": 0.016657728, "exp_v2": 48.58155576, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.015083572, "exp_v3": 827.0232563, "exp_cv3": 54802,
                 "exp_al_fee": 0.4425915842, "exp_rel_fee": 0.3719744198, "exp_g": 0.01, "exp_close_price": 0.012760701,
                 "exp_close_date": '2020-12-24 14:40:00', "exp_profit": -142.0488949}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            # print(p.open_dates[0], p.get_Mag_SL_price())
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.0005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test7():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
         "exp_d2": '2020-12-23 14:30:00', "exp_p2": 0.016657728, "exp_v2": 48.58155576, "exp_cv2": 2915,
         "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.015083572, "exp_v3": 827.0232563, "exp_cv3": 54802,
         "exp_al_fee": 0.4425915842, "exp_rel_fee": 0.3020643811, "exp_g": 0.01, "exp_close_price": 0.010362412,
         "exp_close_date": '2020-12-24 06:30:00', "exp_profit": -281.7990621}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.0005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test8():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:30:00', "exp_p2": 0.016657728, "exp_v2": 48.58155576, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.015083572, "exp_v3": 827.0232563, "exp_cv3": 54802,
                 "exp_al_fee": 0.4425915842, "exp_rel_fee": 0.4177018371, "exp_g": 0.01, "exp_close_price": 0.014329394,
                 "exp_close_date": '2021-01-01 00:01:00', "exp_profit": -50.63978765}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test9():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 13:00:00', "exp_p2": 0.015291918, "exp_v2": 44.59822894, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.013846831, "exp_v3": 759.2134905, "exp_cv3": 54802,
                 "exp_al_fee": 0.4067129772, "exp_rel_fee": 0.164406, "exp_g": 0.01, "exp_close_price": 0.0141,
                 "exp_close_date": '2020-12-23 14:45:00', "exp_profit": 8.032926544}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test10():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 12:30:00', "exp_p2": 0.015291918, "exp_v2": 44.59822894, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.013846831, "exp_v3": 759.2134905, "exp_cv3": 54802,
                 "exp_al_fee": 0.4067129772, "exp_rel_fee": 0.3414753331, "exp_g": 0.01, "exp_close_price": 0.0117144,
                 "exp_close_date": '2020-12-24 14:30:00', "exp_profit": -131.2234766}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test11():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 12:30:00', "exp_p2": 0.015291918, "exp_v2": 44.59822894, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.013846831, "exp_v3": 759.2134905, "exp_cv3": 54802,
                 "exp_al_fee": 0.4067129772, "exp_rel_fee": 0.2772973449, "exp_g": 0.01, "exp_close_price": 0.009512772,
                 "exp_close_date": '2020-12-24 06:35:00', "exp_profit": -259.5152749}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test12():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 13:00:00', "exp_p2": 0.015291918, "exp_v2": 44.59822894, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.013846831, "exp_v3": 759.2134905, "exp_cv3": 54802,
                 "exp_al_fee": 0.4067129772, "exp_rel_fee": 0.3834533882, "exp_g": 0.01, "exp_close_price": 0.01315449,
                 "exp_close_date": '2021-01-01 00:01:00', "exp_profit": -47.30934443}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test13():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:29:00', "exp_p2": 0.016321, "exp_v2": 47.59950286, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.014778665, "exp_v3": 810.3053769, "exp_cv3": 54802,
                 "exp_al_fee": 0.4337460409, "exp_rel_fee": 0.1749, "exp_g": 0.01, "exp_close_price": 0.015,
                 "exp_close_date": '2020-12-23 14:40:00', "exp_profit":6.399272228}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test14():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:29:00', "exp_p2": 0.016321, "exp_v2": 47.59950286, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.014778665, "exp_v3": 810.3053769, "exp_cv3": 54802,
                 "exp_al_fee": 0.4337460409, "exp_rel_fee": 0.364455192, "exp_g": 0.01, "exp_close_price": 0.01250275,
                 "exp_close_date": '2020-12-24 14:30:00', "exp_profit": -139.3798989}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test15():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:29:00', "exp_p2": 0.016321, "exp_v2": 47.59950286, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.014778665, "exp_v3": 810.3053769, "exp_cv3": 54802,
                 "exp_al_fee": 0.4337460409, "exp_rel_fee": 0.2959582942, "exp_g": 0.01, "exp_close_price": 0.010152942,
                 "exp_close_date": '2020-12-23 14:40:00', "exp_profit": -276.3051976}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test16():
    test_case = {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
                 "exp_d2": '2020-12-23 14:29:00', "exp_p2": 0.016321, "exp_v2": 47.59950286, "exp_cv2": 2915,
                 "exp_d3": '2020-12-23 14:35:00', "exp_p3": 0.014778665, "exp_v3": 810.3053769, "exp_cv3": 54802,
                 "exp_al_fee": 0.4337460409, "exp_rel_fee": 0.4123060235, "exp_g": 0.01, "exp_close_price": 0.014144289,
                 "exp_close_date": '2021-01-01 00:01:00', "exp_profit": -43.72608675}

    df = create_data(
    candles, test_case['exp_d1'], prices=[test_case["exp_p1"], test_case["exp_p2"], test_case["exp_p3"], test_case["exp_close_price"]],
    time=[0, to_m(pd.to_datetime(test_case["exp_d2"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_d3"])-pd.to_datetime(test_case["exp_d1"])),
          to_m(pd.to_datetime(test_case["exp_close_date"])-pd.to_datetime(test_case["exp_d1"]))])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1=='2020-12-23 12:24:00']
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
              pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
              pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case["exp_d1"]), approx(test_case["exp_p1"],abs=0.00000005), approx(test_case["exp_v1"],abs=0.005), test_case["exp_cv1"],
                  pd.to_datetime(test_case["exp_d2"]), approx(test_case["exp_p2"],abs=0.00000005), approx(test_case["exp_v2"],abs=0.005), test_case["exp_cv2"],
                  pd.to_datetime(test_case["exp_d3"]), approx(test_case["exp_p3"],abs=0.00000005), approx(test_case["exp_v3"],abs=0.005), test_case["exp_cv3"],
                  approx(test_case["exp_al_fee"],abs=0.000005), approx(test_case["exp_rel_fee"],abs=0.00005),
                  approx(test_case["exp_close_price"],0.0005), pd.to_datetime(test_case["exp_close_date"]), approx(test_case["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

def test17():
    test_case = [
        {"exp_d1": '2020-12-23 12:24:00', "exp_p1": 0.01718, "exp_v1": 10.02094797, "exp_cv1": 583,
         "exp_d2": '2020-12-23 14:35:00', "exp_p2": 0.016657728, "exp_v2": 48.58155576, "exp_cv2": 2915,
         "exp_d3": '2020-12-23 14:41:00', "exp_p3": 0.015083572, "exp_v3": 827.0232563, "exp_cv3": 54802,
         "exp_al_fee": 0.4425915842, "exp_rel_fee": 0.178398, "exp_g": 0.01, "exp_close_price": 0.0153,
         "exp_close_date": '2020-12-23 14:48:00', "exp_profit": 6.185841971},
        {"exp_d1": '2020-12-23 12:25:00', "exp_p1": 0.01713, "exp_v1": 10.00892196, "exp_cv1": 584,
         "exp_d2": '2020-12-23 14:38:00', "exp_p2": 0.016609248, "exp_v2": 48.52325366, "exp_cv2": 2920,
         "exp_al_fee": 0.02925146208, "exp_rel_fee": 0.01173287909, "exp_g": 0.007, "exp_close_price": 0.0167,
         "exp_close_date": '2020-12-23 15:00:00', "exp_profit": -0.02710850117},
        {"exp_d1": '2020-12-23 12:26:00', "exp_p1": 0.01719, "exp_v1": 10.00958229, "exp_cv1": 582,
         "exp_d2": '2020-12-23 14:32:00', "exp_p2": 0.016667424, "exp_v2": 48.52645494, "exp_cv2": 2910,
         "exp_al_fee": 0.02925339192, "exp_rel_fee": 0.02625927092, "exp_g": 0.007, "exp_close_price": 0.015039674,
         "exp_close_date": '2020-12-23 14:44:00', "exp_profit": -6.043754671}
    ]

    df = create_data(
    candles, test_case[2]['exp_d1'], prices=[0.01719, 0.016667424, 0.016657728, 0.016609248, 0.015083572, 0.015039674, 0.0153, 0.0167], time=[0, 126, 129, 132, 135, 138, 142, 154])
    df.to_csv(f'./Data/F{symbol}_1m.csv')
    # print(df)
    config_filename = "Config.json"
    Configs: dict = json.load(open(config_filename, 'r'))
    is_simulation = Configs["simulation"]
    Configs["Candler"]["symbol"] = symbol
    Configs["Position"]["V3_2"]["Use_tp_live_lvl0"] = False
    Configs["Position"]["V3_2"]["Use_tp_live_lvl1"] = False
    Configs["Position"]["V3_2"]["G"] = [0.01, 0.007]
    Configs["Candler"]["back_window"] = 5042
    Configs["run"]["compound_rate"] = 0
    Configs["Mag_Manager"]["quelimit"] = 1
    pos_df, mmg = run(is_simulation, Configs)
    # print(pos_df)
    pos = []
    for i, p in enumerate(pos_df.values()):
        if p._K != -1:
            # print(p.open_dates[0], p.done)
            pos.append(list(p.get_info().values()))
    pos = pd.DataFrame(pos, columns=list(list(pos_df.values())[0].get_info().keys()))
    pos = pos.rename(columns={'1D':'date'})
    pos = pos[pos.d1>='2020-12-23 12:24:00'].sort_values(by='d1')
    result = [pos.d1.iloc[0], pos.p1.iloc[0], pos.v1.iloc[0], pos.cv1.iloc[0], pos.d2.iloc[0], pos.p2.iloc[0], pos.v2.iloc[0], pos.cv2.iloc[0],
                pos.d3.iloc[0], pos.p3.iloc[0], pos.v3.iloc[0], pos.cv3.iloc[0], pos.allocation_fee.iloc[0], pos.release_fee.iloc[0],
                pos.close_price.iloc[0], pos.close_date.iloc[0], pos.profit.iloc[0]]
    exp_result = [pd.to_datetime(test_case[0]["exp_d1"]), approx(test_case[0]["exp_p1"],abs=0.00000005), approx(test_case[0]["exp_v1"],abs=0.005), test_case[0]["exp_cv1"],
                pd.to_datetime(test_case[0]["exp_d2"]), approx(test_case[0]["exp_p2"],abs=0.00000005), approx(test_case[0]["exp_v2"],abs=0.005), test_case[0]["exp_cv2"],
                pd.to_datetime(test_case[0]["exp_d3"]), approx(test_case[0]["exp_p3"],abs=0.00000005), approx(test_case[0]["exp_v3"],abs=0.005), test_case[0]["exp_cv3"],
                approx(test_case[0]["exp_al_fee"],abs=0.000005), approx(test_case[0]["exp_rel_fee"],abs=0.00005),
                approx(test_case[0]["exp_close_price"],0.0005), pd.to_datetime(test_case[0]["exp_close_date"]), approx(test_case[0]["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value
    
    result = [pos.d1.iloc[1], pos.p1.iloc[1], pos.v1.iloc[1], pos.cv1.iloc[1], pos.d2.iloc[1], pos.p2.iloc[1], pos.v2.iloc[1], pos.cv2.iloc[1],
              pos.allocation_fee.iloc[1], pos.release_fee.iloc[1],
              pos.close_price.iloc[1], pos.close_date.iloc[1], pos.profit.iloc[1]]
    exp_result = [pd.to_datetime(test_case[1]["exp_d1"]), approx(test_case[1]["exp_p1"],abs=0.00000005), approx(test_case[1]["exp_v1"],abs=0.005), test_case[1]["exp_cv1"],
                pd.to_datetime(test_case[1]["exp_d2"]), approx(test_case[1]["exp_p2"],abs=0.00000005), approx(test_case[1]["exp_v2"],abs=0.005), test_case[1]["exp_cv2"],
                approx(test_case[1]["exp_al_fee"],abs=0.000005), approx(test_case[1]["exp_rel_fee"],abs=0.00005),
                approx(test_case[1]["exp_close_price"],0.0005), pd.to_datetime(test_case[1]["exp_close_date"]), approx(test_case[1]["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value

    result = [pos.d1.iloc[2], pos.p1.iloc[2], pos.v1.iloc[2], pos.cv1.iloc[2], pos.d2.iloc[2], pos.p2.iloc[2], pos.v2.iloc[2], pos.cv2.iloc[2],
              pos.allocation_fee.iloc[2], pos.release_fee.iloc[2],
              pos.close_price.iloc[2], pos.close_date.iloc[2], pos.profit.iloc[2]]
    exp_result = [pd.to_datetime(test_case[2]["exp_d1"]), approx(test_case[2]["exp_p1"],abs=0.00000005), approx(test_case[2]["exp_v1"],abs=0.005), test_case[2]["exp_cv1"],
                pd.to_datetime(test_case[2]["exp_d2"]), approx(test_case[2]["exp_p2"],abs=0.00000005), approx(test_case[2]["exp_v2"],abs=0.005), test_case[2]["exp_cv2"],
                approx(test_case[2]["exp_al_fee"],abs=0.000005), approx(test_case[2]["exp_rel_fee"],abs=0.00005),
                approx(test_case[2]["exp_close_price"],0.0005), pd.to_datetime(test_case[2]["exp_close_date"]), approx(test_case[2]["exp_profit"],abs=0.00005)]
    
    for i, expected_value in enumerate(exp_result):
        assert result[i] == expected_value
