from playwright.async_api import Page, Locator

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    async def navigate(self, url: str):
        await self.page.goto(url)

    async def wait_for_timeout(self, timeout: int):
        await self.page.wait_for_timeout(timeout)
