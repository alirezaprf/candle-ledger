from argparse import ArgumentParser

parser = ArgumentParser()

parser.add_argument("-c", "--config", default="./Configs/Config1000.json", help="Path to a JSON configuration", dest="config_filename")
parser.add_argument("-i", "--interval", default=180, dest="interval")
parser.add_argument("-S", "--simulation", default=None, action="store_true")
parser.add_argument("-P", "--profiler", default=None, action="store_true")
parser.add_argument("--rs", default=False, action="store_true")


parser.add_argument("--live", action="store_true", help="Allow a non-simulation configuration")
