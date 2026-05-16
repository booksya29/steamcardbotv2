from modules.bot.user_defs import account_class
import asyncio
from modules.steam.browser import Browser_core


async def main():
    await Browser_core.start_browser()
    a = await account_class[0].Gems.get_sack_of_gems()
    print(a)
    await Browser_core.stop_browser()


a = asyncio.run(main())
