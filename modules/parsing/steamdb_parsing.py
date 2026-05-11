from patchright.async_api import async_playwright, expect
from modules.base_dir import BASE_DIR
from modules.utils.logger import logger
from modules.utils.data_manager import uncheck_ids_write
from bs4 import BeautifulSoup


async def steamdb_parsing():
    url = r'https://steamdb.info/sales/?category=29&cc=ua&max_price=30&min_discount=0&min_rating=0&min_reviews=0'
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto(url=url)
        await page.locator('select[aria-controls="DataTables_Table_0"]').select_option('-1')
        html = await page.content()
        soup = BeautifulSoup(html, 'lxml')
        apps = soup.find_all('tr', class_='app')
        import_dict = {}
        for app in apps:
            game_id = app.get('data-appid')
            game_price = app.find_all('td', class_="dt-type-numeric")[2].text.replace('₴', '')
            game_name = app.find('a', class_="b").text #type:ignore
            import_dict[str(game_id)] = {'login':game_name, 'price':game_price}
        uncheck_ids_write(import_dict)
        logger.debug('Успішно отримав всі ігри зі SteamDB')