import json
import auxil.tg as tg
from Signal.SignalModels import SignalType
from datetime import datetime as dt
import pandas as pd
import numpy as np
from tabulate import tabulate
import db.mongo
from copy import deepcopy
from auxil.utils import (to_m, round_price, FEE, MARKET_FEE, LIMIT_FEE, rv)
from auxil.Binance.Bot import BinanceBot
from .PositionStatus import OpenStatus, CloseStatus, OrderType
from .PositionStatus import pstatus_decode, pstatus_encode
from auxil.logist import LOG
from dataclasses import asdict
# ---------------------------------------------------------------------------- #
#                                 Custom Import                                #
# ---------------------------------------------------------------------------- #
'''
Change these based on your config
'''
from auxil.MagManagers.Mag import MagManager
from auxil.MoneyManagers.CMManager import CMManager as MoneyManager
from Configs.CompoundConfig import CompoundConfig as Config
from auxil.TpLive.tplive_len10 import tplive_len10 as tplive


def n_round(value):
    if value is None:
        return value
    else:
        return round(value, 4)


# symbols_info = json.load(open("./Configs/exchange_info.json"))['s']



class PositionBasic():
    def _parse_config(self, config: dict) -> Config:
        pConfig = Config(
            **config
        )
        pConfig.copy()
        return pConfig

    def __init__(self, uuid: str,  current_price: float, config: dict,
                 money_manager: MoneyManager, mag_manager: MagManager,
                 initial_dollar: float, is_long: bool, candles: pd.DataFrame,
                 current_date: dt, simulation: bool = True,
                 reload_data: dict = None, signal_type: SignalType = SignalType.default) -> None:

        self.is_long = is_long
        self.money_manager: MoneyManager = money_manager
        self.mag_manager = mag_manager

        self._K = -1
        self.open_trades = 0  # Logging Purpose

        self.configs = self._parse_config(config)

        self.open_prices = []
        self.volumes = []
        self.coin_volumes = []
        self.open_dates = []
        self.status = []
        self.level_history = []
        self.initial_dollar = initial_dollar
        self.done = False
        self.in_mag = False
        self.mag_open_date = None
        self.profit = None
        self.pure_profit = None
        self.close_price = None
        self.close_date = None
        self.close_event = None
        self.close_market = None
        self.current_price = current_price
        self.current_date = current_date
        self.signal_date = self.current_date
        self._alpha_hit = False
        self._mag_tp_hit = False
        self.on_Te = True
        self.candles = candles

        self.al_fee = 0
        self.rel_fee = 0
        self.low_price = None
        self.last_current_date = current_date
        
        self.last_min_price = np.inf

        self.pid = str(uuid)
        self.symbol = self.configs.symbol
        self.bot = None if simulation else BinanceBot(symbol=self.symbol)

        self.simulation = simulation
        self.signal_type = signal_type

        self.MAX_DEPTH = len(self.configs.L) - 1

        if reload_data is None:
            self.open_new(current_price, self.initial_dollar, self.current_date, status=OpenStatus.InitialOpen)
        else:
            # Reload Position from database
            self.reload_position(reload_data)

    def mongo_save(self, force_save=False):
        if self.simulation and not force_save:
            return
        document = self.get_info()
        db.mongo.MONGOC.upsert_postion(document, str(self.pid))
    # ---------------------------------------------------------------------------- #
    #                               END Reload & Save                              #
    # ---------------------------------------------------------------------------- #

    def update_candle(self, new_candles):
        self.candles = new_candles

    # ---------------------------------------------------------------------------- #
    #                                      Trade                                   #
    # ---------------------------------------------------------------------------- #

    def market_close(self, total_coin: int, close_event: CloseStatus) -> float:
        '''
        #### `Returns : Close Price`  
        '''
        # log-: market close called, inputs: self.pid, total_coin, dt.utcnow(), close_event
        LOG.info("market_close_strategy", extra={"pid": self.pid,
                                                 "total_coin": total_coin,
                                                 "close_event": close_event.status
                                                 })
        if self.simulation:
            return self.current_price
        return self.bot.close_market(self.is_long, total_coin, self.pid, close_event)

    def cancel_orders(self):
        if not self.simulation:
            return self.bot.cancel_orders(self.pid)

    def market_open(self, status: OpenStatus, coin_volume: int):
        '''
        #### `Returns : Open Price`  
        '''
        # log-: market close called, inputs: self.pid, coin_volume, dt.utcnow(), status
        if self.simulation:
            return self.current_price
        return self.bot.open_position(self.is_long, self.pid, status, coin_volume)

    def set_tp(self, tp_price: float,  coinvolume: int, status: CloseStatus):
        self.cancel_orders()  # Cancel Tp order
        self.tp_price = tp_price
        # log-: market close called, inputs: self.pid, coinvolume, tp_price, dt.utcnow(), status
        if not self.simulation:
            return self.bot.set_tp(self.is_long, self.pid, tp_price, coinvolume, status)

    def order_limit_open(self, price: float,  coinvolume: int):
        raise NotImplementedError()

    def order_market_open(self, price: float,  coinvolume: int):
        raise NotImplementedError()

    # ---------------------------------------------------------------------------- #
    #                                    END BOT                                   #
    # ---------------------------------------------------------------------------- #

    def new_level(self, price: float, K: int):
        c = self.configs
        L = c.L[K]
        F = c.F[K]
        T = c.T[K]
        G = c.G[K]

        if self._K == 0 and self.configs.Use_tp_live_lvl0:
            # log-: get alpha, inputs: self.pid, self.current_date
            LOG.debug("get_alpha", extra={"pid": self.pid})
            # ---------------------------------------------------------------------------- #
            tp_live = tplive(self.is_long, self.candles, 14400)
            G = tp_live.get_tp(self.configs.g0_percentile)
            # ---------------------------------------------------------------------------- #
            # log-: get alpha, inputs: self.pid, G, self.current_date
            LOG.debug("get_alpha_G", extra={"pid": self.pid, "G": G,  "K": self._K})
        elif self._K == 1 and self.configs.Use_tp_live_lvl1:
            # log-: get alpha, inputs: self.pid, self.current_date
            LOG.debug("get_alpha", extra={"pid": self.pid})
            # ---------------------------------------------------------------------------- #
            tp_live = tplive(self.is_long, self.candles, 14400)
            G = tp_live.get_tp(self.configs.g1_percentile)
            # ---------------------------------------------------------------------------- #
            # log-: get alpha, inputs: self.pid, G, self.current_date
            LOG.debug("get_alpha_G", extra={"pid": self.pid, "G": G, "K": self._K})

        if not self.is_long:
            # ----------------------------------- SHORT ---------------------------------- #
            L = -L
            F = -F

        self.Li = price * (1 - L)
        self.Fi = price * (1 - F)
        self.Ti = T
        self.Gammai = G

        self.level_history.append([n_round(self.Li),
                                   n_round(self.Fi),
                                   n_round(self.Ti),
                                   n_round(self.Gammai)])

    def get_tp_price(self) -> float:
        if self.is_long:
            tp_price_gamma = self.get_last_open_price() * (1 + self.Gammai + FEE)
            tp_price_fee = np.ceil(self.get_mean_price()*10000)/10000
            tp_price = max(tp_price_gamma, tp_price_fee)
        else:
            tp_price_gamma = self.get_last_open_price() * (1 - self.Gammai - FEE)
            tp_price_fee = np.floor(self.get_mean_price()*10000)/10000
            tp_price = min(tp_price_gamma, tp_price_fee)

        tp_price = round_price(self.symbol, tp_price)
        return tp_price

    def get_mag_tp_price(self, Mag_TP: float) -> float:
        if self.is_long:
            tp_price = np.ceil(self.get_mean_price()*(1 + Mag_TP)*10000)/10000
        else:
            tp_price = np.floor(self.get_mean_price()*(1 - Mag_TP)*10000)/10000

        tp_price = round_price(self.symbol, tp_price)
        return tp_price

    def get_sl_price(self) -> float:
        raise NotImplementedError()

    def get_mag_sl_price(self) -> float:
        if self.is_long:
            return self.get_last_open_price() * (1 - self.configs.Mag_SL)
        else:
            return self.get_last_open_price() * (1 + self.configs.Mag_SL)

    def allocation(self, dollar_volume: float):
        if not self.money_manager.pre_allocate(self.signal_date, self.current_date, dollar_volume, self._K + 1, position_id=self.pid):
            if self._K == -1:
                # SIG_OPEN_DRY_WALLET
                self.done = True
                if not self.simulation and False:
                    db.mongo.MONGOC.insert_ignored_signals(self.signal_date, self.signal_type)
                    tg.msg(f"IGNORED : {tg.TFmt.bold(self.pid)} 🟪" , tg.Topics.IGNORED)
            # elif self._K == 0:
            #     if self.money_manager.lvl0_SL:
            #         self.close(price=self.current_price, close_date=self.current_date, close_event=CloseStatus.lvl0_SL)
            #         self.money_manager.lvl0_SL = False

            return False
        return True

    # ---------------------------------------------------------------------------- #
    #                            region🟢 🟢 OPEN NEW 🟢 🟢                #
    # ---------------------------------------------------------------------------- #
    

    def open_new(self, oprice: float, dollar_volume: float, open_date: dt,
                 status: OpenStatus, is_mag=False, new_level=True):
        # ---------------------------------------------------------------------------- #
        #                           NO LOG BEFORE ALLOCATION                           #
        # ---------------------------------------------------------------------------- #
        dollar_volume = round(dollar_volume , 10)

        dollar_volume_before_rv = None
        if self._K == -1:
            dollar_volume_before_rv = dollar_volume
            dollar_volume, coin_volume = rv(dollar_volume, oprice , n = 0)
        else:
            coin_volume = round(dollar_volume/oprice , 0)
            
        
        # ----------------------------- Allocation Permit ---------------------------- #
        if not self.allocation(dollar_volume):
            return
        # ----------------------------- Allocation Permited ---------------------------- #

        # ------------------------------------ LOG ----------------------------------- #
        LOG.debug("open_new_rv", extra={"pid": self.pid, "dollar_volume": dollar_volume,
                                        "oprice": oprice,
                                        "dollar_volume_before_rv": dollar_volume_before_rv,
                                        "coin_volume": coin_volume
                                        })

        LOG.info("open_new", extra={"pid": self.pid,
                                    "dollar_volume": dollar_volume,
                                    "oprice": oprice,
                                    "status": status.status,
                                    "is_mag": is_mag,
                                    "new_level": new_level,
                                    "K": self._K
                                    })

        open_price = oprice if self.simulation else self.market_open(status, coin_volume)
        dollar_volume = round(coin_volume * open_price , 10)
        self.open_dates.append(open_date)
        self.money_manager.allocate(self.signal_date, self.current_date, dollar_volume, self._K + 1, position_id=self.pid)

        self.open_prices.append(open_price)

        tmp_al_fee = self.money_manager.fee_calculator(dollar_volume, is_market=True)
        self.al_fee += tmp_al_fee

        self.volumes.append(dollar_volume)
        self.coin_volumes.append(coin_volume)

        self._K += 1
        self.status.append(status)
        self.on_Te = True

        self.open_trades += 1

        if new_level:
            self.new_level(open_price, self._K)

        if self._K == 0:
            self.low_price = self.Li
        elif self._K == 1:
            self.low_price = self.Fi
        elif self._K == 2:
            self.low_price = self.configs.Mag_SL2

        if is_mag:
            self.money_manager.mag_sl2 = (self.configs.Mag_SL2) * dollar_volume
            self.tp_price = self.get_mag_tp_price(self.configs.Mag_TP)
            self.set_tp(self.tp_price, self.get_total_coinvolume(), CloseStatus.MagTP)
        else:
            self.tp_price = self.get_tp_price()
            self.set_tp(self.tp_price, self.get_total_coinvolume(), CloseStatus.TP)

        self.level_history[-1].append(self.tp_price)
        # print(f'new order {open_price} with {tp_price}')
        self.mongo_save()
        
        tg.msg(f"Open New #p_{self.pid} \n K:{self._K} {'⚠' if self._K == 1 else ''} \n Price:{tg.TFmt.mono(open_price)}", tg.Topics.Open)
        if self.in_mag:
            tg.msg("🆘" ,tg.Topics.Open , add_date_str=False)

    # ---------------------------------------------------------------------------- #
    #                               region🔴🔴 CLOSE 🔴 🔴                       #
    # ---------------------------------------------------------------------------- #

    
    def close(self, price: float, close_date: dt, close_event: CloseStatus):
        LOG.info("close", extra={"pid": self.pid, "price": price, "close_event": close_event.status})
        self.cancel_orders()
        if not self.simulation:
            self.close_market = price is None
            if self.close_market:
                price = self.market_close(self.get_total_coinvolume(), close_event)

        profit = self.get_prof(price, self.close_market)

        self.profit = profit
        self.rel_fee = self.money_manager.fee_calculator(self.get_total_coinvolume()*price, is_market=self.close_market)
        self.pure_profit = self.profit - self.rel_fee
        self.close_price = price
        self.close_date = close_date
        self.done = True
        self.money_manager.release(self.volumes, self.get_total_coinvolume()*price, close_date,
                                   is_makret_fee=self.close_market,
                                   position_id=self.pid
                                   )
        self.close_event = close_event

        self.status.append(close_event)

        if self.in_mag:
            self.mag_manager.release(pid=self.pid)

        self.mongo_save()

        profit_logo = "✅" if self.pure_profit > 0 else "❌"
        tg.msg(f"Closed PID : #p_{self.pid}\n profit:{round(self.pure_profit , 4)} {profit_logo} \n Price: {tg.TFmt.mono(price)} ", tg.Topics.Close)

    def check_tp_hit(self) -> bool:
        if self.simulation:
            return self.close_target_hit_check(self.tp_price, self.current_price)
        return self._alpha_hit

    def check_mag_tp_hit(self) -> bool:
        if self.simulation:
            return self.close_target_hit_check(self.tp_price, self.current_price)
        return self._mag_tp_hit
    # ---------------------------------------------------------------------------- #
    #                                     region 🅿PROC🅿                                    #
    # ---------------------------------------------------------------------------- #
    def proc(self, current_price, current_date):
        if self.done:
            return
        jump = False
        # print("proc" , current_price)

        d = current_date
        self.current_date = d
        # print("proc is here")
        if self._K != 0 and self.open_dates[-1] == self.current_date and self.simulation:
            return

        self.current_price = current_price

        if to_m(self.current_date-self.last_current_date) == 1:
            if self.current_price < self.last_min_price:
                jump = True
            self.last_min_price = current_price

        if self.current_price < self.last_min_price:
            self.last_min_price = self.current_price

        if self.in_mag:
            return self.mag_proc(current_price, current_date)

        time_passed = to_m(d - self.open_dates[-1]) >= self.Ti
        on_time_limit = to_m(d - self.open_dates[-1]) == self.Ti
        non_mag = self._K < self.MAX_DEPTH
        mag_condition = self._K == self.MAX_DEPTH

        # print(current_price , '#'*10 , '\n' , self.open_target_hit_check(self.Fi, current_price) , time_passed , non_mag , '\n' + '#' * 10)

        if time_passed:
            self.low_price = self.Fi

        if self.check_tp_hit():
            price = self.tp_price
            self.close(price, close_date=d, close_event=CloseStatus.TP)

        elif self.open_target_hit_check(self.Li, current_price) and (not time_passed) and non_mag:
            if self.simulation:
                self.open_new(oprice=self.Li, dollar_volume=self.coin_volumes[0] * self.Li * self.configs.M[self._K], open_date=d, status=OpenStatus.L)
            else:
                self.open_new(oprice=current_price, dollar_volume=self.coin_volumes[0] * current_price * self.configs.M[self._K], open_date=d, status=OpenStatus.L)

        elif on_time_limit and non_mag and self.on_Te:
            self.on_Te = False
            if self.open_target_hit_check(self.Fi, current_price):
                self.open_new(oprice=current_price, dollar_volume=self.coin_volumes[0] * current_price * self.configs.M[self._K], open_date=d, status=OpenStatus.CandleOpen)

        elif self.open_target_hit_check(self.Fi, current_price) and time_passed and non_mag:
            if self.simulation:
                self.open_new(oprice=self.Fi, dollar_volume=self.coin_volumes[0] * self.Fi * self.configs.M[self._K], open_date=d, status=OpenStatus.F)
            else:
                self.open_new(oprice=current_price, dollar_volume=self.coin_volumes[0] * current_price * self.configs.M[self._K], open_date=d, status=OpenStatus.F)

        
        # ---------------------------------------------------------------------------- #
        #                                      END                                     #
        # ---------------------------------------------------------------------------- #

        elif mag_condition and self.open_target_hit_check(self.Fi, current_price):
            if self.is_long:
                if self.mag_manager.was_in_que > 0 or not self.simulation or jump:
                    open_price = current_price
                else:
                    open_price = self.Fi
                mag_volume = self.configs.MAG_Multiplier * self.coin_volumes[0] * open_price
                if self.mag_manager.isAvailable() and self.money_manager.mag_money_available(mag_volume) and (self.mag_manager.last_mag_close_date != d or not self.simulation):
                    self.open_mag(open_price, current_date)

                if self.mag_manager.at_que > self.mag_manager.quelimit:
                    LOG.debug("position_mag_que_full", extra={"pid": self.pid,
                                                              "mag_at_que": self.mag_manager.at_que,
                                                              "mag_quelimit": self.mag_manager.quelimit,
                                                              })
                    self.mag_manager.leave_que()
                    if self.simulation:
                        self.close_market = True
                        self.close(self.current_price,  d,  close_event=CloseStatus.MAG_QUE_FULL)
                    else:
                        self.close(None,  d,  close_event=CloseStatus.MAG_QUE_FULL)
                    # self.mag_manager.leave_que()
            else:
                if self.simulation:
                    self.close_market = True
                    self.close(self.Fi, self.current_date, CloseStatus.SHORT_SL)
                else:
                    self.close(None, self.current_date, CloseStatus.SHORT_SL)
        self.last_current_date = self.current_date

    def open_mag(self, current_price: float, current_date: dt):
        mag_volume = self.configs.MAG_Multiplier * self.coin_volumes[0] * current_price
        if not self.configs.mag_te:
            self.configs.MagTimeEnable = 0
            self.configs.Mag_SL2 = self.configs.Mag_SL
        self.money_manager.mag_te = False

        self.in_mag = True
        self.mag_open_date = current_date

        self.mag_manager.consume(pid=self.pid)

        self.open_new(current_price, mag_volume, current_date, status=OpenStatus.MagOpen, new_level=False, is_mag=True)

    def get_mean_price(self):
        if self.is_long:
            return np.average(np.array(self.open_prices)*(1+MARKET_FEE), weights=self.coin_volumes) * (1/(1-LIMIT_FEE))
        else:
            return np.average(np.array(self.open_prices)*(1-MARKET_FEE), weights=self.coin_volumes) * (1/(1+LIMIT_FEE))

    def get_total_coinvolume(self):
        return round(sum(self.coin_volumes) , ndigits=0)

    def mag_proc(self, current_price, current_date):
        d = current_date
        self.current_price = current_price

        tp = self.configs.Mag_TP
        sl1 = self.configs.Mag_SL
        sl2 = self.configs.Mag_SL2
        mag_time_limit = self.configs.MagTimeLimit

        if self.check_mag_tp_hit():
            self.configs.Mag_TP = tp
            close_price = self.tp_price
            self.close(close_price, d, close_event=CloseStatus.MagTP)
            self.mag_manager.last_mag_close_date = d

            return

        Mag_trade_time = to_m(d - self.mag_open_date)
        mag_after_te_time = mag_time_limit-self.configs.MagTimeEnable

        if Mag_trade_time >= self.configs.MagTimeEnable:
            self.low_price = self.configs.Mag_SL

        if Mag_trade_time <= mag_time_limit:
            if (Mag_trade_time > self.configs.MagTimeEnable) and self.configs.mag_tp_var:
                if Mag_trade_time <= self.configs.MagTimeEnable+(mag_after_te_time)/3:
                    tp = tp - 3 * tp * ((Mag_trade_time)-self.configs.MagTimeEnable) / (mag_after_te_time)
                else:
                    tp = 0
                self.set_tp(self.get_mag_tp_price(tp), self.coin_volumes[-1], CloseStatus.MagTP)
                # log: Mag tp changed, inputs: self.pid, CloseStatus.MagTP, d

            elif Mag_trade_time == self.configs.MagTimeEnable and self.on_Te:
                self.on_Te = False
                if self.open_target_hit_check(self.get_Mag_SL_price(), current_price):
                    # log: Mag SL on TE, inputs: self.pid, CloseStatus.MAG_SL1_On_TimeEn, d

                    close_price = current_price
                    if self.simulation:
                        self.close_market = True
                        self.close(close_price, close_date=d, close_event=CloseStatus.MAG_SL1_On_TimeEn)
                    else:
                        self.close(None, close_date=d, close_event=CloseStatus.MAG_SL1_On_TimeEn)
                    self.mag_manager.last_mag_close_date = d

            elif self.open_target_hit_check(self.get_Mag_SL_price(), current_price) and (Mag_trade_time >= self.configs.MagTimeEnable):
                self.configs.Mag_TP = tp
                if self.simulation:
                    close_price = self.get_Mag_SL_price()
                else:
                    close_price = current_price

                if self.simulation:
                    self.close_market = True
                    self.close(close_price, close_date=d, close_event=CloseStatus.MAG_SL1_AfterTimeEn)
                else:
                    self.close(None, close_date=d, close_event=CloseStatus.MAG_SL1_AfterTimeEn)
                self.mag_manager.last_mag_close_date = d

            elif self.open_target_hit_check(self.get_mag_sl2_price(), current_price):
                if self.simulation:
                    close_price = self.get_mag_sl2_price()
                else:
                    close_price = current_price

                if self.simulation:
                    self.close_market = True
                    self.close(close_price, close_date=d, close_event=CloseStatus.MAG_SL2)
                else:
                    self.close(None, close_date=d, close_event=CloseStatus.MAG_SL2)
                self.mag_manager.last_mag_close_date = d

        else:

            self.configs.Mag_TP = tp
            close_price = current_price
            if self.simulation:
                self.close_market = True
                self.close(close_price, close_date=d, close_event=CloseStatus.MAG_TIME_LIMIT)
            else:
                self.close(None, close_date=d, close_event=CloseStatus.MAG_TIME_LIMIT)
            self.mag_manager.last_mag_close_date = d

    def __str__(self) -> str:
        side = "LONG" if self.is_long else "SHORT"
        return str(
            "\n"+"\n" +
            f"[{side}] Profit:{self.profit}" +
            f"   Done : {self.done}" + "\n" +
            f"Close:{self.close_price} @ {self.close_date} {self.Li = }, {self.Fi = }" + "\n" +
            tabulate(list(zip(self.open_dates, self.volumes, self.open_prices, self.status)),
                     headers=['Date', 'V', 'Price', 'Status'], tablefmt="psql")
            + "\n" + "END" + "\n")

    def __repr__(self) -> str:
        return self.__str__()

    def get_last_open_price(self):
        return self.open_prices[-1]

    def get_value(self, value: list, k: int):
        if self._K >= k:
            return value[k]
        else:
            return None
        # ---------------------------------------------------------------------------- #
    #                                 Reload & Save                                #
    # ---------------------------------------------------------------------------- #

    def reload_position(self, reload_data: dict):
        '''
        Reloader 
        Configs get read from the CONFIG FILE !!!!
        '''
        self.pid = (reload_data['ID'])
        self.is_long = reload_data['is_long']

        if reload_data.get("configs"):
            self.configs = Config(**reload_data["configs"])
            self.configs.copy()

        # ['L0', 'L1'] for a Open , (F | L)  level
        self.signal_type = reload_data['signal_type']
        self._K = reload_data['k']
        self.open_trades = len(reload_data.keys())
        self.open_prices = [reload_data[p] for p in ['p1', 'p2', 'p3'] if reload_data[p] is not None]
        self.volumes = [reload_data[v] for v in ['v1', 'v2', 'v3'] if reload_data[v] is not None]
        self.coin_volumes = [reload_data[v] for v in ['cv1', 'cv2', 'cv3'] if reload_data[v] is not None]

        self.open_dates = [reload_data[d] for d in ['d1', 'd2', 'd3'] if reload_data[d] is not None]

        self.status = [pstatus_decode(v) for v in reload_data["status"]]

        self.in_mag = reload_data['in_mag']
        self.current_date = dt.utcnow()
        self.signal_date = self.open_dates[0]

        self.reload_date = self.current_date

        self.level_history = reload_data['level_history']
        self.Li = self.level_history[-1][0]
        self.Fi = self.level_history[-1][1]
        self.Ti = self.level_history[-1][2]
        self.Gammai = self.level_history[-1][3]

        self.tp_price = reload_data['tp_price']
        self.initial_dollar = reload_data['initial_dollar']

        self.al_fee = reload_data["allocation_fee"]

        if self.in_mag:
            self.mag_open_date = self.open_dates[-1]

        reload_data["pid"] = self.pid
        LOG.info("reloaded_position", extra=reload_data)

        return

    def get_info(self):
        info = {
            'ID': str(self.pid),
            'd1': self.get_value(self.open_dates, 0),
            'v1': (self.get_value(self.volumes, 0)),
            'cv1': (self.get_value(self.coin_volumes, 0)),
            'p1': (self.get_value(self.open_prices, 0)),
            'd2': self.get_value(self.open_dates, 1),
            'v2': (self.get_value(self.volumes, 1)),
            'cv2': (self.get_value(self.coin_volumes, 1)),
            'p2': (self.get_value(self.open_prices, 1)),
            'd3': self.get_value(self.open_dates, 2),
            'v3': (self.get_value(self.volumes, 2)),
            'cv3': (self.get_value(self.coin_volumes, 2)),
            'p3': (self.get_value(self.open_prices, 2)),
            'profit': (self.pure_profit),
            'allocation_fee': (self.al_fee),
            'release_fee': (self.rel_fee),
            'level_history': self.level_history,
            'is_long': self.is_long,
            'done': self.done,
            'in_mag': self.in_mag,
            "mean_price": self.get_mean_price(),
            # ---------------------------------------------------------------------------- #
            'status': [pstatus_encode(v) for v in self.status],
            # ---------------------------------------------------------------------------- #
            'close_event': pstatus_encode(self.close_event),
            # ---------------------------------------------------------------------------- #
            'close_date': self.close_date,
            'close_price': (self.close_price),
            'k': self._K,
            'initial_dollar': self.initial_dollar,
            'gamma': self.Gammai,
            'signal_type': self.signal_type,
            'tp': self.tp_price / self.open_prices[-1],
            'tp_price': float(self.get_mag_tp_price(self.configs.Mag_TP)) if self.in_mag else self.get_tp_price(),
            'mag_tp_price': None if not self.in_mag else float(self.get_mag_tp_price(self.configs.Mag_TP)),
            'mag_sl1_price': None if not self.in_mag else (1 - self.configs.Mag_SL) * self.open_prices[-1],
            'mag_sl2_price': None if not self.in_mag else (1 - self.configs.Mag_SL2) * self.open_prices[-1],
            'configs': asdict(self.configs)
        }

        return info

    def get_prof(self, price: float, close_market: bool):
        # Opening fees are tracked separately from the volume. Closing fees are booked on release.
        total_open = sum(self.volumes)
        total_close = sum(self.coin_volumes) * price

        if self.is_long:
            profit = total_close - total_open
        else:
            profit = total_open - total_close

        return profit - self.al_fee

    def open_target_hit_check(self, target: float, current_price: float):
        if self.is_long:
            return current_price < target
        else:
            return current_price > target

    def close_target_hit_check(self, target: float, current_price: float):
        if self.is_long:
            return current_price >= target
        else:
            return current_price <= target

    def get_Mag_SL_price(self) -> float:
        if self.is_long:
            return self.get_last_open_price() * (1 - self.configs.Mag_SL)
        else:
            return self.get_last_open_price() * (1 + self.configs.Mag_SL)

    def get_mag_sl2_price(self) -> float:
        if self.is_long:
            return self.get_last_open_price() * (1 - self.configs.Mag_SL2)
        else:
            return self.get_last_open_price() * (1 + self.configs.Mag_SL2)

    def limit_got_filled(self, status: CloseStatus):
        if self.simulation:
            raise Exception("no limit_got_filled in simulation ")

        if status == CloseStatus.TP:
            self._alpha_hit = True
        if status == CloseStatus.MagTP:
            self._mag_tp_hit = True

        if self.check_tp_hit():
            self.close(self.tp_price, close_date=self.current_date , close_event=CloseStatus.TP)
