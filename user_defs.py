from aiogram import Router, types, F
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from modules.bot.reply_keyboard import acccount_keyboard, main_keyboard, stats_keyboard
from modules.bot import reply_keyboard
from modules.bot.user_defs import start_sessions, stop_session
import random, asyncio, time
from modules.utils.logger import logger
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from modules.parsing.asf_stats import Asf


class UserStates(StatesGroup):
    days_interval_price_profit = State()


u_rt = Router()


@u_rt.message(F.text == "Аккаунт")
async def account_cmd(message: types.Message):
    builder = acccount_keyboard()
    msg = await message.answer("Ви в меню аккаунта:", reply_markup=builder)


@u_rt.message(F.text == "Повернутися на домашню сторінку")
async def return_cmd(message: types.Message):
    builder = main_keyboard()
    await message.answer("Головна сторінка:", reply_markup=builder)


@u_rt.message(F.text == "Почати парсинг SteamDB")
async def start_parsing_steamDB(message: types.Message):
    from modules.bot.user_defs import time_account_list

    acc = random.choice(time_account_list)
    await acc.start_session()
    msg = await message.answer("Почав парсинг SteamDB..")
    await acc.parsing.steamdb_parsing()
    await msg.edit_text("Отримав айді ігор. Починаю парсинг карток..")
    await acc.parsing.card_parsing()
    await msg.edit_text(
        "Успішно отримав айді вигідних ігор. Оновлюю списки ігор на акаунтах.."
    )
    await acc.stop_session()
    account_class = await start_sessions(message)
    await asyncio.gather(*[account.get_actual_games() for account in account_class])

    await msg.edit_text("Списки оновлено. Починаю додавання їх в корзину..")
    from modules.utils.data_manager import true_game_read

    games_id = true_game_read()
    for acc in account_class:
        try:
            from aiogram.exceptions import TelegramBadRequest
            await msg.edit_text(f"Додаю ігри для {acc.login}")
        except TelegramBadRequest:
            pass
        for game in games_id:
            await acc.account_manager.add_game_to_card(game)
    await msg.delete()
    get_cards_item_list = [
        account.parsing.get_card_items() for account in account_class
    ]
    await asyncio.gather(*get_cards_item_list)
    await stop_session(account_class)
    await message.answer("Завершив парсинг!")
    logger.debug("Закінчив парсинг SteamDB")


@u_rt.message(F.text == "Підтвердити оплату корзин")
async def card_accept(message: types.Message):
    msg = await message.answer("Починаю оплату корзин..")
    account_class = await start_sessions(message)
    await asyncio.gather(*[acc.parsing.get_card_items() for acc in account_class])
    await asyncio.gather(
        *[acc.account_manager.accept_card_buy() for acc in account_class]
    )
    add_games_to_bd_list = [acc.parsing.add_games_to_bd() for acc in account_class]
    await asyncio.gather(*add_games_to_bd_list)
    await msg.delete()
    await stop_session(account_class)
    await message.answer("Успішно купив всі ігри!")


@u_rt.message(F.text == "Продати всі картки")
async def sell_all_cards(message: types.Message):
    msg = await message.answer("Почав продаж карток")

    account_class = await start_sessions(message)
    sell_cards = [account.account_manager.sell_all_cards() for account in account_class]
    await asyncio.gather(*sell_cards)
    await msg.delete()
    await stop_session(account_class)
    await message.answer("Успішно закінчив продаж всіх карток")


@u_rt.message(F.text == "Перевірити переціненні картки")
async def check_red(message: types.Message):
    msg = await message.answer("Почав перевірку червоних карток")
    account_class = await start_sessions(message)
    check_cards = [
        account.account_manager.check_red_cards_on_market() for account in account_class
    ]
    await asyncio.gather(*check_cards)
    await msg.delete()
    await stop_session(account_class)
    await message.answer("Успішно перевірив та зняв з продажу всі червоні картки")


@u_rt.message(F.text == "Система")
async def sys_start(message: types.Message):
    builder = reply_keyboard.sys_keyboard()
    await message.answer("Системне меню:", reply_markup=builder)


@u_rt.message(F.text == "ASF")
async def asf_start(message: types.Message):
    builder = reply_keyboard.asf_keyboard()
    await message.answer("Меню ASF:", reply_markup=builder)


@u_rt.message(F.text == "Запустити ASF")
async def ASF_cmd(message: types.Message):
    msg = await message.answer("Почав запуск ASF")
    from modules.bot.ASF import asf_start

    await asf_start()
    await msg.delete()
    await message.answer("Успішно запустив ASF")


@u_rt.message(F.text == "Дізнатись баланс аккаунтів")
async def account_balance(message: types.Message):
    msg = await message.answer("Починаю перевірку аккаунтів..")
    account_class = await start_sessions(message)
    balance_dict = [account.get_account_balance() for account in account_class]
    balance_list: list = await asyncio.gather(*balance_dict)
    result_message = ""
    for balance in balance_list:
        result_message += (
            f"Аккаунт: {balance.get('login')} --- Баланс: {balance.get('balance')}₴\n\n"
        )
    await stop_session(account_class)
    await msg.edit_text(result_message)


@u_rt.message(F.text == "Вимкнути ПК")
async def shutdown(message: types.Message):
    import subprocess

    subprocess.run(["shutdown", "/s", "/t", "0"])


@u_rt.message(F.text == "Статистика")
async def stats_menu(message: types.Message):
    await message.answer("Статистика:", reply_markup=stats_keyboard())


@u_rt.message(F.text == "Статистика ASF")
async def asf_stats(message: types.Message):
    msg = await message.answer("Отримую статистику ASF...")
    cards_count = await Asf().get_farm_info()
    await msg.delete()
    await message.answer(
        f"Залишилось карток: {cards_count.get('card_left')}\nОрієнтовний час завершення: {cards_count.get('time_left')}"
    )


@u_rt.message(F.text == "Отримати список ігор в корзині")
async def get_cart_items_cmd(message: types.Message):
    msg = await message.answer("Починаю огляд корзин..")
    account_class = await start_sessions(message)
    data: list = [account.parsing.games_into_card for account in account_class]
    print(data)
    for account in data:
        if account == None:
            continue
        account: dict
        login = list(account.keys())
        if len(login) == 0:
            continue
        result = f"Корзина аккаунта {login[0]}:\n\n"
        game_list = account.get(login[0], [])
        for game in game_list:
            game: dict
            game_name = game.get("name")
            price = f"{game.get('price')}₴"
            str_result = f"{game_name} --- {price}\n\n"
            result += str_result
        date = time.localtime(account.get("last_check"))
        result += (
            f"\nОстанній огляд корзини: {date.tm_hour}:{date.tm_min}:{date.tm_sec}"
        )
        await message.answer(result)
    await msg.delete()
    await stop_session(account_class)
    await message.answer("Закінчив огляд корзин!")


@u_rt.message(F.text == "Прибуток")
async def profit_cmd(message: types.Message, state: FSMContext):
    msg = await message.answer("Вітаю! Починаю парсинг маркету..")
    logger.debug("Паршу історію маркета..")
    account_class = await start_sessions(message)
    profit_defs = [acc.parsing.get_market_history() for acc in account_class]
    await asyncio.gather(*profit_defs)
    logger.debug("Закінчив парсинг маркета.")
    await msg.delete()
    await stop_session(account_class)
    await message.answer(
        "Чудово! Отримав історію магазину!\nВведіть за яку кількість днів ви хочете переглянути профітність... Для перегляду всіх напишіть: 0"
    )
    await state.set_state(UserStates.days_interval_price_profit)


@u_rt.message(UserStates.days_interval_price_profit)
async def days_check(message: types.Message, state: FSMContext):
    try:
        interval = float(message.text)
    except:
        await message.answer("Перевірте формат вводу.. Має бути ЧИСЛО без коми.")
        return False
    account_class = await start_sessions(message)
    check_profit_defs = [
        acc.account_manager.get_profit(interval) for acc in account_class
    ]
    results = await asyncio.gather(*check_profit_defs)
    for msg in results:
        if len(msg) >= 4096:
            for i in range(0, len(msg), 4000):
                await message.answer(text=msg[i : i + 4000])
        else:
            await message.answer(text=msg)
    await stop_session(account_class)
    await state.clear()
