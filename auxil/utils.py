from datetime import datetime as dt, timedelta
import time


FEE = 0.001
MARKET_FEE = 0.0005
LIMIT_FEE = 0.0002


def trunc(x, n):
    return x * (10 ** n) // 1 / (10 ** n)


# Round Volume
def rv(volume, price, n=0):
    # return volume
    if round(volume * (10 ** n) / price, 6) == (volume * (10 ** n))//price:
        return volume, round(volume/price, 6)
    if volume == 0:
        return 0, 0
    coin = trunc(volume / price, n) + 0.1 ** n
    return coin * price, round(coin, n+1)


# timeDelta to minutes
def to_m(time_delta):
    """
    TimeDelta To Minutes
    """
    return int(time_delta.total_seconds() / 60)


def round_price(symbol, price):
    return round(price, 4)

def limit(a, expected, lim, kind: str):
    if kind=='<':
        return a < expected*(1-lim)
    elif kind=='<=':
        return a <= expected*(1-lim)
    elif kind=='>':
        return a > expected*(1+lim)
    elif kind=='>=':
        return a >= expected*(1+lim)
    elif kind=='!=':
        return (a<expected*(1-lim)) and (a>expected*(1+lim))
    else:
        return (a>expected*(1-lim)) and (a<expected*(1+lim))


class TimeEvery:
    def __init__(self, current_date: dt) -> None:
        self.last_update_date = current_date

    def seconds(self, current_date: dt, interval: int) -> bool:
        # print("\t " , (current_date - self.last_update_date).seconds)
        if (current_date - self.last_update_date).seconds >= interval:
            self.last_update_date = current_date
            return True
        return False

    def minutes(self, current_date: dt, interval: int) -> bool:
        if (current_date - self.last_update_date).seconds >= interval * 60:
            self.last_update_date = current_date
            return True
        return False

    def hours(self, current_date: dt, interval: int) -> bool:
        if (current_date - self.last_update_date).seconds >= interval * 3600:
            self.last_update_date = current_date
            return True
        return False

    def days(self, current_date: dt, interval: int) -> bool:
        if (current_date - self.last_update_date).days >= interval:
            self.last_update_date = current_date
            return True
        return False

    def months(self, current_date: dt, interval: int) -> bool:
        if current_date.month != self.last_update_date.month:
            # If the month has changed, update
            self.last_update_date = current_date
            return True
        return False


class TimePoint:
    start_points = {}

    # @staticmethod
    # def seconds(name:str , now :dt,  interval:int):
    #     start_point = TimePoint.start_points.setdefault(name , now)
    #     if (now - start_point).seconds >= interval:
    #         TimePoint.start_points[name] = now
    #         return True
    #     return False

    @staticmethod
    def minutes(name: str, now: dt,  interval: int, percise=False):
        if not percise:
            now = now.replace(second=0, microsecond=0)

        start_point: dt = TimePoint.start_points.setdefault(name, now)
        delta = (now - start_point)
        if delta.seconds + delta.days * 86400 >= interval * 60:
            TimePoint.start_points[name] = now
            return True
        return False

    # @staticmethod
    # def hour(name:str , now :dt,  interval:int):
    #     start_point = TimePoint.start_points.setdefault(name , now)
    #     if (now - start_point).seconds >= interval * 3600:
    #         TimePoint.start_points[name] = now
    #         return True
    #     return False


MANUAL_EXIT_EXCEPTION = Exception("Manual Shutdown 🩸❗🩸")
