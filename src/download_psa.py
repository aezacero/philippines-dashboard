from pathlib import Path

import requests

API = "https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB/"
OUT = Path("data/raw/psa")
TABLES = {
    "gdp_per_person.csv": "2A/PPA/0092A5FPPA8.px",
    "total_gdp.csv": "2A/PPA/0012A5FPPA0.px",
    "gdp_by_industry.csv": "2A/PPA/0022A5FPPA1.px",
    "poverty.csv": "1F/FY/0041F3DF02A.px",
    "population.csv": "1A/PO_2024/0221A6DLPD0.px",
    "family_income.csv": "1E/IE/0121E3AMIE0.px",
    "age_groups.csv": "1A/PO_2024/0201A6DPAG0.px",
    "urban.csv": "1A/PO_2024/0241A6DPUP1.px",
    "prices.csv": "2M/PI/CPI/2018NEW/0012M4ACP22.px",
}
# what each table calls its place column, if not Geolocation
PLACE_COLUMNS = {
    "population.csv": "Geographic Location",
    "family_income.csv": "Region, Province, and HUC",
    "age_groups.csv": "Geographic Location",
    "urban.csv": "Geographic Location",
}

# other columns to narrow down, by PSA's value codes; prices only needs "0 - ALL ITEMS" and the yearly "Ave" (code 12)
FILTERS = {
    "prices.csv": {"Commodity Description": ["0"], "Period": ["12"]},
}

OUT.mkdir(parents=True, exist_ok=True)
for filename, table in TABLES.items():
    # raw files are never overwritten: delete one to download it again
    if (OUT / filename).exists():
        print(f"Skipped {filename}, already downloaded")
        continue

    place_column = PLACE_COLUMNS.get(filename, "Geolocation")

    # "all" + "*" selects every place; without it PSA returns only the first one
    query = {
        "query": [{"code": place_column, "selection": {"filter": "all", "values": ["*"]}}],
        "response": {"format": "csv"},
    }
    for column, values in FILTERS.get(filename, {}).items():
        query["query"].append({"code": column, "selection": {"filter": "item", "values": values}})
    response = requests.post(API + table, json=query, timeout=60)
    response.raise_for_status()

    # save the bytes exactly as PSA sends them
    (OUT / filename).write_bytes(response.content)
    print(f"Saved {filename} ({len(response.content):,} bytes)")
