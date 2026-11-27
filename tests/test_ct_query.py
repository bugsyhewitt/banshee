"""Tests for ct_query module."""

from __future__ import annotations

from datetime import date, timedelta
from unittest.mock import MagicMock, patch

import pytest

from banshee.ct_query import CTEntry, extract_subdomains, query_crtsh


def _future_date() -> str:
    return (date.today() + timedelta(days=365)).isoformat() + "T00:00:00"


def _past_date() -> str:
    return (date.today() - timedelta(days=1)).isoformat() + "T00:00:00"


def _make_raw_entry(name: str, expired: bool = False) -> dict:
    return {
        "name_value": name,
        "issuer_name": "Test CA",
        "not_before": "2024-01-01T00:00:00",
        "not_after": _past_date() if expired else _future_date(),
    }


@patch("banshee.ct_query.requests.get")
def test_query_returns_ct_entries(mock_get):
    mock_get.return_value.json.return_value = [_make_raw_entry("api.example.com")]
    mock_get.return_value.raise_for_status = MagicMock()
    result = query_crtsh("example.com")
    assert len(result) == 1
    assert isinstance(result[0], CTEntry)
    assert result[0].name_value == "api.example.com"


@patch("banshee.ct_query.requests.get")
def test_expired_entries_filtered_by_default(mock_get):
    mock_get.return_value.json.return_value = [
        _make_raw_entry("api.example.com", expired=False),
        _make_raw_entry("old.example.com", expired=True),
    ]
    mock_get.return_value.raise_for_status = MagicMock()
    result = query_crtsh("example.com", include_expired=False)
    names = [e.name_value for e in result]
    assert "api.example.com" in names
    assert "old.example.com" not in names


@patch("banshee.ct_query.requests.get")
def test_expired_entries_included_when_flag_set(mock_get):
    mock_get.return_value.json.return_value = [
        _make_raw_entry("old.example.com", expired=True),
    ]
    mock_get.return_value.raise_for_status = MagicMock()
    result = query_crtsh("example.com", include_expired=True)
    assert len(result) == 1
    assert result[0].name_value == "old.example.com"


@patch("banshee.ct_query.requests.get")
def test_duplicate_name_values_deduplicated(mock_get):
    mock_get.return_value.json.return_value = [
        _make_raw_entry("api.example.com"),
        _make_raw_entry("api.example.com"),
    ]
    mock_get.return_value.raise_for_status = MagicMock()
    result = query_crtsh("example.com")
    assert len(result) == 1


@patch("banshee.ct_query.requests.get")
def test_empty_response_returns_empty_list(mock_get):
    mock_get.return_value.json.return_value = []
    mock_get.return_value.raise_for_status = MagicMock()
    result = query_crtsh("example.com")
    assert result == []


def test_extract_subdomains_returns_subdomains_only():
    entries = [CTEntry("api.example.com", "CA", "2024-01-01", "2025-01-01")]
    result = extract_subdomains(entries, "example.com")
    assert "api.example.com" in result
    assert "example.com" not in result


def test_extract_subdomains_strips_wildcard_prefix():
    entries = [CTEntry("*.example.com", "CA", "2024-01-01", "2025-01-01")]
    result = extract_subdomains(entries, "example.com")
    # *.example.com normalizes to example.com which is the base → excluded
    assert result == []


def test_extract_subdomains_strips_wildcard_subdomain():
    entries = [CTEntry("*.api.example.com", "CA", "2024-01-01", "2025-01-01")]
    result = extract_subdomains(entries, "example.com")
    assert "api.example.com" in result


def test_extract_subdomains_sorted_alphabetically():
    entries = [
        CTEntry("www.example.com", "CA", "2024-01-01", "2025-01-01"),
        CTEntry("api.example.com", "CA", "2024-01-01", "2025-01-01"),
        CTEntry("mail.example.com", "CA", "2024-01-01", "2025-01-01"),
    ]
    result = extract_subdomains(entries, "example.com")
    assert result == sorted(result)


def test_extract_subdomains_excludes_non_subdomains():
    entries = [CTEntry("other.com", "CA", "2024-01-01", "2025-01-01")]
    result = extract_subdomains(entries, "example.com")
    assert result == []
