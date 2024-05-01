import time
from dataclasses import dataclass
from binance.client import Client
from typing import List
from auxil.utils import round_price
from auxil.decorators import retry_on_failure
from auxil.enver import API_KEY, API_SECRET
from Strategy.PositionStatus import CloseStatus, OpenStatus
from .OrderName import OrderName
from datetime import datetime as dt
from auxil.logist import LOG


class BinanceBot():
    def __init_binance(self):
        self.bclient = Client(API_KEY, API_SECRET)
        # Retry On Fail
        self.bclient.futures_get_open_orders = retry_on_failure(5, 0.4, 2.5)(self.bclient.futures_get_open_orders)
        self.bclient.futures_cancel_order = retry_on_failure(5, 0.4, 2.5)(self.bclient.futures_cancel_order)
        self.bclient.futures_create_order = retry_on_failure(5, 0.4, 2.5)(self.bclient.futures_create_order)
        self.bclient.futures_get_order = retry_on_failure(5, 0.4, 2.5)(self.bclient.futures_get_order)

    def __init__(self, symbol: str) -> None:
        self.__init_binance()
        self.symbol = symbol
        self.delay_get_order = 0.3

    def get_close_side(self, is_long: bool):
        return "SELL" if is_long else "BUY"

    def get_open_side(self, is_long: bool):
        return "BUY" if is_long else "SELL"

    def get_open_orders(self):
        return self.bclient.futures_get_open_orders(symbol=self.symbol)

    def get_all_orders(self):
        return self.bclient.futures_get_all_orders(symbol=self.symbol, limit=500)

    def cancel_orders(self, position_id):
        open_orders = self.get_open_orders()
        LOG.debug("open_orders_in_cancel", extra={"open_orders": open_orders, "pid": position_id
                                                  })
        for order in open_orders:
            order_name = order['clientOrderId']
            name = OrderName.decode(order_name).name
            if name == str(position_id):
                self.bclient.futures_cancel_order(symbol=self.symbol, origClientOrderId=order_name)
                LOG.info("cancel_order_binance ", extra={"symbol": self.symbol, "order_name": order_name, "pid": position_id})

    def open_position(self, is_long: bool, position_id: int, status: OpenStatus, quantity: float):
        side = self.get_open_side(is_long)
        open_order_name = OrderName(position_id, status.status).encode()

        LOG.debug("open_market_order_binance", extra={"symbol": self.symbol, "pid": position_id,
                                                      "order_name": open_order_name,
                                                      "quantity": quantity})
        # ---------------------------------------------------------------------------- #
        self.bclient.futures_create_order(symbol=self.symbol, side=side, type="MARKET", quantity=quantity,
                                          newClientOrderId=open_order_name)

        # ---------------------------------------------------------------------------- #
        LOG.info("opened_market_order_binance", extra={"symbol": self.symbol, "pid": position_id, "order_name": open_order_name, "quantity": quantity})

        time.sleep(self.delay_get_order)

        # ---------------------------------------------------------------------------- #
        order = self.bclient.futures_get_order(symbol=self.symbol, origclientorderid=open_order_name)

        cumQuote = float(order["cumQuote"])
        executedQty = float(order["executedQty"])
        ap = cumQuote / executedQty
        ap = round(ap, 8)
        # ---------------------------------------------------------------------------- #
        LOG.info("filled_market_order_binance ", extra={"symbol": self.symbol, "pid": position_id,
                                                        "order_name": open_order_name,
                                                        "quantity": quantity,
                                                        "price": ap,
                                                        "cumQuote": cumQuote,
                                                        "executedQty": executedQty,
                                                        })

        return ap

    def set_tp(self, is_long: bool, position_id: int,  price: float, quantity: float, tp_status: CloseStatus):
        side = self.get_close_side(is_long)
        orderId = OrderName(position_id, tp_status.status).encode()
        binance_price = round_price(self.symbol, price)
        self.bclient.futures_create_order(symbol=self.symbol, side=side, type="LIMIT", quantity=quantity,
                                          price=binance_price,
                                          timeInForce="GTC",
                                          newClientOrderId=orderId,
                                          reduceOnly=True
                                          )
        LOG.info("set_tp_binance ", extra={"symbol": self.symbol, "pid": position_id,
                                           "order_name": orderId,
                                           "quantity": quantity,
                                           "price": price,
                                           "binance_price": binance_price,
                                           "side": side
                                           })

    def close_market(self, is_long: bool, quantity: float, position_id: int, status: CloseStatus):
        '''
        Close An Open Position
        '''
        side = self.get_close_side(is_long)
        orderId = OrderName(position_id, status.status).encode()

        LOG.debug("close_market_binance", extra={"symbol": self.symbol, "order_name": orderId,
                                                 "pid": position_id,
                                                 "quantity": quantity})

        self.bclient.futures_create_order(symbol=self.symbol, side=side, type="MARKET", quantity=quantity,
                                          newClientOrderId=orderId,
                                          reduceOnly="True")

        LOG.info("closed_market_order_binance", extra={"symbol": self.symbol, "pid": position_id,
                                                       "order_name": orderId,
                                                       "quantity": quantity})

        time.sleep(self.delay_get_order)

        order = self.bclient.futures_get_order(symbol=self.symbol, origclientorderid=orderId)

        cumQuote = float(order["cumQuote"])
        executedQty = float(order["executedQty"])
        ap = cumQuote / executedQty
        ap = round(ap, 8)

        LOG.info("filled_market_order_binance", extra={"symbol": self.symbol, "pid": position_id,
                                                       "order_name": orderId,
                                                       "quantity": quantity,
                                                       "price": ap,
                                                       "cumQuote": cumQuote,
                                                       "executedQty": executedQty,
                                                       })

        return ap
