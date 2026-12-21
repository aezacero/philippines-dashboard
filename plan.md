# Philippines Dashboard: Part A plan

## Goal
A story site, *Mapping Philippine Progress*, that answers one question: **which places in the Philippines are progressing, and which are falling behind?** It is told in three chapters, with map tools for readers who want to explore on their own.

**Done when:** after 30 seconds, someone who hasn't seen it can name one place that is progressing and one that is falling behind, and say roughly why.

## Context & constraints
- **Timeline:** personal project, no deadline.
- **Readers:** Filipinos and anyone curious about the economy; a first look for people scouting places for business, not an investment verdict.
- **Stack:** Python, uv, pandas, GeoPandas, Streamlit, Plotly; deployed from the public repo on Streamlit Community Cloud.
- **Data:**
  - PSA: GDP for 117 places (2018–2025), poverty with standard errors (2018, 2021, 2023, 2025; no standard errors for 2018), population (2015, 2020, 2024) and density, family income, GDP by industry.
  - HDX `cod-ab-phl`: map boundaries. Flood exposure by province.
- **Learning goal:** turning vague words into metrics, and explaining what drives the numbers.
- **Who does what:** Ali does the analysis and writes the story's words; Claude builds the site.

## Scope
**In**
- The 117 provinces and large cities with GDP figures
- A landing question, three story chapters, and the Explore, Places and Compare tools
- Data caveats shown where they apply

**Out (for now)**
- Part B, the budget surprise: it becomes the story's epilogue and gets its own plan later
- Town-level detail
- Typhoon risk, tourism, news, the "sick man of Asia" comparison with other countries
- Forecasts: chapter 2 shows momentum, not predictions

## Design decisions
| Decision | Why | Rejected |
|---|---|---|
| 117 places | Complete map, no blank areas | Town level: no GDP data |
| Story first, tools second: the landing question, three chapters ("The story"), then Explore, Places and Compare ("Explore yourself") | Readers asked for a message and a flow; the tools stay for those who want to dig | Only the tools, with findings spread evenly across pages |
| **Progressing = a 2×2 of groups.** Axes: GDP per person growth since 2019, and the poverty fall in points from 2021 to 2025, each against the national rate. Groups: inclusive progress, growth without inclusion, inclusive but slow, falling behind; places ranked within each group by distance from the lines | Two yes/no questions anyone can check; keeps "growth without inclusion" visible | One weighted score: the weights can't be defended, and it hides the growth-without-inclusion places |
| A progress index (0–100, the average of each place's percentile on the two axes) as a secondary number, ranked out of 108 (flagged places and those without poverty data left out); already-low places with no clear rise count as matching the national poverty fall | Gives a "ranks 37th of 108" hook without contradicting the groups; without the already-low rule, Baguio (inclusive progress) scored 26 | A separate score with its own measures; leaving already-low places out (a third of the map, mostly the best-known places, unranked) |
| The national rate as the benchmark for both progressing and falling behind | Easy to read: "faster than the country" | The median of the 117 places |
| "Consistently" = GDP per person growth above the national rate in at least 3 of the 5 years from 2021 to 2025 (`notebooks/05_progress.ipynb`) | 2020 is a free pass: 65% of places beat the country because Metro Manila collapsed, against about 50% in other years. A majority of the normal years keeps one lucky year or one bad year from deciding it; every place that passed 4 of 6 still passes | No rule (one big year carries the average); every year (6 places pass); 4 of 6 including 2020; 3 in a row (one dip resets the streak); 3 of any 5-year window and 2 of any 3 (each extra window is another chance to pass; 2 of 3 is close to a coin toss); the last 3 years (that is chapter 2's momentum) |
| Poverty fall in percentage points; places at or below 9% poverty are labelled "already low" | Points read naturally ("5 fewer poor people per 100"); 9% is the national 2028 target, and below it a place has little room to fall (`notebooks/04_threshold.ipynb`) | Share fallen; a 2% or 10% cut-off |
| A poverty change within the 95% margin of error counts as "no clear change" | Poverty comes from a survey; small changes can be sampling luck | Count every change |
| GDP from 2019 (before COVID), poverty from 2021 (first year with standard errors); 2018 poverty shown as long-run context | Avoids measuring the 2021 rebound as growth, and every poverty change can be tested | One window for both: 2018 has no margins, 2021 GDP is a rebound |
| Momentum = GDP per person growth in 2023–2025 against 2021–2023, minus the country's own change (`notebooks/05_progress.ipynb`); shown next to 2021–2023 growth | Past growth predicted later growth poorly in the EDA. Both windows come after COVID: against 2019–2025, momentum mostly measured the 2020 crash (−0.81 with the 2019–2021 drop) and repeated chapter 1 (−0.59 with long-run growth); now 0.18. Fast rebounders cooling down still look like slowing, hence 2021–2023 growth beside it | A forecast; the average since 2019 (mostly COVID bounce back); a ratio (blows up near zero growth) |
| Reasons from the data: industry mix (shift-share), population vs output per person, starting point; hand-written context notes for headline places only. The text says "driving", not "causing" | The data shows what moved with the change, not proof of cause | Foreign investment and policy: no data by place |
| Poor = % of people below the poverty line | Official measure, with error margins | GDP per person: not household income |
| Crowded = people per km² | Published by PSA | "Overpopulated": no agreed cutoff |
| Boundary-file codes as the map key, stored in `src/place_codes.csv` | PSA and the map spell names differently | Joining the map on names |
| GDP shown in constant 2018 prices | Changes over time aren't just inflation | Current prices: only fair within one year |
| Log color scale for GDP and crowding, in one hue from light to dark | Makati and Manila would wash out everywhere else | Ordinary scale; red→blue→gold |
| Compare marks the lowest poverty rate only when the gap beats the margin of error | City estimates are noisy | Always mark the lowest |
| Tropical modern look, with light and dark versions | Upbeat and distinctive | Editorial almanac; one locked theme |
| Same color range every year | A color always means the same amount | Rescaling each year |
| Notebooks split by stage: `01_clean` saves tidy tables to `data/interim/`, `02_eda` asks the questions, `03_maps` draws maps, `04_threshold` sets the "already low" cut-off | Every question reads the same tables | One notebook for everything |
| Dashboard reads the tidy tables in `data/interim/`; only the map shapes come from `src/prepare_data.py` | Cleaning lives in one place | A separate cleaning script for the app |
| Public GitHub repo with the small cleaned tables and map shapes committed; raw files stay out | Streamlit Community Cloud has no storage of its own | Downloading the data when the app starts |

## Done so far
- **Data:** 117 places matched to map shapes; GDP, poverty (2018–2025, with standard errors), population, density, family income and income by tenth, GDP by industry, flood exposure and regions in tidy tables with checks; yearly price index downloaded; misleading Makati and Taguig values flagged; the "already low" threshold investigated.
- **Pages:** Overview (map picture with bright and trouble cards, phone version, tour), Explore (map with layers, views, years, top and bottom lists), Places (pick from a list or the map, breakdown with ranks, region, flood risk, industries, trends, silhouette header), Compare (2–3 places, best of each row marked), Why this matters, About, Sources.
- **Look:** tropical modern style in light and dark, color-block cards, phone layout.
- **Sharing:** online on Streamlit Community Cloud.

## Stage 1 — Ready now (M)
Nothing here waits on the analysis.

**Site**
- [ ] Landing intro on the Overview: title, headline question and intention sentence (placeholder until Ali writes it)
- [ ] Menu groups: "The story" (Overview, chapter 1, chapter 2), "Explore yourself" (Explore, Places, Compare), and About, Why this matters, Sources
- [ ] Chapter 1 and chapter 2 pages with "Coming soon" placeholders
- [ ] Callout styles: one big headline number, pull quotes, a takeaway line above charts
- [ ] Sources line at the bottom of every page
- [ ] Titles, units and data years on every chart
- [ ] Flag data caveats where the place or measure appears (list in `ideas.md`, 2026-12-14); keep flagged places out of cards
- [ ] Check picker clicks on the live app
- [ ] Photos from Wikipedia for each place, credited with author and licence (draft lookup in `src/fetch_photos.py`)

**Chapter 2: momentum**
- [x] **(You)** Write the momentum formula in a notebook: growth in 2023–2025 against 2021–2023 (`notebooks/05_progress.ipynb`)
- [ ] Build the chapter 2 page from it

**Data and words**
- [ ] Compare five values with PSA's website (three poverty values matched on 2026-12-14: Aklan, Ilocos Norte, Zamboanga Sibugay)
- [ ] **(You)** Decide what to do where tables disagree on boundaries: Cotabato City (poverty but no GDP), the Maguindanao provinces (no poverty before 2023), Rizal's land area, Basilan's population
- [ ] **(You)** Intention sentence and subtitle: "This site explores ___ to show ___ so that ___ can ___."

**Done when:** the Overview opens with the question and intro, the menu shows the story and explore groups, every chart has a title, unit and year, and chapter 2 is live.

## Stage 2 — Your analysis (L)
All **(You)**, in notebooks. Each piece unlocks part of Stage 3.
- [x] National benchmarks: national GDP per person growth (sum of the 117 places) and the national poverty fall (PSA's "PHILIPPINES" row)
- [x] **The 2×2 groups:** each place's group and its distance from the lines, using the rules in Design decisions
- [x] The progress index (0–100) from the same two axes
- [ ] Population vs output per person: how much of each place's GDP growth came from more people
- [ ] Catch-up check: did places that started poorer grow faster?
- [ ] Shift-share: what each industry added to or took from each place's growth
- [ ] Family income after inflation (price index downloaded; hint cell ready in `01_clean`)
- [ ] One "did you know" finding per chapter

**Done when:** every place has a group, an index and a growth split, the shift-share runs for all places, and each answer has an **Answer:** cell.

## Stage 3 — Story built on the analysis (M)
Each item names what it waits for.
- [ ] Chapter 1 page: quadrant chart, a leaderboard for each group, and a "why" line for the top places (needs the 2×2, the growth split and the shift-share)
- [ ] Best and weakest all-round cards on the Overview (needs the 2×2)
- [ ] "Progressing" view on Explore, and the index rank on Places (needs the 2×2 and the index)
- [ ] Fastest-growing industry card, "What drove growth" in the breakdown (needs the shift-share)
- [ ] Each card opens a pop-up with a detailed breakdown and its reasons (needs the shift-share)
- [ ] Income after inflation in the app, replacing the "before inflation" captions (needs the income work)
- [ ] Fold Why this matters into the chapters as their "why it matters" lines (needs chapter 1)
- [ ] **(You)** Hand-written context notes for the headline places (needs chapter 1's list)

**Done when:** no "Coming soon" note is left, and chapter 1 explains each top place in one line.

## Stage 4 — Test and share (S)
- [ ] Show it to three people for 30 seconds and ask which place is progressing, which is falling behind, and why
- [ ] Fix the main thing that confused them

**Done when:** at least two of the three name a progressing and a falling-behind place unprompted.

## Stage 5 — Clean up the repo for public viewing (M)
No dependencies: quick wins can start anytime, but the final pass on the docs comes after Stage 3, so they describe the finished site.

**Decide what is public**
- [ ] **(You)** Working notes: keep `plan.md`, `ideas.md` and `CHANGELOG.md` public, move them to a `docs/` folder, or keep them local only (untracked)
- [ ] **(You)** Keep or remove `.devcontainer/`

**Front page**
- [ ] Rewrite `README.md` story-first: the headline question, the live link, a screenshot, how "progressing" is defined, data and caveats, how to run it, the folder layout
- [ ] Licence for the code, and data attribution that follows PSA's terms of use and the HDX licences
- [ ] GitHub repo description, topics and website link

**Code and notebooks**
- [ ] Remove dead code and drafts (for example `src/fetch_photos.py` if photos stay out), and check every module has a one-line docstring
- [ ] Notebooks: drop empty TODO and hint cells once answered, check each runs top to bottom, keep the **Answer:** cells
- [ ] Decide whether the click-through test scripts go in the repo as `tests/`
- [ ] Final `ruff` pass, and a check that no data files, secrets or personal notes are tracked

**Done when:** a stranger can open the repo, understand what the site shows and how to run it from the README alone, and every tracked file has a reason to be there.

## Progress
| Stage | What | Status | Branch / PR | Tests |
|---|---|---|---|---|
| Done so far | Data, pages, look, sharing | ✅ done | `main` | checks in `01_clean.ipynb`; click-through scripts, not in repo |
| Stage 1 | Ready now | 🟡 momentum formula done | `claude/parts-1-2-ideas-a5c424` | – |
| Stage 2 | Your analysis | 🟡 threshold, benchmarks, 2×2 and index done; growth split next | `claude/parts-1-2-ideas-a5c424` | – |
| Stage 3 | Story built on the analysis | ⬜ not started | – | – |
| Stage 4 | Test and share | ⬜ not started | – | – |
| Stage 5 | Clean up the repo for public viewing | ⬜ not started | – | – |

## Risks
| Risk | Early sign | Fallback |
|---|---|---|
| The site waits on the analysis and the plan loops again | Stage 1 done, Stage 2 untouched for weeks | Ship Stage 1 with "Coming soon" chapters; do the 2×2 before anything else in Stage 2 |
| Boundary changes distort GDP per person | Extreme jumps, like Makati's | Flag the place and leave it out of rankings |
| Surprising official estimates (near-zero 2025 poverty) | A place jumps groups on one value | Keep the official value, flag it, keep it out of cards |
| Small poverty changes are only survey noise | Wide error margins | Show "no clear change" |

## Open questions
- For Part B: do the budget files separate formula transfers from other national money?
