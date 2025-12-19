import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from playwright.async_api import Page
from pages.base_page import BasePage

logger = logging.getLogger(__name__)

class MarketDataPage(BasePage):
    BASE_URL = "https://www.epexspot.com/en/market-data"
    TARGET_COLUMNS = ["Low", "High", "Last", "Weight Avg."]

    def __init__(self, page: Page):
        super().__init__(page)

    def get_yesterday_iso(self) -> str:
        """Returns yesterday's date in ISO format (YYYY-MM-DD)."""
        yesterday = datetime.now() - timedelta(days=1)
        return yesterday.strftime("%Y-%m-%d")

    def build_url(self) -> str:
        """Constructs the target URL with parameters."""
        date = self.get_yesterday_iso()
        return (f"{self.BASE_URL}?"
                f"market_area=&"
                f"trading_date=&"
                f"delivery_date={date}&"
                f"underlying_year=&"
                f"modality=Auction&"
                f"sub_modality=DayAhead&"
                f"product=60&"
                f"data_mode=table&"
                f"period=")

    async def accept_cookies(self):
        """Handles the cookie consent banner if it appears."""
        try:
            logger.info("Checking for cookie consent...")
            accept_button = self.page.get_by_text("Accept all cookies", exact=False).or_(
                self.page.get_by_role("button", name="Accept")
            ).first
            
            if await accept_button.is_visible(timeout=5000):
                await accept_button.click()
                logger.info("Cookie consent accepted.")
                await self.wait_for_timeout(1000)
            else:
                logger.info("No cookie banner found or already accepted.")
        except Exception as e:
            logger.warning(f"Cookie handling non-critical error or skipped: {e}")

    async def extract_table_data(self) -> List[Dict]:
        """Finds the market data table and extracts rows."""
        logger.info("Waiting for data table...")
        await self.page.wait_for_selector("table", timeout=30000)
        
        tables = await self.page.locator("table").all()
        target_table = None
        header_map = {} 

        # 1. Find the right table
        for table in tables:
            headers_loc = table.locator("thead th")
            if await headers_loc.count() == 0:
                 headers_loc = table.locator("tr").first.locator("th")
            
            header_texts = [h.strip() for h in await headers_loc.all_inner_texts()]
            
            found_cols = [c for c in self.TARGET_COLUMNS if any(c.lower() in h.lower() for h in header_texts)]
            
            if len(found_cols) >= 3:
                target_table = table
                for idx, h_text in enumerate(header_texts):
                    for target in self.TARGET_COLUMNS:
                        if target.lower() in h_text.lower():
                            header_map[target] = idx
                break
        
        if not target_table:
            logger.error("Could not locate a table with the required columns.")
            return []

        logger.info(f"Found target table with columns: {header_map}")

        # 2. Extract Data
        data_rows = []
        rows = await target_table.locator("tbody tr").all()
        
        if not rows and await target_table.locator("tr").count() > 1:
             all_rows = await target_table.locator("tr").all()
             rows = all_rows[1:] 

        for row in rows:
            cell_texts = await row.locator("td").all_inner_texts()
            
            if len(cell_texts) < max(header_map.values(), default=0):
                continue

            row_data = {}
            for col_name, idx in header_map.items():
                if idx < len(cell_texts):
                    row_data[col_name] = cell_texts[idx].strip()
                else:
                    row_data[col_name] = "N/A"
            
            if row_data:
                data_rows.append(row_data)

        return data_rows
