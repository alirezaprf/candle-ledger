import pandas as pd
import numpy as np

class tplive_len10:
    def __init__(self, is_long: bool,  dataframe: pd.DataFrame, train_period: int):
        self.dataframe = dataframe.reset_index()
        self.train_period = train_period
        self.is_long = is_long

    def update(self, dataframe):
        self.dataframe = dataframe

    def _calculate_candle_length(self):
        self.train['len'] = (self.train['high'] - self.train['low']) / (
            (self.train['open'] <= self.train['close']).astype(int) * self.train['low'] +
            (self.train['open'] > self.train['close']).astype(int) * self.train['high']
        )

    def _calculate_window(self):
        self.train['len10'] = self.train.len.rolling(10).mean()

    def _construct_inc100(self):
        self.train['inc100'] = (
            (self.train['high'].shift(-100).rolling(100).max() - self.train['close']) / self.train['close']
        )

    def _construct_dec100(self):
        self.train['dec100'] = (
            -(self.train['low'].shift(-100).rolling(100).min() - self.train['close']) / self.train['close']
        )

    def _find_same_len(self, trade_index):
        length = self.train.at[trade_index, 'len10']
        self.train = self.train.iloc[10:len(self.train)-101]

        self.train['sorting_key'] = np.abs(self.train['len10'] - length)

        sort_edge = self.train.sorting_key.describe(percentiles=[0.1]).loc['10%']
        self.train = self.train[self.train.sorting_key < sort_edge]
        return self.train

    def _get_long_tp(self, percentile: int):
        trade_index = len(self.dataframe)-1
        if trade_index >= self.train_period+100:
            start = trade_index-110 - self.train_period
            if start < 0:
                start = 0
            self.train = self.dataframe[start:trade_index+1].copy(True)
            self._calculate_candle_length()
            self._calculate_window()
            self._construct_inc100()
            same = self._find_same_len(trade_index)
            if len(same) > 0:
                desired_percentile = same.inc100.describe(percentiles=[(100-percentile)/100]).loc[f'{100-percentile}%']
                tp = desired_percentile                
            else:
                tp = 0.001
        else:
            tp = 0.000101
        if tp < 0.002:
            tp = 0.002
        return tp 
    
    def _get_short_tp(self, percentile: int):
        trade_index = len(self.dataframe)-1
        if trade_index >= self.train_period+100:
            start = trade_index-110 - self.train_period
            if start < 0:
                start = 0
            self.train = self.dataframe[start:trade_index+1].copy(True)
            self._calculate_candle_length()
            self._calculate_window()
            self._construct_dec100()
            same = self._find_same_len(trade_index)
            if len(same) > 0:
                desired_percentile = same.dec100.describe(percentiles=[(100-percentile)/100]).loc[f'{100-percentile}%']
                tp = desired_percentile                
            else:
                tp = 0.001
        else:
            tp = 0.000101
        if tp < 0.002:
            tp = 0.002
        return tp 

    # def _get_short_tp(self, percentile: int):
    #     # TODO : Implement this accordingly
    #     raise NotImplementedError("tp_live_10._get_short_tp")

    def get_tp(self, percentile: int):
        if self.is_long:
            return self._get_long_tp(percentile)
        else:
            return self._get_short_tp(percentile)
