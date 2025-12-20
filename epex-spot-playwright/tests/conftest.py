import pytest

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """
    Override browser context arguments to set a realistic User-Agent.
    This helps bypass basic bot detection on sites like EPEX Spot.
    """
    return {
        **browser_context_args,
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "viewport": {"width": 1920, "height": 1080}
    }
