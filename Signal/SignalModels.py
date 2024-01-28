import pandas as pd
import numpy as np
from datetime import datetime as dt



class SignalType:
    default = "def"
    NOSIGNAL = "NO"
    V3_2 = "V3_2"
    STT = "STT"

class Signal:
    def __init__(self, tr1, tr2, tr3, mean_c, slope_c, bw0, bw1, sr, time_before, limit_ratio) -> None:

        self.last_3_2_date = dt(2020,8,22,7,1,0)
        self.since_last_3_2 = np.inf
        self.timerange1 = tr1
        self.timerange2 = tr2
        self.timerange3 = tr3
        self.mean_coef = mean_c
        self.slope_coef = slope_c
        self.bw0 = bw0
        self.bw1 = bw1
        self.sr = sr
        self.time_before_stt = time_before
        self.l0_limit_ratio = limit_ratio

    def detect_3_2(self, candles:pd.DataFrame):
        copy_candles = candles.iloc[-(self.bw0+self.bw1):].copy()
        copy_candles['body'] = (copy_candles.high - copy_candles.low) / ((pd.Series(copy_candles.open <= copy_candles.close, dtype=int)*copy_candles.low) + (pd.Series(copy_candles.open > copy_candles.close, dtype=int)*copy_candles.high))
        copy_candles['body_window'] = copy_candles.body.rolling(self.bw0).mean()
        signal_3_2 = (copy_candles.body_window > copy_candles.body_window.rolling(self.bw1).quantile(self.sr).shift(1)).iloc[-1]
        return signal_3_2

    def detect_stt(self, candles:pd.DataFrame):
        copy_candles = candles.iloc[-(self.timerange3):].copy()
        candles_mean1=copy_candles.close.rolling(self.timerange1).mean().iloc[-1]
        candles_mean2=copy_candles.close.shift(self.timerange1).rolling(self.timerange2-self.timerange1).mean().iloc[-1]
        candles_mean3=copy_candles.close.shift(self.timerange2).rolling(self.timerange3-self.timerange2).mean().iloc[-1]
        if (candles_mean1 > (candles_mean2*self.mean_coef)) and (candles_mean2 > candles_mean3):
            candles_slope1 = np.polyfit(range(self.timerange1), copy_candles['close'].iloc[-self.timerange1:].values , 1)[0]
            candles_slope2 = np.polyfit(range(self.timerange2-self.timerange1), copy_candles['close'].iloc[-self.timerange2:-self.timerange1].values , 1)[0]
            candles_slope3 = np.polyfit(range(self.timerange3-self.timerange2), copy_candles['close'].iloc[-self.timerange3:-self.timerange2].values , 1)[0]
            stt_signal = ((candles_slope1>(candles_slope2*self.slope_coef))  & (candles_slope2>candles_slope3) & (candles_slope3>0))
        else:
            stt_signal = False
        return stt_signal
    
    def detect(self ,candles, money_manager) -> SignalType:
        self.since_last_3_2 = (candles.iloc[-1].date - self.last_3_2_date).total_seconds()/60
        if  self.detect_3_2(candles):
            self.last_3_2_date = candles.iloc[-1].date
            return SignalType.V3_2
        elif (self.since_last_3_2 > self.time_before_stt) and (money_manager.limits[0]>money_manager.original_limits[0] * self.l0_limit_ratio) and self.detect_stt(candles):
            return SignalType.STT
        else:
            return SignalType.NOSIGNAL


