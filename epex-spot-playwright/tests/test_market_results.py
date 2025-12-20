import pytest
from playwright.sync_api import Page
from src.pages.market_results_page import MarketResultsPage

# --- Unit Tests ---

# TC_001 Verify independent date calculation logic.
def test_independent_date_calculation_logic():
    """Verify independent date calculation logic."""
    market_page = MarketResultsPage(None) 
    expected_len = 10 # YYYY-MM-DD
    assert len(market_page.get_yesterday_iso()) == expected_len

# TC_002 Verify url construction and parameters.
def test_url_construction_and_parameters():
    market_page = MarketResultsPage(None)
    url_30 = market_page.build_url(product="30")
    assert "product=30" in url_30
    
    url_60 = market_page.build_url(product="60")
    assert "product=60" in url_60
    
    # Default behavior 
    url_default = market_page.build_url()
    assert "product=60" in url_default

# --- Logic/Parsing Tests (Mocked HTML) ---

# TC_003 Verify table data extraction success.
def test_table_data_extraction_success(page: Page):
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
    page.set_content(fake_html)
    
    market_page = MarketResultsPage(page)
    data = market_page.extract_table_data()
    
    assert len(data) == 2
    assert data[0]["Low"] == "10.5"

# TC_004 Verify handling of missing columns.
def test_handling_of_missing_columns(page: Page):
    fake_html_bad = """
    <html><body><table><thead><tr><th>Hour</th><th>NoTargetColumn</th></tr></thead><tbody><tr><td>00-01</td><td>10.5</td></tr></tbody></table></body></html>
    """
    page.set_content(fake_html_bad)
    
    market_page = MarketResultsPage(page)
    data = market_page.extract_table_data()
    
    assert data == []

# --- Integration Tests (Live) ---

# TC_005 Verify live market page smoke test.
def test_live_market_page_smoke_test(page: Page):
    market_page = MarketResultsPage(page)
    target_url = market_page.build_url()
    
    # Navigation
    market_page.navigate(target_url)
    assert "epexspot.com" in page.url
    
    # Check for table existence
    market_page.accept_cookies()
    
    try:
        # Increased timeout to 120s to allow manual CAPTCHA solving in headed mode
        page.wait_for_selector("table", timeout=120000)
    except Exception:
        pytest.fail("Live page loaded but table selector failed - site structure might have changed.")
