import pytest
from playwright.async_api import Page
from datetime import datetime, timedelta
from pages.market_data_page import MarketDataPage

# --- Unit Tests ---

def test_get_yesterday_iso():
    """Verify independent date calculation logic."""
    yesterday = datetime.now() - timedelta(days=1)
    expected = yesterday.strftime("%Y-%m-%d")
    
    assert len(expected) == 10
    assert expected[4] == '-'
    assert expected[7] == '-'

def test_build_url_structure():
    """Verify the URL is constructed with all required parameters."""
    # We can mock the page as None since build_url doesn't use it
    market_page = MarketDataPage(None) 
    url = market_page.build_url()
    
    assert "https://www.epexspot.com/en/market-data" in url
    assert "modality=Auction" in url
    assert "sub_modality=DayAhead" in url
    assert "delivery_date=" in url
    assert "product=60" in url

# --- Logic/Parsing Tests (Mocked HTML) ---

async def test_extract_table_data_success(page: Page):
    """Verify data extraction logic using injected HTML (independent of live site)."""
    # 1. Inject Fake HTML
    fake_html = """
    <html>
        <body>
            <table>
                <thead>
                    <tr>
                        <th>Hour</th>
                        <th>Low</th>
                        <th>High</th>
                        <th>Last</th>
                        <th>Weight Avg.</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>00-01</td>
                        <td>10.5</td>
                        <td>20.0</td>
                        <td>15.5</td>
                        <td>12.5</td>
                    </tr>
                    <tr>
                        <td>01-02</td>
                        <td>5.0</td>
                        <td>15.0</td>
                        <td>10.0</td>
                        <td>8.5</td>
                    </tr>
                </tbody>
            </table>
        </body>
    </html>
    """
    await page.set_content(fake_html)
    
    # 2. Run Extraction
    market_page = MarketDataPage(page)
    data = await market_page.extract_table_data()
    
    # 3. Assertions
    assert len(data) == 2
    assert data[0]["Low"] == "10.5"
    assert data[0]["High"] == "20.0"
    assert data[0]["Weight Avg."] == "12.5"
    assert data[1]["Last"] == "10.0"

async def test_extract_table_data_missing_columns(page: Page):
    """Verify that if columns are missing, we handle it gracefully (return empty list or log error)."""
    fake_html_bad = """
    <html>
        <body>
            <table>
                <thead>
                    <tr>
                        <th>Hour</th>
                        <th>NoTargetColumn</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>00-01</td><td>10.5</td></tr>
                </tbody>
            </table>
        </body>
    </html>
    """
    await page.set_content(fake_html_bad)
    
    market_page = MarketDataPage(page)
    # The logs would show an error, but the function should safely return empty list
    data = await market_page.extract_table_data()
    
    assert data == []

# --- Integration Tests (Live) ---

async def test_market_page_live_smoke(page: Page):
    """
    Smoke test: Navigate to real site and check structure.
    """
    market_page = MarketDataPage(page)
    target_url = market_page.build_url()
    
    # Navigation
    await market_page.navigate(target_url)
    assert "epexspot.com" in page.url
    
    # Check for table existence
    await market_page.accept_cookies()
    
    try:
        # We allow a longer timeout for the real network request
        await page.wait_for_selector("table", timeout=15000)
    except Exception:
        pytest.fail("Live page loaded but table selector failed - site structure might have changed.")
