from pprint import pformat
import auxil.tg as tg
import copy
from datetime import datetime as dt
import db.mongo
from auxil.MoneyManagers.Basic import Basic
from auxil.MagManagers.Mag import MagManager
from auxil.utils import MARKET_FEE, LIMIT_FEE
from auxil.logist import LOG
from .Transactions import Transactions, TrType
from typing import List


def R(x):
    '''
    Rounding to avoid error propagation
    '''
    return round(x, 11)


class CMManager(Basic):
    id = "2"

    def __init__(self, levels_limit: list, initial_balance: int, simulation: bool, initial_dollar_rate: float,
                 aux_fill_rate: float, profit_wallet_extra: float, cal_initial_withMean_Th1: float,
                 cal_initial_withMean_Th2: float, n_position: int = 50, release_type='new', ) -> None:
        self.simulation = simulation
        self.initial_dollar_rate = initial_dollar_rate
        self.aux_fill_rate = aux_fill_rate
        self.profit_wallet_extra = profit_wallet_extra
        self.n_position = n_position
        self.cal_initial_withMean_Th1 = cal_initial_withMean_Th1
        self.cal_initial_withMean_Th2 = cal_initial_withMean_Th2
        self.profit_wallet = 0
        self.diff_mag_sl = None
        self.mag_sl2 = None

        self.initial_balance = initial_balance

        self.limits = [R(i*initial_balance) for i in levels_limit[:-1]]
        self.initial_dollar = [R(initial_balance * self.initial_dollar_rate)]
        self.auxiliary_wallet = R(levels_limit[-1] * initial_balance)
        self.original_limits = [R(i*initial_balance) for i in levels_limit[:-1]]
        self.original_lvl = copy.deepcopy(levels_limit)
        self.release_type = release_type

        self.auditor = Transactions(simulation)

    def get_mlap(self):
        '''
        get limits , aux , profit wallet as dictionary
        {limits , aux , profit , money}
        '''
        return {"limits": [round(l, 6) for l in self.limits],
                "aux": round(self.auxiliary_wallet, 7),
                'profit': round(self.profit_wallet, 7),
                'money': round(self.get_current_money(), 9)
                }

    def fee_calculator(self, volume, is_market=True):
        if is_market:
            return R(volume * MARKET_FEE)
        else:
            return R(volume * LIMIT_FEE)

    def funding_fee_allocate(self, current_date: dt, funding_fee: float):

        org_funding_fee = funding_fee  # Orignal

        if funding_fee < 0:
            self.profit_wallet -= funding_fee
            self.mongo_save()
            return

        if self.profit_wallet >= funding_fee:
            self.profit_wallet -= funding_fee
            funding_fee = 0
        else:
            funding_fee -= self.profit_wallet
            self.profit_wallet = 0
            if self.auxiliary_wallet >= funding_fee:
                self.auxiliary_wallet -= funding_fee
                funding_fee = 0
            else:
                funding_fee -= self.auxiliary_wallet
                self.auxiliary_wallet = 0
                if self.limits[2] > funding_fee:
                    self.limits[2] -= funding_fee
                    funding_fee = 0
                else:
                    raise Exception("funding_fee_allocation_fail")

        LOG.info("funding_fee", extra={**self.get_mlap()})

        self.auditor.new_transaction(
            TrType.FUNDING_FEE, current_date, -org_funding_fee, -org_funding_fee, self.get_current_money(),
            extra=self.get_mlap()
        )

        self.mongo_save()

    def wallet_realign(self, binance_balance, bot_balance, coin_vol, price):

        print("************************************************")
        print("************************************************")
        print(f"WARNING - Realign : {binance_balance = } , {bot_balance = }", )
        print("************************************************")
        print("************************************************")

        diff = bot_balance - binance_balance
        orginal_diffrence = diff

        diff_str = f"{orginal_diffrence:.7f}"
        tg.msg(f"🚾 Realign DIFF (Bot - Binance): {tg.TFmt.bold(diff_str)} " , tg.Topics.WALLET)

        if self.profit_wallet >= diff:
            self.profit_wallet -= diff
        else:
            diff -= self.profit_wallet
            self.profit_wallet = 0
            if self.auxiliary_wallet >= diff:
                self.auxiliary_wallet -= diff
            else:
                diff -= self.auxiliary_wallet
                self.auxiliary_wallet = 0
                if self.limits[2] >= diff:
                    self.limits[2] -= diff
                else:
                    raise Exception("! Binance Wallet Huge Diffrence Gap")

        LOG.warning("wallet_realign", extra={**self.get_mlap(),
                                             "binance_blnc": binance_balance,
                                             "wallet_blnc": self.get_current_money() + coin_vol*price*(1-LIMIT_FEE),
                                             "orginal_diff": orginal_diffrence
                                             })

        self.auditor.new_transaction(TrType.REALIGN, dt.utcnow(),
                                     orginal_diffrence, orginal_diffrence,
                                     self.get_current_money(),
                                     extra=self.get_mlap()
                                     )
        self.mongo_save()

    def pre_allocate(self, open_date, current_date,  dollar_volume: float, level: int, position_id=None) -> bool:
        commision = R(self.fee_calculator(dollar_volume, is_market=True))
        estimated_dollar_volume = dollar_volume + commision
        if self.limits[level] >= estimated_dollar_volume * 1.001:
            return True
        else:
            return False

    def allocate(self, open_date, current_date,  dollar_volume: float, level: int, position_id=None):
        comission = self.fee_calculator(dollar_volume, is_market=True)
        ac_dollar_volume = dollar_volume + comission

        if ac_dollar_volume > self.limits[level]:
            diff = ac_dollar_volume - self.limits[level]
            self.limits[level] = 0
            if diff <= self.profit_wallet:
                self.profit_wallet -= diff
            else:
                diff -= self.profit_wallet
                self.profit_wallet = 0
                if diff <= self.auxiliary_wallet:
                    self.auxiliary_wallet -= diff
                else:
                    raise Exception('Allocation Error')
        else:
            self.limits[level] -= ac_dollar_volume

        LOG.info("allocated", extra={"pid": position_id,
                                     **self.get_mlap()})

        self.auditor.new_transaction(TrType.ALLOCATE, current_date, 0, -R(dollar_volume),
                                     self.get_current_money(),
                                     extra={"level": level, "pid": position_id, "is_market": True, **self.get_mlap()})

        self.auditor.new_transaction(TrType.COMMISSION, current_date, -R(comission), -R(comission),
                                     self.get_current_money(),
                                     extra={"level": level, "pid": position_id, "is_market": True, **self.get_mlap()})

        self.mongo_save()

    def _new_release(self, open_volumes: List, current_date: dt,
                     total: float, profit: float,
                     auxiliary_wallet_original: float, pid: str = None):
        '''
        Returnd money(volume for each trade + profit) goes to limits
        then if limits are filled, extra money will go to Aux wallet and
        again if Aux wallet is filled extra money go to the profit wallet
        '''
        for i, v in enumerate(open_volumes):
            self.limits[i] += R((v / total) * profit + v)

            lvl_diff = self.limits[i] - self.original_limits[i]
            if lvl_diff > 0:
                self.auxiliary_wallet += lvl_diff
                self.limits[i] -= lvl_diff

        diff_aux = self.auxiliary_wallet - (auxiliary_wallet_original)
        if diff_aux > 0:
            self.profit_wallet += diff_aux
            self.auxiliary_wallet -= diff_aux

        self.auditor.new_transaction(TrType.RELEASED, current_date,
                                     0, total,
                                     self.get_current_money(),
                                     extra={**self.get_mlap(), "pid": pid}
                                     )

    def _old_release(self):
        raise NotImplementedError()
        # in case you want to use this make sure to add audit transactions and reformat code
        # or just tell poory to do it !!
        '''
        volume for each trade goes to limits. if profit is positive: profit will go to Aux wallet.
            then if Aux wallet is filled, extra money will go to profit wallet.
            if profit is negetive: porfit will distribute among limits based on ratios
        '''
        if profit > 0:
            for i, v in enumerate(open_volumes):
                self.limits[i] += v
            self.auxiliary_wallet += profit
        else:
            profit = -abs(profit)
            for i, v in enumerate(open_volumes):
                self.limits[i] += v
                self.limits[i] += (v / total) * profit  # Negative value

        for i, v in enumerate(len(self.limits)):
            x = self.limits[i]-self.original_limits[i]
            if x > 0:
                self.auxiliary_wallet += x
                self.limits[i] -= x

        diff_aux = self.auxiliary_wallet-(auxiliary_wallet_original)
        if diff_aux > 0:
            self.profit_wallet += diff_aux
            self.auxiliary_wallet -= diff_aux

    def release(self, open_volumes: list, end_volume: float, current_date: dt, is_makret_fee: bool = False, position_id=None):

        total_spent = R(sum(open_volumes))
        comission = R(self.fee_calculator(end_volume, is_makret_fee))
        realized_pnl = R(end_volume - total_spent)
        profit = R(realized_pnl - comission)
        auxiliary_wallet_original = R(self.initial_balance * self.original_lvl[-1])

        self.auditor.new_transaction(TrType.REALIZED_PNL, current_date,
                                     realized_pnl, realized_pnl,
                                     self.get_current_money() + end_volume,
                                     extra={"pid": position_id, **self.get_mlap()}
                                     )

        self.auditor.new_transaction(TrType.COMMISSION, current_date,
                                     -comission, -comission,
                                     self.get_current_money() + end_volume - comission,  # profit is actually (+ realized_pnl - comission)
                                     extra={"is_market": is_makret_fee, "pid": position_id, **self.get_mlap()})

        if self.release_type == 'new':
            self._new_release(open_volumes, current_date, total_spent,
                              profit,
                              auxiliary_wallet_original, position_id)
        elif self.release_type == 'old':
            self._old_release()
        else:
            raise Exception(f'This release type: {self.release_type} is not among the accepted ones')

        LOG.info("release", extra={"pid": position_id, **self.get_mlap()})

        self.mongo_save()

    def _distribution_mag_empty(self, current_date: dt):
        if self.original_limits[2] <= self.limits[2]:
            return

        diff = R(self.original_limits[2] - self.limits[2])

        if diff <= self.auxiliary_wallet:
            self.limits[2] += diff
            self.auxiliary_wallet -= diff
        else:
            self.limits[2] += self.auxiliary_wallet
            diff -= self.auxiliary_wallet
            self.auxiliary_wallet = 0

            if diff <= self.limits[0]:
                self.limits[2] += diff
                self.limits[0] -= diff

            else:
                self.limits[2] += self.limits[0]
                diff -= self.limits[0]
                self.limits[0] = 0

                if diff <= self.limits[1]:
                    self.limits[2] += diff
                    self.limits[1] -= diff

                else:
                    self.limits[2] += self.limits[1]
                    diff -= self.limits[1]
                    self.limits[1] = 0

        LOG.info("dist_mag_empty", extra={**self.get_mlap()})

        self.auditor.new_transaction(TrType.DIST, current_date, 0, 0,
                                     self.get_current_money(),
                                     extra={'type': 'mag_empty', **self.get_mlap()})

    def _distribution_mag_full(self, current_date: dt):

        if self.mag_sl2 <= self.auxiliary_wallet:
            self.limits[2] += self.mag_sl2
            self.auxiliary_wallet -= self.mag_sl2

            self.mag_sl2 = 0
        else:
            self.limits[2] += self.auxiliary_wallet
            self.mag_sl2 -= self.auxiliary_wallet

            self.auxiliary_wallet = 0

            if self.mag_sl2 <= self.limits[0]:
                self.limits[2] += self.mag_sl2
                self.limits[0] -= self.mag_sl2

                self.mag_sl2 = 0
            else:
                self.limits[2] += self.limits[0]
                self.mag_sl2 -= self.limits[0]

                self.limits[0] = 0

                if self.mag_sl2 <= self.limits[1]:
                    self.limits[2] += self.mag_sl2
                    self.limits[1] -= self.mag_sl2

                    self.mag_sl2 = 0
                else:
                    self.limits[2] += self.limits[1]
                    self.mag_sl2 -= self.limits[1]

                    self.limits[1] = 0

        LOG.info("dist_mag_sl", extra={"money": self.get_current_money()})

        self.auditor.new_transaction(TrType.DIST, current_date, 0, 0,
                                     self.get_current_money(),
                                     extra={'type': 'mag_sl', **self.get_mlap()})

    def new_distribution(self, mag: MagManager, date: dt, n_positions: int):
        '''
        If there is not any open Mag trade(mag.isAvailable(add_to_que=False)), we try to recover Mag money to its max.
        If there is an open Mag trade, first we calculate Mag SL. If Mag SL is greater than the current Mag money,
        we try to recover the difrence between Mag SL and current Mag money.
        '''

        LOG.info("dist_call", extra={**self.get_mlap() , 
                                "mag":mag.isAvailable(add_to_que=False) ,
                                "n_positions":n_positions})
        
        total = sum(self.original_limits)
        temp_wallet = sum(self.limits)

        if mag.isAvailable(add_to_que=False):
            self._distribution_mag_empty(date)
        elif self.mag_sl2 > 0:
            self._distribution_mag_full(date)

        temp_wallet = sum(self.limits)

        if n_positions <= self.n_position:
            for i, v in reversed(list(enumerate(self.original_limits))):
                if i < (len(self.limits)-1):
                    self.limits[i] = v/(total-self.original_limits[len(self.limits)-1])*(temp_wallet-self.limits[2])
            
            self.auditor.new_transaction(TrType.DIST, date, 0, 0,
                                     self.get_current_money(),
                                     extra={'type': 'n_positions', **self.get_mlap()})
            
            
        
        self.mongo_save()

    def old_distribution(self, mag, es_dist=0.2, es_noMagTrade=0.5, es_MagTrade=0.1):
        raise NotImplementedError()
        temp_wallet = sum(self.limits)
        total = sum(self.original_limits)
        if temp_wallet > total:
            self.profit_wallet += temp_wallet-total
            temp_wallet = total
        # Emergency Situation
        if temp_wallet < total*(es_dist):
            # Mag has no Trades in it.
            if mag.isAvailable(add_to_que=False):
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
                    if mag.isAvailable(add_to_que=False):
                        if temp_wallet > self.initial_dollar[-1]*100:
                            x = self.initial_dollar[-1]*100
                        else:
                            x = temp_wallet
                    else:
                        x = self.initial_dollar[-1]*10
                    temp_wallet -= x
                else:
                    x = self.original_limits[i]/(total-self.original_limits[len(self.limits)-1])*temp_wallet
                self.limits[i] = x
            temp_wallet = 0
        self.mongo_save()

    def balance(self, current_date: dt, pw_rate=0.2, aux_rate=1):
        '''
        First we create a temp wallet(b_v) then we use its money to balance limits based on the given ratios.
        The balanse_rate is profit effectiveness factor.
        '''
        
        LOG.info("balance_call", extra={**self.get_mlap()})
        
        if self.auxiliary_wallet <= 0:
            return

        total = sum(self.original_limits)
        b_v = pw_rate*self.profit_wallet + self.auxiliary_wallet*aux_rate
        ax_rate = self.auxiliary_wallet*aux_rate/b_v
        p_rate = pw_rate*self.profit_wallet / b_v

        # REFACTOR HERE 👇👇

        for i, v in reversed(list(enumerate(self.original_limits))):
            # ---------------------------------------------------------------------------- #
            if v - self.limits[i] > (v/total*b_v):
                x = v/total * b_v
            elif v - self.limits[i] <= 0 or b_v*(v/total) > v-self.limits[i]:
                x = v - self.limits[i]
            else:
                x = b_v*(v/total)
            # ---------------------------------------------------------------------------- #

            self.auxiliary_wallet -= x * (ax_rate)
            self.profit_wallet -= x * (p_rate)
            self.limits[i] += x
            if self.auxiliary_wallet > self.original_lvl[-1]*self.initial_balance:
                self.profit_wallet += self.auxiliary_wallet - self.original_lvl[-1] * self.initial_balance

                self.auxiliary_wallet -= self.auxiliary_wallet - self.original_lvl[-1] * self.initial_balance

        

        self.auditor.new_transaction(TrType.BALANCE, current_date, 0, 0, self.get_current_money(), extra={**self.get_mlap()})

        self.mongo_save()

    def get_current_money(self):
        return round(sum(self.limits) + self.profit_wallet + self.auxiliary_wallet, 9)

    # REFACTOR HERE 👇👇😓😓
    def compound(self, mag:MagManager, date, compound_rate=1, total_rate=1):
        '''
        First we check if total Mag money and Aux wallet is less than 10% of initial balance,
        then we try to recover Mag money to its max.
        '''
        LOG.info("compound_call", extra={**self.get_mlap(),
                                         "mag":mag.isAvailable(add_to_que=False),
                                         "compound_rate" : compound_rate,
                                         "initial balance": self.initial_balance,
                                         "total_rate":total_rate
                                         })
        
        if self.limits[2]+self.auxiliary_wallet < 0.1 * self.initial_balance and mag.isAvailable(add_to_que=False):
            diff = self.original_limits[2] - self.limits[2]
            if diff <= self.profit_wallet:
                self.limits[2] += diff
                self.profit_wallet -= diff

                diff = 0
            else:
                self.limits[2] += self.profit_wallet
                diff -= self.profit_wallet
                self.profit_wallet = 0

            LOG.info("compound_mag_fill", extra={**self.get_mlap()})

            self.auditor.new_transaction(TrType.COMPOUND, date, 0, 0, self.get_current_money(),
                                         extra={'type': "mag_fill", **self.get_mlap()})

        '''
        Second we check if Aux wallet is full, otherwise we try to recover Aux wallet.
        '''

        current_aux_need = (self.initial_balance * self.original_lvl[-1] * self.aux_fill_rate) - self.auxiliary_wallet
        
        LOG.info("aux_fill_cond.", extra={"lvls": self.limits,
                                          "org lvls": self.original_limits,
                                          "aux": self.auxiliary_wallet,
                                          "initial balance": self.initial_balance
                                          })
        
        if current_aux_need > 0 and (self.limits[0] + self.limits[1] + self.limits[2]) > ((self.original_limits[0] + self.original_limits[1] + self.original_limits[2]) * total_rate):
            if self.profit_wallet > current_aux_need * self.profit_wallet_extra:
                self.auxiliary_wallet += current_aux_need
                self.profit_wallet -= current_aux_need

                LOG.info("compound_aux_fill", extra={**self.get_mlap()})

                self.auditor.new_transaction(TrType.COMPOUND, date, 0, 0, self.get_current_money(),
                                             extra={'type': "aux_fill", **self.get_mlap()})
                # Compounding
                self.initial_balance = (self.initial_balance + self.profit_wallet*compound_rate)
                sgiven = 0            # Sum of given profit to limits & auxiliary_wallet
                for i, v in enumerate(self.original_lvl):
                    given = v*self.profit_wallet*compound_rate
                    if i == (len(self.original_lvl)-1):
                        self.auxiliary_wallet += given

                    else:
                        self.limits[i] += given

                    sgiven += given
                self.original_limits = [i * self.initial_balance for i in self.original_lvl[:-1]]
                self.initial_dollar.append(self.initial_balance * self.initial_dollar_rate)
                self.profit_wallet -= sgiven

            # REFACTOR HERE - add type for compound in LOG in AUDIT
            LOG.info("compound", extra={**self.get_mlap()})
            self.auditor.new_transaction(TrType.COMPOUND, date, 0, 0, self.get_current_money(),
                                         extra={'type': None, **self.get_mlap()})

        elif (self.limits[0] + self.limits[1] + self.limits[2]) > ((self.original_limits[0] + self.original_limits[1] + self.original_limits[2]) * total_rate):
            self.initial_balance = (self.initial_balance + self.profit_wallet*compound_rate)
            sgiven = 0            # Sum of given profit to limits & auxiliary_wallet
            for i, v in enumerate(self.original_lvl):
                given = v*self.profit_wallet*compound_rate
                if i == (len(self.original_lvl)-1):
                    self.auxiliary_wallet += given
                else:
                    self.limits[i] += given

                sgiven += given
            self.original_limits = [i * self.initial_balance for i in self.original_lvl[:-1]]
            self.initial_dollar.append(self.initial_balance * self.initial_dollar_rate)
            self.profit_wallet -= sgiven

            # REFACTOR HERE - add type for compound in LOG in AUDIT
            LOG.info("compound", extra={**self.get_mlap()})
            self.auditor.new_transaction(TrType.COMPOUND, date, 0, 0, self.get_current_money(),
                                         extra={'type': None, **self.get_mlap()})

        self.mongo_save()

    def cal_initial(self):
        coeficient1 = 1
        coeficient2 = 1
        current_money = self.get_current_money() - self.profit_wallet
        level0 = self.limits[0]
        diff = self.initial_dollar[-1] - self.initial_dollar[0]
        if current_money < (self.initial_balance * 0.2):
            coeficient1 = (current_money / self.initial_balance)
        if level0 < (self.original_limits[0] * 0.2):
            coeficient2 = (level0 / self.original_limits[0])

        if coeficient1 == 0:
            init = (coeficient2) * diff + self.initial_dollar[0]
        elif coeficient2 == 0:
            init = (coeficient1) * diff + self.initial_dollar[0]
        else:
            init = (coeficient1 * coeficient2) * diff + self.initial_dollar[0]
        return init

    def cal_initial_withMean(self):
        current_money = self.get_current_money() - self.profit_wallet
        level0 = self.limits[0]
        diff = self.initial_dollar[-1] - self.initial_dollar[0]

        coeficient1 = (current_money / self.initial_balance)
        coeficient2 = (level0 / self.original_limits[0])

        if coeficient1 > self.cal_initial_withMean_Th1 and coeficient2 > self.cal_initial_withMean_Th2:
            init = self.initial_dollar[-1]
        else:
            init = (coeficient2+coeficient1)/2 * diff + self.initial_dollar[0]
        return init

    def get_info(self):
        info = {
            'limit': self.limits,
            'OG_limit': self.original_limits,
            'OG_limit_Aux':  self.initial_balance * self.original_lvl[-1],
            'initial_balance':  self.initial_balance,
            'initial_dollar': [self.initial_dollar[-1]],
            'aux_wallet': self.auxiliary_wallet,
            'profit_wallet': self.profit_wallet,
            'mag_sl2': self.mag_sl2,
        }

        return info

    def mongo_save(self):
        if self.simulation:
            return
        document = self.get_info()
        db.mongo.MONGOC.upsert_moneymanager(document, self.id)

    def set_config(self, money_changed=None, lvl_pct=None, aux_fill_rate=None, profit_wallet_extra=None):
        changed = {}

        if money_changed is not None:
            if money_changed > 0:
                if lvl_pct is not None:
                    total_money = self.get_current_money()
                    profit = total_money - self.initial_balance
                    if profit > 0:
                        total_money -= profit
                        self.profit_wallet = profit
                    else:
                        self.profit_wallet = 0
                    self.initial_balance += money_changed
                    self.original_lvl = lvl_pct
                    self.total_money += money_changed
                    self.limits = [R(i*total_money) for i in lvl_pct[:-1]]
                    self.auxiliary_wallet = R(lvl_pct[-1] * total_money)
                    self.original_limits = [R(i*total_money) for i in lvl_pct[:-1]]
                    self.initial_dollar.append(self.initial_balance * self.initial_dollar_rate)
                    changed['initial balance'] = self.initial_balance
                    changed['original_lvl'] = self.original_lvl
                else:
                    LOG.warning('LVL% not Changed', extra={'LVL%': lvl_pct})
            else:
                LOG.warning('Money Change<0', extra={'Money Changed': money_changed})

        if aux_fill_rate is not None:
            self.aux_fill_rate = aux_fill_rate
            changed['aux_fill_rate'] = aux_fill_rate

        if profit_wallet_extra is not None:
            self.profit_wallet_extra = profit_wallet_extra
            changed['profit_wallet_extra'] = profit_wallet_extra

        if len(changed):
            self.mongo_save()

        return changed

    def reload_moneymanager(self, reload_data: dict):
        self.limits = reload_data['limit']
        self.original_limits = reload_data['OG_limit']
        self.initial_balance = reload_data['initial_balance']
        self.initial_dollar = reload_data['initial_dollar']
        self.auxiliary_wallet = reload_data['aux_wallet']
        self.profit_wallet = reload_data['profit_wallet']
        self.mag_sl2 = reload_data['mag_sl2']

    def __str__(self) -> str:
        return pformat(self.get_mlap()) + f'\nTotal:{self.get_current_money()}'
