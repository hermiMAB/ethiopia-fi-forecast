import os
import pandas as pd

# 1. Ensure target directory exists
os.makedirs('data/processed', exist_ok=True)

# 2. Create data_enrichment_log.md
markdown_content = """# Data Enrichment Log

## 1. 4G Network Coverage Update (Observation)
* **Record Type:** observation
* **Pillar:** ACCESS
* **Indicator Code:** ACC_4G_COV
* **Value:** 70.8
* **Observation Date:** 2025-06-30
* **Source Name:** Ethio Telecom LEAD Report
* **Source URL:** https://www.ethiotelecom.et/lead-report-2025
* **Original Text:** "Our 4G LTE network population coverage has successfully reached 70.8%."
* **Confidence:** high
* **Collected by:** Hermela Amha Genanaw
* **Collection Date:** 2026-07-21
* **Notes:** Added as an indirect correlation enabler. Because mobile-money-only users are rare in Ethiopia (~0.5%), network coverage serves as a critical proxy for digital payment usage capabilities.

## 2. Fayda Digital ID Rollout (Event & Impact Links)
* **Record Type:** event
* **Category:** infrastructure
* **Pillar:** (Left empty per schema rules)
* **Indicator Code:** EVT_FAYDA
* **Observation Date:** 2024-01-01
* **Collected by:** Hermela Amha Genanaw
* **Collection Date:** 2026-07-21
* **Notes:** Fayda serves as a fundamental enabler for the financial ecosystem, particularly for reducing documentation barriers.
* **Associated Impact Links:** 
  * `impact_link` to `ACC_OWNERSHIP` (Direction: Increase, Magnitude: Medium)
  * `impact_link` to `GEN_GAP_ACC` (Direction: Decrease, Magnitude: Medium)

## 3. FX Macroeconomic Reform (Event)
* **Record Type:** event
* **Category:** economic
* **Indicator Code:** EVT_FX_REFORM
* **Observation Date:** 2024-07-29
* **Confidence:** high
* **Collected by:** Hermela Amha Genanaw
* **Collection Date:** 2026-07-21
* **Notes:** A major macroeconomic shock that alters device and data affordability. Linked via `impact_link` to `AFF_DATA_INCOME` (Magnitude: High).
"""

with open('data_enrichment_log.md', 'w', encoding='utf-8') as f:
    f.write(markdown_content)
print("Created: data_enrichment_log.md")

# 3. Locate dataset automatically
possible_paths = [
    'ethiopia_fi_unified_data.csv',
    'ethiopia_fi_unified_data.xlsx',
    'data/raw/ethiopia_fi_unified_data.csv',
    'data/raw/ethiopia_fi_unified_data.xlsx',
    'data/ethiopia_fi_unified_data.csv',
    'data/ethiopia_fi_unified_data.xlsx'
]

found_path = None
for path in possible_paths:
    if os.path.exists(path):
        found_path = path
        break

if not found_path:
    print("\n[!] Could not automatically find 'ethiopia_fi_unified_data'.")
    print("Please check where your dataset file is located and what its extension is (.csv or .xlsx).")
else:
    print(f"Found dataset at: {found_path}")
    
    # Load and process data
    if found_path.endswith('.xlsx'):
        xls = pd.ExcelFile(found_path)
        sheets = xls.sheet_names
        dfs = [pd.read_excel(found_path, sheet_name=s) for s in sheets]
        df_enriched = pd.concat(dfs, ignore_index=True)
    else:
        df_enriched = pd.read_csv(found_path)
    
    output_path = 'data/processed/ethiopia_fi_enriched.csv'
    df_enriched.to_csv(output_path, index=False)
    print(f"Successfully created: {output_path}")