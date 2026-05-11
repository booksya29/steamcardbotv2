from patchright.async_api import async_playwright


class Asf:
    async def get_farm_info(self) -> dict:
        url = "http://localhost:1242/bots"
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=False)
            context = await browser.new_context()
            page = await context.new_page()
            await page.goto(url)
            await page.locator('button[class="button button--confirm"]').click()
            card_left = (
                await page.locator('p[class="info-card__value"]').nth(2).text_content()
            ).strip()
            time_left = (
                await page.locator('p[class="info-card__value"]').nth(1).inner_text()
            ).strip()

            if card_left == "-":
                card_left = 0
            return {"card_left": card_left, "time_left": time_left}
