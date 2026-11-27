"""Tests for dedup module."""

from __future__ import annotations

import pytest

from banshee.dedup import filter_subdomains, group_by_subdomain_depth, normalize_domain


def test_normalize_strips_wildcard():
    assert normalize_domain("*.Example.COM") == "example.com"


def test_normalize_strips_trailing_dot():
    assert normalize_domain("example.com.") == "example.com"


def test_normalize_lowercases():
    assert normalize_domain("API.Example.COM") == "api.example.com"


def test_normalize_wildcard_subdomain():
    assert normalize_domain("*.api.Example.COM") == "api.example.com"


def test_filter_keeps_subdomains():
    domains = ["api.example.com", "www.example.com"]
    result = filter_subdomains(domains, "example.com")
    assert "api.example.com" in result
    assert "www.example.com" in result


def test_filter_removes_base_domain():
    domains = ["api.example.com", "example.com"]
    result = filter_subdomains(domains, "example.com")
    assert "example.com" not in result


def test_filter_removes_non_subdomains():
    domains = ["other.com", "api.other.com"]
    result = filter_subdomains(domains, "example.com")
    assert result == []


def test_group_depth_one():
    domains = ["api.example.com"]
    grouped = group_by_subdomain_depth(domains)
    assert 1 in grouped
    assert "api.example.com" in grouped[1]


def test_group_depth_two():
    domains = ["dev.api.example.com"]
    grouped = group_by_subdomain_depth(domains)
    assert 2 in grouped
    assert "dev.api.example.com" in grouped[2]


def test_group_mixed_depths():
    domains = ["api.example.com", "dev.api.example.com", "staging.dev.api.example.com"]
    grouped = group_by_subdomain_depth(domains)
    assert len(grouped[1]) == 1
    assert len(grouped[2]) == 1
    assert len(grouped[3]) == 1


def test_group_empty_list():
    assert group_by_subdomain_depth([]) == {}
