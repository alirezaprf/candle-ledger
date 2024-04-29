from auxil.MagManagers.Mag import MagManager
from Strategy.PositionStatus import CloseStatus, OrderType
from Strategy.CPosition import PositionBasic
from typing import Dict
from auxil.Binance.OrderName import OrderName
import pandas as pd
import db.mongo
from datetime import datetime as dt
from auxil.MoneyManagers.CMManager import CMManager as MoneyManager
from Signal.Candler import Candler
import auxil.tg as tg


class Reloader:
    def __init__(self, simulation: bool, moeny_manager_configs: dict,
                 mag_manager_configs: dict,
                 position_configs: dict,
                 candler_obj: Candler,) -> None:

        self.is_simulation = simulation
        self.moeny_manager_configs = moeny_manager_configs
        self.mag_manager_configs = mag_manager_configs
        self.position_configs = position_configs
        # ---------------------------------------------------------------------------- #
        # ---------------------------------------------------------------------------- #
        # ---------------------------------------------------------------------------- #
        # ---------------------------------------------------------------------------- #
        # ---------------------------------------------------------------------------- #
        self.moneymanager_obj = None
        self.magmanger_obj = None
        self.moneymanager_obj = None
        self.candler_obj = candler_obj

    def get_money_manager(self):
        moneymanager_obj = MoneyManager(simulation=self.is_simulation, **self.moeny_manager_configs)
        if not self.is_simulation:
            doc = db.mongo.MONGOC.get_money_manager(moneymanager_obj.id)
            if len(doc):
                moneymanager_obj.reload_moneymanager(doc)

        self.moneymanager_obj = moneymanager_obj
        return moneymanager_obj

    def get_mag_manager(self):
        magmanger_obj = MagManager(simulation=self.is_simulation, **self.mag_manager_configs)
        if not self.is_simulation:
            doc = db.mongo.MONGOC.get_mag_manager(magmanger_obj.id)
            if len(doc):
                magmanger_obj.reload(doc)

        self.magmanger_obj = magmanger_obj
        return magmanger_obj

    def check_for_tp_filleds(self, posDict: Dict[str, PositionBasic]):
        if not self.is_simulation:
            if len(posDict):
                print("... Checking TP Filled positions ... ")

                a_position: PositionBasic = next(iter(posDict.values()))

                open_orders = a_position.bot.get_open_orders()
                open_orders_clientOrderIds = [v["clientOrderId"] for v in open_orders]
                open_orders_names = [OrderName.decode(o).name for o in open_orders_clientOrderIds]

                tp_filleds = set(posDict.keys()) - set(open_orders_names)
                tp_filleds = list(tp_filleds)

                all_orders = a_position.bot.get_all_orders()  # TODO FIX here to get more days in case of need
                all_filled_orders_data = [(v["clientOrderId"], v["updateTime"]) for v in all_orders if v["status"] == "FILLED"]
                # print(all_filled_orders_clientOrderIds)
                if len(tp_filleds) and (not len(all_filled_orders_data)):
                    print("Unable to reload properly")
                    exit(-1)

                for clientOrderId, updateTime in all_filled_orders_data:
                    try:
                        decoded_ao = OrderName.decode(clientOrderId)
                    except:
                        continue
                    orderUpdateTime = dt.utcfromtimestamp(updateTime / 1000)
                    pos_id = decoded_ao.name
                    if pos_id in tp_filleds:
                        # print(pos_id , 'found')
                        # Found the filled order for the dangling position
                        for c_status in CloseStatus:
                            if decoded_ao.status == c_status.status:
                                posDict[pos_id].limit_got_filled(c_status)
                                posDict[pos_id].proc(posDict[pos_id].tp_price, orderUpdateTime)
                                posDict.pop(pos_id)
                                print("Found Filled Order  : ", pos_id, decoded_ao.status)

                                break

    def get_positions(self, checkTpFilled: bool) -> Dict[str, PositionBasic]:
        if self.is_simulation:
            return {}

        pos_list = db.mongo.MONGOC.undone_positions()
        posDict = {}
        if len(pos_list):
            candles: pd.DataFrame = self.candler_obj.get_candles()
            for reload_data in pos_list:
                p = PositionBasic(None, None, self.position_configs[reload_data['signal_type']], self.moneymanager_obj, self.magmanger_obj,
                                  None, None, candles, dt.utcnow(),
                                  simulation=False,
                                  reload_data=reload_data)
                posDict[p.pid] = p

        if checkTpFilled:
            self.check_for_tp_filleds(posDict)

        tg.msg(f"☢ Reloaded : {len(posDict)} positions", tg.Topics.BotStart)

        return posDict
