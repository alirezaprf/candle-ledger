from datetime import datetime as dt , timedelta
from pprint import pformat
import auxil.tg as tg
import json
from flask import Flask, request, Response, jsonify
from functools import wraps
import base64
from auxil.MoneyManagers.CMManager import CMManager as moneymanagerCp
from auxil.logist import LOG
import bcrypt
import db
import logging


from os import getenv

USERS = {}
if getenv("LEDGER_API_USER") and getenv("LEDGER_API_PASSWORD_HASH"):
    USERS[getenv("LEDGER_API_USER")] = getenv("LEDGER_API_PASSWORD_HASH")


def check_password(plain_password, hashed_password):
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode())


class FlaskAPIServer:

    def __init__(self, host='127.0.0.1', port=5655):
        self.host = host
        self.port = port
        self.flask_thread = None

        self.money_manager: moneymanagerCp = None
        self.main_config_dict: dict = None
        self._latest_candle_date: dt = dt.utcnow()

        # Initialize Flask app
        self.app = Flask(__name__)
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.WARNING)
        
        self.endpoints()

    def endpoints(self):
        # Define your API routes
        @self.app.route('/')
        def health():
            return jsonify({"status": "ok"})

        # Basic authentication decorator
        def authenticate(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                auth = request.authorization
                if not auth or not self._check_auth(auth.username, auth.password):
                    return Response('Could not verify your access level for that URL.\n'
                                    'You have to login with proper credentials', 401,
                                    {'WWW-Authenticate': 'Basic realm="Login Required"'})
                return func(*args, **kwargs)
            return wrapper

        # Define your API route with basic authentication

        @self.app.route('/signaloff', methods=['PUT'])
        @authenticate
        def signalOff():
            self.main_config_dict["signal_allowed"] = False
            # Handle the PUT request data here
            LOG.warn("signal_disable_api", extra={"username": request.authorization.username})
            self.rewrite_configs()
            tg.msg("Signal ❌  " + f' User:{request.authorization.username}', tg.Topics.API)
            return 'Signal disabled successfully'

        @self.app.route('/signalon', methods=['PUT'])
        @authenticate
        def signalOn():
            self.main_config_dict["signal_allowed"] = True
            # Handle the PUT request data here
            LOG.warn("signal_enable_api", extra={"username": request.authorization.username})
            self.rewrite_configs()
            tg.msg("Signal ✅ " + f'user:{request.authorization.username}', tg.Topics.API)
            return 'Signal enabled successfully'

        @self.app.route('/signal', methods=['GET'])
        def signal_check():
            return jsonify({"signal_allowed": self.main_config_dict["signal_allowed"]})
        
        
        @self.app.route('/latestCandle', methods=['GET'])
        def latest_candle():
            elapsed = (dt.utcnow() -  self._latest_candle_date).seconds - 60 # -60 becuase candle_date is candle open not close date
            ttn = 61 - elapsed
            return jsonify(
                {
                    "latest_candle": str(self._latest_candle_date),
                    "elapsed": elapsed,
                    "time_to_next_seconds" : ttn
                 }
                )
        
        

        @self.app.route('/moneymanagerconfig', methods=['PUT'])
        @authenticate
        def moneymanager_config():
            data = request.json
            # Handle the PUT request data here
            try:
                result = self.money_manager.set_config(**data)
                log_dict = {"input": data, "changed": result, "username": request.authorization.username}
                self.main_config_dict["Money_Manager"].update(data)
                self.rewrite_configs()

                LOG.warn("moneymanager_config_change", extra=log_dict)
                tg.msg("MoneyManager-Config---" + f"Username : {request.authorization.username}" +
                       tg.TFmt.json(json.dumps(result)), tg.Topics.API
                       )

                return jsonify(result)
            except Exception:
                return jsonify(error="Invalid money manager configuration"), 400

        @self.app.route('/config', methods=['PUT'])
        @authenticate
        def main_config():
            data = request.json
            if not isinstance(data, dict) or set(data).intersection({"DB", "simulation"}):
                return jsonify(error="Database and execution mode are fixed at startup"), 400
            try:
                self.main_config_dict.update(data)

                public_config = {k: v for k, v in self.main_config_dict.items() if k != "DB"}
                log_dict = {"input": data, "changed": public_config, "username": request.authorization.username}

                self.rewrite_configs()

                LOG.warn("main_config_change", extra=log_dict)
                tg.msg("⚠Main Configs--" + f"Username : {request.authorization.username}" +
                       tg.TFmt.json(json.dumps(data)), tg.Topics.API
                       )

                return jsonify(public_config)

            except Exception:
                return jsonify(error="Invalid configuration"), 400

    def _check_auth(self, username, password):
        """
        This function is called to check if a username/password combination is valid.
        """
        if username and password and USERS.get(username) is not None:
            return check_password(password, USERS[username])
        else:
            return False

    def start_server(self):
        """
        Starts the Flask server in a separate thread.
        """
        from threading import Thread

        def run_flask():
            self.app.run(host=self.host, port=self.port)

        # Start Flask app in a new thread
        self.flask_thread = Thread(target=run_flask)
        self.flask_thread.daemon = True  # Daemonize the thread
        self.flask_thread.start()
        print("Flask is Up & Running : port = ", self.port)

    def stop_server(self):
        """
        Stops the Flask server.
        """
        if self.flask_thread:
            self.app.shutdown()

    # -------------------------------------------------------------------------------------- #
    # -------------------------------------------------------------------------------------- #
    # -------------------------------------------------------------------------------------- #
    # -------------------------------------------------------------------------------------- #

    def rewrite_configs(self,):
        json.dump(self.main_config_dict, open(self.config_filename, 'w'))
        db.mongo.MONGOC.save_config(self.main_config_dict)

    def register_money_manager_obj(self, money_manager_obj: moneymanagerCp):
        self.money_manager = money_manager_obj

    def register_main_configs(self, configs: dict, configs_filename: str):
        self.main_config_dict = configs
        self.config_filename = configs_filename

    def last_candle_received(self, candle_date: dt):
        self._latest_candle_date = candle_date


if __name__ == "__main__":
    flask_server = FlaskAPIServer()
    flask_server.start_server()
    # You can now interact with your Flask APIs running in another thread

    # For demonstration purposes, let's keep the main thread running
    while True:
        pass
