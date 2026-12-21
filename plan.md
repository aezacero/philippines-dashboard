# Philippines Dashboard: Part A plan

## Goal
A story site, *Mapping Philippine Progress*, answering one question: **which places in the Philippines are progressing, and which are falling behind?** Three chapters tell the story; map tools let readers explore on their own.

**Done when:** after 30 seconds, someone new can name one place that is progressing, one that is falling behind, and roughly why.

## Context
- **Readers:** Filipinos and anyone curious about the economy. Also a first look for business scouting, not an investment verdict.
- **Who does what:** Ali does the analysis and writes the story's words; Claude builds the site.
- **Learning goal:** turning vague words into metrics, and explaining what drives the numbers.
- **Stack:** Python, uv, pandas, GeoPandas, Streamlit, Plotly. Live at https://philippines-explorer.streamlit.app/ (deploys from `main`).
- **Data:** PSA GDP for 117 places (2018–2025), poverty (2018, 2021, 2023, 2025; standard errors from 2021), population (2015, 2020, 2024), family income, GDP by industry. HDX map boundaries and flood exposure by province.
- No deadline.

## Scope
**In:** the 117 provinces and large cities; a landing question, three chapters, and Explore, Places and Compare; data caveats where they apply.

**Out for now:** Part B (the budget surprise; becomes the epilogue, with its own plan), town-level detail, typhoons, tourism, news, cross-country comparisons, forecasts.

## Design decisions
| Decision | Why | Rejected |
|---|---|---|
| Story first ("The story": Overview, chapters), tools second ("Explore yourself": Explore, Places, Compare) | Readers asked for a message and a flow | Only tools, findings spread evenly |
| **Progressing = a 2×2.** Axes: GDP per person growth since 2019, and poverty fall in points 2021–2025, each against the national rate. Groups: inclusive progress, growth without inclusion, inclusive but slow, falling behind; ranked by distance from the lines | Two yes/no questions anyone can check; keeps growth without inclusion visible | One weighted score: weights can't be defended |
| A progress index (0–100, the average of each place's percentile on the two axes) as a secondary number, ranked out of 108 (flagged places and those without poverty data left out); already-low places with no clear rise count as matching the national poverty fall | Gives a "ranks 37th of 108" hook without contradicting the groups; without the already-low rule, Baguio (inclusive progress) scored 26 | A separate score with its own measures; leaving already-low places out (a third of the map, mostly the best-known places, unranked) |
| National rate as the benchmark | "Faster than the country" is easy to read | Median of the 117 places |
| "Consistently" = GDP per person growth above the national rate in at least 3 of the 5 years from 2021 to 2025 (`notebooks/05_progress.ipynb`) | 2020 is a free pass: 65% of places beat the country because Metro Manila collapsed, against about 50% in other years. A majority of the normal years keeps one lucky year or one bad year from deciding it; every place that passed 4 of 6 still passes | No rule (one big year carries the average); every year (6 places pass); 4 of 6 including 2020; 3 in a row (one dip resets the streak); 3 of any 5-year window and 2 of any 3 (each extra window is another chance to pass; 2 of 3 is close to a coin toss); the last 3 years (that is chapter 2's momentum) |
| Poverty fall in points; at or below 9% is "already low" | Points read naturally; 9% is the 2028 national target, below it there is little room to fall (`04_threshold`) | Share fallen; a 2% or 10% cut-off |
| A poverty change inside the 95% margin = "no clear change" | Poverty comes from a survey | Count every change |
| GDP from 2019, poverty from 2021; 2018 poverty as context only | Skips the 2021 rebound; every poverty change can be tested | One window for both |
| Momentum = GDP per person growth in 2023–2025 against 2021–2023, minus the country's own change (`notebooks/05_progress.ipynb`); shown next to 2021–2023 growth | Past growth predicted later growth poorly in the EDA. Both windows come after COVID: against 2019–2025, momentum mostly measured the 2020 crash (−0.81 with the 2019–2021 drop) and repeated chapter 1 (−0.59 with long-run growth); now 0.18. Fast rebounders cooling down still look like slowing, hence 2021–2023 growth beside it. Makati, Taguig and the five 2025 "*" poverty places are left out of the ranking (`src/momentum.py`) | A forecast; the average since 2019 (mostly COVID bounce back); a ratio (blows up near zero growth) |
| Reasons from the data: industry mix (shift-share), population vs output per person, starting point; hand-written notes for headline places only. Say "driving", not "causing" | The data shows what moved with the change, not cause | Investment and policy: no data by place |
| Known data problems live in one list (`CAVEATS` in `src/tables.py`): noted on Places and Compare, listed on Sources, kept out of the cards | One place to add a caveat | Notes scattered by hand |
| Poor = % below the poverty line; crowded = people per km² | Official, with margins / published by PSA | GDP per person; "overpopulated" |
| Map key = boundary codes in `src/place_codes.csv` | PSA and the map spell names differently | Joining on names |
| GDP in constant 2018 prices | Growth isn't inflation | Current prices |
| Log color scale in one hue for GDP and crowding; same range every year | Makati would wash out the rest; a color always means the same amount | Ordinary scale; rescaling yearly |
| Compare marks the lowest poverty only when the gap beats the margin | City estimates are noisy | Always mark it |
| Tropical modern look, light and dark | Upbeat and distinctive | One locked theme |
| Notebooks by stage (`01_clean` → `data/interim/`, `02_eda`, `03_maps`, `04_threshold`); the app reads `data/interim/`, map shapes from `src/prepare_data.py` | Cleaning lives in one place | One notebook; a separate app cleaner |
| Public repo with the small tables and shapes; raw files stay out | Streamlit Cloud has no storage | Downloading at start-up |

## Done so far
- **Data:** 117 places matched to map shapes; tidy tables with checks for GDP, poverty, population, density, income (by tenth), industries, flood exposure, regions; price index downloaded; "already low" threshold set; 8 values checked against PSA's website.
- **Pages:** Overview (map picture, bright and trouble cards, tour, phone layout), Explore, Places, Compare, Why this matters, About, Sources.
- **Look and sharing:** tropical modern light and dark themes; live on Streamlit Community Cloud.

## Stage 1 — Ready now (M)
Nothing here waits on the analysis.

**Site**
- [x] Overview intro: title, headline question, stand-in intention sentence (TODO: replace with the final one)
- [x] Menu groups: The story, Explore yourself, About
- [x] Chapter 1 and 2 pages with "Coming soon"
- [x] Titles, units and years on every chart
- [x] Data caveats flagged where they appear; flagged places kept out of cards
- [x] Callouts: big headline number, pull quotes, takeaway line above charts (`src/story.py`)
- [x] Sources line at the bottom of every page
- [x] Check picker clicks on the live app (fixed: Explore map clicks, ranking reset, picker opens on Metro Manila; phone layout not checked)
- [x] Wikipedia photo for each place, credited (`src/fetch_photos.py` → `data/interim/photos.csv`; some author names need tidying)

**Chapter 2**
- [x] **(You)** Momentum formula in a notebook: growth in 2023–2025 against 2021–2023 (`notebooks/05_progress.ipynb`)
- [x] Chapter 2 page built from it (`src/momentum.py`, `app_pages/momentum.py`; intro and takeaway are placeholders)

**Data and words**
- [x] Values checked against PSA's website (poverty: Aklan, Ilocos Norte, Zamboanga Sibugay; GDP Iloilo 2023, GDP per person Cavite 2022, population Pampanga 2020, manufacturing share Laguna 2023, income Makati 2025)
- [ ] **(You)** Boundary mismatches: Cotabato City (poverty, no GDP), Maguindanao (no poverty before 2023), Rizal's land area, Basilan's population
- [ ] **(You)** Intention sentence and subtitle: "This site explores ___ to show ___ so that ___ can ___."

**Done when:** the Overview opens with the question, the menu shows the groups, every chart has a title, unit and year, and chapter 2 is live.

## Stage 2 — Your analysis (L)
All **(You)**, in notebooks; each piece unlocks part of Stage 3.
- [x] National benchmarks: GDP per person growth (sum of the 117 places) and the poverty fall (PSA's "PHILIPPINES" row)
- [x] **The 2×2:** each place's group and distance from the lines
- [x] Progress index (0–100)
- [x] Population vs output per person: how much GDP growth came from more people (`notebooks/05_progress.ipynb`)
- [ ] Catch-up: did poorer places grow faster?
- [x] Shift-share: what each industry added or took away, with a standout industry per place; use it in "why" lines only where the local effect is positive (`notebooks/05_progress.ipynb`)
- [ ] Family income after inflation (hint cell in `01_clean`)
- [ ] One "did you know" per chapter

**Done when:** every place has a group, an index and a growth split, the shift-share runs for all, and each answer has an **Answer:** cell.

## Stage 3 — Story built on the analysis (M)
- [ ] Chapter 1: quadrant chart, a leaderboard per group, a "why" line for top places (needs 2×2, growth split, shift-share)
- [ ] Best and weakest all-round cards (needs 2×2)
- [ ] "Progressing" view on Explore and index rank on Places (needs 2×2, index)
- [ ] Fastest-growing industry card and "What drove growth" (needs shift-share)
- [ ] Card pop-ups with a breakdown and reasons (needs shift-share)
- [ ] Income after inflation in the app (needs the income work)
- [ ] Fold Why this matters into the chapters (needs chapter 1)
- [ ] **(You)** Context notes for headline places (needs chapter 1)

**Done when:** no "Coming soon" is left, and chapter 1 explains each top place in one line.

## Stage 4 — Test and share (S)
- [ ] Show three people for 30 seconds: which place is progressing, which is falling behind, why?
- [ ] Fix the main confusion

**Done when:** two of three name both places unprompted.

## Stage 5 — Clean up the repo for public viewing (M)
Quick wins anytime; the final docs pass after Stage 3.
- [ ] **(You)** Keep `plan.md`, `ideas.md`, `CHANGELOG.md` public, move them to `docs/`, or keep them local
- [ ] **(You)** Keep or remove `.devcontainer/`
- [ ] README story-first: question, live link, screenshot, definition, data and caveats, how to run, layout
- [ ] Code licence, plus data attribution (PSA terms, HDX licences)
- [ ] GitHub description, topics and website link
- [ ] Remove dead code and drafts; one-line docstring per module
- [ ] Notebooks: drop answered TODO and hint cells, run top to bottom, keep **Answer:** cells
- [ ] Decide whether the click-through tests go in `tests/`
- [ ] Final `ruff`; check no data, secrets or personal notes are tracked

**Done when:** a stranger can understand and run the site from the README alone, and every tracked file has a reason to be there.

## Progress
| Stage | What | Status |
|---|---|---|
| Done so far | Data, pages, look, sharing | ✅ |
| 1 | Ready now | 🟡 site done; (You) final intention sentence and boundary decisions left |
| 2 | Your analysis | 🟡 threshold, benchmarks, 2×2, index, growth split and shift-share done; catch-up next |
| 3 | Story built on the analysis | ⬜ |
| 4 | Test and share | ⬜ |
| 5 | Repo clean-up | ⬜ |

Tests: checks in `01_clean.ipynb`; click-through scripts (not in the repo).

## Risks
| Risk | Early sign | Fallback |
|---|---|---|
| The site waits on the analysis and the plan loops again | Stage 2 untouched for weeks | Ship Stage 1 with "Coming soon"; do the 2×2 first |
| Boundary changes distort GDP per person | Jumps like Makati's | Flag and keep out of rankings |
| Surprising official estimates (near-zero 2025 poverty) | A place jumps groups on one value | Keep, flag, keep out of cards |
| Small poverty changes are survey noise | Wide margins | Show "no clear change" |

## Open questions
- Part B: do the budget files separate formula transfers from other national money?
