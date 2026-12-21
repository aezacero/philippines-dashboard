# Ideas

Brainstorm records, newest first. Settled decisions live in `plan.md` (Design decisions).

## 2026-12-13 — Site intention and story
**Chosen: a guided story in three chapters**, with the exploration pages kept for readers who want to dig.
- **Readers:** Filipinos and anyone curious about the economy; secondary use, a first step in finding places good for business. Before this, the site listed findings evenly with no purpose or thread.
- **Feeling:** curiosity and discovery: "did you know this province is growing fast, and here's why".
- **Landing:** title *Mapping Philippine Progress*; question "Which places in the Philippines are progressing, and which are falling behind?" The contrast with Metro Manila shows in the findings, not the headline.
- **Research question:** which places are progressing, why, and does national money follow?
- **Chapters:** (1) who is progressing or falling behind, and why; (2) who has momentum (a signal, not a forecast: past growth predicted later growth poorly); (3) epilogue, Part B: who gets more national money than expected for their size. Unfinished chapters say "Coming soon".
- **Progressing:** economic growth (total GDP and GDP per person, both shown) plus poverty falling, consistently. Falling behind: below the national rate. Combined as a 2×2 of groups, not a weighted score (details in `plan.md`). Total GDP explains the "why" (more people vs more output per person).
- **Reasons:** industry mix (shift-share), population vs output per person, starting point; hand-written notes (investment, infrastructure, policy) for headline places only. Say "driving", not "causing".
- **MVP:** landing intro plus chapter 1 from the current cards and the shift-share.
- **Riskiest assumption:** that the "why" can be read from the data. Test: shift-share for three bright spots; does each give a readable one-line reason?
- **Intention sentence and subtitle:** TODO (Ali). Drafts lean on: progress beyond Metro Manila and Cebu, a first look, not an investment verdict.

**"Already low" poverty (`notebooks/04_threshold.ipynb`):**
- Two meanings in the data: ~2% (near zero, as low as Metro Manila, changes hard to measure) and ~8–10% (too little room to match the national fall of 8.4 points, 2021–2025).
- The floor comes from measuring in points; the share fallen is similar at every starting level.
- No official cut-off. References: World Bank treats extreme poverty ≤3% as ended; the national plan targets 8–9% by 2028; national poverty was 9.7% in 2025.
- **Chosen: 9%**, the top of the 2028 target. Still open: points or share fallen on the poverty axis.

**Data caveats (2026-12-14):** now in `CAVEATS` in `src/tables.py`, shown on Places, Compare and Sources, and kept out of the cards.
- Poverty below 0.05% ("*") in 2025 for Aklan, Ilocos Norte, Nueva Ecija, Pateros and Zamboanga Sibugay (San Juan every year). Official (PSA 2025 report, Tables 2a and 15) but surprising: Zamboanga Sibugay's towns were 22–33% in 2023.
- Makati and Taguig: barangays moved, so population and GDP per person jump in 2020, Taguig's GDP in 2022.
- GDP per person very high in Makati (₱4.3M), Pasay and San Juan: output counted where people work.
- PSA's population vs the census: Maguindanao del Norte +23% (2020, split), Basilan −13% and Lapu-Lapu +11% (2024).
- Flood risk 0% for eight small islands (Batanes, Biliran, Camiguin, Catanduanes, Dinagat, Marinduque, Romblon, Southern Leyte): the flood map likely misses them.
- Mandaluyong income −28.5% in 2021, back by 2023: COVID plus a small sample.
- Income tenths dip in 145 place-years: tenths are probably ranked by income per person, while values are family income.

**Scoring:**
| Criterion | A. Beyond Manila | B. Next growth story | C. Three chapters |
|---|---|---|---|
| Sparks curiosity | 4 | 4 | 5 |
| Data answers it honestly today | 4 | 2 | 3 |
| Work left | 4 | 2 | 2 |
| Story with tension | 3 | 4 | 5 |

**Runners-up:** A (present-day discovery tour) became chapter 1; B (where's the next growth story) became chapter 2.

**Parked:** still the sick man of Asia? (needs other countries' data); booming but exposed (growth vs flood and storm risk); what changed back home (for Filipinos abroad).

## 2026-12-11 — Philippines growth and budget dashboard
**Chosen:** a map dashboard of which places are booming, poor or crowded (Part A), then a model flagging places that get more or less national money than expected (Part B).
- **Problem:** coverage focuses on Manila and Cebu; the figures sit in separate PSA and local-government tables. First user Ali, then curious non-experts.
- **Solution:** Part A, separate switchable views of GDP, poverty and population instead of one "best city" score. Part B, surprise = actual − expected national money, as a map layer.
- **MVP:** Part A with GDP, poverty and population for provinces and large cities.
- **Riskiest assumption (Part B):** national money outside the formula can be measured per place. Test: do local budget files separate the formula transfer, and do a few places match official figures?
- **Data:** PSA OpenSTAT (GDP 2018–2025, poverty, population); third-party local budget compilations (1992–2025, ~1,700 places; unvalidated, no recognised licence).
- **Success:** Part A, a viewer names a booming, a poor and a crowded place beyond Manila and Cebu. Part B, error on held-out places against a population-only baseline.
- **Working definitions then:** booming = growing now and since 2019, shown separately; crowded = people per km²; budget surprise = unusually high national money, with high local tax income counted as explained; model inputs population, land area, city or town (poverty kept out and compared afterwards).
- **Runner-up:** growth forecast, dropped: only 3 of the 20 fastest growers in 2022–23 stayed top 20 in 2024–25.
- **Parked:** storm and flood risk layer; flood spending vs flood risk; tourism; news per place.
