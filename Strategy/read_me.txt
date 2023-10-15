Overview
The PositionBasic class is a Python implementation for managing trading positions.
It provides functionality for opening, managing, and closing trading positions based on certain trading strategies and configurations.

1. Create an instance of the PositionBasic class by providing the required parameters:
# Example instantiation
position = PositionBasic(uuid, current_price, config, money_manager, mag_manager, initial_dollar, is_long, candles, current_date, simulation, reload_data)

2. Use the class methods to manage your trading position, including opening, closing, and checking.
# Example usage
position.open_new(oprice, dollar_volume, open_date, status, is_mag=False, new_level=True)
position.close(price, close_date, close_event)
position.proc(current_price, current_date)
# ... (other methods)

3. Methods
class PositionBasic:
    def _parse_config(self, config: dict) -> Config:
        # This method parses a configuration dictionary and returns a `Config` object.
        return Config(
            **config
        )

    def __init__(self, uuid: int, current_price: float, config: Config,
                 money_manager: MoneyManager, mag_manager: MagManager,
                 initial_dollar: float, is_long: bool, candles: pd.DataFrame,
                 current_date: dt, simulation: bool = True,
                 reload_data: dict = None) -> None:
        # This is the constructor for the `PositionBasic` class. It initializes the object with various parameters, such as unique ID, current price, configurations, and more.
        # ...

    def reload_position(self, reload_data: dict):
        # Reloads the position from a database using the provided data dictionary.
        # ...

    def mongo_save(self):
        # Saves the position details to a MongoDB database, if the `simulation` mode is disabled.
        # ...

    def update_candle(self, new_candles):
        # Updates the candle data used by the position.
        # ...

    def market_close(self, total_coin: int, close_event: str) -> float:
        # Simulates or executes the closing of a trading position, calculating the closing price based on market conditions.
        # ...

    def cancel_orders(self):
        # Cancels the open order associated with the position.
        # ...

    def market_open(self, status: str, coin_volume: int):
        # Simulates or executes the opening of a trading position, calculating the opening price based on market conditions.
        # ...

    def set_tp(self, tp_price: float, coinvolume: int, status: str):
        # Sets the take profit (TP) price for the trading position and triggers a TP order.
        # ...

    def new_level(self, price: float, K: int):
        # Defines a new trading level with specific parameters, such as tp, F, L and Time Enable.
        # just set configs

    def get_tp_price(self) -> float:
        # Calculates the take profit (TP) price for the trading position based on tp_price_fee and tp_price_gamma.
        # ...

    def get_mag_tp_price(self, Mag_TP: float) -> float:
        # Calculates the current TP price for the MAG positions based on a given mag_tp.
        # ...

    def get_mag_sl_price(self) -> float:
        # Calculates the stop loss (SL) price for the magnified (MAG) position.
        # ...

    def allocation(self, dollar_volume: float):
        # If money_manager.allocate allows, allocates a specific amount of capital to the trading position.
        # ...

    def open_new(self, oprice: float, dollar_volume: float, open_date: dt, status: str, is_mag=False, new_level=True):
        # Opens a new trading position with the specified opening price, capital, and status.
        # ...

    def close(self, price: float, close_date: dt, close_event: str):
        # Closes the trading position, calculating the closing price and profit.
        # Push total_coin_volume * price as input of release func.

    def check_tp_hit(self) -> bool:
        # Checks if the take profit (TP) price has been reached or surpassed, triggering a TP event.
        # Defines low price according to new k
        # Call set_tp function

    def check_mag_tp_hit(self) -> bool:
        # Checks if the magnified (MAG) take profit (TP) price has been reached, triggering a MAG TP event.
        # ...

    def proc(self, current_price, current_date):
        # Processes the trading position based on the current market conditions and trading strategy.
        # ...

    def open_mag(self, current_price: float, current_date: dt):
        # Opens a magnified (MAG) trading position with specific parameters.
        # ...

    def get_mean_price(self):
        # Calculates the mean price of the trading position, considering fees.
        # ...

    def get_total_coinvolume(self):
        # Calculates the total coin volume of the trading position.
        # ...

    def mag_proc(self, current_price, current_date):
        # Processes the magnified (MAG) trading position based on the current market conditions and strategy.
        # ...

