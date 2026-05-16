from aiogram import Router, types
from aiogram.filters import Command

debug_rt = Router()
from modules.bot.user_defs import account_class
import asyncio


@debug_rt.message(Command("pause"))
async def pause_bots(message: types.Message):
    for acc in account_class:
        await acc.pause_steam()
