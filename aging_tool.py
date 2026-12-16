#!/usr/bin/env python3
"""
Reseller Inventory Aging CLI - Track listing age, stale SKUs, and markdown suggestions.
Copyright (c) 2026 Asdale Dynamics, LLC

A free, local-first CLI tool for eBay/Amazon resellers to track listing age,
spot stale SKUs, and get markdown pricing suggestions from a local CSV inventory.
"""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Track listing age, stale SKUs, and markdown suggestions from inventory CSV."
    )
    parser.add_argument(
        "--input", required=True, help="Path to inventory CSV file (required)"
    )
    parser.add_argument(
        "--output", required=True, help="Path for output markdown report (required)"
    )
    parser.add_argument(
        "--today",
        required=True,
        help="Reference date for age calculation (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--stale-30",
        type=int,
        default=30,
        help="Threshold for 'stale' category in days (default: 30)",
    )
    parser.add_argument(
        "--stale-60",
        type=int,
        default=60,
        help="Threshold for 'very stale' category in days (default: 60)",
    )
    parser.add_argument(
        "--stale-90",
        type=int,
        default=90,
        help="Threshold for 'critical' category in days (default: 90)",
    )
    parser.add_argument(
        "--discount-30",
        type=float,
        default=5.0,
        help="Markdown percentage for stale (default: 5.0)",
    )
    parser.add_argument(
        "--discount-60",
        type=float,
        default=10.0,
        help="Markdown percentage for very stale (default: 10.0)",
    )
    parser.add_argument(
        "--discount-90",
        type=float,
        default=15.0,
        help="Markdown percentage for critical (default: 15.0)",
    )
    parser.add_argument(
        "--sku-col",
        default="sku",
        help="Name of SKU column in CSV (default: 'sku')",
    )
    parser.add_argument(
        "--title-col",
        default="title",
        help="Name of title column in CSV (default: 'title')",
    )
    parser.add_argument(
        "--price-col",
        default="price",
        help="Name of price column in CSV (default: 'price')",
    )
    parser.add_argument(
        "--date-col",
        default="date_listed",
        help="Name of date_listed column in CSV (default: 'date_listed')",
    )
    return parser.parse_args()


def load_inventory(csv_path):
    """Load inventory from CSV file."""
    items = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            items.append(row)
    return items


def parse_date(date_str):
    """Parse date string in YYYY-MM-DD format."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def calculate_age(today, listed_date):
    """Calculate age in days between listed_date and today."""
    if listed_date is None or today is None:
        return None
    delta = today - listed_date
    return delta.days


def get_category(age, stale_30, stale_60, stale_90):
    """Determine category based on age."""
    if age is None:
        return "unknown"
    if age >= stale_90:
        return "critical"
    if age >= stale_60:
        return "very_stale"
    if age >= stale_30:
        return "stale"
    return "fresh"


def get_discount(category, discount_30, discount_60, discount_90):
    """Get discount percentage based on category."""
    discounts = {
        "critical": discount_90,
        "very_stale": discount_60,
        "stale": discount_30,
        "fresh": 0.0,
        "unknown": 0.0,
    }
    return discounts.get(category, 0.0)


def calculate_suggested_price(current_price, discount):
    """Calculate suggested price after discount."""
    try:
        price = float(current_price)
        discount_pct = float(discount)
        suggested = price * (1 - discount_pct / 100)
        return round(suggested, 2)
    except (ValueError, TypeError):
        return None


def generate_report(items, today_str, stale_30, stale_60, stale_90, discount_30, discount_60, discount_90):
    """Generate markdown report from inventory items."""
    today = parse_date(today_str)

    # Categorize items
    categorized = {
        "critical": [],
        "very_stale": [],
        "stale": [],
        "fresh": [],
        "unknown": [],
    }

    for item in items:
        sku = item.get("sku", "")
        title = item.get("title", "")
        price = item.get("price", "")
        date_str = item.get("date_listed", "")

        listed_date = parse_date(date_str)
        age = calculate_age(today, listed_date)
        category = get_category(age, stale_30, stale_60, stale_90)
        discount = get_discount(category, discount_30, discount_60, discount_90)
        suggested = calculate_suggested_price(price, discount)

        categorized[category].append({
            "sku": sku,
            "title": title,
            "age": age,
            "price": price,
            "suggested": suggested,
            "category": category,
        })

    # Build report
    lines = []
    lines.append("# Reseller Inventory Aging Report")
    lines.append("")
    lines.append(f"**Generated:** {today_str}")
    lines.append(f"**Thresholds:** 30d={discount_30}% / 60d={discount_60}% / 90d={discount_90}%")
    lines.append("")
    lines.append(f"**Total SKUs:** {len(items)}")
    lines.append(f"**Stale ({stale_30}+ days):** {len(categorized['stale']) + len(categorized['very_stale']) + len(categorized['critical'])}")
    lines.append(f"**Very Stale ({stale_60}+ days):** {len(categorized['very_stale']) + len(categorized['critical'])}")
    lines.append(f"**Critical ({stale_90}+ days):** {len(categorized['critical'])}")
    lines.append("")

    # Sections for each category with markdowns
    stale_89 = stale_90 - 1
    stale_59 = stale_60 - 1
    sections = [
        ("critical", f"## Critical ({stale_90}+ days) — Recommend {discount_90}% Markdown", "critical"),
        ("very_stale", f"## Very Stale ({stale_60}-{stale_89} days) — Recommend {discount_60}% Markdown", "very_stale"),
        ("stale", f"## Stale ({stale_30}-{stale_59} days) — Recommend {discount_30}% Markdown", "stale"),
    ]

    for key, header, category_name in sections:
        items_in_cat = categorized[key]
        if items_in_cat:
            lines.append(header)
            lines.append("")
            lines.append("| SKU | Title | Days Listed | Current Price | Suggested Price |")
            lines.append("|-----|-------|-------------|---------------|-----------------|")
            for item in sorted(items_in_cat, key=lambda x: x["age"], reverse=True):
                age_str = str(item["age"]) if item["age"] is not None else "?"
                price_str = f"${item['price']}" if item["price"] else "?"
                suggested_str = f"${item['suggested']}" if item["suggested"] is not None else "?"
                lines.append(f"| {item['sku']} | {item['title']} | {age_str} | {price_str} | {suggested_str} |")
            lines.append("")

    # Fresh items summary (no markdown)
    if categorized["fresh"]:
        lines.append("## Fresh (No Markdown Needed)")
        lines.append("")
        lines.append(f"**{len(categorized['fresh'])} items** listed recently ({stale_30} days or less).")
        lines.append("")

    # Unknown items (missing dates)
    if categorized["unknown"]:
        lines.append("## Unknown (Missing Dates)")
        lines.append("")
        lines.append(f"**{len(categorized['unknown'])} items** have missing or invalid date_listed values.")
        lines.append("")

    return "\n".join(lines)


def main():
    args = parse_args()

    # Validate input file
    if not Path(args.input).exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Load inventory
    try:
        items = load_inventory(args.input)
    except Exception as e:
        print(f"Error reading CSV: {e}", file=sys.stderr)
        sys.exit(1)

    if not items:
        print("Warning: No items found in CSV", file=sys.stderr)

    # Generate report
    report = generate_report(
        items,
        args.today,
        args.stale_30,
        args.stale_60,
        args.stale_90,
        args.discount_30,
        args.discount_60,
        args.discount_90,
    )

    # Write output
    try:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Report written to: {args.output}")
    except Exception as e:
        print(f"Error writing report: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()