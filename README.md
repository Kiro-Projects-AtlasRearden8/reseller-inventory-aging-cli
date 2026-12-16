# Reseller Inventory Aging CLI

A free, local-first CLI tool for eBay/Amazon resellers to track listing age, spot stale SKUs, and get markdown pricing suggestions — all from a simple CSV inventory file. No API keys, no web logins, no monthly fees.

**Copyright (c) 2026 Asdale Dynamics, LLC**

Created by [Dylan Asdale](https://dylanasdale.github.io), founder of Asdale Dynamics, LLC (Indiana, formed Oct 2026). Author of *The Massive AI Manual*.

## Why This Exists

Resellers often don't realize items are languishing for 60–90+ days, missing visibility and cash flow. This tool reads your exported inventory CSV, calculates how long each item has been listed, flags stale SKUs, and suggests automatic markdowns (5%/10%/15%) to boost sales. It runs offline on your machine — no secrets, no uploads.

## Features

- **Listing Age Calculator** — Computes days since listing from any date column.
- **Stale SKU Alerts** — Highlights items older than 30/60/90 days (configurable thresholds).
- **Markdown Pricing Suggestions** — Recommends 5%/10%/15% discounts based on age tiers.
- **Markdown Report** — Produces a clean, copy-paste-friendly report with actionable items.
- **Zero Secrets** — Works entirely with local CSV files; no API calls or cloud uploads.

## Installation

No installation needed. Requires only Python 3.9+.

```bash
# Download the script (once)
curl -O https://raw.githubusercontent.com/dylanasdale/reseller-inventory-aging-cli/main/aging_tool.py

# Make it executable (optional)
chmod +x aging_tool.py
```

Or clone and run locally:

```bash
git clone https://github.com/dylanasdale/reseller-inventory-aging-cli.git
cd reseller-inventory-aging-cli
python3 aging_tool.py --help
```

## Usage

### 1. Prepare Your Inventory CSV

Export your eBay/Amazon inventory report to CSV. Required columns:

| Column Name | Example         | Description                               |
|-------------|-----------------|-------------------------------------------|
| `sku`       | `ABC-123`       | Your unique stock-keeping unit identifier |
| `title`     | `Vintage Lens`  | Item title                                |
| `price`     | `29.99`         | Current listing price (number)            |
| `date_listed`| `2025-09-15`   | Date item was listed (YYYY-MM-DD format)  |

Optional columns:

| Column Name | Example | Description                            |
|-------------|---------|----------------------------------------|
| `quantity`  | `5`     | Units in stock                         |
| `platform`  | `ebay`  | `ebay` or `amazon` — used in report headers |

### 2. Run the Tool

```bash
python3 aging_tool.py \
  --input inventory.csv \
  --output report.md \
  --today 2025-12-16
```

**Flags:**
- `--input` (required): Path to your inventory CSV.
- `--output` (required): Path for the output markdown report.
- `--today` (required): Reference date for age calculation (YYYY-MM-DD).
- `--stale-30` / `--stale-60` / `--stale-90`: Customize age thresholds (default: 30/60/90).
- `--discount-30` / `--discount-60` / `--discount-90`: Customize markdown per tier (default: 5%/10%/15%).

### 3. Example Report Output

The generated `report.md` includes:

```markdown
# Reseller Inventory Aging Report
**Generated:** 2025-12-16  
**Total SKUs:** 472  
**Stale (30+ days):** 124  
**Very Stale (60+ days):** 48  
**Critical (90+ days):** 12  

## Critical (90+ days) — Recommend 15% Markdown
| SKU      | Title          | Days Listed | Current Price | Suggested Price |
|----------|----------------|-------------|---------------|-----------------|
| VINT-777 | Vintage Lens   | 102         | $29.99        | $25.49          |
| CAMP-222 | Camping Stove  | 118         | $45.00        | $38.25          |

## Very Stale (60–89 days) — Recommend 10% Markdown
...

## Stale (30–59 days) — Recommend 5% Markdown
...
```

Copy-paste the table into your listing tool or spreadsheet to adjust prices.

### 4. Automation (Optional)

Create a simple shell script to run daily:

```bash
#!/bin/bash
# daily-aging-check.sh
cd ~/reseller-tools
python3 aging_tool.py \
  --input ~/exports/amazon-inventory.csv \
  --output ~/reports/aging-report-$(date +%Y-%m-%d).md \
  --today $(date +%Y-%m-%d)
```

Run with `bash daily-aging-check.sh`.

## Testing

All tests pass offline with pytest:

```bash
python3 -m pytest tests/ -v
```

## License

MIT License — see `LICENSE` file.

---

**Copyright (c) 2026 Asdale Dynamics, LLC**

*Made with plain English, step-by-step guides, and zero secrets.*