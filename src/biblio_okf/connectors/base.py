"""Security guards, HTTP retry client, and base interface for bibliographic connectors."""

from __future__ import annotations

import re
import time
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

import httpx

from biblio_okf.models import Researcher, Work

USER_AGENT = "BiblioOKF/0.1 (+https://github.com/andres-chirinos/ciencia)"

_ALLOWED_SCHEMES = {"http", "https"}
_UNSAFE_XML_PATTERN = re.compile(r"<!\s*(DOCTYPE|ENTITY)\b", re.IGNORECASE)
_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def validate_http_url(url: str) -> str:
    """Validate that a URL uses http/https with a non-empty host (OE6 guard)."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Invalid URL: must be a non-empty string")
    cleaned = url.strip()
    if any(ch in cleaned for ch in ("\r", "\n", "\x00")):
        raise ValueError("Invalid URL: control characters are disallowed")
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() not in _ALLOWED_SCHEMES:
        raise ValueError(f"Unsupported URL scheme '{parsed.scheme}': only http/https allowed")
    if not parsed.netloc:
        raise ValueError(f"Invalid URL '{cleaned}': missing network location")
    return cleaned


def parse_xml_safe(xml_text: str | bytes) -> ET.Element:
    """Parse XML after rejecting DOCTYPE and ENTITY declarations (XXE guard)."""
    if isinstance(xml_text, bytes):
        text = xml_text.decode("utf-8", errors="replace")
    elif isinstance(xml_text, str):
        text = xml_text
    else:
        raise TypeError("XML payload must be str or bytes")

    if _UNSAFE_XML_PATTERN.search(text):
        raise ValueError("Unsafe XML: DOCTYPE and ENTITY declarations are disallowed")
    return ET.fromstring(text)


def normalize_doi(doi: str | None) -> str | None:
    """Normalize a DOI string to lowercase bare form without resolver prefix."""
    if not doi:
        return None
    cleaned = doi.strip()
    for prefix in (
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
        "doi:",
    ):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :]
            break
    cleaned = cleaned.strip().lower()
    return cleaned or None


def normalize_arxiv_id(arxiv_id: str | None) -> str | None:
    """Normalize an arXiv identifier by stripping prefix and version suffix."""
    if not arxiv_id:
        return None
    cleaned = arxiv_id.strip()
    for prefix in (
        "https://arxiv.org/abs/",
        "http://arxiv.org/abs/",
        "https://arxiv.org/pdf/",
        "http://arxiv.org/pdf/",
        "arxiv:",
    ):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :]
            break
    cleaned = re.sub(r"\.pdf$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"v\d+$", "", cleaned)
    cleaned = cleaned.strip().lower()
    return cleaned or None


def strip_html_tags(text: str | None) -> str | None:
    """Remove JATS/HTML markup tags and collapse whitespace."""
    if not text:
        return None
    cleaned = re.sub(r"<[^>]+>", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or None


def normalize_license(raw_license: str | None) -> str:
    """Normalize a Creative Commons / SPDX license URL or code into a concise SPDX-like slug."""
    if not raw_license:
        return ""
    cleaned = raw_license.strip().lower()
    if not cleaned:
        return ""
    if "creativecommons.org/publicdomain/zero" in cleaned or cleaned in {"cc0", "cc0-1.0"}:
        return "cc0-1.0"
    cc_match = re.search(
        r"creativecommons\.org/licenses/([a-z-]+)(?:/(\d+\.\d+))?",
        cleaned,
    )
    if cc_match:
        variant = cc_match.group(1).strip("-")
        version = cc_match.group(2)
        return f"cc-{variant}-{version}" if version else f"cc-{variant}"
    if cleaned.startswith("cc-"):
        return cleaned
    if cleaned.startswith(("http://", "https://")):
        return ""
    return cleaned


def _is_daily_quota_429(response: httpx.Response) -> bool:
    """Detect long-window daily-budget HTTP 429 responses that should not be retried immediately."""
    if response.status_code != 429:
        return False
    retry_after = (response.headers.get("Retry-After") or "").strip()
    if retry_after.isdigit() and int(retry_after) > 60:
        return True
    rem_usd = (response.headers.get("X-RateLimit-Remaining-USD") or "").strip()
    if rem_usd in {"0", "0.0", "0.00"}:
        return True
    try:
        body_lower = response.text.lower()
    except (UnicodeDecodeError, RuntimeError):
        return False
    return "daily budget" in body_lower or "insufficient budget" in body_lower


class BibliographicConnector(ABC):
    """Abstract base class for bibliographic API connectors."""

    name: str = "base"
    base_url: str = ""

    def __init__(
        self,
        *,
        client: httpx.Client | None = None,
        timeout: float = 10.0,
        max_retries: int = 2,
        backoff_factor: float = 0.4,
        sleep_fn: Callable[[float], None] | None = None,
    ) -> None:
        self._owns_client = client is None
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self._sleep = sleep_fn or time.sleep
        self.client = client or httpx.Client(
            timeout=timeout,
            headers={"User-Agent": USER_AGENT},
            follow_redirects=True,
        )

    def close(self) -> None:
        """Close the underlying HTTP client only if owned by this connector."""
        if self._owns_client:
            self.client.close()

    def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        json_body: Any | None = None,
    ) -> httpx.Response:
        """Execute a validated HTTP request with exponential backoff on transient 429/5xx."""
        safe_url = validate_http_url(url)
        merged_headers = {"User-Agent": USER_AGENT}
        if headers:
            merged_headers.update(headers)

        last_response: httpx.Response | None = None
        for attempt in range(self.max_retries + 1):
            req_kwargs: dict[str, Any] = {
                "params": params,
                "headers": merged_headers,
            }
            if json_body is not None:
                req_kwargs["json"] = json_body
            response = self.client.request(method, safe_url, **req_kwargs)
            last_response = response
            if response.status_code not in _RETRYABLE_STATUS_CODES:
                return response
            if _is_daily_quota_429(response):
                return response
            if attempt < self.max_retries:
                retry_after = response.headers.get("Retry-After")
                delay = self.backoff_factor * (2**attempt)
                if retry_after and retry_after.isdigit():
                    delay = min(float(retry_after), 2.0)
                self._sleep(delay)

        assert last_response is not None
        return last_response

    def _get_json(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """Perform GET request, raise for HTTP errors, and decode JSON."""
        response = self._request("GET", url, params=params, headers=headers)
        response.raise_for_status()
        return response.json()

    @abstractmethod
    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        country: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        open_access: bool = False,
    ) -> list[Work] | list[Researcher]:
        """Search the underlying bibliographic source."""

    def get_work(self, identifier: str) -> Work | None:
        """Retrieve a single work by DOI or source-specific identifier."""
        return None
