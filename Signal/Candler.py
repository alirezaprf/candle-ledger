import pandas as pd
from binance.client import Client
from datetime import timedelta, datetime as dt
import os
import os.path
import time
from auxil.utils import to_m
from auxil.decorators import retry_on_failure


class Candler:
    '''
    back_window : minutes 

    '''

    def __init__(self, symbol: str, back_window: int, simulation: bool,
                 interval="1m", futures=True, data_path="./Data/" , candles_max_len : int = None) -> None:
        self.symbol = symbol
        self.back_window = back_window
        self.simulation = simulation

        if self.simulation:
            self.binance_client = None
        else:
            self.binance_client = Client("", "")
            self.binance_client.futures_historical_klines = retry_on_failure(4, 1, 1.5)(self.binance_client.futures_historical_klines)

        self.interval = interval
        self.futures = futures

        self.start_date = dt.utcnow() - timedelta(minutes=back_window * 2)

        self.data_path = data_path
        if not os.path.exists(self.data_path):
            os.mkdir(self.data_path)

        self.candles_df = self._load_or_download()
        if candles_max_len:
            self.candles_df = self.candles_df[:candles_max_len]

        if simulation:
            self._len = len(self.candles_df)


        self.simulation_counter_index = 0

    def _download_candles(self, start: dt, end: dt) -> pd.DataFrame:
        if self.simulation:
            return None
        if end <= start:
            return None
        if self.futures:
            jdata = self.binance_client.futures_historical_klines(self.symbol, self.interval,
                                                                  start_str=int(start.timestamp()*1000),
                                                                  end_str=int(end.timestamp()*1000), limit=1000)
        else:
            jdata = self.binance_client.get_historical_klines(self.symbol, self.interval,
                                                              start_str=int(start.timestamp()*1000),
                                                              end_str=int(end.timestamp()*1000))
        if len(jdata) == 0:
            return None
        data = pd.DataFrame(jdata)
        data.columns = ["date", "open", "high", "low", "close", "volume",
                        "closetime", "QuoteAV", "NT", "Taker.buy.base", "Taker.buy", "Ignore", ]
        data = data[['date', 'open', 'high', 'low', 'close', "volume"]]
        data['date'] = pd.to_datetime(data['date'], unit='ms')
        if (dt.utcnow() - data['date'].iloc[-1]).seconds < 60:
            data.drop(data.index[-1], inplace=True)

        return data

    def _load_or_download(self, load_back_window=10) -> pd.DataFrame:

        end = dt.now()

        file_prefix = ""
        if self.futures:
            file_prefix = "F"

        file_path = self.data_path + f"{file_prefix}{self.symbol}_{self.interval}.csv"

        try:
            df = pd.read_csv(file_path, parse_dates=["date"])
            has_df = True
        except FileNotFoundError:
            has_df = False
            if self.simulation:
                raise Exception(f"Data File ({file_path}) Required for simulation")

        if not self.simulation:
            if has_df:
                # df.date = pd.to_datetime(df.date)
                df_start = df.date[0] - timedelta(seconds=1)
                def_end_index = len(df)-1
                df_end = df.date[def_end_index - load_back_window] + timedelta(seconds=1)
                df = pd.concat(
                    (
                        self._download_candles(self.start_date, df_start),
                        df[:-load_back_window],
                        self._download_candles(df_end, end)
                    )
                )
            else:
                df = self._download_candles(self.start_date, end)
                
            df.to_csv(file_path, index=False)

        columns_to_apply = [col for col in df.columns if col != 'date']

        df[columns_to_apply] = df[columns_to_apply].apply(pd.to_numeric, errors='ignore')

        return df.reset_index(drop=True)

    def wait_until_candle(self):

        if self.simulation:
            return
        else:
            sec_left = 60 - dt.now().second + 0.3  # 300ms to make sure next candle is ready
            time.sleep(sec_left)

    def candle_available(self):
        '''
        simulation -> True 

        live -> True if new candle is available
        '''
        if self.simulation:
            return True

        # print(dt.utcnow() , self.candles_df["date"].iloc[-1])
        if to_m(dt.utcnow() - self.candles_df["date"].iloc[-1]) > 1:
            return True

        return False

    def get_candles(self) -> pd.DataFrame:
        # self.wait_until_candle()
        if self.simulation:
            # ---------------------------------------------------------------------------- #
            #                            Iteration over candles                            #
            # ---------------------------------------------------------------------------- #
            sx = self.simulation_counter_index
            self.simulation_counter_index += 1
            returnValue = self.candles_df[sx: sx + self.back_window]
        else:
            # ---------------------------------------------------------------------------- #
            #                          Download And Return New DF                          #
            # ---------------------------------------------------------------------------- #
            self.start_date = dt.utcnow() - timedelta(minutes=self.back_window + 1)
            self.candles_df = self._load_or_download()
            returnValue = self.candles_df[-self.back_window:]

        if len(returnValue) < self.back_window:
            return None
        return returnValue

    def len(self):
        return self._len

# while True:
#     if c.candle_available():
#         print(c.get_candles().tail(12))
#         print("#" * 20)
#         c.wait_until_candle()
