# from creds import API_KEY , API_SECRET
from pprint import pprint
from binance import ThreadedWebsocketManager
from threading import Event
from .OrderName import OrderName
from Strategy.PositionStatus import CloseStatus, OrderType
from dataclasses import dataclass
from typing import List
from auxil.enver import API_KEY, API_SECRET
from binance.client import Client
from auxil.logist import log_exception , LOG
from auxil.decorators import retry_on_failure
import sys
import os



def exception_handler():
    exc_type, exc_value, exc_traceback = sys.exc_info()
    log_exception(exc_type, exc_value, exc_traceback)
    #exception_exit_1
    os._exit(1)

@dataclass
class LimitFilled:
    position_name: str
    status: CloseStatus


class BinanceEvent:
    def __init__(self, simulation: bool, symbol: str) -> None:
        self.simulation = simulation
        self.symbol = symbol
        self.funding_fee: int = 0
        if not simulation:
            self._twm = ThreadedWebsocketManager(api_key=API_KEY, api_secret=API_SECRET)
            self._client = Client(api_key=API_KEY, api_secret=API_SECRET)
            
            
            # ---------------------------------------------------------------------------- #
            #                                     RETRY                                    #
            # ---------------------------------------------------------------------------- #
            self._client.futures_account_balance = retry_on_failure(5 , 0.4 , 2.5)(self._client.futures_account_balance)

            self._current_price = None
            self._filled_orders: List[LimitFilled] = []

            self._start_sockets()
            self.price_event = Event()

    def _start_sockets(self):
        self._twm.setDaemon(True)
        self._twm.start()
        self._twm.start_kline_socket(callback=self._on_kline_message, symbol=self.symbol)
        self._twm.start_futures_user_socket(callback=self._on_user_event)

        # self.twm.join()

    def _on_user_event(self, message: dict):
        # print(message)
        try:
            e = message['e']
            if e == 'ORDER_TRADE_UPDATE':
                self._order_update_event(message)
            elif e == "ACCOUNT_UPDATE":
                self._account_update_event(message)
        except:
            exception_handler()
            
    def _order_update_event(self, message: dict):
        order = message['o']
        # symbol = order['s']
        oid = order['c']
        OrderStatus = order["X"]
        if OrderStatus == 'FILLED':
            self._limit_order_fill(oid)
            

    def _account_update_event(self, message: dict):
        data = message["a"]
        event_reason_type = data["m"]

        if event_reason_type == "FUNDING_FEE":
            self.funding_fee += float(data["B"][0]["bc"])
        elif event_reason_type == "ORDER":
            # pprint(data)
            # pprint('===' * 15)
            # pprint(self.get_futures_wallet_balance())
            LOG.debug("binance_order_registered", extra={"account_update_event_order" : data})
            pass

    def _on_kline_message(self, message: dict):
        try:
            e = message['e']
            if e == "kline":
                price = float(message['k']['c'])
                self._current_price = price
                self.price_event.set()
        except:
            exception_handler()
            
            
    def _limit_order_fill(self, oid: str):
        orderName = OrderName.decode(oid)
        LOG.info("binance_order_fill_event" , extra={"oid" : oid , "pid":orderName.name})
        for c_status in CloseStatus:
            if orderName.status == c_status.status:
                if c_status.order_type == OrderType.LIMIT_ORDER:
                    self._filled_orders.append(
                        LimitFilled(orderName.name, c_status)
                    )
                break

    def get_current_price(self) -> float:
        '''
        Get Current Price if not simualtion
        '''
        if self.simulation:
            return

        self.price_event.wait()
        return self._current_price

    def get_limit_filled_orders(self):
        _tmp = self._filled_orders.copy()
        self._filled_orders.clear()
        return _tmp

    def get_funding_fee(self):
        '''
        Return last funding fee or 0 if not available
        '''
        funding_fee = self.funding_fee
        self.funding_fee = 0  # Used
        return -(funding_fee)

    def get_futures_wallet_balance(self, availableBalance=False):
        usdt_balance = [v for v in self._client.futures_account_balance() if v['asset'] == "USDT"][0]
        if availableBalance:
            return float(usdt_balance["availableBalance"])
        return float(usdt_balance["balance"])

    # def get_futures_premiumIndex(self):
    #     return self._client.futures_mark_price(symbol=self.symbol)

    # def get_futures_bookTicker(self):
    #     return self._client.futures_orderbook_ticker(symbol=self.symbol)

    # def get_futures_priceTicker(self):
    #     self._client.futures_position_information()
    #     return float(self._client.futures_symbol_ticker(symbol=self.symbol)["price"])

    # def get_position_information(self):
    #     return self._client.futures_position_information(symbol=self.symbol)
