"""Give each persistence test its own isolated MongoDB substitute."""
from unittest.mock import patch

import mongomock

import db.mongo


def init_db():
    with patch.object(db.mongo, "MongoClientFT", mongomock.MongoClient):
        db.mongo.init_db(db.mongo.MongoDb(
            simulation=False,
            connection_str="mongodb://localhost",
            db="test_db_auto",
            position_collection="test_positions",
            counters_collection="test_counters",
            money_manager_collection="test_money_manager",
            mag_manager_collection="test_mag_manager",
        ))
