# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased] — CP1 to CP4

### Added
- Streamlit dashboard (`app.py`) with a map, a year slider and the 10 highest or lowest places, for GDP per person, poverty rate and crowding.
- Comparison of up to four places, with a line chart over time and a bar chart of changes.
- `01_eda.ipynb`: data cleaning, all 117 PSA places matched to the map, and one map shape per place.
- `02_maps.ipynb`: maps of GDP per person (2018–2025), poverty (2018, 2021, 2023) and people per square km (2015, 2020, 2024).
- `src/download_psa.py`, which downloads the GDP, poverty and population files from PSA.
- `src/prepare_data.py`, which cleans them into one table and stops if places are missing or duplicated.
- Warning in the dashboard when Makati or Taguig's GDP per person is compared across 2020, because the population counted there changes.

### Changed
- Split `eda.ipynb` into `01_eda.ipynb` and `02_maps.ipynb`.
- GDP maps use a log scale from red (poorest) to navy (richest).
