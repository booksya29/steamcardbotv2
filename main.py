from modules.steam.browser import Browser_core
import asyncio, os
from modules.base_dir import BASE_DIR
from modules.bot.user_defs import account_class
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from user_defs import u_rt
from modules.bot.reply_keyboard import main_keyboard
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from modules.utils.config import tg_token  # type: ignore
from debug_cmd import debug_rt

tg_token: str
bot = Bot(token=tg_token)
dp = Dispatcher()
dp.include_routers(u_rt, debug_rt)


async def start_core():
    bw = Browser_core()
    await bw.start_browser()


@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    builder = main_keyboard()
    msg = await message.answer(
        "Вітаю!\nБот готовий до роботи, успішно запустив ядро браузера та сессії аккаунтів.",
        reply_markup=builder,
    )


async def main():
    path_f = str(BASE_DIR / "data" / "DataBases" / "Games.db")
    if os.path.exists(path_f):
        os.remove(path_f)
    await start_core()
    await dp.start_polling(bot)


try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("Завершив роботу..")
