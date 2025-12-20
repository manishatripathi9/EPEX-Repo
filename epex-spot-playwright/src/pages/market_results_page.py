import logging
from typing import List, Dict
from datetime import datetime, timedelta
from playwright.sync_api import Page
from src.pages.base_page import BasePage
from src.config.settings import get_logger, BASE_URL

logger = get_logger(__name__)

class MarketResultsPage(BasePage):
    TARGET_COLUMNS = ["Low", "High", "Last", "Weight Avg."]

    def __init__(self, page: Page):
        super().__init__(page)

    def get_yesterday_iso(self) -> str:
        """Returns yesterday's date in ISO format (YYYY-MM-DD)."""
        yesterday = datetime.now() - timedelta(days=1)
        return yesterday.strftime("%Y-%m-%d")

    def build_url(self, product: str = "60") -> str:
        """Constructs the target URL with parameters."""
        date = self.get_yesterday_iso()
        return (f"{BASE_URL}?"
                f"market_area=GB&"
                f"auction=&"
                f"trading_date=&"
                f"delivery_date={date}&"
                f"underlying_year=&"
                f"modality=Continuous&"
                f"sub_modality=&"
                f"technology=&"
                f"data_mode=table&"
                f"period=&"
                f"production_period=&"
                f"product={product}")

    def accept_cookies(self):
        """Handles the cookie consent banner if it appears."""
        try:
            logger.info("Checking for cookie consent...")
            accept_button = self.page.get_by_text("Accept all cookies", exact=False).or_(
                self.page.get_by_role("button", name="Accept")
            ).first
            
            if accept_button.is_visible(timeout=5000):
                accept_button.click()
                logger.info("Cookie consent accepted.")
                self.page.wait_for_timeout(1000)
            else:
                logger.info("No cookie banner found or already accepted.")
        except Exception as e:
            logger.warning(f"Cookie handling non-critical error or skipped: {e}")

    def extract_table_data(self) -> List[Dict]:
        """Finds the market data table and extracts rows."""
        logger.info("Waiting for data table...")
        try:
            # Polling loop: The page loads a summary table first, then the data table.
            # We must keep checking until the data table with correct columns appears.
            end_time = datetime.now() + timedelta(seconds=60)
            target_table = None
            header_map = {}

            while datetime.now() < end_time:
                # Re-fetch tables every iteration to get newly loaded ones
                tables = self.page.locator("table").all()
                found_match = False
                
                for table in tables:
                    headers_loc = table.locator("thead th")
                    if headers_loc.count() == 0:
                         headers_loc = table.locator("tr").first.locator("th")
                    
                    header_texts = [h.strip() for h in headers_loc.all_inner_texts()]
                    
                    # Check if this table has our detailed target columns
                    # We need at least 3 matches to be confident
                    found_cols = [c for c in self.TARGET_COLUMNS if any(c.lower() in h.lower() for h in header_texts)]
                    
                    if len(found_cols) >= 3:
                        target_table = table
                        found_match = True
                        for idx, h_text in enumerate(header_texts):
                            for target in self.TARGET_COLUMNS:
                                if target.lower() in h_text.lower():
                                    header_map[target] = idx
                        break
                
                if found_match:
                    logger.info("Target data table found!")
                    break
                
                self.page.wait_for_timeout(1000) # Sleep 1s before retry

            if not target_table:
                logger.error("Timed out waiting for table with required columns.")
                return []
        except Exception as e:
            logger.error(f"Error extracting table data: {e}")
            return []

        logger.info(f"Found target table with columns: {header_map}")

        # 2. Extract Data
        data_rows = []
        rows = target_table.locator("tbody tr").all()
        
        if not rows and target_table.locator("tr").count() > 1:
             all_rows = target_table.locator("tr").all()
             rows = all_rows[1:] 

        for row in rows:
            cell_texts = row.locator("td").all_inner_texts()
            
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
