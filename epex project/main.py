import asyncio
import csv
import logging
import sys
from playwright.async_api import async_playwright
from pages.market_data_page import MarketDataPage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

OUTPUT_FILE = "market_data.csv"

async def main():
    async with async_playwright() as p:
        # Launch Browser
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        try:
            # Initialize Page Object
            market_page = MarketDataPage(page)
            
            # Scrape Flow
            target_url = market_page.build_url()
            logger.info(f"Navigating to: {target_url}")
            
            await market_page.navigate(target_url)
            await market_page.accept_cookies()
            
            data = await market_page.extract_table_data()
            logger.info(f"Extracted {len(data)} rows of data.")

            # Write to CSV
            if data:
                fieldnames = MarketDataPage.TARGET_COLUMNS
                with open(OUTPUT_FILE, mode='w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    for r in data:
                        safe_row = {k: r.get(k, "") for k in fieldnames}
                        writer.writerow(safe_row)
                logger.info(f"Successfully wrote data to {OUTPUT_FILE}")
            else:
                logger.warning("No data rows extracted.")

        except Exception as e:
            logger.error(f"An error occurred: {e}")
            await page.screenshot(path="error_screenshot.png")
            logger.info("Saved error_screenshot.png")

        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
