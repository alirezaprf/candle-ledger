import functools
import logging.config
import sys
import time
import auxil.tg as tg
from auxil.fmt.logformatter import MillisecondJsonFormatter
from auxil.enver import LOGGER_NAME

LOG_PATH = "candle-ledger.log"
DATADOG_LOGGER = False

if DATADOG_LOGGER:
    LOG_PATH = "/var/log/datadog/candle-ledger.log"





LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json_formatter": {
            "()": f"auxil.MillisecondJsonFormatter",
            "format": "%(asctime)s %(timestamp)d %(levelname)s %(name)s %(module)s %(filename)s %(lineno)d %(message)s",
        },
    },
    "handlers": {
        "file_handler": {
            "class": "logging.FileHandler",
            "formatter": "json_formatter",
            "filename": LOG_PATH,
        },
        "stderr_handler": {
            "class": "logging.StreamHandler",
            "formatter": "json_formatter",
            "stream": "ext://sys.stderr",
            "level": "CRITICAL",  # Only captures critical and above logs
        },
    },
    "loggers": {
        "": {
            "handlers": ["stderr_handler"],  # Only stderr_handler for default logger
            "level": "CRITICAL",  # Only critical and above for default logger
        },
        LOGGER_NAME: {
            "handlers": ["file_handler", "stderr_handler"],
            "level": "DEBUG",
            "propagate": False  # Prevent messages from being propagated to root logger
        },
    },
}


def log_exception(exctype, value, traceback):
    """Handler for uncaught exceptions."""
    logger = logging.getLogger(LOGGER_NAME)
    if exctype == KeyboardInterrupt:
        logger.critical(f"KeyboardInterrupt !" , exc_info=(exctype, value, traceback))
        tg.msg(f"KeyboardInterrupt \n{tg.TFmt.mono(value)}", tg.Topics.Critical)
        tg.sender.finish()
    else:
        logger.critical(f"Exc: {value}", exc_info=(exctype, value, traceback))
        tg.msg(f"Exception : \n{tg.TFmt.mono(value)}", tg.Topics.Critical)
        tg.sender.finish()
        sys.__excepthook__(exctype, value, traceback)  # Call the default exception handler


# Attach the exception handler
def init_logger(simulation:bool):
    if simulation :
        return
    global __logger
    global LOG
    __logger = logging.getLogger(LOGGER_NAME)
    LOG = __logger
    sys.excepthook = log_exception
    logging.config.dictConfig(LOGGING_CONFIG)
    logging.Formatter.converter = time.gmtime


__logger = logging.getLogger(LOGGER_NAME)


def log_on_function_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        __logger.debug(f"Func Enter", extra={"func_name": func.__name__,
                                             "args": args[1:],
                                             "kwargs": kwargs
                                             })
        result = func(*args, **kwargs)
        __logger.debug(f"Func Exit", extra={"func_name": func.__name__,
                                            "result": result
                                            })

        return result
    return wrapper


class LogistMethod(type):
    def __new__(cls, name, bases, dct):
        for attr_name, attr_value in dct.items():
            if callable(attr_value):
                dct[attr_name] = log_on_function_call(attr_value)
        return super().__new__(cls, name, bases, dct)


# ---------------------------------------------------------------------------- #
#                                 Example Usage                                #
# ---------------------------------------------------------------------------- #
# class Test(metaclass = LogistMethod):
#     pass
# ---------------------------------------------------------------------------- #


LOG = __logger
