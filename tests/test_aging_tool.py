#!/usr/bin/env python3
"""
Tests for Reseller Inventory Aging CLI.
Copyright (c) 2026 Asdale Dynamics, LLC
"""

import csv
import os
import tempfile
from pathlib import Path

import pytest

from aging_tool import (
    calculate_age,
    calculate_suggested_price,
    generate_report,
    get_category,
    get_discount,
    load_inventory,
    parse_args,
    parse_date,
)


class TestParseDate:
    """Tests for parse_date function."""

    def test_valid_date(self):
        assert parse_date("2025-09-15").isoformat() == "2025-09-15"

    def test_invalid_format(self):
        assert parse_date("15-09-2025") is None

    def test_none_input(self):
        assert parse_date(None) is None

    def test_empty_string(self):
        assert parse_date("") is None


class TestCalculateAge:
    """Tests for calculate_age function."""

    def test_same_day(self):
        from datetime import date
        today = date(2025, 12, 16)
        listed = date(2025, 12, 16)
        assert calculate_age(today, listed) == 0

    def test_one_day_old(self):
        from datetime import date
        today = date(2025, 12, 16)
        listed = date(2025, 12, 15)
        assert calculate_age(today, listed) == 1

    def test_negative_age(self):
        from datetime import date
        today = date(2025, 12, 16)
        listed = date(2025, 12, 17)  # future
        assert calculate_age(today, listed) == -1

    def test_none_date(self):
        from datetime import date
        today = date(2025, 12, 16)
        assert calculate_age(today, None) is None
        assert calculate_age(None, today) is None


class TestGetCategory:
    """Tests for get_category function."""

    def test_fresh(self):
        assert get_category(15, 30, 60, 90) == "fresh"

    def test_stale_30(self):
        assert get_category(30, 30, 60, 90) == "stale"

    def test_stale_45(self):
        assert get_category(45, 30, 60, 90) == "stale"

    def test_very_stale_60(self):
        assert get_category(60, 30, 60, 90) == "very_stale"

    def test_very_stale_75(self):
        assert get_category(75, 30, 60, 90) == "very_stale"

    def test_critical_90(self):
        assert get_category(90, 30, 60, 90) == "critical"

    def test_critical_100(self):
        assert get_category(100, 30, 60, 90) == "critical"

    def test_none_age(self):
        assert get_category(None, 30, 60, 90) == "unknown"


class TestGetDiscount:
    """Tests for get_discount function."""

    def test_fresh_no_discount(self):
        assert get_discount("fresh", 5.0, 10.0, 15.0) == 0.0

    def test_stale_discount(self):
        assert get_discount("stale", 5.0, 10.0, 15.0) == 5.0

    def test_very_stale_discount(self):
        assert get_discount("very_stale", 5.0, 10.0, 15.0) == 10.0

    def test_critical_discount(self):
        assert get_discount("critical", 5.0, 10.0, 15.0) == 15.0

    def test_unknown_category(self):
        assert get_discount("unknown", 5.0, 10.0, 15.0) == 0.0


class TestCalculateSuggestedPrice:
    """Tests for calculate_suggested_price function."""

    def test_no_discount(self):
        assert calculate_suggested_price(29.99, 0.0) == 29.99

    def test_5_percent_discount(self):
        assert calculate_suggested_price(100.00, 5.0) == 95.0

    def test_10_percent_discount(self):
        assert calculate_suggested_price(100.00, 10.0) == 90.0

    def test_15_percent_discount(self):
        assert calculate_suggested_price(100.00, 15.0) == 85.0

    def test_invalid_price(self):
        assert calculate_suggested_price("invalid", 10.0) is None

    def test_invalid_discount(self):
        assert calculate_suggested_price(29.99, "invalid") is None


class TestLoadInventory:
    """Tests for load_inventory function."""

    def test_load_simple_csv(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.writer(f)
            writer.writerow(["sku", "title", "price", "date_listed"])
            writer.writerow(["SKU-001", "Test Item", "29.99", "2025-09-15"])
            temp_path = f.name

        try:
            items = load_inventory(temp_path)
            assert len(items) == 1
            assert items[0]["sku"] == "SKU-001"
            assert items[0]["title"] == "Test Item"
        finally:
            os.unlink(temp_path)

    def test_load_multiple_items(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.writer(f)
            writer.writerow(["sku", "title", "price", "date_listed"])
            writer.writerow(["SKU-001", "Item 1", "10.00", "2025-01-01"])
            writer.writerow(["SKU-002", "Item 2", "20.00", "2025-06-01"])
            writer.writerow(["SKU-003", "Item 3", "30.00", "2025-11-01"])
            temp_path = f.name

        try:
            items = load_inventory(temp_path)
            assert len(items) == 3
        finally:
            os.unlink(temp_path)


class TestGenerateReport:
    """Tests for generate_report function."""

    def test_empty_inventory(self):
        report = generate_report([], "2025-12-16", 30, 60, 90, 5.0, 10.0, 15.0)
        assert "**Total SKUs:** 0" in report
        assert "**Stale (30+ days):** 0" in report

    def test_all_fresh_items(self):
        items = [
            {
                "sku": "SKU-001",
                "title": "Fresh Item",
                "age": 15,
                "price": "29.99",
                "suggested": 29.99,
                "category": "fresh",
                "date_listed": "2025-12-01",
            }
        ]
        report = generate_report(items, "2025-12-16", 30, 60, 90, 5.0, 10.0, 15.0)
        assert "Fresh (No Markdown Needed)" in report
        assert "## Critical" not in report

    def test_has_critical_items(self):
        items = [
            {
                "sku": "SKU-001",
                "title": "Old Item",
                "age": 90,  # exact 90 days to hit critical
                "price": "50.00",
                "suggested": 42.50,
                "category": "critical",
                "date_listed": "2025-09-17",
            }
        ]
        report = generate_report(items, "2025-12-16", 30, 60, 90, 5.0, 10.0, 15.0)
        assert "## Critical (90+ days)" in report
        assert "| SKU | Title | Days Listed | Current Price | Suggested Price |" in report
        assert "| SKU-001 | Old Item | 90 | $50.00 | $42.5 |" in report

    def test_custom_discounts(self):
        items = [
            {
                "sku": "SKU-001",
                "title": "Old Item",
                "age": 100,
                "price": "100.00",
                "suggested": 75.0,
                "category": "critical",
                "date_listed": "2025-09-17",
            }
        ]
        report = generate_report(items, "2025-12-16", 30, 60, 90, 5.0, 10.0, 25.0)
        assert "25.0%" in report


class TestIntegration:
    """Integration tests using temporary CSV files."""

    def test_full_workflow(self):
        """Test full flow: CSV input → report generation."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.writer(f)
            writer.writerow(["sku", "title", "price", "date_listed"])
            writer.writerow(["VINT-001", "Vintage Lens", "29.99", "2025-09-15"])  # 92 days
            writer.writerow(["CAMP-001", "Camping Stove", "45.00", "2025-10-15"])  # 62 days
            writer.writerow(["NEW-001", "New Item", "19.99", "2025-12-01"])  # 15 days
            temp_csv = f.name

        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            temp_report = f.name

        try:
            # Simulate running the tool
            from aging_tool import load_inventory, generate_report

            items = load_inventory(temp_csv)
            report = generate_report(items, "2025-12-16", 30, 60, 90, 5.0, 10.0, 15.0)

            # Verify report content
            assert "**Total SKUs:** 3" in report
            assert "## Critical (90+ days)" in report
            assert "## Very Stale (60-89 days)" in report
            assert "Fresh (No Markdown Needed)" in report
            assert "$29.99" in report
            assert "$45.00" in report

        finally:
            os.unlink(temp_csv)
            os.unlink(temp_report)

    def test_custom_thresholds(self):
        """Test with custom thresholds."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            writer = csv.writer(f)
            writer.writerow(["sku", "title", "price", "date_listed"])
            writer.writerow(["SKU-001", "Item", "20.00", "2025-11-01"])  # 45 days
            temp_csv = f.name

        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            temp_report = f.name

        try:
            items = load_inventory(temp_csv)
            report = generate_report(items, "2025-12-16", 60, 90, 120, 5.0, 10.0, 15.0)

            # With custom 60-day stale threshold, 45-day item should be fresh
            assert "Fresh (No Markdown Needed)" in report
            assert "## Critical" not in report

        finally:
            os.unlink(temp_csv)
            os.unlink(temp_report)