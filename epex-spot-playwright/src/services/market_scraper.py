from playwright.sync_api import sync_playwright
from src.pages.market_results_page import MarketResultsPage
from src.utils.csv_writer import write_to_csv
from src.config.settings import get_logger, OUTPUT_FILE, HEADLESS

logger = get_logger(__name__)

def run_scraper():
    with sync_playwright() as p:
        logger.info("Launching browser...")
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            market_page = MarketResultsPage(page)
            target_url = market_page.build_url()
            logger.info(f"Navigating to: {target_url}")
            
            market_page.navigate(target_url)
            market_page.accept_cookies()
            
            data = market_page.extract_table_data()
            logger.info(f"Extracted {len(data)} rows of data.")

            if write_to_csv(data, OUTPUT_FILE, MarketResultsPage.TARGET_COLUMNS):
                 logger.info(f"Successfully wrote data to {OUTPUT_FILE}")
            else:
                 logger.warning("No data rows extracted or write failed.")

        except Exception as e:
            logger.error(f"An error occurred: {e}")
            page.screenshot(path="error_screenshot.png")
            logger.info("Generated error_screenshot.png")

        finally:
            browser.close()
            logger.info("Browser closed.")

if __name__ == "__main__":
    run_scraper()
