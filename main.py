import argsparse
import random
import json
import db.mongo
import pandas as pd
from auxil.Binance.Event import BinanceEvent
from datetime import datetime as dt
from auxil.utils import TimePoint, MARKET_FEE, MANUAL_EXIT_EXCEPTION, limit, to_m
from auxil.live_check import live_check
import time
from auxil.Reloader import Reloader
from auxil.logist import LOG, init_logger
from auxil.PosManager import PositionManager
from auxil.API.api import FlaskAPIServer
import auxil.tg as tg
from threading import Thread
# Change this according to your configs
# ---------------------------------------------------------------------------- #
import Signal.Candler
import Signal.SignalModels
from Signal.SignalModels import SignalType
from Strategy.CPosition import PositionBasic
from auxil.MoneyManagers.CMManager import CMManager
from pprint import pprint
import subprocess


class Runner:

    # ---------------------------------------------------------------------------- #
    #                                   __INIT__                                   #
    # ---------------------------------------------------------------------------- #
    def __init__(self, config_filename: str, tqdm_verbose=True, tqdm_notebook=False , cli_args = None) -> None:

        self.while_running = True
        
        self.price_proc_flag = True

        self.current_date = None
        self.last_price = None
        self.candle_available = None
        self.candles = None
        self.signal_limit = 1
        
        self.cli_args = cli_args
        self.dev_mode_init()

        self.config_filename = config_filename
        self.Configs: dict = json.load(open(config_filename, 'r'))

        self.simulation = self.Configs["simulation"]
        if self.simulation is not True:
            if self.simulation is not False or not getattr(cli_args, "live", False) or cli_args.simulation:
                raise ValueError("A live configuration requires explicit --live and cannot use --simulation")
            from auxil.enver import API_KEY, API_SECRET, TGBOT_TOKEN, TGCHANNEL
            if not all((API_KEY, API_SECRET, TGBOT_TOKEN, TGCHANNEL, self.Configs["DB"]["connection_str"])):
                raise ValueError("Live services are not configured")
        self.Configs.setdefault("signal_allowed", True)
        self.is_long = self.Configs['is_long']

        self.flask_server = None
        init_logger(self.simulation)

        self.pre_run()
        self.init_objects()

        # ---------------------------------------------------------------------------- #
        #                             WALLET RELOAD REALIGN                            #
        # ---------------------------------------------------------------------------- #
        self.wlt_realign(in_reload=True)
        # ============================================================================ #

        self.register_api_objects()  # Register Config and money_manager for outside calls ❓🙄

        self.print_objcts()

        self.pbar = self.tqdm_init(tqdm_verbose, tqdm_notebook)

        self.bot_started()

        self.run()
    
    def dev_mode_init(self):
        self.main_prints = False
        self.random_signal = bool(self.cli_args and self.cli_args.rs)
        self.live_check_flag = True
    # ---------------------------------------------------------------------------- #
    #                                    PRE RUN                                   #
    # ---------------------------------------------------------------------------- #
    def pre_run(self):
        db.mongo.init_db(db.mongo.MongoDb(simulation=self.simulation, **self.Configs["DB"]))
        if not self.simulation:
            print("**" * 30)
            print("Telegram :")
            tg.sender.init_bot(self.simulation)
            # ---------------------------------------------------------------------------- #
            # ---------------------------------------------------------------------------- #
            print("**" * 30)
            print("Flask :")
            self.flask_server = FlaskAPIServer()
            self.flask_server.start_server()

            # ---------------------------------------------------------------------------- #
            # ---------------------------------------------------------------------------- #
            Thread(target=self.keyboard_listener, daemon=True).start()

    def init_objects(self):
        # -------------------------- Download Or Load Candle ------------------------- #
        self.candler_obj = Signal.Candler.Candler(simulation=self.simulation, **self.Configs["Candler"])
        # ------------------------------ Signal Detector ----------------------------- #
        self.signal_detector = Signal.SignalModels.Signal(**self.Configs["SignalModels"])
        # ---------------------------------------------------------------------------- #
        reloader = Reloader(self.simulation,
                            self.Configs['Money_Manager'],
                            self.Configs['Mag_Manager'],
                            self.Configs["Position"], self.candler_obj)

        # ---------------------------------------------------------------------------- #
        #                                 RELOAD THESE                                 #
        # ---------------------------------------------------------------------------- #
        self.moneymanager_obj = reloader.get_money_manager()
        self.magmanger_obj = reloader.get_mag_manager()
        self.posManager = PositionManager(reloader.get_positions(checkTpFilled=True))
        self.binance = BinanceEvent(simulation=self.simulation, symbol=self.Configs["symbol"])
        # ------------------------------------ @@@ ----------------------------------- #

    def shutdown(self):
        print("------- ! SHUTDOWN ! -------")
        self.while_running = False

    def toggle_main_prints(self):
        print(f"------- TOGGLE PRINTS {not self.main_prints} -------")
        self.main_prints = not self.main_prints

    def mprint(self, *args, **kwargs):
        if self.main_prints:
            print(*args, **kwargs)

    def keyboard_listener(self):
        while True:
            uinput = input(">>> ")
            if uinput.lower() == "l":
                self.toggle_main_prints()
            elif uinput.lower() == '$':
                self.shutdown()
            elif uinput.lower() == '!p':
                self.price_proc_flag = not self.price_proc_flag
                print("Price Proc Toggled to =>", self.price_proc_flag)
            elif uinput.lower() == '!ls':
                self.live_check_flag = not self.live_check_flag
                print("live_check_flag Toggled to =>", self.live_check_flag)
                 

    def wlt_realign(self, in_reload: bool):

        if self.simulation:
            return

        all_coins = self.posManager.all_coins()

        if all_coins and not in_reload:
            return

        current_price = self.binance.get_current_price()
        bot_wallet_balance = self.moneymanager_obj.get_current_money() + all_coins * current_price * (1-MARKET_FEE)
        binance_wallet_balance = self.binance.get_futures_wallet_balance(availableBalance=False)
        if all_coins:
            # ------------------------------ Open Positions ------------------------------ #
            if abs(binance_wallet_balance / bot_wallet_balance - 1) * 100 > 1.2:
                self.moneymanager_obj.wallet_realign(binance_wallet_balance, bot_wallet_balance, all_coins, current_price)
                self.Configs["signal_allowed"] = False
                tg.msg("Signal OFF : 1.2% > diff on positions open  ", tg.Topics.WALLET)
        else:
            # -------------------------------- All Closed -------------------------------- #
            if in_reload and round(binance_wallet_balance, 3) != round(bot_wallet_balance, 3) and in_reload:
                self.Configs["signal_allowed"] = False
                tg.msg("Signal OFF : huge diff on positions closed ", tg.Topics.WALLET)

            if round(binance_wallet_balance, 6) != round(bot_wallet_balance, 6):
                self.moneymanager_obj.wallet_realign(binance_wallet_balance, bot_wallet_balance, all_coins, current_price)

    def register_api_objects(self):
        if self.simulation:
            return
        self.flask_server.register_money_manager_obj(self.moneymanager_obj)
        self.flask_server.register_main_configs(self.Configs, self.config_filename)

    def print_objcts(self):
        print("Money Manager : \n", self.moneymanager_obj)

    def tqdm_init(self, verbose: bool, notebook: bool):
        if not (verbose and self.simulation):
            return

        total = self.candler_obj.len()
        if notebook:
            from tqdm.notebook import tqdm as tqdmnotebook
            return tqdmnotebook(total=total)
        else:
            from tqdm import tqdm as tqdmcli
            return tqdmcli(total=total)

    def bot_started(self):
        if self.simulation:
            return
        db.mongo.MONGOC.save_config(self.Configs)
        tg.msg(tg.tmplates.bot_start(self.Configs["signal_allowed"],
                                     self.posManager.get_len(),
                                     self.moneymanager_obj.get_current_money()), tg.Topics.BotStart)

        # ------------------------------------ LOG ----------------------------------- #
        LOG.info("bot_start ", extra={"money_manager": str(self.moneymanager_obj),
                                      "mag_manager": str(self.magmanger_obj),
                                      "positions": list(self.posManager.get_copy().keys())
                                      })

    def funding_fee_handler(self):
        if self.simulation:
            return

        funding_fee = self.binance.get_funding_fee()
        if funding_fee != 0:
            self.moneymanager_obj.funding_fee_allocate(self.current_date, funding_fee)

    def save_wallet_balance(self):
        if self.simulation:
            return
        # ---------------------------------------------------------------------------- #
        #                         insert total balance every interval                  #
        # ---------------------------------------------------------------------------- #
        if TimePoint.minutes("wlt_blnc_save", self.current_date, interval=30):
            all_coins = self.posManager.all_coins()
            wallet_balance = self.moneymanager_obj.get_current_money() + all_coins * self.last_price
            db.mongo.MONGOC.add_balance_point(wallet_balance)

    def mmg_dist_blnc_cmpnd(self):
        # ---------------------------------------------------------------------------- #
        #                           DIST & BALANCE & COMPOUND                           #
        # ---------------------------------------------------------------------------- #
        compound_rate = self.Configs['run']['compound_rate']
        cmpnd_time = self.Configs['run']['compound_time']
        blnc_time = self.Configs['run']['balance_time']
        total_rate = self.Configs['run']['total_rate']
        dist_time = self.Configs['run']['dist_time']
        aux_rate = self.Configs['run']['aux_rate']
        pw_rate = self.Configs['run']['pw_rate']

        if TimePoint.minutes("dist_time", self.current_date, interval=dist_time):
            self.mprint(self.current_date, "dist")
            self.moneymanager_obj.new_distribution(self.magmanger_obj, self.current_date, self.posManager.get_len())

        if TimePoint.minutes("balance_time", self.current_date, interval=blnc_time):
            self.mprint(self.current_date, "balance")
            self.moneymanager_obj.balance(self.current_date, pw_rate=pw_rate, aux_rate=aux_rate)

        if TimePoint.minutes("compound_time", self.current_date, interval=cmpnd_time):
            self.mprint(self.current_date, "compound")
            self.moneymanager_obj.compound(self.magmanger_obj, self.current_date, compound_rate=compound_rate, total_rate=total_rate)

    def tqdm_update(self, n=1):
        if self.simulation and self.pbar is not None:
            self.pbar.update(n)

    def announce_filled_orders(self):
        # ---------------------------------------------------------------------------- #
        #                                 FILLED ORDERS                                #
        # ---------------------------------------------------------------------------- #
        if self.simulation:
            return

        for lf in self.binance.get_limit_filled_orders():
            self.mprint(lf)
            if (position := self.posManager.get_postion(lf.position_name)) is not None:
                position: PositionBasic
                position.limit_got_filled(lf.status)

    def price_proc(self):
        # ---------------------------------------------------------------------------- #
        #                                 Price Process                                #
        # ---------------------------------------------------------------------------- #
        if not self.price_proc_flag:
            return
        self.posManager.price_process(self.candle_available, self.candles, self.current_date, self.last_price)
        self.magmanger_obj.reset_at_que()

    def posManagerClean(self):
        if self.simulation:
            return

        if TimePoint.minutes("PosDictClean", self.current_date, 60):
            self.posManager.clear_dones()

    def candles_finished(self):
        self.candle_available = self.candler_obj.candle_available()
        if (self.candle_available):
            self.candles: pd.DataFrame = self.candler_obj.get_candles()

            if self.candles is None:
                return True

            if self.last_price is None and self.simulation:
                self.last_price = self.candles['close'].iloc[-1]
                self.current_date = self.candles['date'].iloc[-1]

        return False

    def sleep(self):
        if not self.simulation:
            time.sleep(0.1)

    def V3_2_position(self, uuid: str):
        self.mprint("V3_2 SIGNAL")
        p = PositionBasic(
            uuid, self.last_price, self.Configs["Position"]["V3_2"],
            self.moneymanager_obj, self.magmanger_obj, initial_dollar=self.moneymanager_obj.cal_initial_withMean(),
            current_date=self.current_date,
            is_long=self.is_long, candles=self.candles, simulation=self.simulation, signal_type=SignalType.V3_2)
        if not p.done:
            self.posManager.add_postion(uuid, p)

    def STT_position(self, uuid: str):
        # p = PositionBasic(
        #     uuid, price, Configs["Position"]["STT"],
        #     moneymanager_obj, magmanger_obj, initial_dollar=moneymanager_obj.cal_initial_withMean(),
        #     current_date=current_date,
        #     is_long=is_long, candles=candles, simulation=is_simulation , signal_type=detected_signal_type)
        # posDict.update({uuid:p})
        return

    def candle_available_handler(self):
        if not self.candle_available:
            return

        self.mprint("------------Candle Available------------", self.current_date)

        if not self.simulation and self.flask_server:
            self.flask_server.last_candle_received(self.candles['date'].iloc[-1])

        # ---------------------------------------------------------------------------- #
        #                                 POSITION MAKE                                #
        # ---------------------------------------------------------------------------- #
        if self.Configs["signal_allowed"] and self.signal_limit:
            detected_signal_type = self.signal_detector.detect(self.candles, self.moneymanager_obj)
            
            if self.simulation and self.random_signal:
                detected_signal_type = SignalType.V3_2

            if detected_signal_type == SignalType.NOSIGNAL:
                return

            uuid = str(self.candles.index[-1]) if self.simulation else db.mongo.MONGOC.get_next_postion_uuid()
            self.signal_limit -= 1

            if detected_signal_type == SignalType.STT:
                self.STT_position(uuid)
            elif detected_signal_type == SignalType.V3_2:
                self.V3_2_position(uuid)
            else:
                raise NotImplementedError()

    # ---------------------------------------------------------------------------- #
    #                                    😊RUN😊                                   #
    # ---------------------------------------------------------------------------- #
    def run(self):
        while self.while_running:
            # self.mprint("While Running ")
            self.last_price = self.binance.get_current_price()
            self.current_date = dt.utcnow()

            self.funding_fee_handler()

            # ---------------------------------------------------------------------------- #

            if self.candles_finished():
                break

            self.tqdm_update()

            self.save_wallet_balance()

            self.mmg_dist_blnc_cmpnd()

            self.candle_available_handler()

            self.announce_filled_orders()

            # -------------------------------- PRICE 💲🧧 PROC -------------------------------- #
            self.price_proc()
            # ---------------------------------------------------------------------------- #

            self.posManagerClean()

            if self.posManager.get_undones_count() == 0 and TimePoint.minutes("WltReAlign", self.current_date, 120):
                self.wlt_realign(in_reload=False)

            self.sleep()

        if not self.while_running:
            raise MANUAL_EXIT_EXCEPTION

    def get_results(self):
        return self.posManager.get_copy(), self.moneymanager_obj


def main(args, profiler: bool = False):
    if profiler or args.profiler:
        import cProfile
        profiler = cProfile.Profile()
        print("Profiling Enabled /// ")
        profiler.enable()

    Runner(args.config_filename , cli_args = args)

    if profiler:
        profiler.disable()
        profiler.dump_stats("profile.prof")
        subprocess.Popen("snakeviz profile.prof", shell=True)


if __name__ == "__main__":
    main(argsparse.parser.parse_args())
