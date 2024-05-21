import time
# from auxil.logist import LOG
from dotenv import dotenv_values
from threading import Event, Thread
import sys
from dataclasses import dataclass
from collections import deque
import requests
from queue import Queue
from datetime import datetime as dt
from auxil.enver import TGBOT_TOKEN , TGCHANNEL
# ---------------------------------------------------------------------------- #


# SECRETS = dotenv_values(".env.secrets")
SECRETS = {"TGBOT_TOKEN": TGBOT_TOKEN}
MESSAGE_RETRY = 3


class MessageEvent(Event):
    def __init__(self) -> None:
        self.message = None
        super().__init__()

    def set(self, message: str) -> None:
        self.message = message
        return super().set()

    def clear(self) -> None:
        self.message = None
        return super().clear()

    def get_message(self):
        return self.message


class Topics:
    General = None
    BotStart = '4'
    Critical = '6'
    Close = '32'
    Open = '24'
    API = '46'
    WALLET = '1181'
    IGNORED = '1187'
    LIVETEST = '630'


class TFmt:
    @staticmethod
    def bold(s: str):
        return f"<b>{s}</b>"

    @staticmethod
    def json(s: str):
        return f'<pre language="json">{s}</pre>'

    @staticmethod
    def mono(s: str):
        return f"<code>{s}</code>"
    
    @staticmethod
    def quote(s: str):
        return f"<blockquote>{s}</blockquote>"
    


@dataclass
class MessageInfo:
    message: str
    topic: str = None
    message_date: dt = None
    add_date_str : bool = True


class TelegramManager:
    def __init__(self) -> None:
        self.simulation = True

    def init_bot(self, simulation: bool):
        print("Telegram Bot Live Mode !!!")
        self.simulation = simulation
        self.parse_mode = "HTML"
        self.telgram_bot = None
        self.chat_id = None
        self.send_event = Event()
        self.chat_id = TGCHANNEL
        self.queue: Queue[MessageInfo] = Queue()
        self.done = False

        token = SECRETS["TGBOT_TOKEN"]
        self.url = f"https://api.telegram.org/bot{token}/sendMessage"

        self.thread = Thread(daemon=False, target=self._que_process)
        self.thread.start()

    def finish(self):
        if self.simulation:
            return
        print("- WARNING - Telegram Thread Finish")
        self.done = True
        self.send_event.set()

    def _tg_send(self, message, topic_id=None):
        data = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": self.parse_mode
        }
        if topic_id:
            data["message_thread_id"] = topic_id

        res = requests.post(self.url, json=data)
        if res.status_code != 200:
            raise Exception(f"telegram exception :\n{res.status_code} \n\n {res.text}")

    def send(self, message_info: MessageInfo):
        message = message_info.message
        topic_id = message_info.topic
        message_dt = message_info.message_date
        
        if message_info.add_date_str:
            message_dt_str = "⌛️ " + message_dt.strftime("%m/%d %H:%M:%S") + ' ⌛️'
            message = TFmt.quote(message_dt_str) + '\n\n' + message
        else:
            message = str(message)

        for i in range(MESSAGE_RETRY):
            try:
                self._tg_send(message, topic_id)
                break
            except Exception as e:
                if i == MESSAGE_RETRY - 1:
                    print()
                    print(e)  # print on last retry only
                    print()
            time.sleep(1)
        else:
            print('tg send failed :', topic_id, message)

    def msg(self, message: str, topic_id: Topics = None , add_date_str:bool = True):
        if self.simulation:
            return
        info = MessageInfo(message=message, topic=topic_id, message_date=dt.utcnow() , add_date_str = add_date_str)
        self.queue.put(info)
        self.send_event.set()

    def _que_process(self):
        print("Telegram Thread Started")
        while True:
            self.send_event.wait()

            while not self.queue.empty():
                message_info = self.queue.get()
                self.send(message_info)
                time.sleep(0.3)

            self.send_event.clear()

            if self.done:
                break

        print("Telegram Thread Done ❎")


sender: TelegramManager = TelegramManager()
