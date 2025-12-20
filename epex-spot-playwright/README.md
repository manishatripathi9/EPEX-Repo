EPEX Spot Market Scraper

A web scraper built with Python 3.12 and Playwright (Sync API) to extract daily market result data from the EPEX Spot website in a reliable and maintainable way.

Features

Dynamic Date Handling
Automatically calculates yesterday’s date and injects it into URL query parameters when data is unavailable for the current day.

Targeted Data Extraction
Scrapes only the required columns:

Low

High

Last

Weight Avg.

Maintainable Architecture
Uses the Page Object Model (POM) pattern to clearly separate:

Page interactions

Business logic

Utilities

Resilient Loading Strategy
Implements smart polling to handle:

Summary table loading

Data table rendering delays

Slow or inconsistent network responses

Cross-Browser Validation
Test suite runs automatically on:

Chromium

Firefox

WebKit (Safari)

Bot & CAPTCHA Handling

Realistic user-agent configuration

Headed browser mode

Extended timeout (120s) to allow manual CAPTCHA solving

Installation
1. Clone the repository
git clone <repo-url>
cd epex-spot-playwright

2. Set up a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate

3. Install dependencies
pip install -r requirements.txt

4. Install Playwright browsers
playwright install

Usage
Run the Scraper

Scrape market data and generate the CSV output:

python -m src.services.market_scraper


Output location:

output/market_results.csv


ℹ️ The scraper runs in headed mode by default.
If a CAPTCHA appears, solve it manually within the 120-second timeout window.

Run Tests

The project uses pytest for validation.

Run all tests (cross-browser)

Runs the same test suite on Chromium, Firefox, and WebKit:

pytest

Run a specific test
pytest tests/test_market_results.py::test_table_data_extraction_success

Project Structure
epex-spot-playwright/
├── output/                 # Generated CSV files
├── src/
│   ├── config/             # Global configuration (URLs, timeouts)
│   ├── pages/              # Page Object Models (UI interactions)
│   ├── services/           # Business logic (scraper runner)
│   └── utils/              # Utilities (CSV writer, helpers)
├── tests/                  # Pytest test suite
├── playwright.config.py    # Playwright configuration
├── pytest.ini              # Test runner settings (browsers, modes)
└── requirements.txt        # Python dependencies

Configuration Notes

Browser Configuration
Defined in pytest.ini:

--headed

--browser chromium

--browser firefox

--browser webkit

Product Selection
Default product ID is 60 (minute granularity).
The scraper also supports:

15

30

Example:

build_url(product="30")

Known Issues & Limitations

CAPTCHA Challenges
EPEX Spot aggressively enforces bot protection.
This scraper intentionally pauses execution to allow manual CAPTCHA resolution.

Slow Data Availability
If market data is delayed, the polling logic retries for up to 60 seconds before failing gracefully with a clear error message.