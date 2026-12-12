import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.charts import (
    BOUNDARY_CHANGES,
    GROUP_OF,
    INDUSTRY_GROUPS,
    MEASURES,
    PLACE_COLORS,
    Measure,
    calculate_growth,
    draw_change,
    draw_industry_map,
    draw_industry_shares,
    draw_map,
    draw_ranking,
    draw_trend,
    find_biggest_industries,
    growth_measure,
)
from src.tables import (
    Headline,
    build_flood_risk,
    build_industries,
    build_measures,
    find_headlines,
)

ROOT = Path(__file__).parent
INTERIM = ROOT / "data" / "interim"
SHAPES = ROOT / "data" / "processed" / "shapes.geojson"
TABLES = ["places", "gdp", "population", "poverty", "income", "industries", "flood"]

# the map's layers, grouped by the question each one helps answer
LAYERS = {
    "Economy": ["gdp_per_person", "total_gdp"],
    "People": ["poverty_rate", "poorest_40_income", "middle_income", "density"],
    "Why": ["industry", "flood_risk"],
}
LAYER_HELP = {
    "gdp_per_person": "What a place produces per resident",
    "total_gdp": "The size of a place's economy",
    "poverty_rate": "Share of people below the poverty line",
    "poorest_40_income": "Average yearly income of the poorest 40% of families",
    "middle_income": "Income of the families in the middle, close to the median",
    "density": "People per square km",
    "industry": "Each place's biggest industry",
    "flood_risk": "Share of people in flood-prone areas",
}
# how each profile figure is written, with a short unit
PROFILE_FORMATS = {
    "gdp_per_person": "₱{:,.0f}",
    "total_gdp": "₱{:,.1f} billion",
    "poverty_rate": "{:.1f}%",
    "poorest_40_income": "₱{:,.0f}",
    "middle_income": "₱{:,.0f}",
    "density": "{:,.0f} per km²",
}
PROFILE_MEASURES = list(PROFILE_FORMATS)
# Plotly's toolbar covers the legends
NO_TOOLBAR = {"displayModeBar": False}

SOURCES = """
| What | Years | Source |
|---|---|---|
| GDP per person | 2018–2025 | [PSA OpenSTAT](https://openstat.psa.gov.ph), *Per Capita Gross Domestic Product by Province and HUC* |
| Total GDP | 2018–2025 | [PSA OpenSTAT](https://openstat.psa.gov.ph), *Gross Domestic Product by Province and HUC* |
| Poverty rate | 2018, 2021, 2023, 2025 | [PSA OpenSTAT](https://openstat.psa.gov.ph) (2018) and [PSA poverty statistics](https://psa.gov.ph/statistics/poverty) (2021–2025, Table 2a) |
| Family income | 2018, 2021, 2023, 2025 | [PSA Family Income and Expenditure Survey](https://psa.gov.ph/statistics/income-expenditure/fies), average income by tenth of families |
| Population and crowding | 2015, 2020, 2024 | [PSA OpenSTAT](https://openstat.psa.gov.ph), *Population, Land Area and Population Density* |
| Industries | 2018–2025 | [PSA OpenSTAT](https://openstat.psa.gov.ph), *Gross Domestic Product by Industry, Province and HUC* |
| Flood risk | | [Humanitarian Data Exchange](https://data.humdata.org/dataset/philippines---risk-assessment-indicators), *Risk Assessment Indicators* by HeiGIT |
| Map shapes | | [Humanitarian Data Exchange](https://data.humdata.org/dataset/cod-ab-phl), *cod-ab-phl* |

PSA is the Philippine Statistics Authority. An HUC is a highly urbanized city.
"""

METHOD = """
- **Places:** 117 in all: 82 provinces, 34 cities and Pateros. A large city's figures are not included in its province.
- **GDP per person** is what a place produces per resident, not what residents earn.
- **Prices:** GDP uses constant 2018 prices, which remove inflation. Family income is before inflation.
- **Growth** is the average yearly change between the two years you choose. Poverty shows the total change in
  percentage points instead.
- **Poverty rate** is the share of people below the official poverty line. It comes from a survey, so small changes
  may not be real.
- **Family income:** each place's families are split into 10 groups of equal size. The poorest 40% is the average of
  the 4 poorest groups. The middle families are the 5th and 6th groups, which sit either side of the median.
- **Crowding** is people per square km of land.
- **Industry:** the map shows each place's biggest of 16 industries, colored by the group it belongs to. Shares use
  current prices, because they compare industries within one year. Industry growth is after inflation.
- **Flood risk** is the share of people living where a once-in-100-years flood would be deeper than 30 cm. It is
  calculated from the number of women, the only group counted in all the files.
"""

LIMITS = """
- **Makati and Taguig:** 10 neighborhoods moved from Makati to Taguig. GDP per person counts them from 2020 and family
  income from 2025, so growth across those years is left blank for both cities.
- **Maguindanao del Norte and del Sur** were one province until 2022, so they have no poverty or income figures before
  2023.
- **Basilan and Sulu** show poverty falls of about 37 points from 2021 to 2025, as reported by PSA. These were among
  PSA's least precise estimates.
- **Cotabato City** isn't shown, because it has no separate GDP figure.
- **Crowding may be off in some places**, such as Rizal, where PSA's land area doesn't match the map.
- **Hidden industries:** PSA hides agriculture and mining in Metro Manila.
- **Flood risk covers whole provinces**, so a city shows the figure for the province around it. Basilan, Sulu, Tawi-Tawi
  and Isabela City have no figure.
"""


# cached, so files are read again only when they change on disk, not on every click
@st.cache_data
def load_tables(modified: tuple[float, ...]) -> dict[str, pd.DataFrame]:
    places = pd.read_csv(INTERIM / "places.csv")
    return {
        "places": places,
        "measures": build_measures(INTERIM, places),
        "industries": build_industries(INTERIM, places),
        "flood_risk": build_flood_risk(INTERIM, places),
    }


@st.cache_data
def load_shapes(modified: float) -> dict:
    return json.loads(SHAPES.read_text())


def pick_colors(places: list[str]) -> dict[str, str]:
    """Give each place a color it keeps when others are added or removed."""
    colors = {p: c for p, c in st.session_state.get("colors", {}).items() if p in places}
    free = [c for c in PLACE_COLORS if c not in colors.values()]
    for place in places:
        if place not in colors:
            colors[place] = free.pop(0)
    st.session_state["colors"] = colors
    return {place: colors[place] for place in places}


def copy_state(source: str, target: str) -> None:
    st.session_state[target] = st.session_state[source]


def pick_year(years: list[int], key: str) -> int:
    """A slider and a box for the same year: changing one updates the other."""
    slider, box = f"slider_{key}", f"box_{key}"
    for widget in (slider, box):
        st.session_state.setdefault(widget, years[-1])

    slider_column, box_column = st.columns([2, 1], vertical_alignment="bottom")
    slider_column.select_slider("Year", years, key=slider, on_change=copy_state, args=(slider, box))
    box_column.selectbox("Type a year", years, key=box, on_change=copy_state, args=(box, slider))
    return st.session_state[slider]


def pick_growth_years(years: list[int], key: str) -> tuple[int, int]:
    # a headline button sets new default years and a new key, which makes a fresh slider with those years
    default = st.session_state.get(f"timeframe_default_{key}", (years[0], years[-1]))
    version = st.session_state.get(f"timeframe_version_{key}", 0)
    start, end = st.select_slider("Timeframe", years, value=default, key=f"timeframe_{key}_{version}")
    return start, end


def highlight_clicked_bar(chart: str) -> None:
    """Highlight the place whose bar was clicked; clicking it again removes the highlight."""
    points = st.session_state[chart].selection.points
    if points:
        place = points[0]["y"]
        st.session_state["highlight"] = None if st.session_state.get("highlight") == place else place


def show_on_map(headline: Headline) -> None:
    """Switch the map to a headline's layer and years, and highlight its place."""
    st.session_state["map_measure"] = headline.layer
    st.session_state[f"view_{headline.layer}"] = "growth"
    st.session_state[f"timeframe_default_{headline.layer}"] = (headline.start, headline.end)
    version = f"timeframe_version_{headline.layer}"
    st.session_state[version] = st.session_state.get(version, 0) + 1
    st.session_state["highlight"] = headline.place


def describe_place(data: pd.DataFrame, ranked: pd.DataFrame, measure: Measure, place: str, highest: bool) -> str:
    """One line with a place's value, and its rank if it is among the ranked places."""
    rows = data.set_index("place")
    if place not in rows.index:
        return f"**{place}:** no data"
    value = measure.label(rows.loc[place, "value"])
    if "industry" in rows:
        return f"**{place}:** {rows.loc[place, 'industry']}, {value}"

    ranks = ranked.set_index("place")["value"].rank(ascending=not highest, method="min")
    rank = f", number {ranks[place]:.0f} of {len(ranks)}" if place in ranks else ""
    return f"**{place}:** {value}{rank}"


def show_headlines(headlines: list[Headline]) -> None:
    """Four findings, each with a button that shows it on the map."""
    with st.container(horizontal=True):
        for number, headline in enumerate(headlines):
            # markdown rather than st.metric, so long place names wrap instead of being cut off
            with st.container(border=True, height="stretch"):
                st.markdown(f"**{headline.label}**")
                st.markdown(f"#### {headline.value}")
                st.caption(headline.detail)
                st.button(
                    "Show on map",
                    key=f"headline_{number}",
                    icon=":material/map:",
                    on_click=show_on_map,
                    args=(headline,),
                )


def pick_layer() -> str:
    """The map layer, chosen in the sidebar from groups of measures."""
    with st.sidebar:
        options = [layer for layers in LAYERS.values() for layer in layers]
        group_of = {layer: group for group, layers in LAYERS.items() for layer in layers}
        key = st.radio(
            "Map layer",
            options,
            format_func=lambda k: f"{group_of[k]} · {MEASURES[k].name}",
            captions=[LAYER_HELP[k] for k in options],
            key="map_measure",
        )
        return key


def show_explorer(tables: dict[str, pd.DataFrame], shapes: dict) -> None:
    measures, industries, places = tables["measures"], tables["industries"], tables["places"]
    key = pick_layer()
    measure = MEASURES[key]
    data, title, note = tables["flood_risk"], measure.name, "Cities show the figure for the province around them."
    view = "level"

    # flood risk has one figure per place and no years, so it has no other view
    if key != "flood_risk":
        names = {
            "level": "Biggest industry" if key == "industry" else "By year",
            "growth": "Change" if measure.change == "points" else "Growth",
        }
        with st.sidebar:
            view = st.segmented_control(
                "View", list(names), default="level", format_func=names.get, required=True, key=f"view_{key}"
            )
            group = None
            if key == "industry" and view == "growth":
                group = st.selectbox("Industry group", list(INDUSTRY_GROUPS), key="industry_group")

        if key == "industry":
            rows = industries[industries["place"] != "Philippines"]
        elif key == "density" and view == "growth":
            # land area doesn't change, and population isn't rounded like density is
            rows = measures[measures["measure"] == "population"]
        else:
            rows = measures[measures["measure"] == key]
        if key == "total_gdp":
            rows = rows.assign(value=rows["value"] / 1e9)
        years = sorted(rows["year"].unique().tolist())

        with st.sidebar:
            if view == "growth":
                start, end = pick_growth_years(years, key)
            else:
                year = pick_year(years, key)
        if view == "growth" and start == end:
            st.info("Choose two different years to see growth.")
            return

        note = ""
        if view == "growth":
            if group:
                rows = rows[rows["industry"].map(GROUP_OF) == group]
                # min_count keeps a fully hidden group missing instead of zero
                rows = rows.groupby(["place", "map_code", "year"])["constant"].sum(min_count=1)
                rows = rows.rename("value").reset_index()
            data = calculate_growth(rows, start, end, measure)
            if measure.boundary_break and start < measure.boundary_break <= end:
                note = "Makati and Taguig are blank because their boundaries change in between."
            if "before inflation" in measure.unit:
                note += " Growth is before inflation."
            measure = growth_measure(measure, group or measure.name, data["value"])
            title = f"{measure.name}, {start}–{end}"
        else:
            data = rows[rows["year"] == year]
            title = f"{'Biggest industry' if key == 'industry' else measure.name}, {year}"

    biggest_view = key == "industry" and view == "level"
    if biggest_view:
        # the same groups every year, so the legend doesn't change
        leading = {
            group for _, one_year in rows.groupby("year") for group in find_biggest_industries(one_year)["group"]
        }
        groups = [group for group in INDUSTRY_GROUPS if group in leading]
        data = find_biggest_industries(data)
        counts = data["group"].value_counts()
        note = f"{counts.index[0]} leads in the most places: {counts.iloc[0]} of {len(data)}."

    # the box that sets this comes after the map, but its value is already known when the script reruns
    highlight = st.session_state.get("highlight")
    map_codes = places.set_index("place")["map_code"]

    map_column, ranking_column = st.columns([3, 2])
    with map_column:
        st.subheader(title)
        unit = "colored by type of industry" if biggest_view else measure.unit
        st.caption(f"{unit[0].upper()}{unit[1:]}. Places with no data are left blank. {note}")
        map_code = map_codes.get(highlight)
        st.plotly_chart(
            draw_industry_map(data, shapes, groups, map_code)
            if biggest_view
            else draw_map(data, shapes, measure, map_code),
            key="map",
            alt=f"Map of {title}" + (f", with {highlight} highlighted" if highlight else ""),
        )
    with ranking_column:
        # each choice, and whether it shows the highest values
        if view == "level":
            ends = {"10 highest": True, "10 lowest": False}
        elif measure.change == "points":
            ends = {"Biggest falls": False, "Biggest rises": True}
        else:
            ends = {"Fastest": True, "Slowest": False}
        end_control, kind_control = st.columns(2)
        end = end_control.segmented_control(
            "Ranking", list(ends), default=next(iter(ends)), required=True, key=f"ranking_{'_'.join(ends)}"
        )
        # flood figures cover whole provinces, so cities have none of their own to rank
        kinds = ["Provinces"] if key == "flood_risk" else ["All", "Cities", "Provinces"]
        kind = kind_control.segmented_control(
            "Places", kinds, default=kinds[0], required=True, key=f"kind_{len(kinds)}"
        )
        chosen = (
            places if kind == "All" else places[places["kind"] == {"Cities": "city", "Provinces": "province"}[kind]]
        )
        ranked = data[data["place"].isin(chosen["place"])]

        st.selectbox(
            "Highlight a place", sorted(map_codes.index), index=None, placeholder="Click a bar or type", key="highlight"
        )
        # a new key clears the old click, so the same bar can be clicked again
        chart = f"ranking_{highlight}"
        st.plotly_chart(
            draw_ranking(ranked, measure, highest=ends[end], highlight=highlight),
            key=chart,
            config=NO_TOOLBAR,
            on_select=lambda: highlight_clicked_bar(chart),
            selection_mode="points",
            alt=f"{end}: places ranked by {title}",
        )
        if highlight:
            st.markdown(describe_place(data, ranked, measure, highlight, ends[end]))

    if highlight:
        show_profile(highlight, tables, key)
    else:
        st.info("Click a bar or pick a place under **Highlight a place** to see its profile.", icon=":material/info:")


def latest_and_change(measures: pd.DataFrame, place: str, key: str) -> tuple[str, str | None, str]:
    """A place's latest value of a measure, its change from the figure before, and the years compared."""
    measure = MEASURES[key]
    values = measures[(measures["place"] == place) & (measures["measure"] == key)].set_index("year")["value"]
    values = values.sort_index().dropna()
    if values.empty:
        return "no data", None, ""
    if key == "total_gdp":
        values = values / 1e9
    year, value = int(values.index[-1]), values.iloc[-1]
    if len(values) < 2:
        return PROFILE_FORMATS[key].format(value), None, str(year)

    before, previous = int(values.index[-2]), values.iloc[-2]
    across_break = measure.boundary_break and place in BOUNDARY_CHANGES and before < measure.boundary_break <= year
    if across_break:
        change = None
    elif measure.change == "points":
        change = f"{value - previous:+.1f} points"
    else:
        change = f"{(value / previous - 1) * 100:+.1f}%"
    return PROFILE_FORMATS[key].format(value), change, f"{year}, vs {before}"


def show_profile(place: str, tables: dict[str, pd.DataFrame], key: str) -> None:
    """Everything about one place, with a comparison over time."""
    measures, industries = tables["measures"], tables["industries"]
    st.header(place, divider="gray")

    with st.container(horizontal=True):
        for name in PROFILE_MEASURES:
            measure = MEASURES[name]
            value, change, years = latest_and_change(measures, place, name)
            st.metric(
                measure.name,
                value,
                change,
                delta_color="inverse" if measure.lower_is_better else "off" if name == "density" else "normal",
                delta_description=years or None,
                help=f"{measure.unit[0].upper()}{measure.unit[1:]}",
                border=True,
            )

    flood = tables["flood_risk"].set_index("place")["value"]
    if place in flood.index:
        st.caption(f"Flood risk: {flood[place]:.0f}% of people in the surrounding province live in flood-prone areas.")

    shares_column, compare_column = st.columns(2)
    with shares_column:
        last = int(industries["year"].max())
        current = industries[(industries["year"] == last) & industries["place"].isin([place, "Philippines"])]
        here = current[current["place"] == place].dropna(subset="share").sort_values("share", ascending=False)
        order = here["industry"].tolist()
        st.markdown(f"**What {place} produces, {last}**")
        st.plotly_chart(
            draw_industry_shares(current[current["industry"].isin(order)], place, order),
            key="industry_shares",
            config=NO_TOOLBAR,
            alt=f"Each industry's share of GDP in {place}; {order[0]} is the biggest",
        )
        if len(order) < current["industry"].nunique():
            st.caption("PSA hides agriculture and mining figures for Metro Manila.")

    with compare_column:
        compare_key = key if key in PROFILE_MEASURES else "gdp_per_person"
        st.markdown("**Over time, compared with other places**")
        others = st.multiselect(
            "Compare with (up to 3)",
            sorted(set(tables["places"]["place"]) - {place}),
            max_selections=len(PLACE_COLORS) - 1,
            key="compare_places",
        )
        chosen = [place, *others]
        colors = pick_colors(chosen)
        measure = MEASURES[compare_key]
        data = measures[(measures["measure"] == compare_key) & measures["place"].isin(chosen)].sort_values("year")
        if compare_key == "total_gdp":
            data = data.assign(value=data["value"] / 1e9)
        st.plotly_chart(
            draw_trend(data, measure, colors),
            key="trend",
            config=NO_TOOLBAR,
            alt=f"{measure.name} over time in {', '.join(chosen)}",
        )
        st.caption(f"{measure.name}, {measure.unit}. Change the map layer to compare another measure.")
        with st.expander("Change from the previous figure"):
            st.plotly_chart(
                draw_change(data, measure, colors),
                key="change",
                config=NO_TOOLBAR,
                alt=f"Changes in {measure.name} in {', '.join(chosen)}",
            )


st.set_page_config(page_title="Analyzing the Philippines", page_icon="🇵🇭", layout="wide")
st.title("Analyzing the Philippines")
st.caption("Which places beyond Manila and Cebu are growing, getting less poor, or falling behind.")

missing = [name for name in TABLES if not (INTERIM / f"{name}.csv").exists()]
if missing:
    st.error(f"Missing tables in data/interim: {', '.join(missing)}. Run `notebooks/01_clean.ipynb` first.")
    st.stop()
if not SHAPES.exists():
    st.error("No map shapes yet. Run `uv run python src/prepare_data.py` first.")
    st.stop()

tables = load_tables(tuple((INTERIM / f"{name}.csv").stat().st_mtime for name in TABLES))
show_headlines(find_headlines(tables["measures"]))
show_explorer(tables, load_shapes(SHAPES.stat().st_mtime))

with st.expander("Sources, method and known problems"):
    st.subheader("Where the data comes from")
    st.markdown(SOURCES)
    st.subheader("How to read it")
    st.markdown(METHOD)
    st.subheader("Known problems")
    st.markdown(LIMITS)
