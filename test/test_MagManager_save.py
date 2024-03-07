from auxil.MagManagers.Mag import MagManager
from init_db import init_db
import db.mongo


def test_save():
    init_db()
    mg = MagManager(300 , False)
    mg.consume()
