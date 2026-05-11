import math
from modules.utils.data_manager import true_game_write
from modules.utils.logger import logger


def get_commission(price: float):
    if price <= 12:
        res = price - 2
    elif price <= 22.99:
        res = (price - 1) / 1.1
    elif price >= 23:
        res = price / 1.15
    return math.floor(res)


def check_profit(game_price: float, card_prices: list, game_id: int):
    if len(card_prices) == 0:
        return False
    mid_price = sum(card_prices) / len(card_prices)
    min_price = float(min(card_prices))
    card_drops = float(math.ceil(len(card_prices) / 2))
    if card_drops * min_price < float(game_price):
        return False
    elif card_drops * min_price > float(game_price):
        true_game_write(game_id)
        logger.debug(
            f"Гра {game_id} принесе мінімум {min_price * card_drops - float(game_price)}"
        )
        return True
