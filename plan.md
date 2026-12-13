# Philippines Dashboard: Part A plan

## Goal
A map dashboard showing which parts of the Philippines are booming, progressing, poor or crowded, beyond Manila and Cebu.

**Done when:** after 30 seconds, someone who hasn't seen it can name one place that is richer than they thought and one that is progressing a lot.

## Context & constraints
- **Timeline:** personal project, no deadline assumed.
- **Stack:** Python, uv, pandas, GeoPandas, Streamlit, Plotly.
- **Data:**
  - PSA OpenSTAT API: GDP for 117 places (2018–2025), poverty (2018, 2021, 2023), population (2010, 2015, 2020, 2024) and density.
  - HDX `cod-ab-phl`: map boundaries.
- **Learning goal:** joining datasets by place, and turning vague words into metrics.

## Scope
**In**
- The 117 provinces and large cities with GDP figures
- Four views: booming, progressing, poor, crowded
- A page for each place, with year-on-year charts and side-by-side comparison

**Out (for now)**
- Town-level detail
- Local budgets and the budget-surprise model (Part B)
- Typhoon risk, tourism, news
- Growth prediction
- A single "best city" score

## Design decisions
| Decision | Why | Rejected |
|---|---|---|
| 117 places | Complete map, no blank areas | Town level: no GDP data |
| Separate views | Disagreements between views are the story | One blended score hides them |
| Streamlit | All Python, quick to share | JavaScript web app: more to learn at once |
| Booming has two parts. **Economic boom:** total GDP growth after inflation, and population growth. **Inclusive improvement:** the fall in poverty, and the income growth of the poorest 40% of families | Based on established economics: places people move to grow in output and population (Rosen–Roback, Glaeser 1995), and growth counts as inclusive when it reaches poor people (Kakwani & Pernia 2000; the World Bank's bottom-40% "shared prosperity" measure). Average income can rise because only the rich get richer | GDP growth alone: ignores whether families benefit. Causes such as industry, flood risk or crowding in the definition: they would then "explain" booming by construction |
| Poor = % of people below the poverty line | Official measure, with error margins | GDP per person: not household income |
| Crowded = people per km² | Published by PSA | "Overpopulated": no agreed cutoff |
| Boundary-file codes as the map key, stored in `src/place_codes.csv` | PSA and the map spell names differently | Joining the map on names |
| GDP shown in constant 2018 prices | Changes over time aren't just inflation | Current prices: only fair within one year |
| Log color scale for GDP and crowding, in one hue from light to dark | Makati and Manila would wash out everywhere else; GDP per person only goes one way, so it needs no middle color | Ordinary scale; red→blue→gold, which read as good vs bad and made the top bar look highlighted |
| Compare marks the lowest poverty rate only when the gap beats the margin of error | City estimates are noisy; 0.0% vs 0.8% may be chance | Always mark the lowest |
| Tropical modern look, with light and dark versions | Upbeat and distinctive, and readers can pick a background | Editorial almanac (serif on warm paper); one locked theme |
| Same color range every year | A color always means the same amount | Rescaling each year |
| Notebooks split by stage: `01_clean` saves tidy tables to `data/interim/`, `02_eda` asks the questions, `03_maps` draws maps | Cleaning stays separate from the questions, and every question reads the same tables | One notebook for cleaning and questions: grew hard to follow |
| Dashboard reads the tidy tables in `data/interim/`, made by `01_clean`; only the map shapes still come from `src/prepare_data.py` | Cleaning lives in one place | A separate cleaning script for the app: the same cleaning twice |
| An Overview page: bright-spot and trouble-spot cards (blue and orange) that set the map's own controls, the map with its controls above it, and a breakdown of the chosen place with its rank among cities or provinces. About, Why this matters and Sources get their own pages | A visitor starts from a finding and keeps exploring from there, without the page jumping | Layers in a sidebar (took space, distracting captions); a separate Findings page next to a Map page; national totals as headline numbers |
| Public GitHub repo with the small cleaned tables (`data/interim/`, 1.7 MB) and map shapes (1.1 MB) committed; raw files stay out | Streamlit Community Cloud runs the app from the repo and has no storage of its own | Downloading the data when the app starts: slower and breaks if PSA's site changes |

## CP1 — First map (M) ✅
One dataset, all the way to the screen.
- [x] Set up the project folder and dependencies
- [x] Download GDP per person and save the raw file unchanged
- [x] Download the boundaries and build one shape for each of the 117 places, cutting large cities out of their provinces
- [x] **(You)** Build the table matching PSA place names to map codes
- [x] Show GDP per person on a Streamlit map

**Done when:** the app runs locally, all 117 places are colored, and none are unmatched.

## CP2 — One clean table (M)
- [x] Add total GDP, poverty, population and density
- [ ] **(You)** Decide what to do where tables disagree on boundaries
  - Cotabato City has a poverty rate but no GDP of its own, so it isn't on the map
  - The Maguindanao provinces have no poverty rate before 2023, and San Juan has none after 2018
  - PSA's land area doesn't match the map for some places (Rizal: 988 vs about 1,680 km²)
  - The population behind GDP differs from the census (Basilan 2024: 13% lower)
- [x] Add checks: 117 places, no duplicates, missing values listed
- [ ] Compare five values with PSA's website

**Done when:** one table covers all 117 places, checks pass, and five values match PSA's website.

## CP3 — The four views (M)
- [ ] **(You)** Write each booming measure as a formula in `02_eda.ipynb`, and choose one period for all four
- [x] Download poverty and family income for 2018–2025, including income by tenth of families
- [ ] Adjust income for inflation with each province's consumer price index
- [x] Count poverty as falling only when the change is larger than its error margin (in the findings cards; the map's change view still shows every change)
- [x] Add a view switcher and top-10 and bottom-10 lists (GDP per person, poverty and crowding so far)
- [ ] Add booming and progressing to the switcher
- [x] Flag misleading values (Makati and Taguig)

**Done when:** you can switch between four views and explain why the top place in each one ranks first.

## CP4 — Explore and compare (M)
- [x] Choose a place to see its trends and year-on-year changes
- [x] Compare up to four places side by side
- [x] **(You)** Pick the opening surprise: four bright-spot and five trouble-spot cards. The "richer than Cebu City" card was dropped

**Done when:** you can compare Iloilo, Cagayan de Oro and Cebu City without touching code.

## CP5 — 30-second test and sharing (S)
- [ ] Add titles, units, sources and data years to every chart (sources and data issues have their own page)
- [ ] Add a "How to use" section to the dashboard
- [ ] Show it to three people for 30 seconds and ask what surprised them
- [ ] Fix the main thing that confused them
- [x] Put it online: public repo, deployed on Streamlit Community Cloud as *Mapping Philippine Progress*

**Done when:** at least two of the three name a richer or progressing place unprompted.

## CP6 — Redesign: from foundations to polish (L)
Overview as an executive summary, depth on demand. Each phase leaves the live app working.

### Phase 1: Foundations (data and analysis)
- [x] Add each place's region (Region I to BARMM) to `places.csv`, from the first 7 characters of its map code
- [ ] Adjust family income for inflation with each province's consumer price index
  - [x] Download PSA's yearly price index (2018 = 100) to `data/raw/psa/prices.csv`
  - [ ] **(You)** Clean it and divide income by it in `01_clean` (hint cell ready)
- [ ] **(You)** Split each place's growth into what each industry added or took away (shift-share), in `02_eda.ipynb`
- [ ] **(You)** Write the overall performance score: GDP growth, population growth, fall in poverty, poorest 40%'s income

### Phase 2: Structure (pages and navigation)
- [x] Places page: pick a place from a list filtered by region (regions in Region I, II, III… order)
- [x] Pick a place by clicking the map: a "Pick on the map" drop-down on Places and Compare; click the place itself (clicks not yet checked in a real browser)
- [x] Breakdown: figures with ranks, region, flood risk, industries, trends
- [ ] Add what drove growth, once the shift-share is done (a "Coming soon" note holds its place in the breakdown)
- [x] Compare 2–3 places in a table: aspects as rows, places as columns, best of each row in green (poverty only when the gap is bigger than the margin of error)
- [x] The chosen place carries over between Places, Compare and back
- [x] Explore page: the current map with all its controls; cards and links from other pages open it

### Phase 3: Story (Overview as an executive summary)
- [x] Fixed map in the center drawn as a picture, with cards on both sides and lines from each card to its place; Bright spots and Trouble spots each have their own set of cards
- [ ] The 8 cards on each side
  - [x] Bright: Manila's share, total economy, fastest-growing economy, richest beyond Manila, biggest drop in poverty, poorest families catching up
  - [x] Trouble: slowest economy, poorest place, poverty went up, poorest families fell behind, losing people, lowest output per person, most exposed to floods
  - [ ] **(You)** Best and weakest all-round performer, from the score (gray "Coming soon" cards for now)
  - [ ] **(You)** Fastest-growing industry, from the shift-share (gray "Coming soon" card for now)
- [x] Each finished card opens its finding on the Explore map, with its place's breakdown below (buttons under the picture, since the picture itself can't be clicked)

### Phase 4: Polish (look and feel)
- [x] Restyle as **tropical modern**: clean but distinctive, not a generic dashboard. A characterful grotesque font, a sun mark, solid color blocks from the flag used with restraint, matching map colors
- [x] Light and dark versions (Streamlit's `[theme.light]` and `[theme.dark]`), switched from the app's settings menu; pick a softer background than pure white for light; for dark, a near-black blue (`#060a14`), darker than the old `#0b1220`
- [x] Color-block cards: drawn inside the Overview picture (blue for bright, coral for trouble, white text), so no CSS is needed
- [x] Place header: the place's silhouette, large and faint, behind its name and figures, with a small country map marking where it is (on Places and Explore)
- [x] Phone layout: on narrow screens the Overview shows the map with numbered markers and the cards stacked below (a small CSS rule picks the version)
- [x] Tour with drawings of the app and arrows instead of paragraphs of text
- [ ] Photos from Wikipedia for each place, credited with author and licence (draft lookup in `src/fetch_photos.py`, not in the app yet)

**Done when:** a first-time visitor gets the story from the Overview alone, and can open any place and compare it with others in two clicks.

## Progress
| CP | What | Status | Branch / PR | Tests |
|---|---|---|---|---|
| CP1 | First map | ✅ done | `main` | none in repo |
| CP2 | One clean table | 🟡 in progress | `main` | checks inside `01_clean.ipynb` |
| CP3 | The four views | 🟡 in progress: booming formula next | `main` | click-through script, not in repo |
| CP4 | Explore and compare | 🟡 in progress: compare and breakdown done | `main` | click-through script, not in repo |
| CP5 | 30-second test and sharing | 🟡 in progress: online, not yet tested on people | `main` | – |
| CP6 | Redesign: foundations to polish | 🟡 in progress: all design done; income after inflation, shift-share and score are yours | `main` | click-through scripts, not in repo |

## Risks
| Risk | Early sign | Fallback |
|---|---|---|
| Map shapes don't match the 117 places | Blank or double-counted areas in CP1 | Start with regions and add places gradually |
| Boundary changes distort GDP per person | Extreme jumps, like Makati's +153% | Flag the place and leave it out of rankings |
| "Richer" is misread as household wealth | Testers talk about salaries | Label it "GDP per person" and show poverty beside it |
| Small poverty changes are only survey noise | Wide error margins | Show "no clear change" |

## Open questions
- What poverty rate counts as "low"? Suggested start: 10%.
- For Part B: do the budget files separate formula transfers from other national money?
