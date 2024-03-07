import db.mongo
from auxil.logist import LOG

class MagManager:
    id = "1"

    def __init__(self, quelimit: int, simulation: bool = True) -> None:
        self.available = True
        self.quelimit = quelimit
        self.at_que = -1
        self.was_in_que = -1
        self.last_mag_close_date = None
        self.simulation = simulation

    def isAvailable(self, add_to_que=True) -> bool:
        if add_to_que:
            self.at_que += 1
        return self.available

    def leave_que(self):
        self.at_que -= 1

    def consume(self , pid = None):
        self.available = False
        self.save()
        LOG.info("mag_locked" , extra={"pid" : pid})

    def release(self , pid = None):
        self.available = True
        self.save()
        LOG.info("mag_release" , extra={"pid" : pid})

    def reset_at_que(self):
        self.was_in_que = self.at_que
        self.at_que = -1 if self.available else 0

    def get_was_que_full(self) -> bool:
        return self.was_in_que > self.quelimit

    def save(self):
        if self.simulation:
            return

        db.mongo.MONGOC.upsert_magmanager(
            {
                "available": self.available,
                "quelimit": self.quelimit,
            }, self.id
        )

    def reload(self, document: dict):
        self.available = document["available"]
        self.quelimit = document["quelimit"]

    def __str__(self):
        return f"{self.available , self.quelimit  , self.at_que  , self.was_in_que  , self.last_mag_close_date  , self.simulation }"
    
    