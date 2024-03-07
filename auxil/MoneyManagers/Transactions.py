from datetime import datetime as dt
import db.mongo
from enum import Enum


class TrType(Enum):
    COMMISSION = "COMMISSION"
    REALIZED_PNL = "REALIZED_PNL"
    FUNDING_FEE = "FUNDING_FEE"
    ALLOCATE = "ALLOCATE"
    RELEASED = "RELEASED"
    REALIGN = "REALIGN"

    # ---------------------------------------------------------------------------- #
    #                                  DEBUG TYPES                                 #
    # ---------------------------------------------------------------------------- #
    # ------------------------------ will be deleted ----------------------------- #
    DIST = "DIST"
    BALANCE = "BLNC"
    COMPOUND = "COMPND"
    # ---------------------------------------------------------------------------- #
    #                                 FUTURE TYPES                                 #
    # ---------------------------------------------------------------------------- #
    TRANSFER = "TRANSFER"  # future feature for hot wallet money injection

    def __str__(self):
        return str(self.value)


class Transactions:
    def __init__(self, is_simulation: bool) -> None:
        self.simulation = is_simulation
        if self.simulation:
            self._transactions_history = []

    def _insert_transaction(self, tranasction: dict):
        if self.simulation:
            self._transactions_history.append(tranasction)
        else:
            db.mongo.MONGOC.insert_transaction(tranasction)

    def new_transaction(self,
                        transaction_type: TrType,
                        current_utcdate: dt, 
                        income: float, wallet_change : float, 
                        total: float,
                        extra={}):
        """
        Creates a new transaction.

        Parameters:
        - transaction_type: The type of transaction (TrType enum).
        - current_utcdate: The current date and time in UTC (datetime object).
        - income: The amount of actual income for the transaction (float).
        - wallet_change : the arbitary amount of wallet change (float)
        - symbol: The symbol associated with the transaction (string).
        - total: total wallet balance (float).
        - extra: Additional data for the transaction (optional, dictionary).

        """
        transaction = {
            # "symbol": "MATICUSDT",
            "incomeType": str(transaction_type),  # Convert transaction_type to string
            "income": str(float(income)),  
            "wc": str(float(wallet_change)), #Wallet change  
            # "asset": "USDT",  
            "timestamp": int(dt.utcnow().timestamp() * 1000),  # Convert current_utcdate to timestamp in milliseconds
            "current_timestamp": int(current_utcdate.timestamp() * 1000),  # Convert current_utcdate to timestamp in milliseconds
            "total": total
        }

        if len(extra):
            transaction['extra'] = extra  # Add extra data if provided

        self._insert_transaction(transaction)

    def get_transactions(self):
        if self.simulation:
            return self._transactions_history
        else:
            raise NotImplementedError()
