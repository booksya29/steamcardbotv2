from modules.steam.account import Account
from modules.utils.config import get_steam_logins
from aiogram.types import Message
import asyncio

account_class = [Account(account) for account in get_steam_logins()]
time_account_list = account_class


async def start_sessions(message: Message) -> list:
    results = await asyncio.gather(*[acc.start_session() for acc in account_class])
    use_list = []
    for in_use, self in results:
        if in_use == False:
            await message.answer(
                text=f"❌ Аккаунт {self.login} зараз виконує інше завдання... "
            )
        else:
            use_list.append(self)
    return use_list


async def stop_session(use_list):
    await asyncio.gather(*[acc.stop_session() for acc in use_list])
