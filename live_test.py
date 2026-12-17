import db.mongo
import pandas as pd
import json
import argsparse
import Signal.Candler
from datetime import datetime as dt
from auxil.utils import TimePoint, MANUAL_EXIT_EXCEPTION
import auxil.tg as tg
from auxil.live_check import live_check
from threading import Thread
import time


class posTest:
    def __init__(self, config_filename: str, interval: int) -> None:
        # Load Config
        self.interval = interval
        self.config_filename = config_filename
        self.Configs: dict = json.load(open(config_filename, 'r'))
        self.simulation = self.Configs["simulation"]
        if self.simulation is not False:
            raise ValueError("This monitor expects a live configuration")

        db.mongo.init_db(db.mongo.MongoDb(simulation=self.simulation, **self.Configs["DB"]))

        self.candler_obj = Signal.Candler.Candler(simulation=self.simulation, **self.Configs["Candler"])

        tg.sender.init_bot(self.simulation)

        self.close_date = pd.to_datetime('2020-01-01 00:00:00')
        self.while_running = True
        Thread(target=self.keyboard_listener, daemon=True).start()
        print('running test func!')

        self.run()

    def shutdown(self):
        print("------- ! SHUTDOWN ! -------")
        self.while_running = False
    
    def keyboard_listener(self):
        while True:
            uinput = input(">>> ")
            if uinput.lower() == '$':
                self.shutdown()

    def test(self, lim: float=0.002):
        # Read Database
        self.pos_df = pd.DataFrame(list(db.mongo.MONGOC.position_collection.find({'done':True}))).sort_values(by='close_date')
        self.pos_df['close_date'] = pd.to_datetime(pd.to_datetime(self.pos_df['close_date']).dt.strftime('%Y-%m-%d %H:%M:%S'))
        self.pos_df = self.pos_df[self.pos_df.close_date > self.close_date]
        self.pos_df['d1'] = pd.to_datetime(pd.to_datetime(self.pos_df['d1']).dt.strftime('%Y-%m-%d %H:%M:%S'))
        self.pos_df['d2'] = pd.to_datetime(pd.to_datetime(self.pos_df['d2']).dt.strftime('%Y-%m-%d %H:%M:%S'))
        self.pos_df['d3'] = pd.to_datetime(pd.to_datetime(self.pos_df['d3']).dt.strftime('%Y-%m-%d %H:%M:%S'))

        tg.msg(f"Checking Positions that Have Been Done in the Last {self.interval} Minutes!", tg.Topics.General)
        counter = 0
        if len(self.pos_df) > 0:
            # Download Candles
            self.candles = self.candler_obj._download_candles(start=self.pos_df.d1.min(), end=self.pos_df.close_date.iloc[-1])
            self.candles['low'] = self.candles['low'].astype('float64')
            self.candles['high'] = self.candles['high'].astype('float64')

            for i in range(len(self.pos_df)):
                config = self.Configs['Position'][self.pos_df['signal_type'].iloc[i]]
                MSG = live_check(self.candles, self.pos_df.iloc[i], config, lim)
                for msg in MSG:
                    tg.msg(msg, tg.Topics.General)
                    counter += 1
            self.close_date = self.pos_df['close_date'].iloc[-1]
            
        if counter > 0:
            tg.msg(f'Everything Checked! Some Problems were Found! "❌❌❌❌❌"', tg.Topics.General)
        else:
            tg.msg(f'Everything Checked! "✅"', tg.Topics.General)


    def run(self):
        while self.while_running:
            self.test()
            time.sleep(self.interval*60)
        
        if not self.while_running:
            raise MANUAL_EXIT_EXCEPTION

def main(args):
    if not args.live or args.simulation:
        raise SystemExit("This monitor requires a live configuration and explicit --live")
    posTest(args.config_filename, int(args.interval))

if __name__ == "__main__":
    main(argsparse.parser.parse_args())
