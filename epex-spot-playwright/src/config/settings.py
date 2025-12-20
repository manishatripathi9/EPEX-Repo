import os
import sys
import logging

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "market_results.csv")

# Constants
BASE_URL = "https://www.epexspot.com/en/market-data"
TIMEOUT = 30000
HEADLESS = False

# Logging Logic
def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )

def get_logger(name):
    return logging.getLogger(name)
