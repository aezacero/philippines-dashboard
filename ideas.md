# Ideas

## 2026-12-13 — Site intention and story
**Chosen:**
- **Idea** — A guided story in three chapters about the Philippine economy place by place, with the exploration pages kept for readers who want to dig on their own.
- **Problem & user** — Filipinos and anyone curious about the state of the Philippine economy; secondary use as a first step towards finding provinces that could be good for business. Today the site lists findings evenly, with no stated purpose or thread.
- **Solution** — One umbrella question on the landing page, then three story chapters: (1) who is doing well and who is not, and why; (2) who has momentum; (3) who gets more national money than expected. Explore, Places and Compare stay as a separate "explore yourself" group. Unfinished chapters show "Coming soon".
- **Feeling** — curiosity and discovery: "did you know this province is growing fast, and here is why".
- **MVP** — landing intro with the intention sentence, plus chapter 1 using the current cards and the shift-share for the "why".
- **Riskiest assumption** — that the "why" can be explained from the data. Test: run the shift-share for three bright spots and check whether the drivers make a readable one-line reason.
- **Momentum, not forecast** — chapter 2 uses momentum signals (recent growth, falling poverty, people moving in), since past growth predicted later growth poorly in the EDA.
- **Landing page** — title "Mapping Philippine Progress"; headline question "Which places in the Philippines are progressing, and which are falling behind?" The contrast with Metro Manila shows in the findings, not the headline.
- **Research question** — Which places are progressing, why, and do they receive their fair share of national money? "Progressing" covers economy, living standards, people and risk; its definition is the overall score.
- **Chapters** — (1) who is progressing or falling behind, and why; (2) who has momentum; (3) who gets more national money than expected for their size.
- **Definitions so far** — Progressing: economic growth (total GDP and GDP per person, both shown) plus inclusive progress (poverty falling), consistently over the period. Falling behind: below the national rate over the period. Momentum: recent acceleration (last two years against the average since 2019). Rule for "consistently" still open.
- **Combining (chosen: 2×2 groups, no weighted score)** — axes: GDP per person growth vs the national rate, and poverty fall in percentage points vs the national fall. Groups: inclusive progress, growth without inclusion, inclusive but slow, falling behind; ranked within each group by distance from the lines. Total GDP explains the "why" (population vs output per person). Benchmark: the national rate for both progressing and falling behind. Window: latest of each, which is 2018–2025 for both (poverty has 2018, 2021, 2023 and 2025). Poverty changes within the 95% margin count as no clear change; 2018 has no standard errors, so margins exist only from 2021. Chosen for the 2×2: poverty change 2021–2025 (every change testable against the margin), GDP per person growth since 2019 (pre-COVID base, avoids the 2021 rebound); 2018 poverty shown as long-run context only. Open: the "consistently" count (for example 4 of the 6 yearly rates from 2019 to 2025).
- **"Already low" threshold (findings in `notebooks/04_threshold.ipynb`)** — two candidates for two meanings: about 2% (near zero, as low as Metro Manila, where changes become hard to measure) and about 8–10% (too little room to match the national fall of 8.4 points, 2021–2025). The floor comes from measuring the fall in points; the share fallen is similar at every starting level. Chosen: "already low" = at or below the national 2028 target (9%, the top of the 8–9% plan range). Still open: points or share fallen for the poverty axis. Near-zero 2025 rates: the PSA table marks Aklan, Nueva Ecija, Zamboanga Sibugay, Ilocos Norte and Pateros as "*" (below 0.05%) with a blank coefficient of variation. Checked in the PSA 2025 report (Tables 2a and 15): the "*" is official, and the PSA places Aklan and Zamboanga Sibugay in its lowest-poverty group; still statistically surprising (Zamboanga Sibugay's towns were 22–33% in 2023), so flag rather than feature. Reference points found: no official "low poverty" cut-off; World Bank treats extreme poverty at or below 3% as ended; the national plan targets 8–9% by 2028; national poverty was 9.7% in 2025.
- **Reasons ("why")** — data-backed: industry mix (shift-share), population versus output per person, starting point. Hand-written context notes for headline places only (foreign investment, infrastructure, policy). Wording: "driving", not "causing".
- **Part B** — epilogue: does public money follow progress and need?
- **Intention sentence and subtitle** — TODO (Ali), from the drafts: explores progress beyond Metro Manila and Cebu as a first look, not an investment verdict.

**Data caveats (found 2026-12-14; to flag on the site):**
- Poverty 2025 below 0.05% ("*") for Aklan, Nueva Ecija, Zamboanga Sibugay, Ilocos Norte and Pateros (San Juan every year): official PSA values (Tables 2a and 15) but statistically surprising; keep, flag, and keep them out of cards.
- Makati and Taguig: barangays moved between them, so population and GDP per person jump in 2020 and Taguig's GDP in 2022.
- GDP per person in Makati (₱4.3M), Pasay and San Juan: output is counted where people work, not where they live.
- GDP-based population against the census: Maguindanao del Norte +23% (2020, province split), Basilan −13% and Lapu-Lapu +11% (2024).
- Flood risk 0% for small islands (Batanes, Catanduanes, Camiguin, Romblon, Biliran, Marinduque, Dinagat, Southern Leyte): likely the flood map misses small islands, not a real zero.
- Mandaluyong average family income −28.5% in 2021, back in 2023: COVID plus a small survey sample.
- Income by tenths dips slightly in 145 place-years: tenths are probably ranked by income per person while values are family income.

**Scoring:**
| Criterion | A. Beyond Manila (present) | B. Next growth story | C. Three chapters |
|---|---|---|---|
| Sparks curiosity | 4 | 4 | 5 |
| Data answers it honestly today | 4 | 2 | 3 |
| Work left | 4 | 2 | 2 |
| Story with tension | 3 | 4 | 5 |

**Runners-up:**
- A. Beyond Manila: present-only discovery tour; becomes chapter 1.
- B. Where's the next growth story: future-led; becomes chapter 2 as momentum signals.

**Parked:**
- Still the sick man of Asia? Needs cross-country data (Vietnam, Indonesia, Thailand).
- Booming but exposed: growth versus flood and storm risk, could sit inside chapter 1 or 2.
- What changed back home: personal lens for Filipinos abroad.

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
