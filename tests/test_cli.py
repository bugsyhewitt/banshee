"""Tests for CLI module."""

from __future__ import annotations

import json
from datetime import date, timedelta
from unittest.mock import patch

from click.testing import CliRunner

from banshee.cli import cli
from banshee.ct_query import CTEntry


def _future() -> str:
    return (date.today() + timedelta(days=365)).isoformat() + "T00:00:00"


MOCK_ENTRIES = [
    CTEntry("api.example.com", "CA", "2024-01-01", _future()),
    CTEntry("www.example.com", "CA", "2024-01-01", _future()),
    CTEntry("dev.api.example.com", "CA", "2024-01-01", _future()),
]


def test_scan_command_accepted():
    runner = CliRunner()
    with patch("banshee.cli.query_crtsh", return_value=[]):
        result = runner.invoke(cli, ["scan", "--domain", "example.com"])
    assert result.exit_code == 0


def test_domain_required():
    runner = CliRunner()
    result = runner.invoke(cli, ["scan"])
    assert result.exit_code != 0
    assert "domain" in result.output.lower() or "missing" in result.output.lower()


def test_json_flag_produces_json():
    runner = CliRunner()
    with patch("banshee.cli.query_crtsh", return_value=MOCK_ENTRIES):
        result = runner.invoke(cli, ["scan", "--domain", "example.com", "--json"])
    assert result.exit_code == 0
    parsed = json.loads(result.output)
    assert isinstance(parsed, list)


def test_json_output_contains_subdomain():
    runner = CliRunner()
    with patch("banshee.cli.query_crtsh", return_value=MOCK_ENTRIES):
        result = runner.invoke(cli, ["scan", "--domain", "example.com", "--json"])
    parsed = json.loads(result.output)
    assert len(parsed) >= 1


def test_include_expired_flag_passed_through():
    runner = CliRunner()
    with patch("banshee.cli.query_crtsh", return_value=[]) as mock_q:
        runner.invoke(cli, ["scan", "--domain", "example.com", "--include-expired"])
    mock_q.assert_called_once_with("example.com", include_expired=True, timeout=15)


def test_depth_flag_filters_results():
    runner = CliRunner()
    with patch("banshee.cli.query_crtsh", return_value=MOCK_ENTRIES):
        result = runner.invoke(cli, ["scan", "--domain", "example.com", "--json", "--depth", "1"])
    parsed = json.loads(result.output)
    # depth 1 should include api.example.com and www.example.com but not dev.api.example.com
    assert all("." + "example.com" in s for s in parsed)
    for s in parsed:
        # depth 1 means only one subdomain label above example.com
        labels = s.split(".")
        assert len(labels) == 3, f"Expected depth-1 subdomain, got {s}"


def test_text_output_one_per_line():
    runner = CliRunner()
    with patch("banshee.cli.query_crtsh", return_value=MOCK_ENTRIES):
        result = runner.invoke(cli, ["scan", "--domain", "example.com"])
    lines = [l for l in result.output.splitlines() if l.strip()]
    assert len(lines) >= 1
