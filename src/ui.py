"""The map, ranking and place profile, shared by the Findings and Map pages."""

import base64
import json
from dataclasses import dataclass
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
    draw_picker,
    draw_ranking,
    draw_trend,
    find_bar_cap,
    find_biggest_industries,
    growth_measure,
)
from src.overview_map import Outline, build_outline, draw_locator, draw_silhouette
from src.tables import (
    CAVEATS,
    GROWTH_START,
    METRO_MANILA,
    Headline,
    build_flood_risk,
    build_industries,
    build_measures,
    find_bright_spots,
    find_more_bright_spots,
    find_more_trouble_spots,
    find_trouble_spots,
    rank_place,
    yearly_growth,
)

ROOT = Path(__file__).resolve().parents[1]
INTERIM = ROOT / "data" / "interim"
SHAPES = ROOT / "data" / "processed" / "shapes.geojson"
TABLES = ["places", "gdp", "population", "poverty", "income", "industries", "flood"]

LAYERS = [
    "gdp_per_person",
    "total_gdp",
    "poverty_rate",
    "poorest_40_income",
    "middle_income",
    "density",
    "industry",
    "flood_risk",
]
LAYER_HELP = {
    "gdp_per_person": "What a place produces per person, after inflation.",
    "total_gdp": "The size of the economy, after inflation.",
    "poverty_rate": "Share of people below the official poverty line.",
    "poorest_40_income": "Average yearly income of the poorest 40% of families, before inflation.",
    "middle_income": "Income of the middle 20% of families, close to the median, before inflation.",
    "density": "People per square km.",
    "industry": "Each place's biggest industry.",
    "flood_risk": "Share of people living where a 1-in-100-year flood goes above 30 cm.",
}
# how each profile figure is written, with a short unit
PROFILE_FORMATS = {
    "gdp_per_person": "₱{:,.0f}",
    "total_gdp": "₱{:,.0f}B",
    "poverty_rate": "{:.1f}%",
    "poorest_40_income": "₱{:,.0f}",
    "middle_income": "₱{:,.0f}",
    "density": "{}/km²",
}
# Plotly's toolbar covers the legends
NO_TOOLBAR = {"displayModeBar": False}


@dataclass
class Layer:
    """What the map shows: the values per place and how to describe them."""

    data: pd.DataFrame
    measure: Measure
    title: str
    note: str
    # industry groups in the legend, for the biggest-industry map only
    groups: list[str] | None = None


def check_data() -> None:
    missing = [name for name in TABLES if not (INTERIM / f"{name}.csv").exists()]
    if missing:
        st.error(f"Missing tables in data/interim: {', '.join(missing)}. Run `notebooks/01_clean.ipynb` first.")
        st.stop()
    if not SHAPES.exists():
        st.error("No map shapes yet. Run `uv run python src/prepare_data.py` first.")
        st.stop()


# cached, so files are read again only when they change on disk, not on every click
@st.cache_data
def read_tables(modified: tuple[float, ...]) -> dict:
    places = pd.read_csv(INTERIM / "places.csv")
    measures = build_measures(INTERIM, places)
    flood_risk = build_flood_risk(INTERIM, places)
    return {
        "places": places,
        "measures": measures,
        "industries": build_industries(INTERIM, places),
        "flood_risk": flood_risk,
        "bright": find_bright_spots(measures) + find_more_bright_spots(measures),
        "trouble": find_trouble_spots(measures) + find_more_trouble_spots(measures, flood_risk),
    }


@st.cache_data
def read_shapes(modified: float) -> dict:
    return json.loads(SHAPES.read_text())


@st.cache_data
def read_outline(modified: float) -> Outline:
    return build_outline(read_shapes(modified))


def load_outline() -> Outline:
    """The country drawn as SVG paths for the Overview, rebuilt only when the shapes file changes."""
    return read_outline(SHAPES.stat().st_mtime)


def clicked_place(chart: str) -> str | None:
    """The place clicked on a pick-on-map chart, if any."""
    points = st.session_state[chart].selection.points
    if not points:
        return None
    point = points[0]
    if point.get("customdata"):
        return point["customdata"][0]
    # a filled map always reports the clicked shape's map code
    places = load_tables()["places"]
    return places.set_index("map_code")["place"].get(point.get("location"))


def pick_on_map(places: pd.DataFrame, chosen: list[str], key: str, on_pick) -> None:
    """A map to pick places from, hidden in an expander until it is needed."""
    with st.expander("Pick on the map", icon=":material/touch_app:"):
        st.caption("Click a place to pick it.")
        # the map can't keep the reader's zoom between picks, so after a Metro Manila pick it opens there
        codes = places.set_index("place")["map_code"]
        in_manila = bool(chosen) and codes.get(chosen[-1], "").startswith(METRO_MANILA)
        st.plotly_chart(
            draw_picker(places, load_shapes(), chosen, in_manila),
            key=key,
            config=NO_TOOLBAR,
            on_select=on_pick,
            selection_mode="points",
            alt="Map of every province and city to pick from",
        )


def load_tables() -> dict:
    return read_tables(tuple((INTERIM / f"{name}.csv").stat().st_mtime for name in TABLES))


def load_shapes() -> dict:
    return read_shapes(SHAPES.stat().st_mtime)


def copy_state(source: str, target: str) -> None:
    st.session_state[target] = st.session_state[source]


def pick_year(years: list[int], key: str) -> int:
    """A slider and a box for the same year: changing one updates the other."""
    slider, box = f"slider_{key}", f"box_{key}"
    for widget in (slider, box):
        st.session_state.setdefault(widget, years[-1])
    st.select_slider("Year", years, key=slider, on_change=copy_state, args=(slider, box), width=240)
    st.selectbox("Type a year", years, key=box, on_change=copy_state, args=(box, slider), width=110)
    return st.session_state[slider]


def layer_years(tables: dict, key: str, view: str) -> list[int]:
    rows = layer_rows(tables, key, view)
    return sorted(rows["year"].unique().tolist()) if "year" in rows else []


def layer_rows(tables: dict, key: str, view: str) -> pd.DataFrame:
    """The rows behind a layer, in the units the map shows."""
    measures = tables["measures"]
    if key == "flood_risk":
        return tables["flood_risk"]
    if key == "industry":
        return tables["industries"][tables["industries"]["place"] != "Philippines"]
    # land area doesn't change, and population isn't rounded like density is
    name = "population" if key == "density" and view == "growth" else key
    rows = measures[measures["measure"] == name]
    return rows.assign(value=rows["value"] / 1e9) if key == "total_gdp" else rows


def build_layer(tables: dict, key: str, view: str, start: int, end: int, group: str | None = None) -> Layer:
    """The values to color the map with, for one layer, view and pair of years."""
    measure = MEASURES[key]
    rows = layer_rows(tables, key, view)
    if key == "flood_risk":
        return Layer(rows, measure, measure.name, "with cities showing the figure for the province around them")

    if view == "growth":
        if group:
            rows = rows[rows["industry"].map(GROUP_OF) == group]
            # min_count keeps a fully hidden group missing instead of zero
            rows = rows.groupby(["place", "map_code", "year"])["constant"].sum(min_count=1)
            rows = rows.rename("value").reset_index()
        data = calculate_growth(rows, start, end, measure)
        # clauses that finish the sentence under the map title
        clauses = []
        if "before inflation" in measure.unit:
            clauses.append("before inflation")
        if measure.boundary_break and start < measure.boundary_break <= end:
            clauses.append("with Makati and Taguig left blank because their boundaries changed in between")
        measure = growth_measure(measure, group or measure.name, data["value"])
        return Layer(data, measure, f"{measure.name}, {start}–{end}", ", ".join(clauses))

    data = rows[rows["year"] == end]
    if key != "industry":
        return Layer(data, measure, f"{measure.name}, {end}", "")

    # the same groups every year, so the legend doesn't change
    leading = {group for _, one_year in rows.groupby("year") for group in find_biggest_industries(one_year)["group"]}
    groups = [group for group in INDUSTRY_GROUPS if group in leading]
    data = find_biggest_industries(data)
    counts = data["group"].value_counts()
    note = f"with {counts.index[0]} leading in {counts.iloc[0]} of {len(data)} places"
    return Layer(data, measure, f"Biggest industry, {end}", note, groups)


def highlight_clicked_bar(chart: str, key: str) -> None:
    """Highlight the place whose bar was clicked; clicking it again removes the highlight."""
    points = st.session_state[chart].selection.points
    if points:
        place = points[0]["y"]
        st.session_state[key] = None if st.session_state.get(key) == place else place


def highlight_clicked_shape(chart: str, key: str) -> None:
    """Highlight the place clicked on the map; clicking it again removes the highlight."""
    place = clicked_place(chart)
    if place:
        st.session_state[key] = None if st.session_state.get(key) == place else place


def describe_place(layer: Layer, ranked: pd.DataFrame, place: str, highest: bool) -> str:
    """One line with a place's value, and its rank among the ranked places."""
    rows = layer.data.set_index("place")
    if place not in rows.index:
        return f"**{place}:** no data"
    value = layer.measure.label(rows.loc[place, "value"])
    if "industry" in rows:
        return f"**{place}:** {rows.loc[place, 'industry']}, {value}"
    ranks = ranked.set_index("place")["value"].rank(ascending=not highest, method="min")
    rank = f", number {ranks[place]:.0f} of {len(ranks)}" if place in ranks else ""
    return f"**{place}:** {value}{rank}"


def show_map(
    layer: Layer, tables: dict, shapes: dict, prefix: str, highlight_key: str, highest: bool = True
) -> str | None:
    """The map next to a clickable ranking. Returns the highlighted place."""
    places = tables["places"]
    measure, data = layer.measure, layer.data
    # the box that sets this comes after the map, but its value is already known when the script reruns
    highlight = st.session_state.get(highlight_key)
    map_codes = places.set_index("place")["map_code"]

    map_column, ranking_column = st.columns([3, 2])
    with map_column:
        st.subheader(layer.title)
        unit = "Colored by type of industry" if layer.groups else f"In {measure.unit}"
        with st.container(horizontal=True, vertical_alignment="center"):
            st.caption(f"{unit}, {layer.note}." if layer.note else f"{unit}.")
            # Metro Manila's cities are a few pixels wide at country scale
            metro_manila = st.toggle("Zoom to Metro Manila", key=f"{prefix}_metro_manila", width="content")
        map_code = map_codes.get(highlight)
        map_chart = f"{prefix}_map"
        st.plotly_chart(
            draw_industry_map(data, shapes, layer.groups, map_code, metro_manila)
            if layer.groups
            else draw_map(data, shapes, measure, map_code, metro_manila),
            key=map_chart,
            on_select=lambda: highlight_clicked_shape(map_chart, highlight_key),
            selection_mode="points",
            alt=f"Map of {layer.title}" + (f", with {highlight} highlighted" if highlight else ""),
        )

    with ranking_column:
        # each choice, and whether it shows the highest values
        if "change" in measure.name:
            ends = {"Biggest falls": False, "Biggest rises": True}
        elif "growth" in measure.name:
            ends = {"Fastest": True, "Slowest": False}
        else:
            ends = {"10 highest": True, "10 lowest": False}
        default = next(name for name, value in ends.items() if value == highest)
        # flood figures cover whole provinces, so cities have none of their own to rank
        kinds = ["Provinces"] if "flood" in measure.name.lower() else ["All", "Cities", "Provinces"]
        with st.container(horizontal=True):
            end = st.segmented_control(
                "Ranking", list(ends), default=default, required=True, key=f"{prefix}_ranking_{'_'.join(ends)}"
            )
            kind = st.segmented_control(
                "Places", kinds, default=kinds[0], required=True, key=f"{prefix}_kind_{len(kinds)}"
            )
        chosen = (
            places if kind == "All" else places[places["kind"] == {"Cities": "city", "Provinces": "province"}[kind]]
        )
        ranked = data[data["place"].isin(chosen["place"])]

        st.selectbox(
            "Highlight a place",
            sorted(map_codes.index),
            index=None,
            placeholder="Click a bar or type",
            key=highlight_key,
        )
        # a new key clears the old click, so the same bar can be clicked again
        chart = f"{prefix}_ranking_{highlight}"
        st.plotly_chart(
            draw_ranking(ranked, measure, highest=ends[end], highlight=highlight),
            key=chart,
            config=NO_TOOLBAR,
            on_select=lambda: highlight_clicked_bar(chart, highlight_key),
            selection_mode="points",
            alt=f"{end}: places ranked by {layer.title}",
        )
        top = ranked.nlargest(2, "value")
        if ends[end] and find_bar_cap(top["value"]):
            st.caption(f"{top['place'].iloc[0]}'s bar is cut short so the others can be compared.")
        if measure.name == "GDP per person":
            st.caption(
                "Business districts like Makati look very high because GDP per person counts output where it's "
                "produced, and many of their workers live elsewhere."
            )
        if highlight:
            st.markdown(f"{describe_place(layer, ranked, highlight, ends[end])} [See full breakdown ↓](#breakdown)")
    return highlight


def latest_and_change(measures: pd.DataFrame, place: str, key: str) -> tuple[str, str | None, str]:
    """A place's latest value, its change from the figure before, and the years compared."""
    measure = MEASURES[key]
    values = measures[(measures["place"] == place) & (measures["measure"] == key)].set_index("year")["value"]
    values = values.sort_index().dropna()
    if values.empty:
        return "No data", None, ""
    if key == "total_gdp":
        values = values / 1e9
    year, value = int(values.index[-1]), values.iloc[-1]
    # crowding goes up to tens of thousands, so shorten it to fit the card
    shown = PROFILE_FORMATS[key].format(
        f"{value / 1000:.1f}k"
        if key == "density" and value >= 10_000
        else f"{value:,.0f}"
        if key == "density"
        else value
    )
    if value == 0 and measure.zero_text:
        shown = PROFILE_FORMATS[key].replace("{:.1f}", measure.zero_text)
    if len(values) < 2:
        return shown, None, str(year)

    before, previous = int(values.index[-2]), values.iloc[-2]
    if measure.boundary_break and place in BOUNDARY_CHANGES and before < measure.boundary_break <= year:
        change = None
    elif value == previous == 0 and measure.zero_text:
        # both are only "under 0.05%", so the change is unknown
        change = None
    elif measure.change == "points":
        change = f"{value - previous:+.1f} points"
    else:
        change = f"{(value / previous - 1) * 100:+.1f}%"
    years = f"{year} vs {before}"
    if "before inflation" in measure.unit:
        years += ", before inflation"
    return shown, change, years


def national_gdp_per_person(measures: pd.DataFrame) -> pd.Series:
    """The country's GDP per person each year, after inflation: total GDP over the people behind it."""
    wide = measures[measures["measure"].isin(["total_gdp", "total_gdp_current", "gdp_per_person_current"])]
    wide = wide.pivot_table(index=["place", "year"], columns="measure", values="value")
    # PSA's GDP per person implies how many people each place's GDP is shared between
    people = (wide["total_gdp_current"] / wide["gdp_per_person_current"]).groupby("year").sum()
    return wide["total_gdp"].groupby("year").sum() / people


def pick_colors(places: list[str]) -> dict[str, str]:
    """Give each place a color it keeps when others are added or removed."""
    colors = {p: c for p, c in st.session_state.get("colors", {}).items() if p in places}
    free = [c for c in PLACE_COLORS if c not in colors.values()]
    for place in places:
        if place not in colors:
            colors[place] = free.pop(0)
    st.session_state["colors"] = colors
    return {place: colors[place] for place in places}


def describe_kind(places: pd.DataFrame, place: str) -> str:
    """'Province', 'City', or 'Town' for Pateros, which PSA lists with the cities."""
    if place == "Pateros":
        return "Town"
    return places.set_index("place").loc[place, "kind"].capitalize()


def remember_place(key: str) -> None:
    """Keep the chosen place when the user changes page, since widget values are dropped then."""
    value = st.session_state[key]
    if isinstance(value, list):
        # a cleared list keeps the last place; otherwise remember the one just added
        if not value:
            return
        value = value[-1]
    st.session_state["chosen_place"] = value


def remember_places(key: str, saved: str) -> None:
    """Copy a multiselect's places to a key that survives a page change, and remember the latest one."""
    copy_state(key, saved)
    remember_place(key)


def latest_values(measures: pd.DataFrame, key: str, chosen: list[str]) -> pd.Series:
    """Each chosen place's most recent value of one measure, blank if it has none."""
    rows = measures[(measures["measure"] == key) & measures["place"].isin(chosen)].dropna(subset="value")
    return rows.sort_values("year").groupby("place")["value"].last().reindex(chosen)


def clearly_lowest(rates: pd.Series, errors: pd.Series) -> bool:
    """Whether the lowest poverty rate is lower than the next one by more than the 95% error margin."""
    order = rates.dropna().sort_values().index
    if len(order) < 2:
        return False
    first, second = order[0], order[1]
    margin = 1.96 * (errors[first] ** 2 + errors[second] ** 2) ** 0.5
    return rates[second] - rates[first] > margin


def write_row(values: pd.Series, shown: pd.Series, lower_is_better: bool | None) -> pd.Series:
    """A row of the comparison: 'No data' where a value is missing, the best in bold green.
    lower_is_better=None leaves the row unmarked."""
    shown = shown.where(values.notna(), "No data")
    if lower_is_better is None or values.notna().sum() < 2:
        return shown
    best = values.min() if lower_is_better else values.max()
    return shown.where(values != best, ":green[**" + shown + "**]")


def build_comparison(tables: dict, chosen: list[str]) -> pd.DataFrame:
    """One column per place and one row per figure, written out, with the best of each row marked."""
    measures, places = tables["measures"], tables["places"]
    rows = {"Region": places.set_index("place").loc[chosen, "region"]}

    for key in PROFILE_FORMATS:
        measure = MEASURES[key]
        values = latest_values(measures, key, chosen)
        shown = pd.Series({place: latest_and_change(measures, place, key)[0] for place in chosen})
        better: bool | None = measure.lower_is_better
        # crowding is neither good nor bad; a poverty gap within the error margin may be noise
        if key == "density" or (
            key == "poverty_rate" and not clearly_lowest(values, latest_values(measures, "poverty_error", chosen))
        ):
            better = None
        rows[measure.name] = write_row(values, shown, better)

    total = measures[measures["measure"] == "total_gdp"].pivot(index="place", columns="year", values="value")
    growth = yearly_growth(total, GROWTH_START, int(total.columns.max())).reindex(chosen)
    rows[f"Economy growth a year, since {GROWTH_START}"] = write_row(growth, growth.map("{:+.1f}%".format), False)

    flood = tables["flood_risk"].set_index("place")["value"].reindex(chosen)
    rows["Flood risk"] = write_row(flood, flood.map("{:.0f}%".format), True)
    return pd.DataFrame(rows).T


def hero_style(place: str, places: pd.DataFrame, key: str) -> None:
    """Put the place's silhouette behind the keyed header container, large and faint."""
    code = places.set_index("place").loc[place, "map_code"]
    picture = base64.b64encode(draw_silhouette(load_outline(), code, PLACE_COLORS[0]).encode()).decode()
    st.html(
        f"""<style>
        .st-key-{key} {{
            background-image: url("data:image/svg+xml;base64,{picture}");
            background-repeat: no-repeat;
            background-position: right 8% center;
            background-size: auto 92%;
        }}
        /* on a phone the figures stack and the box grows tall, so the shape is sized by width instead,
           left of the small country map, and the figures get smaller so two fit side by side */
        @media (max-width: 760px) {{
            .st-key-{key} {{
                background-position: 58% top;
                background-size: 42% auto;
            }}
            .st-key-{key} [data-testid="stMetricValue"] {{
                font-size: 1.35rem;
            }}
        }}
        </style>"""
    )


def show_profile(place: str, tables: dict, key: str, prefix: str) -> None:
    """Everything about one place: figures with ranks, industries, and a comparison over time."""
    measures, industries, places = tables["measures"], tables["industries"], tables["places"]
    code = places.set_index("place").loc[place, "map_code"]
    hero = st.container(key=f"{prefix}_hero")
    hero_style(place, places, f"{prefix}_hero")
    with hero:
        with st.container(horizontal=True, vertical_alignment="top"):
            with st.container():
                st.header(place, anchor="breakdown")
                st.caption(f"{describe_kind(places, place)} in {places.set_index('place').loc[place, 'region']}")
            st.image(
                draw_locator(load_outline(), code, PLACE_COLORS[0]),
                width=90,
                alt=f"Where {place} is in the Philippines",
            )
        st.space("small")
        metrics_row = st.container(horizontal=True)
    with metrics_row:
        for name in PROFILE_FORMATS:
            measure = MEASURES[name]
            value, change, years = latest_and_change(measures, place, name)
            with st.container(border=True, height="stretch"):
                st.metric(
                    measure.name,
                    value,
                    change,
                    delta_color="inverse" if measure.lower_is_better else "off" if name == "density" else "normal",
                    delta_description=years or None,
                    help=LAYER_HELP[name],
                )
                st.caption(rank_place(measures, places, place, name))

    st.caption(
        ":material/construction: Incomes are shown before inflation until the figures after inflation are ready."
    )
    show_caveats([place])

    flood = tables["flood_risk"].set_index("place")["value"]
    if place in flood.index:
        # flood figures cover whole provinces, or a district of Metro Manila
        row = places.set_index("place").loc[place]
        if row["map_code"].startswith(METRO_MANILA):
            area = "this part of Metro Manila"
        elif row["kind"] == "city":
            area = "the surrounding province"
        else:
            area = "the province"
        st.caption(f"Flood risk: {flood[place]:.0f}% of people in {area} live in flood-prone areas.")

    shares_column, compare_column = st.columns(2)
    with shares_column:
        last = int(industries["year"].max())
        current = industries[(industries["year"] == last) & industries["place"].isin([place, "Philippines"])]
        here = current[current["place"] == place].dropna(subset="share").sort_values("share", ascending=False)
        order = here["industry"].tolist()
        st.markdown(f"**What {place} produces, {last}**")
        st.plotly_chart(
            draw_industry_shares(current[current["industry"].isin(order)], place, order),
            key=f"{prefix}_industry_shares",
            config=NO_TOOLBAR,
            alt=f"Each industry's share of GDP in {place}; {order[0]} is the biggest",
        )
        if len(order) < current["industry"].nunique():
            st.caption("PSA hides agriculture and mining for Metro Manila.")
        st.info(
            "A breakdown of which industries drove this place's growth, and which held it back, is coming soon.",
            title="What drove growth",
            icon=":material/construction:",
        )

    with compare_column:
        compare_key = key if key in PROFILE_FORMATS else "gdp_per_person"
        measure = MEASURES[compare_key]
        years = measures.loc[measures["measure"] == compare_key, "year"]
        st.markdown(f"**{measure.name}, {years.min()}–{years.max()}**")
        others = st.multiselect(
            "Compare with",
            sorted(set(places["place"]) - {place}),
            max_selections=len(PLACE_COLORS) - 1,
            placeholder="Up to 3 places",
            key=f"{prefix}_compare",
        )
        chosen = [place, *others]
        colors = pick_colors(chosen)
        data = measures[(measures["measure"] == compare_key) & measures["place"].isin(chosen)].sort_values("year")
        if compare_key == "total_gdp":
            data = data.assign(value=data["value"] / 1e9)
        st.plotly_chart(
            draw_trend(
                data, measure, colors, national_gdp_per_person(measures) if compare_key == "gdp_per_person" else None
            ),
            key=f"{prefix}_trend",
            config=NO_TOOLBAR,
            alt=f"{measure.name} over time in {', '.join(chosen)}",
        )
        with st.expander("Change from the previous figure"):
            st.plotly_chart(
                draw_change(data, measure, colors),
                key=f"{prefix}_change",
                config=NO_TOOLBAR,
                alt=f"Changes in {measure.name} in {', '.join(chosen)}",
            )


def show_caveats(places: list[str], measure: str | None = None) -> None:
    """A warning line for each known data problem in these places' figures, naming the places when there are several."""
    for caveat in CAVEATS:
        named = [place for place in places if place in caveat.places]
        if named and (measure is None or measure in caveat.measures):
            names = f"**{', '.join(named)}:** " if len(places) > 1 else ""
            st.caption(f":material/warning: {names}{caveat.text}")


def show_card_on_map(headline: Headline) -> None:
    """Set the map's own controls to a card's layer, years and place."""
    layer, view = headline.layer, headline.view
    st.session_state["layer"] = layer
    st.session_state[f"view_{layer}"] = view
    if view == "growth":
        # a range slider's years can't be reset through session state, so a new key makes a fresh slider
        st.session_state[f"timeframe_default_{layer}"] = (headline.start, headline.end)
        st.session_state[f"timeframe_version_{layer}"] = st.session_state.get(f"timeframe_version_{layer}", 0) + 1
    else:
        st.session_state[f"slider_{layer}"] = st.session_state[f"box_{layer}"] = headline.end
    st.session_state["map_highlight"] = headline.place
    st.session_state["ranking_highest"] = headline.highest
    # forget earlier ranking choices, so this card's end of the ranking shows
    for key in [key for key in st.session_state if str(key).startswith("map_ranking_")]:
        del st.session_state[key]


def timeframe_key(layer: str) -> str:
    return f"timeframe_{layer}_{st.session_state.get(f'timeframe_version_{layer}', 0)}"


def link_to_card(label: str, mode_name: str, headline: Headline) -> None:
    """A button that opens the Explore page with this card shown on the map."""
    if st.button(label, icon=":material/map:", key=f"link_{headline.label}"):
        st.session_state["mode"] = mode_name
        show_card_on_map(headline)
        st.switch_page("app_pages/explore.py")
