from typing import Dict
from Strategy.CPosition import PositionBasic


class PositionManager:
    def __init__(self, posDict: dict) -> None:
        self.__posDict: Dict[str, PositionBasic] = posDict
        self.__alives_count = 0

    def all_coins(self):
        return sum([sum(p.coin_volumes) for p in self.__posDict.values() if not p.done])

    def add_postion(self, position_name: str, position: PositionBasic):
        if self.__posDict.get(position_name, None) != None:
            raise Exception("Postion with conflicting Keys " + position_name)

        self.__posDict[position_name] = position

    def clear_dones(self):
        _pos_names = list(self.__posDict.keys())
        for _p in _pos_names:
            if self.__posDict[_p].done:
                self.__posDict.pop(_p)

    def __str__(self) -> str:
        return self.__posDict.__str__()

    def get_copy(self):
        return self.__posDict.copy()

    def get_len(self) -> int:
        return len(self.__posDict)

    def price_process(self, candle_available, candles, current_date, price: float):
        self.__alives_count = 0
        for position in self.__posDict.values():
            position: PositionBasic
            if candle_available:
                position.update_candle(candles)

            position.proc(price, current_date)
            if not position.done:
                self.__alives_count += 1

    def get_postion(self, name) -> PositionBasic:
        return self.__posDict.get(name)

    def get_undones_count(self):
        return self.__alives_count