# Mapping Philippine Progress

**Which places in the Philippines are progressing, and which are falling behind?** An interactive story and map of the country's 117 provinces and large cities, built from official statistics.

Live: https://philippines-explorer.streamlit.app/

## What's on the site
- **The story:** the Overview (a map with bright and trouble spots), then chapters on who is progressing and who has momentum. Chapters marked "Coming soon" are still being analysed.
- **Explore yourself:** a full map with layers by year or growth (GDP, GDP per person, poverty, family income, crowding, biggest industry, flood risk), a profile for any place, and a side-by-side comparison of up to three.

A place is **progressing** when its GDP per person grows faster than the country's *and* its poverty falls faster than the country's. Poverty changes inside the survey's margin of error count as no clear change.

## Data
| What | Years | Source |
|---|---|---|
| GDP, GDP per person, GDP by industry | 2018–2025 | [PSA OpenSTAT](https://openstat.psa.gov.ph) |
| Poverty rate | 2018–2025 | [PSA poverty statistics](https://psa.gov.ph/statistics/poverty) |
| Family income, by tenth of families | 2018–2025 | [PSA Family Income and Expenditure Survey](https://psa.gov.ph/statistics/income-expenditure/fies) |
| Population and density | 2015–2024 | [PSA OpenSTAT](https://openstat.psa.gov.ph) |
| Flood risk | | [HDX Risk Assessment Indicators](https://data.humdata.org/dataset/philippines---risk-assessment-indicators) (HeiGIT) |
| Map shapes | | [HDX cod-ab-phl](https://data.humdata.org/dataset/cod-ab-phl) |

The repo holds the cleaned tables (`data/interim/`) and simplified map shapes (`data/processed/shapes.geojson`); raw files are not included. Known data problems are listed on the site's Sources page.

## Run it
Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run streamlit run app.py
```

To rebuild the data: `uv run python src/download_psa.py` (PSA CSVs to `data/raw/psa/`; the 2025 poverty and income Excel files and HDX files are downloaded by hand), then run `notebooks/01_clean.ipynb`, then `uv run python src/prepare_data.py` for the map shapes.

## Layout
| Path | What it does |
|---|---|
| `app.py` | Menu and page groups |
| `app_pages/` | One file per page |
| `src/ui.py` | Map, ranking and place profile shared by the pages |
| `src/tables.py` | Findings, ranks and the list of data caveats |
| `src/charts.py` | Maps, charts, and how each measure is named and colored |
| `src/overview_map.py` | The Overview's map picture |
| `notebooks/` | `01_clean` (tidy tables), `02_eda` (questions), `03_maps`, `04_threshold` ("already low" poverty) |
