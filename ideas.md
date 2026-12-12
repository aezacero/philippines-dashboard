# Ideas

## 2026-12-11 — Philippines growth and budget dashboard
**Chosen:**
- **Idea** — A map-based dashboard showing which parts of the Philippines are booming, poor or crowded (Part A), followed by a model that flags places receiving more or less national money than expected (Part B).
- **Problem & user** — Coverage focuses on Manila and Cebu, so it is hard to see which other places are rising or struggling. First user: Ali, then curious non-experts. The figures sit in separate PSA and local-government tables.
- **Solution** — Part A: GDP, poverty and population by place, with separate switchable views instead of one "best city" score. Part B: surprise = actual − expected national money, shown as a new map layer.
- **MVP** — Part A with GDP, poverty and population only, for provinces and large cities.
- **Riskiest assumption** — Part B: national money outside the formula can be measured per place. Cheap test: check whether the local budget files separate the formula transfer from other national money, and compare a few places with official figures.
- **Data** — PSA OpenSTAT API: GDP for 117 places (2018–2025), poverty (2018, 2021, 2023), population (2010–2024). Third-party compilations of local budgets (1992–2025, about 1,700 places), not validated, no licence recognised by GitHub.
- **Success metric + baseline** — Part A: a viewer can name a booming, a poor and a crowded place beyond Manila and Cebu. Part B: error on held-out places, against a population-only baseline.

**Working definitions:**
- Booming: growing now (last two years) and over time (average since 2019), shown separately.
- Good future place to live: GDP per person growth and falling poverty. Not settled: whether already-low poverty counts.
- Crowded (instead of "overpopulated"): people per km²; people per room if data is found.
- Budget surprise: unusually high national money. High local tax income counts as explained.
- Model inputs: population, land area, city or town. Poverty is kept out and compared with the results afterwards.

**Scoring:** Not scored; chosen directly.

**Runners-up:**
- Growth forecast: too little history; only 3 of the 20 fastest-growing places in 2022–23 were still top 20 in 2024–25.

**Parked:**
- Storm and flood risk layer
- Flood spending vs. flood risk
- Tourism by province
- News events per place
