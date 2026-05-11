from modules.steam.browser import Browser_core
from modules.utils.logger import logger
from modules.base_dir import BASE_DIR
from patchright.async_api import Playwright, BrowserContext
from modules.utils.config import password, steam_api, get_steam_id
import asyncio, steam_totp, sys
from modules.parsing.parsing_class import Parsing
from modules.utils.data_manager import account_info, login_games_write
from modules.steam.account_manager import Account_Manager


class Account(Browser_core):

    def __init__(self, login: str):
        super().__init__()
        self.login = login
        self.id = get_steam_id(self.login)
        self.parsing = Parsing(self.login, self)
        if self.id == None:
            logger.error(f"Аккаунта {self.login} не існує. Зупиняю програму..")
            sys.exit()
        self.password = password
        self.headless = False
        self.context: BrowserContext
        self.in_use: bool = False

    async def start_session(self):
        if self.in_use == True:
            logger.error(
                "Аккаунт вже використовується іншою функцією.. Спробуйте пізніше"
            )
            return False, self
        self.in_use = True
        chrome_path = BASE_DIR / "data" / "chrome"
        sih_path = chrome_path / "sih"
        account_path = chrome_path / "sessions" / self.login
        if self.browser:
            self.context = await self.browser.chromium.launch_persistent_context(
                user_data_dir=account_path,
                args=[
                    f"--disable-extensions-except={sih_path}",
                    f"--load-extension={sih_path}",
                ],
                headless=self.headless,
            )
        self.account_manager = Account_Manager(self.context, self.login, self.id, self)
        logger.debug(f"Успішно запустив браузер для аккаунта {self.login}")
        await asyncio.sleep(1)
        page = await self.context.new_page()
        await page.goto(f"https://steamcommunity.com/profiles/{self.id}")
        return True, self

    async def refresh_auth(self) -> bool:
        accounts = await account_info()
        account_data = None
        for i in accounts:
            if self.login in i.values():
                account_data = i
            else:
                pass
        if account_data == None:
            logger.error(
                f"На жаль, данних з аккаунту {self.login} не знайшлося в account.json.."
            )
        page = await self.context.new_page()
        await page.goto("https://store.steampowered.com/login/?redir=&redir_ssl=1")
        await asyncio.sleep(1)
        if page.url == "https://store.steampowered.com/":
            logger.debug(f"Сессія досі активна. Виходжу з сесії {self.login}..")
            await self.end_auth()
            await page.goto("https://store.steampowered.com/login/?redir=&redir_ssl=1")
            await asyncio.sleep(3)
        await page.locator('input[type="text"]').nth(1).fill(f"{self.login}")
        await page.locator('input[type="password"]').first.fill(f"{self.password}")
        await page.locator('button[type="submit"]').nth(1).click()
        await asyncio.sleep(2)
        logger.debug(f"Генерую код для {self.login}")
        if account_data != None:
            code = steam_totp.generate_twofactor_code_for_time(
                account_data.get("shared_secret")
            )
            logger.debug(f"Код {code} для {self.login}")
        await page.locator("form").nth(1).locator("input").first.press_sequentially(
            text=code
        )
        logger.debug(f"Успішно зайшов в аккаунт {self.login}")
        await asyncio.sleep(2)
        return True

    async def get_account_balance(self) -> dict:
        try:
            page = await self.context.new_page()
            await page.goto("https://store.steampowered.com/")
            balance = await page.locator('a[id="header_wallet_balance"]').text_content()
            if balance == None:
                logger.error(
                    "При парсингу сторінки для отримання балансу отримав None.."
                )
                return {}
            self.balance = float(
                balance.replace("₴", "").replace(",", ".").split("Pending")[0]
            )
            return {"login": self.login, "balance": self.balance}
        except Exception as e:
            logger.error(f"При отриманні балансу аккаунтів видало помилку. {e}")
            return {}
        finally:
            await page.close()

    async def end_auth(self):
        page = await self.context.new_page()
        await page.goto("https://store.steampowered.com/")
        await page.locator('button[id="account_pulldown"]').click()
        await page.locator("a", has_text="Sign out of account...").click()
        await asyncio.sleep(1.5)
        await page.close()

    async def get_actual_games(self):
        url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
        params = {
            "key": steam_api,
            "steamid": self.id,
            "format": "json",
            "include_appinfo": "true",
        }
        conn = await self.context.request.get(url=url, params=params)
        data = await conn.json()
        games = data["response"]["games"]
        self.actual_games = []
        for game in games:
            game_id = game.get("appid")
            self.actual_games.append(game_id)
        login_games_write(self.login, self.actual_games)

    async def check_auth(self):
        page = await self.context.new_page()
        await page.goto("https://store.steampowered.com/login/?redir=&redir_ssl=1")
        await asyncio.sleep(2)
        if page.url == "https://store.steampowered.com/":
            await page.close()
            return True
        else:
            await page.close()
            return False

    async def open_inventory(self):
        page = await self.context.new_page()
        await page.goto(f"https://steamcommunity.com/profiles/{self.id}/inventory#753")
        logger.debug("Почав оновлення сессії через інвентар.. Очікую")
        await asyncio.sleep(5)
        await page.close()
        logger.debug("Завершив оновлення сессії через інвентар.")

    async def stop_session(self):
        await self.context.close()
        self.in_use = False
        logger.debug(f"Успішно закрив сессію для {self.login}")
