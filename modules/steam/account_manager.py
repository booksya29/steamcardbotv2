from patchright.async_api import BrowserContext, expect
from modules.base_dir import BASE_DIR
import time
from modules.utils.data_manager import login_games_write, login_games_read, account_info
import dotenv, os, asyncio, sqlite3
from modules.utils.logger import logger
from modules.base_dir import BASE_DIR


class Account_Manager:
    def __init__(self, context, login, id, account):
        self.context = context
        self.login = login
        self.id = id
        self.balance = None
        self.context: BrowserContext
        self.account = account
        self.last_check_balance_time = None

    async def get_balance(self):
        now = time.time()
        if (
            self.last_check_balance_time == None
            or now - self.last_check_balance_time > 600
            or self.balance == None
        ):
            self.balance_dict = await self.account.get_account_balance()
            self.balance = self.balance_dict.get("balance")
            self.last_check_balance_time = now
            return self.balance

    async def add_game_to_card(self, game_id):
        await self.get_balance()
        cards: list = login_games_read(self.account.login)
        if cards == None:
            logger.error("Список повернув None")
        if int(game_id) in cards:
            logger.debug(f"Гра {game_id} вже є на аккаунті {self.account.login}")
            return

        db = sqlite3.connect(str(BASE_DIR / "data" / "DataBases" / "Games.db"))
        cursor = db.cursor()
        cursor.execute(f"SELECT Price FROM BuyHistory WHERE Id = ?", (game_id,))
        page = await self.context.new_page()
        await page.goto(f"https://store.steampowered.com/app/{game_id}")
        result = cursor.fetchone()
        print(result)
        if not result:
            logger.error(f"Не знайшов гру {game_id} в БД")
            return
        else:
            price = float(result[0])
        if float(self.balance) < float(price) or float(self.balance) <= 0:
            logger.debug("На аккаунті закінчились гроші..")
            await page.close()
            return
        self.balance -= float(price)
        try:
            try:
                await page.locator('select[name="ageYear"]').select_option(
                    "2000", timeout=1000
                )
                await page.locator('a[id="view_product_page_btn"]').click(timeout=1500)
            except Exception as e:
                pass
            try:
                await page.locator(
                    'div[class="game_area_purchase_game"]'
                ).first.locator('div[class="btn_addtocart"]').click()
            except Exception as e:
                logger.error(
                    f'Не вдалось натиснути на кнопку "Додати до кошика". Помилка: {e}'
                )
            try:
                await page.wait_for_selector('div[role="dialog"]', timeout=2000)
                logger.debug("Успішно знайшов підтвердження покупки")
            except:
                logger.error("Не вдалось знайти блок з підтвердженням корзини..")
        except Exception as e:
            logger.error(f"Не вийшло додати гру до кошика. Помилка: {e}")
        finally:
            await page.close()

    async def accept_card_buy(self):
        page = await self.context.new_page()
        await page.goto("https://store.steampowered.com/cart")
        try:
            await page.get_by_role("button", name="Continue to payment").first.click(
                timeout=5000
            )
            await page.locator('input[name="accept_ssa"]').set_checked(True)
            await page.locator('span[id="purchase_button_bottom_text"]').first.click()
            await asyncio.sleep(5)
        except:
            logger.debug(f"Немає ігор для покупки на {self.login}. Пропускаю..")
            return
        finally:
            await page.close()

    async def sell_all_cards(self):
        try:
            page = await self.context.new_page()
            await page.goto(
                f"https://steamcommunity.com/profiles/{self.id}/inventory#753"
            )
            try:
                await page.locator(
                    'a[class="sih_button_2 sih_select_all_inventory_button"]'
                ).click()
            except Exception as e:
                logger.error(
                    f"Не вдалось знайти кнопку ВИБРАТИ ВСЕ при продажу карток. Помилка: {e}"
                )
                return False
            try:
                await page.locator('a[class="sih_button_1 go_sale_button"]').click(
                    timeout=5000
                )
            except Exception as e:
                logger.error("Не вдалось знайти кнопку продажу при продажу карток")
                return False
            try:
                await page.locator('button[id="autosell"]').click(timeout=1500)
            except Exception as e:
                logger.error(
                    f"Не вдалось знайти кнопки Автопродажу\nСкоріш за все, карток на аккаунті немає. Помилка: {e}"
                )
                return False
            try:
                await page.locator('input[id="ck_autoadjust"]').set_checked(True)
            except Exception as e:
                logger.error(
                    f"Не вдалося поставити галочку на дозвіл Автопродажу. Помилка: {e}"
                )
                return False
            try:
                await page.locator('input[title="adjust amount"]').fill(str(0))
            except Exception as e:
                logger.error(
                    f"Не вдалося заповнити поле з змінною ціни при автопродажу на 0. Помилка: {e}"
                )
                return False
            try:
                await page.locator('button[id="market_sell_dialog_accept"]').click()
            except Exception as e:
                logger.error(
                    f"Не вдалось натиснути кнопку підтвердження продажу карток. Помилка: {e}"
                )
                return False
            try:
                await page.locator('button[id="market_sell_dialog_ok"]').click()
            except Exception as e:
                logger.error(
                    f"Не вдалося знайти кнопку ОК після підтвердження продажу карток"
                )
                return False
            while await page.locator('div[id="market_sell_dialog"]').is_visible():
                await asyncio.sleep(1.5)
            logger.debug(f"Завершив продаж карток для {self.login}!")
            return True
        except Exception as e:
            logger.error("Не вийшло виставити картки на продаж..")
            return False
        finally:
            logger.debug(f"Завершив спробу виставити картки для {self.login}")
            await page.close()

    async def check_red_cards_on_market(self):
        page = await self.context.new_page()
        await page.goto("https://steamcommunity.com/market")
        try:
            try:
                await page.locator('a[id="my_listing_pagesize_100"]').click(
                    timeout=5000
                )
            except:
                logger.error("Не знайшов кнопки відображення по 100.")
            while True:
                await asyncio.sleep(2)
                try:
                    while await page.locator('div[id="_priceQueueCont"]').is_visible(
                        timeout=5000
                    ):
                        await asyncio.sleep(1)
                except Exception as e:
                    logger.warning("Не знайшов нових карток. Пропускаю.")
                logger.debug("Завершив очікування")
                await page.locator('a[class="sih-select-overprices"]').click(force=True)
                count_op = await page.locator(
                    'span[class="sih-select-overprices__selected-count text fs-12"]'
                ).text_content()
                print(count_op)
                if int(count_op) == 0:  # type: ignore
                    try:
                        await page.locator(
                            'span[id="tabContentsMyActiveMarketListings_btn_next"]'
                        ).click(timeout=5000)
                    except Exception as e:
                        logger.error(
                            f"Не знайшов кнопки переходу на наступну сторінку, можливо її немає."
                        )
                        break
                else:
                    try:
                        await page.locator(
                            'div[class="sih-market-filter__right-side"]'
                        ).locator("path").click()
                        logger.debug("Успішно натиснув")
                    except:
                        logger.error("Не вдалось натиснути")
                    await page.locator('a[class="sih-remove-listing__remove"]').click()
                    await asyncio.sleep(5)
        finally:
            await page.close()
        await self.account.stop_session()

    async def get_profit(self, interval: float) -> str:
        """Витягує з 2 ДБ інформацію про куплені ігри на аккаунті та продану історію для цих аккаунтів. Приймає інтервал днів за яку перевіряти профіт. Повертає: готове повідомлення для відправки в тг бота"""
        buy_db_path = str(
            BASE_DIR
            / "data"
            / "DataBases"
            / "GamesHistory"
            / f"games_history_{self.login}.db"
        )
        sell_db_path = str(BASE_DIR / "data" / "DataBases" / "market_history.db")
        if interval == 0:
            db_interval = 0
        else:
            db_interval = time.time() - interval * 24 * 60 * 60
        buy_db_conn = sqlite3.connect(database=buy_db_path)
        buy_cursor = buy_db_conn.cursor()
        buy_cursor.execute(
            f"SELECT Id, Price, CardCount, Date, GameName FROM {self.login} WHERE Date >= ?",
            (db_interval,),
        )
        buy_history = buy_cursor.fetchall()
        if len(buy_history) == 0:
            logger.debug(f"Немає куплених ігр за останні {interval} днів")
            return f"Аккаунт {self.login} не має продажів за цей період."
        buy_db_conn.close()
        logger.debug(f"Успішно дістав всі куплені ігри за останні {interval} днів")

        sell_db_path_conn = sqlite3.connect(sell_db_path)
        sell_cursor = sell_db_path_conn.cursor()
        result = f"Аккаунт: {self.login}\n\n"
        n = 0
        for game in buy_history:
            n += 1
            game_id = game[0]
            price = game[1]
            card_count = game[2]
            buy_date = game[3]
            game_name = game[4]
            sell_cursor.execute(
                f"SELECT Price FROM {self.login} WHERE FatherGame = ?", (game_id,)
            )
            sell_cards_tuple = sell_cursor.fetchall()
            sell_cards_count = len(sell_cards_tuple)
            sell_cards_price = sum([price[0] for price in sell_cards_tuple])
            if sell_cards_count == card_count:
                if sell_cards_price - price > 0:
                    conclusion = "Профітно! ✅"
                else:
                    conclusion = "Непрофітно! ❌"
            else:
                conclusion = "Ще продав не всі картки! ⚙️"
            result += f"{n}) Гра: {game_name}. Ціна: {price}. Принесла: {round(sell_cards_price, 1)}. Заробіток: {round(sell_cards_price-price, 1)}. Продано карток: ({sell_cards_count} з {card_count}). Висновок: {conclusion}\n\n ———————————————————————————————\n\n"
        logger.debug(f"Успішно перевірив всі ігри на {self.login}")
        sell_db_path_conn.close()
        return result
