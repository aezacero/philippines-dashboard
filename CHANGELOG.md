# Changelog

Newest first. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased] — Stage 1

### Added
- Menu groups: "The story" (Overview, 1. Who is progressing, 2. Who has momentum), "Explore yourself" (Explore, Places, Compare), "About".
- Chapter pages for progressing and momentum, with their definitions and "Coming soon".
- Overview opens with the headline question and a short intro.
- One list of known data problems (`CAVEATS` in `src/tables.py`), shown as warnings on Places and Compare and listed on Sources.
- A Wikipedia photo on each place's page, with author, licence and links (`src/fetch_photos.py`, `data/interim/photos.csv`).
- `notebooks/04_threshold.ipynb`: when is poverty "already low"? (chosen: 9%).
- `notebooks/05_progress.ipynb`: national benchmarks, the 2×2 groups, the progress index and momentum.
- Chapter 2 ranks 110 places by momentum (GDP per person growth in 2023–2025 against 2021–2023, minus the country's change of −1.5 points), next to their 2021–2023 growth; Makati, Taguig and the five 2025 "*" poverty places are left out.
- Story callouts for any page: a big headline number, a pull quote, a takeaway line and a "Story text to come" box (`src/story.py`).
- A sources line, with a link to Sources and data issues, at the bottom of every page.

### Changed
- Cards skip places with a data caveat: "Poorest families caught up" now names Tacloban (86 of 109 places) instead of Zamboanga Sibugay.
- Charts over time show their years in the title.
- Data caveat lines name their place when several places are shown (Compare, chapter 2).
- Chapter 2's definition now matches the momentum formula (2023–2025 against 2021–2023).
- `plan.md` reorganised into stages; working notes shortened.

### Fixed
- Clicking a place on the Explore map now highlights it and opens its breakdown.
- Explore opened from the menu shows the highest values again, not the last card's "lowest".
- The pick-on-map picker opens on Metro Manila after a Metro Manila pick, instead of zooming back out each time.

## Redesign — 2026-12-13

### Added
- Overview drawn as one picture: the country in the middle, 8 bright and 8 trouble cards linked to their places by lines (new: the ₱23.2 trillion economy, Baguio, Sulu, Manila's flood exposure). Phone version with numbered markers.
- Explore page with the full map; cards and Why this matters links open it.
- Places (pick a region, then a place) and Compare (up to 3 side by side, best in green), both with "Pick on the map".
- Breakdown header with the place's silhouette, region and a small locator map.
- "Coming soon" cards and notes for the all-round score, fastest-growing industry, what drove growth and income after inflation.
- PSA consumer price index (`prices.csv`); `src/download_psa.py` can request part of a table.

### Changed
- *Tropical modern* look in light and dark: new fonts, pill buttons, a sun logo, "Progress" in yellow; chart colors readable on both.
- The chosen place carries across pages; growth since 2019 is one setting (`GROWTH_START`).
- Tour covers Overview, Explore, Places and Compare, one tip and drawing per step.
- Cards drop the runners-up; big numbers smaller so values aren't cut off; text rewritten as complete sentences.

### Fixed
- Poverty shown as 0% where PSA writes "*": now "<0.05%", with no change computed.

## First public version — 2026-12-12

### Added
- Public repo and live app, *Mapping Philippine Progress*.
- Overview with Bright spots (Metro Manila's 31% of GDP, Iligan's 6.0% a year, Basilan's 37-point poverty drop, 90 of 115 places where the poorest caught up) and Trouble spots (Palawan, Camarines Sur, 7 places with rising poverty, 25 where the poorest fell behind, Dinagat Islands); each card sets the map.
- Layers for poverty to 2025, the poorest 40%'s income and middle families' income.
- Place breakdown: latest figures, rank among cities or provinces, industries vs the national mix, a chart vs up to three places, dashed national line.
- "Zoom to Metro Manila", a four-step tour, About, Why this matters, and Sources pages.
- `01_clean.ipynb` (tidy tables in `data/interim/`, poverty with margins, income by tenth) and `02_eda.ipynb`; README.

### Changed
- GDP per person map in one blue; a bar over 3× the next is cut short; charts over time start at zero.
- A poverty drop counts as clear only beyond PSA's margin of error; Makati and Taguig's growth is blank across their boundary changes.
- The app reads `data/interim/`; code split into `app.py`, `app_pages/`, `src/ui.py`, `src/tables.py`; controls above the map.
- `02_maps.ipynb` renamed `03_maps.ipynb`.

### Removed
- `01_eda.ipynb` (split into `01_clean` and `02_eda`), separate Compare and Industries tabs, national totals as headline numbers.

## First dashboard — before 2026-12-12 (not tracked in git)

### Added
- Streamlit map with a year slider and the 10 highest or lowest places, for GDP per person, poverty and crowding; comparison of up to four places.
- `01_eda.ipynb` (117 places matched to the map), `02_maps.ipynb`, `src/download_psa.py`, `src/prepare_data.py` (stops on missing or duplicate places).
- Warning when Makati or Taguig's GDP per person is compared across 2020.
