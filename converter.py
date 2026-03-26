import pandas as pd
import re
import os

# ───────────────────────── CONFIGURATION ─────────────────────────
DEFAULT_VENDOR = "<vendor>"
DEFAULT_WEIGHT = <num>
WEIGHT_UNIT = "<weight>"
INVENTORY_TRACKER = "<inventorytracker>"
OUT_OF_STOCK_POLICY = "DENY" # Use "DENY" to stop selling at 0, "CONTINUE" to allow overselling

# ───────────────────────── HELPERS ─────────────────────────

def clean_handle(desc, item_code):
    """Creates a unique URL handle."""
    if not isinstance(desc, str):
        desc = "unnamed-product"
    slug = desc.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'\s+', '-', slug.strip())
    code = str(item_code).lower().strip().replace(" ", "-")
    return f"{slug}-{code}"

def clean_numeric(value):
    if pd.isna(value): return 0.0
    val = re.sub(r'[^\d.]', '', str(value))
    try: return float(val)
    except ValueError: return 0.0

def parse_inventory(size_str, total_qty_col):
    """
    Logic:
    1. S*2, M*4 -> (S, 2), (M, 4)
    2. S, M     -> (S, 1), (M, 1) (Assuming 1*1 if no * is present)
    3. Empty    -> (Default Title, total_qty_col)
    """
    column_qty = int(clean_numeric(total_qty_col))
    
    if pd.isna(size_str) or str(size_str).strip() == "":
        return [("Default Title", column_qty)]

    raw_items = [s.strip() for s in str(size_str).split(',') if s.strip()]
    results = []

    for item in raw_items:
        if '*' in item:
            parts = item.split('*')
            name = parts[0].strip()
            try:
                qty = int(float(parts[1].strip()))
            except:
                qty = 1
            results.append((name, qty))
        else:
            # Assume 1*1 if no multiplier is provided
            results.append((item, 1))
            
    return results

def get_gender(value):
    val = str(value).lower()
    if 'ladies' in val or 'women' in val: return 'Female'
    elif 'men' in val: return 'Male'
    return 'Unisex'

# ───────────────────────── MAIN ─────────────────────────

def generate_production_csv(input_excel, output_csv):
    print(f"Reading {input_excel}...")
    
    # Load and find header row
    raw_df = pd.read_excel(input_excel, header=None, nrows=25)
    header_idx = None
    for i, row in raw_df.iterrows():
        if row.astype(str).str.contains("SHORT DESCRIPTION").any():
            header_idx = i
            break
    
    if header_idx is None:
        print("Error: Could not find header row.")
        return

    df = pd.read_excel(input_excel, header=header_idx)
    df.columns = df.columns.str.upper().str.strip()

    # Column mappings
    cols = {
        'code': 'ITEM CODE',
        'desc': 'SHORT DESCRIPTION',
        'price': 'SELLING PRICE',
        'cost': 'BUYING PRICE PER ITEM',
        'cat': 'CATEGORY',
        'gender': 'LADIES/ MEN',
        'sizes': 'SIZES',
        'qty': 'QUANTITY'
    }

    shopify_rows = []
    
    for _, row in df.iterrows():
        desc = str(row.get(cols['desc'], "Product"))
        item_code = str(row.get(cols['code'], "SKU"))
        handle = clean_handle(desc, item_code)
        
        variants = parse_inventory(row.get(cols['sizes']), row.get(cols['qty']))
        
        for size_name, variant_qty in variants:
            is_default = (size_name == "Default Title")
            
            shopify_rows.append({
                'Title': desc,
                'URL handle': handle,
                'Description': "",
                'Vendor': DEFAULT_VENDOR,
                'Product category': "",
                'Type': row.get(cols['cat'], ""),
                'Tags': f"{row.get(cols['gender'], '')}, {row.get(cols['cat'], '')}",
                'Published on online store': True,
                'Status': 'Active',
                'SKU': f"{item_code}-{size_name}" if not is_default else item_code,
                'Barcode': "",
                'Option1 name': 'Size' if not is_default else "",
                'Option1 value': size_name if not is_default else "",
                'Option1 Linked To': "",
                'Option2 name': "",
                'Option2 value': "",
                'Option2 Linked To': "",
                'Option3 name': "",
                'Option3 value': "",
                'Option3 Linked To': "",
                'Price': clean_numeric(row.get(cols['price'])),
                'Compare-at price': "",
                'Cost per item': clean_numeric(row.get(cols['cost'])),
                'Charge tax': True,
                'Tax code': "",
                'Unit price total measure': "",
                'Unit price total measure unit': "",
                'Unit price base measure': "",
                'Unit price base measure unit': "",
                'Inventory tracker': INVENTORY_TRACKER,
                'Inventory quantity': variant_qty,
                'Continue selling when out of stock': OUT_OF_STOCK_POLICY,
                'Weight value (grams)': DEFAULT_WEIGHT,
                'Weight unit for display': WEIGHT_UNIT,
                'Requires shipping': True,
                'Fulfillment service': "manual",
                'Product image URL': "",
                'Image position': "",
                'Image alt text': "",
                'Variant image URL': "",
                'Gift card': False,
                'SEO title': "",
                'SEO description': "",
                'Color (product.metafields.shopify.color-pattern)': "",
                'Google Shopping / Google product category': "",
                'Google Shopping / Gender': get_gender(row.get(cols['gender'])),
                'Google Shopping / Age group': "Adult",
                'Google Shopping / Manufacturer part number (MPN)': item_code,
                'Google Shopping / Ad group name': "",
                'Google Shopping / Ads labels': "",
                'Google Shopping / Condition': "New",
                'Google Shopping / Custom product': False,
                'Google Shopping / Custom label 0': "",
                'Google Shopping / Custom label 1': "",
                'Google Shopping / Custom label 2': "",
                'Google Shopping / Custom label 3': "",
                'Google Shopping / Custom label 4': ""
            })

    final_df = pd.DataFrame(shopify_rows)
    
    # Final production column order as per your reference CSV
    template_columns = [
        'Title', 'URL handle', 'Description', 'Vendor', 'Product category', 'Type', 'Tags', 
        'Published on online store', 'Status', 'SKU', 'Barcode', 'Option1 name', 'Option1 value', 
        'Option1 Linked To', 'Option2 name', 'Option2 value', 'Option2 Linked To', 'Option3 name', 
        'Option3 value', 'Option3 Linked To', 'Price', 'Compare-at price', 'Cost per item', 
        'Charge tax', 'Tax code', 'Unit price total measure', 'Unit price total measure unit', 
        'Unit price base measure', 'Unit price base measure unit', 'Inventory tracker', 
        'Inventory quantity', 'Continue selling when out of stock', 'Weight value (grams)', 
        'Weight unit for display', 'Requires shipping', 'Fulfillment service', 'Product image URL', 
        'Image position', 'Image alt text', 'Variant image URL', 'Gift card', 'SEO title', 
        'SEO description', 'Color (product.metafields.shopify.color-pattern)', 
        'Google Shopping / Google product category', 'Google Shopping / Gender', 
        'Google Shopping / Age group', 'Google Shopping / Manufacturer part number (MPN)', 
        'Google Shopping / Ad group name', 'Google Shopping / Ads labels', 
        'Google Shopping / Condition', 'Google Shopping / Custom product', 
        'Google Shopping / Custom label 0', 'Google Shopping / Custom label 1', 
        'Google Shopping / Custom label 2', 'Google Shopping / Custom label 3', 
        'Google Shopping / Custom label 4'
    ]
    
    final_df = final_df[template_columns]
    final_df.to_csv(output_csv, index=False)
    print(f"Production CSV ready: {output_csv}")

if __name__ == "__main__":
    generate_production_csv("inventory.xlsx", "finaloutput.csv")