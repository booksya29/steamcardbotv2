import asyncio
import sqlite3
import aiosqlite
from modules.base_dir import BASE_DIR
import time
from aiosqlite import Cursor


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


async def add_games_info(data: dict):
    """Додає в БД всю інформацію для ігор. Створена під функції GemClass get_games_with_gems"""
    now = time.time()
    async with aiosqlite.connect(
        BASE_DIR / "modules" / "Gems" / "databases" / "Inventory.db"
    ) as bd:
        cursor = await bd.cursor()
        await cursor.execute("CREATE TABLE IF NOT EXISTS Info(Param TEXT UNIQUE, Data)")
        await cursor.execute(
            "INSERT OR REPLACE INTO Info(Param, Data) VALUES(?, ?)",
            ("Last Checked", now),
        )
        await cursor.execute(
            "CREATE TABLE IF NOT EXISTS Inventory(GameId INTEGER PRIMARY KEY, Name TEXT, Gems INTEGER, Price REAL, Volume INTEGER, OneGemPrice REAL)"
        )
        for game in data:
            id = int(game)
            name = data[game].get("name")
            try:
                gems = data[game].get("price_in_gems")
            except ValueError:
                gems = None
            try:
                price = data[game].get("price_in_uah")
            except ValueError:
                price = None
            try:
                volume = data[game].get("volume")
            except ValueError:
                volume = None
            try:
                one_gem_price = data[game].get("one_game_price")
            except ValueError:
                one_gem_price = None
            await cursor.execute(
                "INSERT OR REPLACE INTO Inventory(Name,GameId, Gems, Price, Volume, OneGemPrice) VALUES(?,?,?,?,?,?)",
                (name, id, gems, price, volume, one_gem_price),
            )
        await bd.commit()


async def check_for_update_time() -> bool:
    """Створена під функцію GemClass get_games_with_gems. Перевіряє чи пройшло 3 години після останньої перевірки карток.
    # Returns
    bool - повертає True, якщо пройшло, та False, якщо не пройшло"""
    async with aiosqlite.connect(
        BASE_DIR / "modules" / "Gems" / "databases" / "Inventory.db"
    ) as db:
        cursor = await db.cursor()
        await cursor.execute("SELECT Data FROM Info WHERE Param = 'Last Checked'")
        data: list = await cursor.fetchall()  # type: ignore
        now = time.time()
        print(data[0][0])
        if now - data[0][0] > 3 * 3600:
            return True
        else:
            return False
