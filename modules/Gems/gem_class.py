from __future__ import annotations
from pprint import pprint
from typing import TYPE_CHECKING
import asyncio
from modules.utils.logger import logger
from patchright.async_api import Page
from modules.analytics.check import get_commission
import aiosqlite
from modules.base_dir import BASE_DIR

if TYPE_CHECKING:
    from modules.steam.account import Account
from modules.Gems.utils import add_one_game_price_history, check_for_update_time


class Gems:
    """Клас для взаємодії з Гемами. Тут зібрано все для заробітку пов'язаним з ними"""

    def __init__(self, account):
        self.account: Account = account
        self.update_session_try = 0

    async def get_sack_of_gems(self) -> float | None:
        """Функція для отримання поточної ціни за один гем на ринку

        Returns:
            float | None: Повертає ціну за один гем.
        """

        url = "https://steamcommunity.com/market/itemordershistogram?"
        params = {
            "country": "UA",
            "language": "ukrainian",
            "currency": 18,
            "item_nameid": 26463978,
        }
        await self.account.start_session(True)
        page = await self.account.context.new_page()
        conn = await page.request.get(url=url, params=params)
        data: dict = await conn.json()
        status = conn.status
        await page.close()
        await self.account.stop_session()
        if status != 200:
            return
        if data.get("price_suffix") != "₴":
            self.update_session_try += 1
            if self.update_session_try >= 5:
                return None
            await self.account.open_inventory()
            return await self.get_sack_of_gems()
        self.update_session_try = 0
        try:
            price = float(data.get("lowest_sell_order")) / 100  # type: ignore
        except Exception as e:
            logger.error(f"Не вдалося знайти ціна мішка з гемами --- {e}")
        price_for_one = price / 1000
        add_one_game_price_history(price, price_for_one)
        return price_for_one

    async def get_games_with_gems(self) -> dict | None:
        """Отримує список айді ігр з картками на аккааунті"""
        url = f"https://steamcommunity.com/profiles/{self.account.id}/ajaxgetboostereligibility/"
        await self.account.start_session(b_headless=True)
        page = await self.account.context.new_page()
        await page.goto(url)
        games: list = (
            await page.locator('ul[class="booster_eligibility_games"]')
            .locator('li[class="booster_eligibility_game"]')
            .all()
        )
        result_dict = {}
        logger.debug("Почав перевірку ігор..")
        len_games = len(games)
        n = 0
        time_s = await check_for_update_time()
        if time_s == False:
            logger.debug("Ще не пройшло 3 години з останньої перевірки карток.")
            return None
        for game in games:
            n += 1
            game: Page
            game_selector = game.locator("a")
            game_name = await game_selector.first.text_content()
            logger.debug(f"[{n} / {len_games}] Записую гру {game_name}")
            id_data: str | None = await game_selector.first.get_attribute(name="href")
            game_id = id_data.split("/")[-1]  # type: ignore
            result_dict[game_id] = {"name": game_name}
        url = "https://steamcommunity.com/tradingcards/boostercreator#"
        logger.debug(
            "Завершив отримання всіх айді. Переходжу до отримання ціни в гемах"
        )
        len_games = len(result_dict)
        n = 0
        for game_id in result_dict:
            n += 1
            logger.debug(
                f"[{n} / {len_games}] Отримую ціну в гемах для {result_dict[game_id].get('name')}"
            )
            await page.goto(f"{url}{game_id}")
            price_in_games_data: str | None = await page.locator(
                'div[class="booster_goo_cost"]'
            ).first.text_content()

            price_in_games = (
                price_in_games_data.strip().split(" ")[0].replace("\xa0", "")  # type: ignore
            )
            try:
                result_dict[game_id]["price_in_gems"] = int(price_in_games)
            except ValueError:
                logger.error(
                    f"Гра {game_id} -- {result_dict[game_id].get('name')}. Не вдалось конвертувати стр ціну в гемах в інт"
                )
        logger.debug(
            "Завершив отримання цін в гемах. Переходжу до отримання цін в гривнях"
        )
        n = 0
        len_games = len(result_dict)
        for game in result_dict:
            n += 1
            url = "https://steamcommunity.com/market/search/render/"
            params: dict[str, str | float | bool] = {
                "category_753_item_class[]": "tag_item_class_5",
                "appid": "753",
                "category_753_Game[]": f"tag_app_{game}",
                "norender": "1",
            }
            result_un_rend = await page.request.get(url=url, params=params)
            result = await result_un_rend.json()
            logger.debug(
                f"[{n} / {len_games}] Додаю ціну, хеш нейм, volume, ціну за один гем.."
            )
            try:
                data: dict = result["results"][0]
            except IndexError:
                pass
            price_in_uah_not_rend = float(data.get("sell_price") / 100)  # type: ignore
            price_in_uah = get_commission(price_in_uah_not_rend)
            hash_name = data.get("hash_name")
            url = "https://steamcommunity.com/market/priceoverview/"
            params = {"appid": "753", "currency": "1", "market_hash_name": hash_name}
            result_unr = await page.request.get(url=url, params=params)
            result = await result_unr.json()
            try:
                volume = result.get("volume").replace(",", ".")
            except AttributeError:
                volume = None
            result_dict[game]["price_in_uah"] = price_in_uah
            result_dict[game]["volume"] = volume
            result_dict[game]["one_game_price"] = float(price_in_uah) / float(
                result_dict[game].get("price_in_gems")
            )
            await asyncio.sleep(1.5)
        await add_games_info(result_dict)
        return result_dict

    async def get_profit_games(self):
        """Перевіряє профіт ігр, які зараз доступні для створення бустреів

        Returns:
            result: Список айдішніков ігр з потенційним прибутком
        """
        one_game_price_r = await self.get_sack_of_gems()
        print(one_game_price_r)
        async with aiosqlite.connect(
            BASE_DIR / "modules" / "Gems" / "databases" / "Inventory.db"
        ) as db:
            cursor = await db.cursor()
            await cursor.execute(
                "SELECT * FROM Inventory WHERE OneGemPrice > ?  AND Volume >= 1 ",
                (one_game_price_r,),
            )
            data = await cursor.fetchall()
            result = []
            for game in data:
                result.append(game[0])
            return result
