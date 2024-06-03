import pandas as pd
import numpy as np
from .utils import limit, to_m
from datetime import timedelta as td


def live_check(candles: pd.DataFrame, pos: pd.Series, config: dict, lim: float):
    MSG = []
    if pos['status'] == ["Io", "TP"]:
        if round(pos['p1']*(1+pos['gamma']+0.001),4) != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price: {round(pos['p1']*(1+pos['gamma']+0.001),4)} and Close Price: {pos['close_price']} Are Not the Same!"
            MSG.append(msg)
        if limit(pos['v1']+pos['profit'], pos['cv1']*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has volume problem! Bought and Sold Volume are not the Same! Fee is Considered!"
            MSG.append(msg)
        
        if pos['d1']+td(minutes=config['T'][0]) > pos['close_date']:
            query_string = f"'{pos['d1']}' < date <= '{pos['close_date']}'"
            if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had L-Condition Before Hitting TP! Touch or Ignore is Possible"
                MSG.append(msg)
        else:
            query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
            if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had L-Condition Before Hitting TP! Touch or Ignore is Possible"
                MSG.append(msg)
            query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['close_date']}'"
            if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had F-Condition Before Hitting TP! Touch or Ignore is Possible"
                MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).high.max())>pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had TP Condition Before This! Touch is Possible"
            MSG.append(msg)

        return MSG

    elif pos['status'] == ["Io", "F", "TP"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F1% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) < config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Should Have L as Status, But its F! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower Than TE: {config['T'][0]}"
            MSG.append(msg)
        if round(pos['p2']*(1+pos['gamma']+0.001),4) != pos['close_price'] and round(np.ceil(pos['mean_price']*10000)/10000,4) != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price {round(pos['p2']*(1+pos['gamma']+0.001),4) != pos['close_price']} or {round(np.ceil(pos['mean_price']*10000)/10000,4)} and Close Price {pos['close_price']} are not the Same! BreakEven is Considered"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['profit'], (pos['cv1']+pos['cv2'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, But it Hit F! Touch or Ignore is Possible!"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has hit TP Price_0 Before Hitting New Level! Touch is Possible!"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_1 before Current Close! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit F2 before Current Close! Touch or Ignore is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "TP"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L1% problem! Real Open Price: {pos['p2']}, Calculated Open Price: {pos['level_history'][0][0]}. Diff Between these 2 is Higher Than {lim}"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Should Have F OR O as Status, But its L! D2: {pos['d2']} Minus D1: {pos['d1']} is Equal or Higher Than TE: {config['T'][0]}"
            MSG.append(msg)
        if round(pos['p2']*(1+pos['gamma']+0.001),4) != pos['close_price'] and round(np.ceil(pos['mean_price']*10000)/10000,4) != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price {round(pos['p2']*(1+pos['gamma']+0.001),4) != pos['close_price']} or {round(np.ceil(pos['mean_price']*10000)/10000,4)} and Close Price {pos['close_price']} are not the Same! BreakEven is Considered"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['profit'], (pos['cv1']+pos['cv2'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} had L-Condition Before Current L-Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before Entering New Level! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_1 before Current Close! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F2 Condition before Current Close! Touch or Ignore is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "TP"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            print(pos['p2'], pos['level_history'][0][1],pos['level_history'][0][0])
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem! O%: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L']}"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Not Equal to TE: {config['T'][0]}"
            MSG.append(msg)
        if round(pos['p2']*(1+pos['gamma']+0.001),4) != pos['close_price'] and round(np.ceil(pos['mean_price']*10000)/10000,4) != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price {round(pos['p2']*(1+pos['gamma']+0.001),4) != pos['close_price']} or {round(np.ceil(pos['mean_price']*10000)/10000,4)} and Close Price {pos['close_price']} are not the Same! BreakEven is Considered"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['profit'], (pos['cv1']+pos['cv2'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is considered"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before TimeEnable! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before Entering lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_1 before Current Close! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit F2 before Current Close! Touch or Ignore is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "F", "MagOpen", "MAGTP"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F1% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) <= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower or Equal to TE: {config['T'][0]} But Status is F!"
            MSG.append(msg)
        if np.ceil(pos['mean_price']*(1+config['Mag_TP'])*10000)/10000 != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price {np.ceil(pos['mean_price']*(1+config['Mag_TP'])*10000)/10000} and Close Price {pos['close_price']} are not the Same! BreakEven is Considered"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are not the Same! Fee is Considered"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['d2']-td(minutes=1)}'"    
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 Before Entering New Level! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F2 Price, Before Current D3! Touch or Ignore is Possible"
            MSG.append(msg)
        if pos['d3']+td(minutes=config['MagTimeEnable']) > pos['close_date']:
            query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition Before, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
        else:
            query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition Before TimeEnable Expiry, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
            query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' < date <= '{pos['close_date']-td(minutes=1)}'"    
            if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "F", "MagOpen", "MAG-SL2"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F1% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) <= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower or Equal to TE: {config['T'][0]} But Status is F!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) > config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTimeEnable Problem! It Hit MagSL2 after MagTimeEnable!"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl2_price'], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagSL2 Price Problem! MagSL2 Price: {pos['mag_sl2_price']} & Close Price: {pos['close_price']} Difference is Higher Than {lim}% "
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['d2']-td(minutes=1)}'"    
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 Before Entering New Level! Touch is Possible!"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible!"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F2 Price, Before D3! Touch or Ignore is Possible!"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagSL2 before Current Close! Touch is Possible!"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagTP before Current Close! Touch is Possible!"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "F", "MagOpen", "MAG-SL1-AfterTE"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F1% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) <= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower or Equal to TE: {config['T'][0]} But Status is F!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) < config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']}, Close Date: {pos['close_date']} Minus D3: {pos['d3']} is Lower Than MagTimeEnable:{config['MagTimeEnable']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} MagSL1% Problem! MagSL1 Price: {pos['mag_sl1_price']} & Close Price: {pos['close_price']} Diff is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['d2']-td(minutes=1)}'"    
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 Before Entering New Level! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition Before, But Didnt Hit it!"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This!"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "F", "MagOpen", "MAG-SL1-On-TE"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) <= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower or Equal to TE: {config['T'][0]} But Status is F!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) != config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTE problem! Close Date: {pos['close_date']} Minus D3: {pos['d3']} in Not Equal to MagTimeEnable: {config['MagTimeEnable']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '>') or limit(pos['close_price'], pos['mag_sl2_price'], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Didnt Close Between SL1 AND SL2 Price! Close Price: {pos['close_price']} / MagSL1Price: {pos['mag_sl1_price']} / MagSL2Price: {pos['mag_sl2_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['d2']-td(minutes=1)}'"    
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F2 Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date < '{pos['close_date']}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagSL2 before close! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagTP before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "F", "MagOpen", "MAG-TIME-LIMIT"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) <= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower or Equal to TE: {config['T'][0]} But Status is F!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3'])-1 != config['MagTimeLimit']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has MagTL problem! Close Date: {pos['close_date']} Minus D3: {pos['d3']} in Not Equal to MagTimeLimit: {config['MagTimeLimit']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Close Price: {pos['close_price']} is Lower Than MagSL1 Price: {pos['mag_sl1_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['d2']-td(minutes=1)}'"    
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F Condition, But It Didnt Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F2 Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' <= date <= '{pos['d3'] + td(minutes=config['MagTimeEnable'])}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "MagOpen", "MAGTP"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L% problem! Calculated Open Price: {pos['level_history'][0][0]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Greater Than TE: {config['T'][0]} But Status is L!"
            MSG.append(msg)
        if np.ceil(pos['mean_price']*(1+config['Mag_TP'])*10000)/10000 != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price {np.ceil(pos['mean_price']*(1+config['Mag_TP'])*10000)/10000} and Close Price {pos['close_price']} are not the Same! BreakEven is Considered"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before Current L-Hit! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F2 Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)

        if pos['d3']+td(minutes=config['MagTimeEnable']) > pos['close_date']:
            query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it!"
                MSG.append(msg)
        else:
            query_string = f"'{pos['d3']}' <= date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
            query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it!"
                MSG.append(msg)
    
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "MagOpen", "MAG-SL2"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L% problem! Calculated Open Price: {pos['level_history'][0][0]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Greater or Equal to TE: {config['T'][0]} But Status is L!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) > config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTimeEnable Problem! It Hit MagSL2 after MagTimeEnable!"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl2_price'], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagSL2 Price Problem! MagSL2 Activated Not on the Determined Price! Close Price: {pos['close_price']} / MagSL2 Price = {pos['mag_sl2_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before entering New Level! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagSL2 before close! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagTP before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "MagOpen", "MAG-SL1-AfterTE"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L% problem! Calculated Open Price: {pos['level_history'][0][0]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Greater or Equal to TE: {config['T'][0]} But Status is L! "
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) < config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTimeEnable Problem! Close Date Minus D3 is Lower than MagTimeEnable"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} MagSL1% Problem! MagSL1 Activated Not on the Determined Price! Close Price: {pos['close_price']} / MagSL2 Price = {pos['mag_sl1_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)

        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before Current L-Hit! Touch or Ingore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "MagOpen", "MAG-SL1-On-TE"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L% problem! Calculated Open Price: {pos['level_history'][0][0]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem!  D2: {pos['d2']} Minus D1: {pos['d1']} is Greater or Equal to TE: {config['T'][0]} But Status is L!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) != config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTE problem! Close Date Minus D3 Is Not Equal to MagTimeEnable!"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '>') or limit(pos['close_price'], pos['mag_sl2_price'], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Didnt Close Between SL1 AND SL2 Price! Close Price: {pos['close_price']} / MagSL1Price: {pos['mag_sl1_price']} / MagSL2Price: {pos['mag_sl2_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagSL2 before close! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagTP before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "MagOpen", "MAG-TIME-LIMIT"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L% problem! Calculated Open Price: {pos['level_history'][0][0]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}% "
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem!  D2: {pos['d2']} Minus D1: {pos['d1']} is Greater or Equal to TE: {config['T'][0]} But Status is L!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3'])-1 != config['MagTimeLimit']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Didnt Hit MagTimeLimit on the Right Spot! Close Date: {pos['close_date']} Minus D3: {pos['d3']} is Not Equal to MagTL: {config['MagTimeLimit']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Close Price: {pos['close_price']} is Lower Than MagSL1 Price: {pos['mag_sl1_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Inore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "MagOpen", "MAGTP"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem!  O%: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L'][0]}"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is not Equal to TE: {config['T'][0]} But Status is O!"
            MSG.append(msg)
        if np.ceil(pos['mean_price']*(1+config['Mag_TP'])*10000)/10000 != pos['close_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has close price problem! Calculated TP Price {np.ceil(pos['mean_price']*(1+config['Mag_TP'])*10000)/10000} and Close Price {pos['close_price']} are not the Same! BreakEven is Considered"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ingore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)

        if pos['d3']+td(minutes=config['MagTimeEnable']) > pos['close_date']:
            query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
        else:        
            query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
            query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
            if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
                msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it! Touch is Possible"
                MSG.append(msg)
    
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "MagOpen", "MAG-SL2"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem! O%: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L'][0]}"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is not Equal to TE: {config['T'][0]} But Status is O!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) > config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTimeEnable Problem!  Close Date: {pos['close_date']} Minus D3: {pos['d3']} in Greater THan MagTimeEnable: {config['MagTimeEnable']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl2_price'], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagSL2 Price Problem! MagSL2 Didnt Activat on the Determined Price! Close Price: {pos['close_price']} / MagSL2 Price = {pos['mag_sl2_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagSL2 before close! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagTP before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "MagOpen", "MAG-SL1-AfterTE"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem!  O%: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L'][0]}"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem!  D2: {pos['d2']} Minus D1: {pos['d1']} is not Equal to TE: {config['T'][0]} But Status is O!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) < config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTimeEnable Problem!  Close Date: {pos['close_date']} Minus D3: {pos['d3']} is Lower than MagTimeEnable: {config['MagTimeEnable']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} MagSL1% Problem! MagSL1 Activated Not on the Determined Price! Close Price: {pos['close_price']} / MagSL2 Price = {pos['mag_sl1_price']}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition before, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "MagOpen", "MAG-SL1-On-TE"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem! O%: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L'][0]}"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem!  D2: {pos['d2']} Minus D1: {pos['d1']} is not Equal to TE: {config['T'][0]} But Status is O!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3']) != config['MagTimeEnable']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagTE problem!  Close Date: {pos['close_date']} Minus D3: {pos['d3']} in Not Equal to MagTimeEnable: {config['MagTimeEnable']}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '>') or limit(pos['close_price'], pos['mag_sl2_price'], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has MagSL1 or MagSL2 problem! Close Price is Even Lower than MagSL2 or Greater than MagSL1"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch Or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagSL2 before close! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit MagTP before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "MagOpen", "MAG-TIME-LIMIT"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem!  O%: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L'][0]}"
            MSG.append(msg)
        if limit(pos['p3'], pos['level_history'][1][1], lim, '>'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F2% problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem!  D2: {pos['d2']} Minus D1: {pos['d1']} is not Equal to TE: {config['T'][0]} But Status is O!"
            MSG.append(msg)
        if to_m(pos['close_date']-pos['d3'])-1 != config['MagTimeLimit']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Close Date: {pos['close_date']} Minus D3: {pos['d3']} is Not Equal to MagTimeLimit: {config['MagTimeLimit']}!"
            MSG.append(msg)
        if limit(pos['close_price'], pos['mag_sl1_price'], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit SL1 Before TimeLimit and after MagTimeEnable!"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['v3']+pos['profit'], (pos['cv1']+pos['cv2']+pos['cv3'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same!"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before! Touch OR Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date < '{pos['d3']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Hit TP1 Before Entering MAG! Touch is Possible"
            MSG.append(msg)
        if float(candles.query(query_string).low.min())<=pos['level_history'][1][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has Seen a Price Lower Than F Price, Before D3! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['d3']+td(minutes=config['MagTimeEnable'])}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl2_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL2 Condition, But Didnt Hit it! Touch is POssible"
            MSG.append(msg)
        query_string = f"'{pos['d3']+td(minutes=config['MagTimeEnable'])}' <= date <= '{pos['close_date']-td(minutes=1)}'"
        if float(candles.query(query_string).low.min())<=pos['mag_sl1_price']:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had MagSL1 Condition, But Didnt Hit it! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d3']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['mean_price']*(1+config['Mag_TP']):
            msg = f"This ID {pos['ID']} with this status {pos['status']} TP Hit Condition Before This! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "F", "MAG-QUE-FULL"]:
        # Close Price Should be Equal to F2Price
        if limit(pos['p2'], pos['level_history'][0][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if limit(pos['close_price'], pos['level_history'][1][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has F2 price problem! Calculated Open Price: {pos['level_history'][1][1]}, Real Open Price: {pos['p3']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) <= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Lower OR Equal to TE: {config['T'][0]} But Status is F!"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['profit'], (pos['cv1']+pos['cv2'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! FEE Is Considered"
            MSG.append(msg)
        
        query_string = f"'{pos['d1']}' < date <= '{pos['d1']+td(minutes=config['T'][0])}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, Before Hitting F! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']+td(minutes=config['T'][0])}' < date <= '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][1]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had F1 Condition, Before Current F-Hit! Touch or Ignore is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_1 before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "L", "MAG-QUE-FULL"]:
        if limit(pos['p2'], pos['level_history'][0][0], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has L% problem!"
            MSG.append(msg)
        if limit(pos['close_price'], pos['level_history'][1][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has F1 price problem!"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) >= config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Greater Than TE: {config['T'][0]} But Status is L!"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['profit'], (pos['cv1']+pos['cv2'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)

        query_string = f"'{pos['d1']}' < date <= '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} Had L Condition, Before Hitting L! Touch or Ignore is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_1 before close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    elif pos['status'] == ["Io", "O", "MAG-QUE-FULL"]:
        if limit(pos['p2'], pos['level_history'][0][1], lim, '>') or limit(pos['p2'], pos['level_history'][0][0], lim, '<'):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has F% or L% problem! O% Hit: {1 - (pos['p2']/pos['p1'])} is Either Higher Than F%: {config['F'][0]} or Lower Than L%: {config['L'][0]}"
            MSG.append(msg)
        if limit(pos['close_price'], pos['level_history'][1][1], lim, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} Has F2 price problem! Calculated Open Price: {pos['level_history'][0][1]}, Real Open Price: {pos['p2']} Diff Between these 2 is Higher Than {lim}%"
            MSG.append(msg)
        if to_m(pos['d2']-pos['d1']) != config['T'][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has TE problem! D2: {pos['d2']} Minus D1: {pos['d1']} is Not Equal to TE: {config['T'][0]}"
            MSG.append(msg)
        if limit(pos['v1']+pos['v2']+pos['profit'], (pos['cv1']+pos['cv2'])*pos['close_price']-pos['allocation_fee']-pos['release_fee'], 0.00001, '!='):
            msg = f"This ID {pos['ID']} with this status {pos['status']} has volume problem! Bought and Sold Volume are Not the Same! Fee is Considered"
            MSG.append(msg)
        query_string = f"'{pos['d1']}' < date < '{pos['d2']}'"
        if float(candles.query(query_string).low.min())<=pos['level_history'][0][0]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit L before TE! Touch is Possible"
            MSG.append(msg)
        if candles.query(query_string).high.max()>=pos['level_history'][0][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_0 before lvl1! Touch is Possible"
            MSG.append(msg)
        query_string = f"'{pos['d2']}' < date <= '{pos['close_date']-td(minutes=1)}'"
        if candles.query(query_string).high.max()>=pos['level_history'][1][4]:
            msg = f"This ID {pos['ID']} with this status {pos['status']} has hit TP price_1 before Current Close! Touch is Possible"
            MSG.append(msg)
    
        return MSG

    else:
        msg = f"This ID {pos['ID']} has this status {pos['status']} and we don't check it!"
        MSG.append(msg)
        return MSG

