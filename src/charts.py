from dataclasses import dataclass, replace

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.colors import hex_to_rgb, sample_colorscale
from plotly.subplots import make_subplots
from shapely.geometry import shape


@dataclass(frozen=True)
class Measure:
    """How one measure is named, colored and formatted."""

    name: str
    unit: str
    number_format: str
    colors: list
    color_range: tuple[float, float]
    # legend labels; a log scale is used when log is True
    ticks: list[float]
    log: bool = False
    # "percent" = % change from the previous figure, "points" = simple difference
    change: str = "percent"
    # a fall is good news for some measures, such as poverty
    lower_is_better: bool = False
    source: str = ""
    # the first year counted on new boundaries in Makati and Taguig, so changes across it are left out
    boundary_break: int | None = None
    # how a 0 is written when the source only says the value is tiny, such as PSA's "*" for poverty
    zero_text: str | None = None

    def number(self, value: float) -> str:
        """The value alone: '12.0', or '<0.05' for a tiny value the source rounds to 0."""
        return self.zero_text if value == 0 and self.zero_text else f"{value:{self.number_format}}"

    def label(self, value: float) -> str:
        """The value with its unit: '12% of people' or '120,000 pesos'."""
        return f"{self.number(value)}{self.unit_text}"

    @property
    def unit_text(self) -> str:
        return self.unit if self.unit.startswith("%") else f" {self.unit}"


# one blue from light (least) to dark (most), placed on a log scale of pesos
GDP_COLORS = {
    40_000: "#cfe0fa",
    80_000: "#a6c4f3",
    150_000: "#7aa6ec",
    400_000: "#4f86e0",
    1_000_000: "#2b62c4",
    5_000_000: "#123f8f",
}
# Plotly wants each color's position from 0 to 1, measured here on a log scale
log_pesos = np.log10(list(GDP_COLORS))
positions = (log_pesos - log_pesos[0]) / (log_pesos[-1] - log_pesos[0])
GDP_SCALE = [[float(position), color] for position, color in zip(positions, GDP_COLORS.values())]

# one color per measure, from pale to strong
MEASURES = {
    "gdp_per_person": Measure(
        name="GDP per person",
        unit="pesos, constant 2018 prices",
        number_format=",.0f",
        colors=GDP_SCALE,
        color_range=(40_000, 5_000_000),
        ticks=list(GDP_COLORS),
        log=True,
        source="PSA provincial accounts",
        boundary_break=2020,
    ),
    "total_gdp": Measure(
        name="Total GDP",
        unit="billion pesos, constant 2018 prices",
        number_format=",.1f",
        colors=["#fff0b3", "#fcd116", "#e8a200", "#b87700"],
        color_range=(5, 1_500),
        ticks=[10, 100, 1_000],
        log=True,
        source="PSA provincial accounts",
    ),
    "poverty_rate": Measure(
        name="Poverty rate",
        unit="% of people",
        number_format=".1f",
        zero_text="<0.05",
        colors=["#fbd5d5", "#f58a8f", "#e03131", "#b5152a"],
        color_range=(0, 60),
        ticks=[0, 20, 40, 60],
        change="points",
        lower_is_better=True,
        source="PSA poverty statistics",
    ),
    "poorest_40_income": Measure(
        name="Poorest 40%'s income",
        unit="pesos a year per family, before inflation",
        number_format=",.0f",
        colors=["#e6f4ea", "#9fd8ad", "#3fa864", "#1d6b3a"],
        color_range=(80_000, 500_000),
        ticks=[100_000, 200_000, 400_000],
        log=True,
        source="PSA family income survey",
        boundary_break=2025,
    ),
    "middle_income": Measure(
        name="Middle families' income",
        unit="pesos a year per family, before inflation",
        number_format=",.0f",
        colors=["#e6f4ea", "#9fd8ad", "#3fa864", "#1d6b3a"],
        color_range=(100_000, 700_000),
        ticks=[100_000, 200_000, 400_000],
        log=True,
        source="PSA family income survey",
        boundary_break=2025,
    ),
    "density": Measure(
        name="Crowding",
        unit="people per square km",
        number_format=",.0f",
        colors=["#d6e4ff", "#8fb4ff", "#3f78e0", "#2350c0"],
        color_range=(10, 50_000),
        ticks=[10, 100, 1_000, 10_000],
        log=True,
        source="PSA census",
    ),
    # the map colors this one by industry group instead
    "industry": Measure(
        name="Industry",
        unit="% of GDP",
        number_format=".1f",
        colors=[],
        color_range=(0, 0),
        ticks=[],
        source="PSA provincial accounts",
    ),
    "flood_risk": Measure(
        name="Flood risk",
        unit="% of people living in flood-prone areas",
        number_format=".0f",
        colors=["#cdeee9", "#5cc9bd", "#14948a", "#0b6b68"],
        color_range=(0, 75),
        ticks=[0, 25, 50, 75],
        source="HeiGIT",
    ),
}

# shrinking to growing, with gray for no change
GROWTH_COLORS = ["#e8590c", "#f7b583", "#dfe3ea", "#8bb8f5", "#2160d3"]

INDUSTRY_GROUPS = {
    "Farming and fishing": ["Agriculture"],
    "Manufacturing": ["Manufacturing"],
    "Construction and utilities": ["Construction", "Electricity and water"],
    "Mining": ["Mining"],
    "Trade, transport and tourism": ["Trade", "Transport", "Hotels and restaurants"],
    "Modern services": ["IT and communication", "Finance", "Business services"],
    "Public services": ["Government", "Education", "Health"],
    "Other": ["Real estate", "Other services"],
}
GROUP_OF = {industry: group for group, industries in INDUSTRY_GROUPS.items() for industry in industries}
GROUP_COLORS = {
    "Farming and fishing": "#2f9e44",
    "Manufacturing": "#e03131",
    "Construction and utilities": "#f08c00",
    "Mining": "#8d6748",
    "Trade, transport and tourism": "#4c8df5",
    "Modern services": "#a05bea",
    "Public services": "#f06fb0",
    "Other": "#98a2b3",
}

# one color per compared place, in an order that stays readable for colorblind people
# mid-tones that read on both the light and the dark background
PLACE_COLORS = ["#2f6fe0", "#e0533d", "#d9a400", "#14948a"]

# 10 neighborhoods moved from Makati to Taguig: in 2020 for GDP, in 2025 for the family income survey
BOUNDARY_CHANGES = ["City of Makati", "City of Taguig"]


def growth_measure(measure: Measure, name: str, growth: pd.Series) -> Measure:
    """A copy of a measure that describes its growth, with colors that fit the values."""
    points = measure.change == "points"
    # ignore the 5% most extreme places, or everywhere else would look the same
    top = max(1, int(np.ceil(growth.abs().quantile(0.95))))
    colors, low = GROWTH_COLORS[::-1] if measure.lower_is_better else GROWTH_COLORS, -top
    if growth.quantile(0.05) >= 0:
        # almost everywhere grew, so spend all the colors on telling those places apart
        colors, low = colors[2:], 0
    return replace(
        measure,
        name=f"{name} {'change' if points else 'growth'}",
        unit="percentage points" if points else "% per year",
        number_format="+.0f" if points else "+.1f",
        colors=colors,
        color_range=(low, top),
        ticks=sorted({low, 0, top}),
        log=False,
    )


def calculate_growth(data: pd.DataFrame, start: int, end: int, measure: Measure) -> pd.DataFrame:
    """Change in each place between two years: average % per year, or total points for a rate."""
    wide = data.pivot(index=["place", "map_code"], columns="year", values="value")
    if measure.change == "points":
        growth = wide[end] - wide[start]
    else:
        # the same percentage every year that would turn the start value into the end value
        growth = ((wide[end] / wide[start]) ** (1 / (end - start)) - 1) * 100
    growth = growth.rename("value").reset_index()

    if measure.boundary_break and start < measure.boundary_break <= end:
        growth = growth[~growth["place"].isin(BOUNDARY_CHANGES)]
    return growth.dropna(subset="value")


def find_biggest_industries(industries: pd.DataFrame) -> pd.DataFrame:
    """One row per place: its biggest industry, that industry's share of GDP, and its group."""
    biggest = industries.loc[industries.groupby("place")["share"].idxmax()]
    group = biggest["industry"].map(GROUP_OF)
    color = group.map({name: f"rgb{hex_to_rgb(color)}" for name, color in GROUP_COLORS.items()})
    return biggest.rename(columns={"share": "value"}).assign(group=group, color=color)


def draw_map(
    data: pd.DataFrame, shapes: dict, measure: Measure, highlight: str | None = None, metro_manila: bool = False
) -> go.Figure:
    """Color the places by value, and make the place with map code `highlight` stand out."""
    scale = np.log10 if measure.log else np.asarray
    fig = color_places(
        data.assign(color_value=scale(data["value"])),
        shapes,
        color_continuous_scale=measure.colors,
        range_color=list(scale(np.array(measure.color_range))),
        custom_data=["place", "value"],
        metro_manila=metro_manila,
    )
    fig.update_traces(
        hovertemplate=f"<b>%{{customdata[0]}}</b><br>%{{customdata[1]:{measure.number_format}}}"
        f"{measure.unit_text}<extra></extra>",
    )
    fig.update_coloraxes(
        colorbar={
            "title": None,
            "thickness": 12,
            # the colors may use log values, so label the legend with the real numbers
            "tickvals": scale(np.array(measure.ticks)),
            "ticktext": [f"{tick:,}" for tick in measure.ticks],
        }
    )
    return finish_map(fig, shapes, highlight, metro_manila)


def draw_industry_map(
    biggest: pd.DataFrame, shapes: dict, groups: list[str], highlight: str | None = None, metro_manila: bool = False
) -> go.Figure:
    """Color each place by the group of its biggest industry."""
    # each group becomes a number, and each number gets one flat block of the color scale
    count = len(groups)
    blocks = [[edge / count, GROUP_COLORS[group]] for i, group in enumerate(groups) for edge in (i, i + 1)]
    fig = color_places(
        biggest.assign(color_value=biggest["group"].map(groups.index)),
        shapes,
        color_continuous_scale=blocks,
        range_color=[-0.5, count - 0.5],
        custom_data=["place", "industry", "value"],
        metro_manila=metro_manila,
    )
    fig.update_traces(
        hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}, %{customdata[2]:.1f}% of GDP<extra></extra>"
    )
    # the legend sits on the sea, so its long labels don't shrink the map
    fig.update_coloraxes(
        colorbar={
            "title": None,
            "thickness": 12,
            "len": 0.36,
            "x": 0.98,
            "xanchor": "right",
            "y": 0.97,
            "yanchor": "top",
            "bgcolor": "rgba(255, 255, 255, 0.85)",
            "tickfont": {"color": "#16213a"},
            "tickvals": list(range(count)),
            "ticktext": groups,
        }
    )
    return finish_map(fig, shapes, highlight, metro_manila)


# Metro Manila's cities are a few pixels wide at country scale, so maps can open on this view instead
METRO_MANILA_VIEW = {"center": {"lat": 14.58, "lon": 121.03}, "zoom": 9.4}
# the picker is shorter than the main map, so it starts a little further out
COUNTRY_VIEW = {"center": {"lat": 12.3, "lon": 122.5}, "zoom": 4.4}


def color_places(data: pd.DataFrame, shapes: dict, metro_manila: bool = False, **options) -> go.Figure:
    """A map of the places, colored by the column color_value, showing the whole country or Metro Manila."""
    view = (
        METRO_MANILA_VIEW
        if metro_manila
        else {
            "center": {"lat": 12.3, "lon": 122.5},
            "zoom": 4.7,
        }
    )
    fig = px.choropleth_map(
        data,
        geojson=shapes,
        locations="map_code",
        featureidkey="properties.map_code",
        color="color_value",
        map_style="carto-voyager",
        height=640,
        **view,
        **options,
    )
    return fig.update_traces(marker_line={"width": 0.5, "color": "#ffffff"})


def draw_picker(places: pd.DataFrame, shapes: dict, chosen: list[str], metro_manila: bool = False) -> go.Figure:
    """A plain map to click places on; places already chosen are blue. Opens on Metro Manila if asked."""
    is_chosen = places["place"].isin(chosen)
    fig = go.Figure(
        go.Choroplethmap(
            geojson=shapes,
            locations=places["map_code"],
            featureidkey="properties.map_code",
            customdata=places[["place"]],
            # a plain list: Streamlit's map doesn't read the packed 1-byte numbers Plotly makes from booleans
            z=is_chosen.astype(int).tolist(),
            colorscale=[[0, "#8a94a8"], [1, PLACE_COLORS[0]]],
            marker_opacity=0.6,
            # a clicked place stays solid while the others fade, until the page redraws with it in blue
            selected={"marker": {"opacity": 0.95}},
            unselected={"marker": {"opacity": 0.4}},
            zmin=0,
            zmax=1,
            showscale=False,
            marker_line={"width": 0.6, "color": "#ffffff"},
            hovertemplate="<b>%{customdata[0]}</b><br>Click to pick<extra></extra>",
        )
    )
    return fig.update_layout(
        map={"style": "carto-voyager", **(METRO_MANILA_VIEW if metro_manila else COUNTRY_VIEW)},
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=520,
        showlegend=False,
        uirevision="metro_manila" if metro_manila else "country",
    )


def finish_map(fig: go.Figure, shapes: dict, highlight: str | None, metro_manila: bool = False) -> go.Figure:
    add_blank_places(fig, shapes)
    add_highlight(fig, shapes, highlight)
    # uirevision keeps the user's zoom and position when the map is redrawn; a new value moves the view
    revision = "metro_manila" if metro_manila else "country"
    return fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 0}, uirevision=revision)


def add_blank_places(fig: go.Figure, shapes: dict) -> None:
    """Outline the places with no data, without a color."""
    names = {f["properties"]["map_code"] for f in shapes["features"]}
    blank = sorted(names - set(fig.data[0].locations))
    fig.add_choroplethmap(
        geojson=shapes,
        locations=blank,
        featureidkey="properties.map_code",
        z=[0 for _ in blank],
        colorscale=[[0, "rgba(255,255,255,0.6)"], [1, "rgba(255,255,255,0.6)"]],
        showscale=False,
        marker_line={"width": 0.5, "color": "#6b7690"},
        hovertemplate="No data<extra></extra>",
    )


def add_highlight(fig: go.Figure, shapes: dict, map_code: str | None) -> None:
    """Fade the map, then outline one place and put a dot on it."""
    features = [f for f in shapes["features"] if f["properties"]["map_code"] == map_code]
    # cities are too small to spot by their outline; this point is always inside the shape
    points = [shape(feature["geometry"]).representative_point() for feature in features]
    if features:
        # the chosen place keeps its full color
        fig.data[0].marker.opacity = [1 if code == map_code else 0.35 for code in fig.data[0].locations]
    # a clicked place looks like a highlighted one, so the click and the redraw agree
    fig.data[0].update(selected={"marker": {"opacity": 1}}, unselected={"marker": {"opacity": 0.35}})

    # with no place chosen both layers stay but are empty: adding layers later would reload the whole map
    fig.add_choroplethmap(
        geojson={"type": "FeatureCollection", "features": features},
        locations=[map_code for _ in features],
        featureidkey="properties.map_code",
        z=[0 for _ in features],
        # a see-through shape, so only its outline shows
        colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
        showscale=False,
        marker_line={"width": 2, "color": "#0b1220"},
        hoverinfo="skip",
    )
    fig.add_scattermap(
        lat=[point.y for point in points],
        lon=[point.x for point in points],
        marker={"size": 9, "color": "#0b1220"},
        hoverinfo="skip",
        showlegend=False,
    )


def pick_bar_colors(values: pd.Series, measure: Measure) -> list[str]:
    """The map's color for each value."""
    scale = np.log10 if measure.log else np.asarray
    low, high = scale(np.array(measure.color_range))
    # 0 is the start of the color scale and 1 is the end
    positions = np.clip((scale(values) - low) / (high - low), 0, 1)
    return sample_colorscale(measure.colors, list(positions))


def find_bar_cap(values: pd.Series) -> float | None:
    """Where to cut off a top bar that is over 3 times the next one, so the others stay readable."""
    top = values.nlargest(2)
    if len(top) < 2 or top.iloc[1] <= 0 or top.iloc[0] <= 3 * top.iloc[1]:
        return None
    return top.iloc[1] * 1.3


def draw_ranking(
    data: pd.DataFrame,
    measure: Measure,
    highest: bool,
    highlight: str | None = None,
    count: int = 10,
) -> go.Figure:
    """Bar chart of the places with the highest or lowest values."""
    ranked = data.nlargest(count, "value") if highest else data.nsmallest(count, "value")
    # a table with its own colors keeps them; the others match the map
    colors = ranked["color"].tolist() if "color" in ranked else pick_bar_colors(ranked["value"], measure)
    names = ranked["industry"] + ", " if "color" in ranked else ""
    labels = names + ranked["value"].map(measure.number)
    if "color" in ranked:
        labels += "%"
    if highlight in set(ranked["place"]):
        # "rgb(1, 2, 3)" becomes "rgba(1, 2, 3, 0.35)", a faded version
        faded = [color.replace("rgb(", "rgba(").replace(")", ", 0.35)") for color in colors]
        colors = [c if place == highlight else f for place, c, f in zip(ranked["place"], colors, faded)]

    # the bar is drawn to the cap, but its label and hover keep the real value
    cap = find_bar_cap(ranked["value"]) if highest else None
    plotted = ranked.assign(real=ranked["value"], value=ranked["value"].clip(upper=cap))
    fig = px.bar(plotted, x="value", y="place", orientation="h", text=labels, custom_data=["real"], height=560)
    fig.update_traces(
        marker_color=colors,
        textposition="outside",
        cliponaxis=False,
        hovertemplate=f"<b>%{{y}}</b><br>%{{customdata[0]:{measure.number_format}}}{measure.unit_text}<extra></extra>",
    )
    # bars already carry their values; the first row goes on top
    low, high = min(plotted["value"].min(), 0), max(plotted["value"].max(), 0)
    # room for the labels, which are longer when they name an industry
    room = ((high - low) or 1) * (0.6 if "color" in ranked else 0.25)
    fig.update_xaxes(
        visible=False,
        range=[low - room if low < 0 else 0, high + room if high > 0 else 0],
    )
    fig.update_yaxes(title=None, autorange="reversed")
    return fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 0}, bargap=0.35)


def draw_trend(
    data: pd.DataFrame, measure: Measure, colors: dict[str, str], national: pd.Series | None = None
) -> go.Figure:
    """Line per place over time, from zero, with an optional dashed line for the whole country."""
    fig = px.line(
        data,
        x="year",
        y="value",
        color="place",
        color_discrete_map=colors,
        category_orders={"place": list(colors)},
        markers=True,
        height=380,
    )
    fig.update_traces(line_width=2, marker_size=8, hovertemplate=f"%{{y:{measure.number_format}}}")
    if national is not None:
        fig.add_scatter(
            x=national.index,
            y=national.values,
            name="Philippines",
            mode="lines",
            line={"color": "#8a94a8", "width": 1.5, "dash": "dash"},
            hovertemplate=f"%{{y:{measure.number_format}}}",
        )
    # starting at zero keeps a small dip from looking like a crash
    fig.update_yaxes(rangemode="tozero")
    return style_time_chart(fig, sorted(data["year"].unique()), measure.unit)


def add_change(data: pd.DataFrame, measure: Measure) -> pd.DataFrame:
    """Add each place's change from its previous figure."""
    data = data.sort_values(["place", "year"])
    values = data.groupby("place")["value"]
    change = values.diff() if measure.change == "points" else values.pct_change() * 100

    if measure.boundary_break:
        # the first figure on the new boundaries, compared with the last one on the old
        after = data["year"] >= measure.boundary_break
        first_after = after & ~after.groupby(data["place"]).shift(fill_value=False)
        change = change.mask(data["place"].isin(BOUNDARY_CHANGES) & first_after)
    return data.assign(change=change).dropna(subset="change")


def draw_change(data: pd.DataFrame, measure: Measure, colors: dict[str, str]) -> go.Figure:
    """Bar per place and year, showing the change from the previous figure."""
    data = add_change(data, measure)
    years = sorted(data["year"].unique())
    fig = px.bar(
        data.assign(year=data["year"].astype(str)),
        x="year",
        y="change",
        color="place",
        color_discrete_map=colors,
        category_orders={"place": list(colors), "year": [str(year) for year in years]},
        barmode="group",
        height=380,
    )
    unit = "percentage points" if measure.change == "points" else "%"
    fig.update_traces(hovertemplate=f"%{{y:+.1f}} {unit}")
    fig.add_hline(y=0, line_width=1, line_color="#8a94a8")
    return style_time_chart(fig, [str(year) for year in years], f"Change ({unit})")


def draw_industry_shares(shares: pd.DataFrame, place: str, order: list[str]) -> go.Figure:
    """Each industry's share of GDP in one place, next to the Philippines."""
    fig = px.bar(
        shares,
        x="share",
        y="industry",
        color="place",
        # plotly draws the last one on top
        category_orders={
            "industry": order,
            "place": list(dict.fromkeys(["Philippines", place])),
        },
        color_discrete_map={
            place: PLACE_COLORS[0],
            # the country is the neutral reference, in gray
            "Philippines": PLACE_COLORS[0] if place == "Philippines" else "#8a94a8",
        },
        barmode="group",
        orientation="h",
        height=640,
    )
    fig.update_traces(hovertemplate="%{y}: %{x:.1f}% of GDP")
    # list the place first in the legend too
    fig.update_layout(legend_traceorder="reversed")
    return style_industry_chart(fig, "% of GDP")


def draw_industry_growth(growth: pd.DataFrame, order: list[str]) -> go.Figure:
    """Yearly growth of each industry in one place."""
    fig = px.bar(
        growth,
        x="growth",
        y="industry",
        orientation="h",
        category_orders={"industry": order},
        text="growth",
        height=640,
    )
    fig.update_traces(
        marker_color=PLACE_COLORS[0],
        texttemplate="%{text:.1f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}: %{x:.1f}% per year<extra></extra>",
    )
    fig.add_vline(x=0, line_width=1, line_color="#8a94a8")
    # room for the labels outside the longest bars
    low, high = min(growth["growth"].min(), 0), max(growth["growth"].max(), 0)
    room = (high - low) * 0.15
    fig.update_xaxes(range=[low - room if low < 0 else 0, high + room])
    return style_industry_chart(fig, "% per year, after inflation")


def style_industry_chart(fig: go.Figure, x_title: str) -> go.Figure:
    """Shared look for the two industry charts."""
    fig.update_xaxes(title=x_title, zeroline=False)
    fig.update_yaxes(title=None)
    return fig.update_layout(
        legend={
            "title": None,
            "orientation": "h",
            "y": 1.02,
            "yanchor": "bottom",
            "x": 0,
        },
        margin={"l": 0, "r": 0, "t": 10, "b": 0},
        bargap=0.3,
    )


def style_time_chart(fig: go.Figure, years: list, y_title: str) -> go.Figure:
    """Shared look for the two charts over time."""
    fig.update_xaxes(title=None, tickvals=years, showgrid=False)
    fig.update_yaxes(title=y_title, zeroline=False)
    return fig.update_layout(
        hovermode="x unified",
        legend={
            "title": None,
            "orientation": "h",
            "y": 1.02,
            "yanchor": "bottom",
            "x": 0,
        },
        margin={"l": 0, "r": 0, "t": 10, "b": 0},
    )


def draw_momentum(ranked: pd.DataFrame, country_early: float) -> go.Figure:
    """Momentum per place next to its 2021–2023 growth, so a fast rebound cooling down reads as such."""
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.08,
        subplot_titles=("Momentum (points, against the country)", "Growth a year, 2021–2023 (%), country dashed"),
    )
    # blue for speeding up, orange for slowing, from the growth map's ends
    colors = [GROWTH_COLORS[-1] if value >= 0 else GROWTH_COLORS[0] for value in ranked["momentum"]]
    fig.add_bar(
        x=ranked["momentum"],
        y=ranked["place"],
        orientation="h",
        marker_color=colors,
        text=ranked["momentum"].map("{:+.1f}".format),
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Momentum: %{x:+.1f} points<extra></extra>",
        row=1,
        col=1,
    )
    fig.add_bar(
        x=ranked["early"],
        y=ranked["place"],
        orientation="h",
        marker_color="#8a94a8",
        text=ranked["early"].map("{:.1f}%".format),
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>2021–2023: %{x:.1f}% a year<extra></extra>",
        row=1,
        col=2,
    )
    fig.add_vline(x=0, line_width=1, line_color="#8a94a8", row=1, col=1)
    # sun yellow, so the country line stands out from the gray bars on both backgrounds
    fig.add_vline(x=country_early, line_width=2, line_dash="dash", line_color=PLACE_COLORS[2], row=1, col=2)
    # room for the labels outside the bars on both sides
    for col, values in ((1, ranked["momentum"]), (2, ranked["early"])):
        low, high = min(values.min(), 0), max(values.max(), 0)
        room = ((high - low) or 1) * 0.25
        fig.update_xaxes(range=[low - room if low < 0 else 0, high + room], zeroline=False, row=1, col=col)
    fig.update_yaxes(autorange="reversed", title=None)
    fig.update_annotations(font_size=13)
    return fig.update_layout(
        showlegend=False,
        height=max(320, 34 * len(ranked) + 80),
        margin={"l": 0, "r": 0, "t": 40, "b": 0},
        bargap=0.35,
    )
