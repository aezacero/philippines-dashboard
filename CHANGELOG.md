# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased] — CP6 redesign

### Added
- Places page: pick a region, then a place, and see its full breakdown.
- Compare page: up to 3 places side by side, with the best value in each row in green.
- Each place's region in `places.csv` and in the breakdown header.
- PSA's yearly consumer price index (`prices.csv`) in `src/download_psa.py`, which can now ask PSA for only some values of a table.
- Overview drawn as one picture: the country in the middle, cards on both sides and a line from each card to its place. Bright spots has 8 cards (new: the whole economy, ₱23.2 trillion, and Baguio as the richest place beyond Manila); Trouble spots has 8 (new: Sulu with the lowest output per person, and Manila as the most exposed to floods).
- Gray "Coming soon" cards for the all-round score and the fastest-growing industry, and notes in each breakdown for what drove growth and income after inflation.
- Explore page with the full map and its controls; the Overview's cards and the links on Why this matters open it.
- "Pick on the map" drop-down on Places and Compare: click a place to open it or add it.
- Phone version of the Overview: numbered markers on the map, the matching cards below it.
- Each place's breakdown opens with its silhouette, large and faint, behind its name and figures, and a small country map marking where it is.

### Changed
- New look, *tropical modern*: Bricolage Grotesque headings, Plus Jakarta Sans text, pill buttons, a sun logo and "Progress" in sun yellow.
- Light (warm sand) and dark (near-black blue) versions, switched from the app's settings menu.
- Comparison and chart colors chosen to read on both backgrounds; the country is gray in industry charts.
- The place chosen on one page carries over to the others.
- Growth since 2019 is one setting (`GROWTH_START`) used by the cards and the Compare page.
- The tour now walks through the Overview, Explore, Places and Compare, each step a one-line tip and a drawing of the app with arrows.
- Cards no longer list the runners-up ("Next: …").
- Big numbers are a little smaller (and smaller still on phones), so values like ₱234,308 are no longer cut off.
- Text across the site rewritten so each note is one complete sentence instead of two clipped ones, and the About page's how-to now covers the new pages.

### Fixed
- Poverty shown as 0% for places PSA marks "*": it now reads "<0.05%", and its change is not computed.

## [Unreleased] — CP3 to CP5

### Added
- "Zoom to Metro Manila" switch above the map.
- Tutorial pop-up in four steps, opened from "New here? Take the tour" under the title.
- Dashed national line in the GDP per person chart over time.
- Note under the GDP per person ranking that business districts like Makati look high because many workers live elsewhere.
- "See full breakdown" link next to the highlighted place.
- Public GitHub repo and a live app on Streamlit Community Cloud, named *Mapping Philippine Progress*.
- Overview page with a Bright spots / Trouble spots switch:
  - Bright spots (blue): Metro Manila's 31% of GDP, Iligan as the fastest-growing economy (6.0% a year since 2019), Basilan's 37-point drop in poverty, and the 90 of 115 places where the poorest families caught up.
  - Trouble spots (orange): Palawan's shrinking economy, Camarines Sur as the poorest place, 7 places where poverty rose, 25 places where the poorest families fell behind, and Dinagat Islands losing people.
  - Each card sets the map below to its layer, years and place.
- Map layers for poverty up to 2025, the poorest 40%'s income and middle families' income.
- Place breakdown: latest figures with their change, rank among cities or provinces (for example "Highest of 82 provinces"), industries next to the national mix, and a chart comparing up to three other places.
- About this project, Why this matters, and Sources and data issues pages.
- `notebooks/01_clean.ipynb`: loads, checks and saves tidy tables to `data/interim/`, including poverty 2018–2025 with error margins and family income by tenth of families.
- `notebooks/02_eda.ipynb`: questions and answers read from `data/interim/`.
- `README.md` with what the app shows, the data sources and how to run it.

### Changed
- GDP per person map in one blue from light to dark, instead of red to blue to gold.
- A ranking bar more than 3 times the next one is cut short, with its full value printed.
- Charts over time start at zero.
- Income changes in the breakdown say "before inflation".
- Poverty card reads "Poverty down 37 points"; flood risk for Metro Manila cities says "this part of Metro Manila"; crowding shows as "14.6k/km²".
- Less space above the title, so the cards show without scrolling on a laptop.
- The app reads the cleaned tables in `data/interim/`; `src/prepare_data.py` now only matters for the map shapes.
- Code split into `app.py` (navigation), `app_pages/` (one file per page), `src/ui.py` (map, ranking and breakdown) and `src/tables.py` (findings and ranks).
- Map controls sit in one row above the map instead of in a sidebar.
- A drop in poverty only counts as clear in the findings when it is larger than PSA's margin of error.
- Makati and Taguig's growth is left blank across 2020 for GDP and across 2025 for family income, when their boundaries change.
- Sources, method and data issues rewritten as short plain lines.
- `02_maps.ipynb` renamed to `03_maps.ipynb`.

### Removed
- `01_eda.ipynb`, replaced by `01_clean.ipynb` and `02_eda.ipynb`.
- Separate Compare places and Industries tabs; both are now part of the place breakdown.
- National totals as headline numbers.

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
