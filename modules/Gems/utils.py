import sqlite3
from modules.base_dir import BASE_DIR
import time


def add_one_game_price_history(price: float, price_for_one) -> bool:
    """Додає в БД інформацію про мішки з гемами.
    ## Вигляд БД -> Id ::: Price ::: PriceForOneGem ::: Date

    Args:
        price (float): Повна ціна мішка з гемами
        price_for_one (_type_): Ціна за один гем

    Returns:
        bool: True - успішно записав, False - не записав
    """
    db = sqlite3.connect(
        database=BASE_DIR / "modules" / "Gems" / "databases" / "GemsHistory.db"
    )
    cursor = db.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS OneGemPriceHistory(Id INTEGER PRIMARY KEY, Price REAL, PriceForOneGem, Date REAL)"
    )
    cursor.execute(
        "INSERT INTO OneGemPriceHistory(Price, Date, PriceForOneGem) VALUES(?,?, ?)",
        (price, time.time(), price_for_one),
    )
    db.commit()
    db.close()
    return True
