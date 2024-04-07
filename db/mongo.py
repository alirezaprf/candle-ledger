# from pymongo import MongoClient
from version import VERSION
from datetime import datetime as dt , timezone
from .MongoClinetFT import MongoClientFT

class MongoDb:
    def __init__(self, simulation: bool, connection_str: str, db: str,
                 position_collection: str, money_manager_collection: str,
                 counters_collection: str,
                 mag_manager_collection: str,) -> None:

        self.simulation = simulation
        if self.simulation:
            return

        self.client = MongoClientFT(connection_str)
        self.db = self.client[db]

        self.client.server_info()

        version_str = "_" + VERSION

        self.counters_collection_name = counters_collection + version_str
        self.counters_collection = self.db[self.counters_collection_name]

        # ---------------------------------------------------------------------------- #
        #                                  🎃 Position 🎃                             #
        # ---------------------------------------------------------------------------- #
        self.position_collection_name = position_collection + version_str
        self.position_collection = self.db[self.position_collection_name]

        # ---------------------------------------------------------------------------- #
        #                                 💸 Money Manager 💸                          #
        # ---------------------------------------------------------------------------- #
        self.money_manager_collection_name = money_manager_collection + version_str
        self.money_manager_collection = self.db[self.money_manager_collection_name]

        # ---------------------------------------------------------------------------- #
        #                                🔎 MagManager Save 🔍                        #
        # ---------------------------------------------------------------------------- #
        self.mag_manager_collection_name = mag_manager_collection + version_str
        self.mag_manager_collection = self.db[self.mag_manager_collection_name]

        # ---------------------------------------------------------------------------- #
        #                            📉 Balance Change History 📈                     #
        # ---------------------------------------------------------------------------- #
        self.balance_history_collection_name = "balance_history" + version_str
        self.balance_history_collection = self.db[self.balance_history_collection_name]

        # ---------------------------------------------------------------------------- #
        #                                    ⚙ Configs ⚙                              #
        # ---------------------------------------------------------------------------- #
        self.configs_collection_name = "configs" + version_str
        self.configs_collection = self.db[self.configs_collection_name]

        # ---------------------------------------------------------------------------- #
        #                                🤷‍♀️ Ignored Signals 🤷‍♀️                        #
        # ---------------------------------------------------------------------------- #
        self.ignored_signals_collection_name = "ignored_signals" + version_str
        self.ignored_signals_collection = self.db[self.ignored_signals_collection_name]

        # ---------------------------------------------------------------------------- #
        #                                 💳 Transactions 💳                                 #
        # ---------------------------------------------------------------------------- #
        self.transactions_collection_name = "transactions" + version_str
        self.transactions_collection = self.db[self.transactions_collection_name]

    def get_next_postion_uuid(self):
        # sequence_document = self.counters_collection.find_one_and_update(
        #     {'_id': self.position_collection_name},
        #     {'$inc': {'sequence_value': 1}},
        #     return_document=True,
        #     upsert=True
        # )
        # return str(sequence_document['sequence_value'])
        return dt.utcnow().strftime('%y%m%d%H%M%S')

    def upsert_postion(self, document: dict, pid: int):

        self.position_collection.update_one({'_id': pid}, {'$set': document}, upsert=True)

    def upsert_moneymanager(self, document: dict, id: str):

        self.money_manager_collection.update_one({'_id': id}, {'$set': document}, upsert=True)

    def upsert_magmanager(self,   document: dict, id: str):

        self.mag_manager_collection.update_one({'_id': id}, {'$set': document}, upsert=True)

    def undone_positions(self):
        resp = self.position_collection.find({"done": False})
        if resp is None:
            return []
        return list(resp)

    def get_money_manager(self, id: str) -> dict:
        resp = self.money_manager_collection.find_one({"_id": id})
        if resp is None:
            return {}
        return dict(resp)

    def get_mag_manager(self, id: str) -> dict:
        resp = self.mag_manager_collection.find_one({"_id": id})
        if resp is None:
            return {}
        return dict(resp)

    def add_balance_point(self, wallet_balance: float):
        self.balance_history_collection.insert_one({"_id": int(dt.utcnow().timestamp()),  "date": dt.utcnow(), "balance": wallet_balance})

    def save_config(self, Configs: dict):
        m = Configs.copy()
        m["timestamp"] = int(dt.now(timezone.utc).timestamp() * 1000)
        m.pop("DB")

        self.configs_collection.insert_one(m)

    def insert_ignored_signals(self, signal_date: dt, signal_type: str):
        if self.simulation:
            return
        self.ignored_signals_collection.insert_one({'_id': signal_date, "signal_type": signal_type},)

    def insert_transaction(self, transaction: dict):
        self.transactions_collection.insert_one(transaction)


MONGOC: MongoDb


def init_db(db: MongoDb):
    global MONGOC
    MONGOC = db
