import copy
import pandas as pd
import pickle


class Basic:
    def __init__(self, levels_limit: list, save_name: str = None) -> None:

        self.limits = copy.deepcopy(levels_limit)
        self.profit_wallet = 0
        self.original_limits = copy.deepcopy(levels_limit)
        self.history = []
        self.save_name = save_name

    def allocate(self, open_date, current_date,  dollar_volume: float, level: int) -> bool:
        raise NotImplementedError()

    def release(self, open_volumes: list, profit: float, current_date):
        raise NotImplementedError()
        

    def balance(self, mag, initial_dollar):
        raise NotImplementedError()
        total = sum(self.original_limits)
        all_left = 0
        es_dist = 0.2
        es_noMagTrade = 0.5
        es_MagTrade = 0.1
        balance_rate = 0.2
        # for i , v in enumerate(self.original_limits):
        #     self.limits[i] += (v / total) * self.profit_wallet

        # print("--------- Start Balance ------------", d)
        for i, v in reversed(list(enumerate(self.original_limits))):
            all_left += self.limits[i]
            # print("level limit before balance",i,":",self.limits[i])

        temp_wallet = sum(self.limits)
        if temp_wallet > total:
            self.profit_wallet += temp_wallet-total
            temp_wallet = total
        # Emergency Situation
        if temp_wallet < total*(es_dist):
            # Mag has no Trades in it.
            if mag.isAvailable():
                self.limits[2] = temp_wallet*es_noMagTrade
                self.limits[1] = temp_wallet*(1 - es_noMagTrade)
                self.limits[0] = 0
            # Mag has a trade.
            else:
                self.limits[2] = temp_wallet*es_MagTrade
                self.limits[1] = temp_wallet*(1 - es_MagTrade)
                self.limits[0] = 0
            temp_wallet = 0
        # Normal Situation
        else:
            for i, v in reversed(list(enumerate(self.original_limits))):
                if i == len(self.limits)-1:
                    if mag.isAvailable():
                        if temp_wallet > initial_dollar*100:
                            x = initial_dollar*100
                        else:
                            x = temp_wallet
                    else:
                        x = initial_dollar*10
                    temp_wallet -= x
                else:
                    x = self.original_limits[i]/(total-self.original_limits[len(self.limits)-1])*temp_wallet
                self.limits[i] = x
            temp_wallet = 0

        if self.profit_wallet > 0:
            b_v = balance_rate*self.profit_wallet
            # print('----------------BALANCING-------------:',d)
            for i, v in reversed(list(enumerate(self.original_limits))):
                if self.profit_wallet > b_v and v - self.limits[i] > (v/total*b_v):
                    x = v/total * b_v
                elif v - self.limits[i] <= 0 or b_v*(v/total) > v-self.limits[i]:
                    x = v - self.limits[i]
                else:
                    # print('------------------------------------------------------------------:',self.profit_wallet)
                    x = b_v*(v/total)
                self.limits[i] += x
                self.profit_wallet -= x

        self.save()

    def get_current_money(self):
        return sum(self.limits) + self.profit_wallet

    def mag_money_available(self, volume_dollar):
        return self.limits[-1] > volume_dollar

    def save(self):
        if self.save_name is None:
            return
        with open(self.save_name, 'wb') as fp:
            pickle.dump(self, fp)

    def __str__(self) -> str:
        return f"\n{'='*20}\n{self.limits}\n{self.profit_wallet}\n{'-'*20}\n"

    def __repr__(self) -> str:
        return self.__str__()
