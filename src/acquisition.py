"""
Data Acquisition Module for 'The Geography of Recognition'

Handles fetching raw data from the official Nobel Prize REST API (v2.1)
and caching payloads locally in JSON format.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
import requests

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

BASE_URL = "https://api.nobelprize.org/2.1"
DEFAULT_RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def fetch_nobel_endpoint(
    endpoint: str,
    params: Optional[Dict[str, Any]] = None,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Fetch raw JSON response from a specified Nobel Prize API v2.1 endpoint.

    Args:
        endpoint: Endpoint path string (e.g., 'laureates' or 'nobelPrizes').
        params: Query parameters dictionary (e.g., {'offset': 0, 'limit': 1000}).
        timeout: Request timeout in seconds.

    Returns:
        Parsed JSON response dictionary.

    Raises:
        requests.HTTPError: If the server returns a non-200 status code.
    """
    url = f"{BASE_URL}/{endpoint}"
    headers = {"User-Agent": "GeographyOfRecognitionResearch/1.0"}
    
    logger.info(f"Querying API endpoint: {url} with params: {params}")
    response = requests.get(url, headers=headers, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()


def fetch_all_laureates(limit: int = 1000) -> Dict[str, Any]:
    """Fetch complete list of laureates from the API."""
    params = {"offset": 0, "limit": limit}
    return fetch_nobel_endpoint("laureates", params=params)


def fetch_all_prizes(limit: int = 1000) -> Dict[str, Any]:
    """Fetch complete list of Nobel Prizes from the API."""
    params = {"offset": 0, "limit": limit}
    return fetch_nobel_endpoint("nobelPrizes", params=params)


def save_raw_json(data: Dict[str, Any], filepath: Path) -> None:
    """Save raw API response dictionary to local JSON file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info(f"Successfully saved raw payload to {filepath}")


def get_or_fetch_dataset(
    dataset_name: str,
    raw_dir: Path = DEFAULT_RAW_DIR,
    force_refresh: bool = False
) -> Dict[str, Any]:
    """
    Idempotently retrieve dataset from cache or download from API.

    Args:
        dataset_name: Either 'laureates' or 'prizes'.
        raw_dir: Target directory for storing raw JSON cache.
        force_refresh: If True, redownload even if local cache exists.

    Returns:
        JSON response payload.
    """
    filename_map = {
        "laureates": "laureates_raw.json",
        "prizes": "prizes_raw.json"
    }
    
    if dataset_name not in filename_map:
        raise ValueError(f"Unknown dataset_name: {dataset_name}. Must be 'laureates' or 'prizes'.")

    file_path = raw_dir / filename_map[dataset_name]

    if file_path.exists() and not force_refresh:
        logger.info(f"Loading cached dataset from {file_path}")
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    logger.info(f"Cache miss or force_refresh=True for '{dataset_name}'. Initiating API call...")
    if dataset_name == "laureates":
        data = fetch_all_laureates()
    else:
        data = fetch_all_prizes()

    save_raw_json(data, file_path)
    return data


if __name__ == "__main__":
    # Execute default acquisition when run directly
    logger.info("Starting raw Nobel Prize data acquisition...")
    laureates_payload = get_or_fetch_dataset("laureates")
    prizes_payload = get_or_fetch_dataset("prizes")
    logger.info("Data acquisition phase complete!")