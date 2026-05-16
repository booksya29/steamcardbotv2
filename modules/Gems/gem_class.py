import asyncio
from modules.utils.logger import logger

# from modules.steam.account import Account
from modules.Gems.utils import add_one_game_price_history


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
            price = float(data.get("lowest_sell_order")) / 100
        except Exception as e:
            logger.error(f"Не вдалося знайти ціна мішка з гемами --- {e}")
        price_for_one = price / 1000
        add_one_game_price_history(price, price_for_one)
        return price_for_one
