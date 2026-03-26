# Shopify Product CSV Generator

This script converts raw inventory data from an Excel file into a Shopify-ready CSV for bulk product uploads.

It intelligently parses sizes, quantities, pricing, and metadata to generate structured product variants suitable for Shopify imports.

## Features

- Converts Excel inventory → Shopify CSV
- Automatically generates unique product handles
- Supports variant creation (sizes & quantities)
- Cleans and formats pricing data
- Smart inventory parsing:
- `S*2, M*4` → Size with quantities
- `S, M` → Defaults to quantity 1
- Empty sizes → Uses Default Title
- Auto-generates SKU per variant, Tags, Google Shopping fields
- Handles messy Excel formats (auto-detects header row)

## Installation

```bash
pip install pandas openpyxl
```

## Input File Requirements

Your Excel file (`inventory.xlsx`) should contain:

| Column                | Description        |
| --------------------- | ------------------ |
| ITEM CODE             | Product identifier |
| SHORT DESCRIPTION     | Product name       |
| SELLING PRICE         | Retail price       |
| BUYING PRICE PER ITEM | Cost price         |
| CATEGORY              | Product category   |
| LADIES/ MEN           | Gender             |
| SIZES                 | Size variants      |
| QUANTITY              | Stock quantity     |

The script automatically detects the header row (looks for "SHORT DESCRIPTION").

## Configuration

Update these values at the top of the script:

```python
DEFAULT_VENDOR = "Nike Inc"
DEFAULT_WEIGHT = 300
WEIGHT_UNIT = "g"
INVENTORY_TRACKER = "shopify"
OUT_OF_STOCK_POLICY = "DENY"  # or "CONTINUE"
```

## How It Works

### 1. Handle Generation

Creates SEO-friendly URLs: `"Red Joggers" + "SKU123"` → `red-joggers-sku123`

### 2. Variant Parsing

| Input (SIZES) | Output Variants          |
| ------------- | ------------------------ |
| S*2, M*4      | S (2), M (4)             |
| S, M, L       | S (1), M (1), L (1)      |
| (empty)       | Default Title (full qty) |

### 3. SKU Logic

- With variants: `ITEMCODE-SIZE`
- Without variants: `ITEMCODE`

### 4. Inventory Handling

Quantity distributed per variant, controlled via `OUT_OF_STOCK_POLICY`

### 5. Google Shopping Fields

Automatically sets: Gender, Age group (Adult), Condition (New)

## Usage

```bash
python script.py
```

**Output:** `finaloutput.csv` (ready for Shopify upload)

## Output Structure

The generated CSV includes:

- Product details (Title, Description, Vendor)
- Variants (Size, SKU, Price)
- Inventory tracking
- SEO fields
- Google Shopping metadata

## Important Notes

- Ensure Excel column names match expected values
- Missing/invalid numeric values default to 0
- Sizes without quantities default to 1
- Empty size field → single variant product

## Use Cases

- Bulk product uploads to Shopify
- Inventory migration from POS/Excel systems
- Fast catalog setup for e-commerce stores
- Data cleaning & normalization pipelines

## Customization Ideas

- Add image URLs automatically
- Map categories to Shopify product types
- Generate SEO titles & descriptions
- Integrate with Shopify Admin API
- Add support for colors & multiple options

## Troubleshooting

**"Could not find header row"**

- Ensure your Excel contains `SHORT DESCRIPTION` within the first 25 rows

**Incorrect quantities**

- Check SIZES format: ✅ `S*2, M*3` (❌ `Sx2` not supported)

## License

MIT License — free to use and modify.
