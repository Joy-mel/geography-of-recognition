"""
Data Acquisition Module for 'The Geography of Recognition'

Handles paginated fetching of raw data from the official Nobel Prize REST API (v2.1),
retry handling for transient errors, completeness validation, local JSON caching,
and provenance metadata logging.
"""

from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import time
from typing import Any, Dict, List, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

BASE_URL = "https://api.nobelprize.org/2.1"
DEFAULT_RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
METADATA_FILENAME = "acquisition_metadata.json"
USER_AGENT = "GeographyOfRecognitionResearch/1.0"


def _build_session(
    max_retries: int = 3,
    backoff_factor: float = 1.0
) -> requests.Session:
    """Create a requests Session configured with retry logic for transient errors."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    retry_strategy = Retry(
        total=max_retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_nobel_endpoint(
    endpoint: str,
    params: Optional[Dict[str, Any]] = None,
    timeout: int = 30,
    session: Optional[requests.Session] = None
) -> Dict[str, Any]:
    """
    Fetch a single raw JSON response from a specified Nobel Prize API v2.1 endpoint.

    Args:
        endpoint: Endpoint path string (e.g., 'laureates' or 'nobelPrizes').
        params: Query parameters dictionary (e.g., {'offset': 0, 'limit': 200}).
        timeout: Request timeout in seconds.
        session: Optional reusable requests.Session with retry configuration.

    Returns:
        Parsed JSON response dictionary.

    Raises:
        requests.HTTPError: If the server returns a non-200 status code.
    """
    url = f"{BASE_URL}/{endpoint}"
    active_session = session or _build_session()

    logger.info("Querying API endpoint: %s with params: %s", url, params)
    response = active_session.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()


def _fetch_paginated_endpoint(
    endpoint: str,
    data_key: str,
    page_size: int = 200,
    delay_seconds: float = 0.2
) -> Dict[str, Any]:
    """
    Fetch all pages from a paginated Nobel Prize API endpoint and verify completeness.

    Args:
        endpoint: API endpoint path ('laureates' or 'nobelPrizes').
        data_key: Top-level JSON key holding the list of records.
        page_size: Number of records requested per page.
        delay_seconds: Polite pause between consecutive page requests.

    Returns:
        Combined raw-format dictionary with all records and summary metadata.

    Raises:
        ValueError: If the total fetched records do not match API meta.count.
    """
    session = _build_session()
    all_records: List[Dict[str, Any]] = []
    offset = 0
    reported_count: Optional[int] = None

    while True:
        params = {"offset": offset, "limit": page_size}
        page = fetch_nobel_endpoint(endpoint, params=params, session=session)

        meta = page.get("meta", {})
        if reported_count is None:
            reported_count = meta.get("count")

        batch = page.get(data_key, [])
        if not batch:
            break

        all_records.extend(batch)
        logger.info(
            "Fetched %d / %s records from '%s'",
            len(all_records),
            reported_count,
            endpoint
        )

        if reported_count is not None and len(all_records) >= reported_count:
            break

        offset += len(batch)
        if delay_seconds > 0:
            time.sleep(delay_seconds)

    # Completeness check before returning
    if reported_count is None:
        raise ValueError(
            f"API response for '{endpoint}' did not include meta.count; "
            "cannot verify completeness."
        )
    if len(all_records) != reported_count:
        raise ValueError(
            f"Completeness check failed for '{endpoint}': "
            f"expected {reported_count} records, got {len(all_records)}."
        )

    return {
        data_key: all_records,
        "meta": {
            "offset": 0,
            "limit": len(all_records),
            "count": reported_count,
        },
    }


def fetch_all_laureates(page_size: int = 200) -> Dict[str, Any]:
    """Fetch complete, paginated list of laureates from the API."""
    return _fetch_paginated_endpoint(
        endpoint="laureates",
        data_key="laureates",
        page_size=page_size
    )


def fetch_all_prizes(page_size: int = 200) -> Dict[str, Any]:
    """Fetch complete, paginated list of Nobel Prizes from the API."""
    return _fetch_paginated_endpoint(
        endpoint="nobelPrizes",
        data_key="nobelPrizes",
        page_size=page_size
    )


def save_raw_json(data: Dict[str, Any], filepath: Path) -> None:
    """Save raw API response dictionary to local JSON file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info("Successfully saved raw payload to %s", filepath)


def update_acquisition_metadata(
    dataset_name: str,
    endpoint: str,
    data_key: str,
    payload: Dict[str, Any],
    raw_dir: Path = DEFAULT_RAW_DIR
) -> None:
    """Record provenance metadata for a freshly fetched dataset."""
    metadata_path = raw_dir / METADATA_FILENAME
    metadata: Dict[str, Any] = {}

    if metadata_path.exists():
        with open(metadata_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

    metadata[dataset_name] = {
        "acquired_at_utc": datetime.now(timezone.utc).isoformat(),
        "api_base_url": BASE_URL,
        "endpoint": endpoint,
        "reported_meta_count": payload.get("meta", {}).get("count"),
        "actual_records_saved": len(payload.get(data_key, [])),
    }

    save_raw_json(metadata, metadata_path)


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
    dataset_config = {
        "laureates": {
            "filename": "laureates_raw.json",
            "endpoint": "laureates",
            "data_key": "laureates",
            "fetcher": fetch_all_laureates,
        },
        "prizes": {
            "filename": "prizes_raw.json",
            "endpoint": "nobelPrizes",
            "data_key": "nobelPrizes",
            "fetcher": fetch_all_prizes,
        },
    }

    if dataset_name not in dataset_config:
        raise ValueError(
            f"Unknown dataset_name: {dataset_name}. Must be 'laureates' or 'prizes'."
        )

    config = dataset_config[dataset_name]
    file_path = raw_dir / config["filename"]

    if file_path.exists() and not force_refresh:
        logger.info("Loading cached dataset from %s", file_path)
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    logger.info(
        "Cache miss or force_refresh=True for '%s'. Initiating API call...",
        dataset_name
    )
    data = config["fetcher"]()
    save_raw_json(data, file_path)
    update_acquisition_metadata(
        dataset_name=dataset_name,
        endpoint=config["endpoint"],
        data_key=config["data_key"],
        payload=data,
        raw_dir=raw_dir,
    )
    return data


if __name__ == "__main__":
    logger.info("Starting raw Nobel Prize data acquisition...")
    laureates_payload = get_or_fetch_dataset("laureates")
    prizes_payload = get_or_fetch_dataset("prizes")
    logger.info("Data acquisition phase complete!")