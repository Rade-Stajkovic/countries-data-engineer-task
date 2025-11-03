import logging
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .config import API_URL, API_FIELDS

logger = logging.getLogger(__name__)

def _session_with_retries() -> requests.Session:
    retry_strategy = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)

    s = requests.Session()
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s

def extract_data() -> list[dict]:
    url = f"{API_URL}?fields={API_FIELDS}"
    session = _session_with_retries()
    logger.info("Starting extraction from REST Countries API...")
    try:
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, list):
            raise ValueError("API returned unexpected payload (expected list).")
        logger.info(f"Extracted {len(data)} countries from API.")
        return data
    except requests.Timeout:
        logger.exception("Request timed out while contacting REST Countries API.")
        raise
    except requests.RequestException as e:
        logger.exception(f"HTTP error while contacting REST Countries API: {e}")
        raise
    except ValueError as e:
        logger.exception(f"Payload validation error: {e}")
        raise
    finally:
        session.close()
