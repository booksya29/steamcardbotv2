from modules.base_dir import BASE_DIR
from modules.utils.logger import logger
from patchright.async_api import async_playwright, Playwright


class Browser_core:
    
    browser = None 

    def __init__(self):
        pass

    @classmethod
    async def start_browser(cls):
        if cls.browser == None:
            cls.browser = await async_playwright().start()
            logger.debug('Успішно запустив ядро браузеру..')
        else:
            logger.debug('Браузер вже запущений, пропускаю..')
            pass
    @classmethod
    async def stop_browser(cls):
        if cls.browser != None:
            await cls.browser.stop()
            logger.debug('Успішно закрив ядро браузеру..')
        else:
            logger.warning('Браузер не був запущений..')
            return