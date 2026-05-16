from patchright.async_api import async_playwright, expect, Page
from modules.base_dir import BASE_DIR
from modules.utils.logger import logger
from modules.utils.data_manager import true_game_write, true_game_clear
from bs4 import BeautifulSoup
import asyncio, time
from modules.analytics.check import get_commission, check_profit

import sqlite3, math


class Parsing:
    def __init__(self, login, account):
        self.login = login
        from modules.steam.account import Account

        self.account: Account = account
        self.games_into_card = None
        self.game_result_list = []

    async def steamdb_parsing(self):
        true_game_clear()
        url = r"https://steamdb.info/sales/?category=29&cc=ua&max_price=30&min_discount=0&min_rating=0&min_reviews=0"
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=False)
            context = await browser.new_context()
            page = await context.new_page()
            await page.goto(url=url)
            await page.locator(
                'select[aria-controls="DataTables_Table_0"]'
            ).select_option("-1")
            html = await page.content()
            soup = BeautifulSoup(html, "lxml")
            apps = soup.find_all("tr", class_="app")
            self.import_dict = {}  # Словник з усіма іграми, які спаршені зі SteamDB
            for app in apps:
                game_id = app.get("data-appid")
                game_price = app.find_all("td", class_="dt-type-numeric")[
                    2
                ].text.replace("₴", "")
                game_name = app.find("a", class_="b").text  # type: ignore
                self.import_dict[str(game_id)] = {
                    "login": game_name,
                    "price": game_price,
                }
            logger.debug("Успішно отримав всі ігри зі SteamDB")

    async def card_parsing(self):
        bd = sqlite3.connect(str(BASE_DIR / "data" / "DataBases" / "Games.db"))
        cursor = bd.cursor()
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS BuyHistory(Id INTEGER UNIQUE, GameName TEXT, CountCard INTEGER, Price INTEGER)"
        )
        url = "https://steamcommunity.com/market/search/render/"
        check_bool = await self.account.check_auth()
        if check_bool == True:
            pass
        else:
            await self.account.refresh_auth()
        test_params = {
            "appid": 753,
            "currency": 18,
            "norender": 1,
            "count": 100,
            "start": 0,
            "category_753_item_class[]": "tag_item_class_2",
            "category_753_Game[]": f"tag_app_582660",
            "cc": "ua",
        }

        page = await self.account.context.new_page()
        logger.debug("Починаю парсинг тестової гри")
        while True:
            test_data = await page.request.get(url=url, params=test_params)
            if test_data.status != 200:
                logger.error(f"Статус код: {test_data.status}, для тестової гри.")
            test_data_json = await test_data.json()
            test_value = test_data_json["results"][1].get("sell_price_text")
            if "₴" in test_value:
                logger.debug(f"Чудово. Парсинг віддає ціну в гривнях: {test_value}")
                break
            else:
                logger.warning(
                    f"Погано.. Парсинг віддає ціну в долларах:{test_value}\nПочинаю оновлення сессії"
                )
                await self.account.open_inventory()
        app_ids_list = self.import_dict.keys()
        total_games = len(app_ids_list)
        try_number = 0
        for app in app_ids_list:
            try_number += 1
            await asyncio.sleep(3)
            start = 0
            checked_card = 0
            game_cards_prices = []
            game_name = self.import_dict[app].get("login")
            count_try = 0
            while True:
                params = {
                    "appid": 753,
                    "currency": 18,
                    "norender": 1,
                    "count": 100,
                    "start": start,
                    "category_753_item_class[]": "tag_item_class_2",
                    "category_753_Game[]": f"tag_app_{app}",
                    "cc": "ua",
                }
                conn = await self.account.context.request.get(url=url, params=params)
                data = await conn.json()
                if data.get("total_count") == 0:
                    count_try += 1
                    wait_t = count_try * 60
                    if count_try >= 2:
                        break
                    logger.error(
                        f"Повернув 0 карток для {app}, чекаю {wait_t} секунд.."
                    )
                    await asyncio.sleep(wait_t)
                    continue
                total_count = data.get("total_count")
                for card in data.get("results"):
                    card_type = card["asset_description"].get("type")
                    card_name = card.get("name")
                    checked_card += 1
                    start += 1
                    if "Foil" in card_type:
                        continue
                    price = (
                        card.get("sell_price_text")
                        .replace("₴", "")
                        .replace(",", ".")
                        .strip()
                    )
                    if data.get("total_count") != 0:
                        game_cards_prices.append(get_commission(price=float(price)))
                if total_count <= checked_card:
                    logger.debug(
                        f"[{try_number} / {total_games}]Успішно закінчив перегляд карток для гри {app}"
                    )
                    break
            game_price = self.import_dict[app].get("price")
            check_profit_bool = check_profit(game_price, game_cards_prices, app)
            if check_profit_bool == True:
                logger.debug(f"Гра {app} профітна. Записую в БД..")
                true_game_write(app)
                cursor.execute(
                    "INSERT INTO BuyHistory VALUES(?,?,?,?)",
                    (
                        int(app),
                        game_name,
                        int(math.ceil(len(game_cards_prices) / 2)),
                        game_price,
                    ),
                )
                bd.commit()

    async def get_card_items(self) -> dict:
        data = await self.account.context.request.get(
            f"https://store.steampowered.com/dynamicstore/userdata?id={self.account.id}&cc=UA&v=38"
        )
        content: dict = await data.json()
        in_card: list = content.get("rgPackagesInCart", [])
        if in_card == []:
            logger.error(f"На аккаунті {self.account.login} немає ігор в корзині..")
            return {}
        self.game_result_list = []
        for game in in_card:
            await asyncio.sleep(5)
            while True:
                url = f"https://store.steampowered.com/api/packagedetails?cc=ua&packageids={game}"
                gamedata = await (await self.account.context.request.get(url)).json()
                if gamedata:
                    break
                else:
                    await asyncio.sleep(5)
            data = gamedata[str(game)]
            try:
                game_name = data["data"].get("name")
            except Exception as e:
                logger.error(f"Не вийшло отримати ім'я при парсингу корзини..\n{e}")
                return {}
            try:
                game_price = float(data["data"]["price"].get("final")) / 100
            except Exception as e:
                logger.error(f"При отриманні ціни гри з корзини вибило помилку:{e}")
            game_dict = {
                "name": game_name,
                "price": game_price,
                "id": data["data"]["apps"][0]["id"],
            }
            self.game_result_list.append(game_dict)
        self.games_into_card = {self.account.login: self.game_result_list}
        self.games_into_card["last_check"] = time.time()
        return self.games_into_card

    async def add_games_to_bd(self):
        db = sqlite3.connect(
            database=str(
                BASE_DIR
                / "data"
                / "DataBases"
                / "GamesHistory"
                / f"games_history_{self.login}.db"
            )
        )
        cursor = db.cursor()
        cursor.execute(
            f"CREATE TABLE IF NOT EXISTS {self.login} (id UNIQUE, GameName TEXT, Price REAL, CardCount INTEGER, Date REAL)"
        )
        games_list: list = self.game_result_list
        for game in games_list:
            game_name = game["name"]
            game_price = game["price"]
            game_id = game["id"]
            buy_date = time.time()
            url = f"https://steamcommunity.com/profiles/{self.account.id}/gamecards/{game_id}"
            page = await self.account.context.new_page()
            await page.goto(url)
            text_content: str = await page.locator(
                'div[class="badge_card_to_collect_header"]'
            ).inner_text()
            await page.close()
            text_list = text_content.split(" ")
            cards_count = math.ceil(int(text_list[0]) / 2)
            db.execute(
                f"INSERT OR IGNORE INTO {self.login} (id, GameName, Price, CardCount, Date) VALUES(?, ?, ?, ?, ?)",
                (game_id, game_name, game_price, cards_count, buy_date),
            )
        db.commit()
        db.close()

    async def get_market_history(self):
        from modules.parsing.history_parsing import unparsing_history_json

        db = sqlite3.connect(str(BASE_DIR / "data" / "DataBases" / "market_history.db"))
        cursor = db.cursor()
        cursor.execute(
            f"CREATE TABLE IF NOT EXISTS {self.login}(TransactionId TEXT PRIMARY KEY, FatherGame INTEGER, Price REAL)"
        )
        db.commit()
        start = 0
        while True:
            count = 100
            url = "https://steamcommunity.com/market/myhistory"
            params = {"count": str(count), "start": (start)}
            conn = await self.account.context.request.get(url=url, params=params)
            print(conn.url)
            data = await conn.json()
            if data == None:
                return
            result = unparsing_history_json(data)
            transactions = result.keys()
            for transaction in transactions:
                game_id = result[transaction].get("game_id")
                element_price = result[transaction].get("price")
                cursor.execute(
                    f"INSERT OR IGNORE INTO {self.login}(TransactionId, FatherGame, Price) VALUES(?,?,?)",
                    (transaction, game_id, element_price),
                )
            db.commit()
            if start + count >= data["total_count"]:
                break
            else:
                start += count
                await asyncio.sleep(3)
        db.close()
