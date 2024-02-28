from dataclasses import dataclass , asdict
from typing import List

@dataclass
class CompoundConfig:
    symbol:str
    L: List[float]
    F: List[float]
    T: List[int]
    G: List[float]
    M: List[int]
    Mag_TP: float
    Mag_SL: float
    Mag_SL2: float
    mag_tl_var: bool
    mag_tp_var: bool
    mag_te: bool
    Use_tp_live_lvl0 : bool
    Use_tp_live_lvl1 : bool
    g0_percentile: int = None
    g1_percentile: int = None
    MagTimeEnable: int = 360
    MagTimeLimit: int = 3 * 1440
    MAG_Multiplier: int = 94
    

    def copy(self):
        '''
        Use this if you want dedicated config instead of global one
        any changes to the global config will result to change in all of configs if you do not
        use this method
        '''
        self.L = list(self.L)
        self.F = list(self.F)
        self.T = list(self.T)
        self.G = list(self.G)
        self.M = list(self.M)
        