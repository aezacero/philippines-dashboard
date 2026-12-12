# Mapping Philippine Progress

An interactive map of the Philippines' 117 provinces and large cities, showing which places beyond Manila and Cebu are growing, getting less poor, or falling behind.

## What it shows
- **Bright spots and trouble spots:** cards for Metro Manila's share of GDP, the fastest-growing economy and the biggest drop in poverty, and for the slowest economy, the poorest place, rising poverty and shrinking population. Each card sets the map below to its layer, years and place.
- **Map layers**, by year or as growth between two years:
  - Economy: GDP per person and total GDP, after inflation
  - People: poverty rate (to 2025), income of the poorest 40% of families, middle-income families, crowding
  - Why: each place's biggest industry, and flood risk
- **A ranking** of the highest and lowest places, and a **breakdown** for any place: its latest figures and where it ranks among cities or provinces, its industries next to the national mix, and a chart over time compared with up to three other places.

## Questions behind it
1. **What** is booming? Economic boom (GDP and population growth) and inclusive improvement (falling poverty, rising income for the poorest 40%).
2. **Why?** Industries, flood risk, room to grow.
3. **How?** Case studies of individual places.
4. **So what?** Where to invest, move or open a business.

The app answers the first two so far. [plan.md](plan.md) has the scope and the metric definitions.

## Data
| What | Years | Source |
|---|---|---|
| GDP, GDP per person, GDP by industry | 2018–2025 | [PSA OpenSTAT](https://openstat.psa.gov.ph) |
| Poverty rate | 2018–2025 | [PSA poverty statistics](https://psa.gov.ph/statistics/poverty) |
| Family income, by tenth of families | 2018–2025 | [PSA Family Income and Expenditure Survey](https://psa.gov.ph/statistics/income-expenditure/fies) |
| Population and density | 2015–2024 | [PSA OpenSTAT](https://openstat.psa.gov.ph) |
| Flood risk | | [HDX Risk Assessment Indicators](https://data.humdata.org/dataset/philippines---risk-assessment-indicators) (HeiGIT) |
| Map shapes | | [HDX cod-ab-phl](https://data.humdata.org/dataset/cod-ab-phl) |

The repo includes the cleaned tables (`data/interim/`) and simplified map shapes (`data/processed/shapes.geojson`) the app reads. The raw files are not included.

## Run it
Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run streamlit run app.py
```

## Rebuild the data
1. `uv run python src/download_psa.py` downloads the PSA CSV files to `data/raw/psa/`. The 2025 poverty and income Excel files and the HDX files are downloaded by hand from the links above.
2. Run `notebooks/01_clean.ipynb`, which checks the raw files and writes the tables in `data/interim/`.
3. `uv run python src/prepare_data.py` builds the map shapes.

## Project layout
| Path | What it does |
|---|---|
| `app.py` | Page navigation |
| `app_pages/` | One file per page: Overview, Why this matters, About, Sources |
| `src/ui.py` | The map, ranking and place breakdown shared by the pages |
| `src/tables.py` | Turns the cleaned tables into map data, findings and ranks |
| `src/charts.py` | Maps and charts, and how each measure is named, colored and formatted |
| `notebooks/01_clean.ipynb` | Loads, checks and cleans the raw files |
| `notebooks/02_eda.ipynb` | Exploratory questions and answers |
| `notebooks/03_maps.ipynb` | Static maps |

## Known limits
- Family income is before inflation.
- Makati and Taguig's boundaries change (2020 for GDP, 2025 for income), so their growth across those years is left blank.
- Maguindanao del Norte and del Sur have no poverty or income figures before 2023.
- Poverty rates come from a survey; the app only calls a fall clear when it is larger than its error margin.
