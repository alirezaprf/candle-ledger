from enum import Enum
# class PositionStatus:
#     InitialOpen = "Io"
#     F = "F"
#     L = "L"
#     CandleOpen = "O"
#     MagOpen = "MagOpen"
#     TP = "TP"
#     MagTP = "MAGTP"
#     MagSL = "MAGSL"
#     MAG_QUE_FULL = "MAG-QUE-FULL"
#     MAG_TIME_LIMIT = "MAG-TIME-LIMIT"
#     MAG_SL2 = "MAG-SL2"
#     MAG_SL1_AfterTimeEn = "MAG-SL1-AfterTimeEn"
#     MAG_SL1_On_TimeEn = "MAG-SL1-On-TimeEn"
#     lvl0_SL = 'lvl0-SL'
#     SHORT_SL = "SHORT-SL"


class OrderType(Enum):
    LIMIT_ORDER = 0
    MARKET_ORDER = 1


OT = OrderType


class StatusEnum(Enum):
    status:str
    order_type: OrderType
    
    def __init__(self, value, order_type: OrderType) -> None:
        self.status:str = value
        self.order_type = order_type
        super().__init__()
        
    
    def __str__(self) -> str:
        return f"{self.status}"

    def __repr__(self) -> str:
        return super().__repr__()




class OpenStatus(StatusEnum):
    InitialOpen = "Io",                             OT.MARKET_ORDER
    F = "F",                                        OT.MARKET_ORDER
    L = "L",                                        OT.MARKET_ORDER
    CandleOpen = "O",                               OT.MARKET_ORDER
    MagOpen = "MagOpen",                            OT.MARKET_ORDER


class CloseStatus(StatusEnum):
    TP = "TP",                                      OT.LIMIT_ORDER
    MagTP = "MAGTP",                                OT.LIMIT_ORDER
    MagSL = "MAGSL",                                OT.MARKET_ORDER
    MAG_QUE_FULL = "MAG-QUE-FULL",                  OT.MARKET_ORDER
    MAG_TIME_LIMIT = "MAG-TIME-LIMIT",              OT.MARKET_ORDER
    MAG_SL2 = "MAG-SL2",                            OT.MARKET_ORDER
    MAG_SL1_AfterTimeEn = "MAG-SL1-AfterTE",        OT.MARKET_ORDER
    MAG_SL1_On_TimeEn = "MAG-SL1-On-TE",            OT.MARKET_ORDER
    lvl0_SL = 'lvl0-SL',                            OT.MARKET_ORDER
    SHORT_SL = "SHORT-SL",                          OT.MARKET_ORDER


def pstatus_encode(x) -> str:
    if x is None:
        return None
    
    return str(x)


def pstatus_decode(x:str):
    for v in OpenStatus:
        if v.status == x:
            return v
    
    for v in CloseStatus:
        if v.status == x:
            return v
    