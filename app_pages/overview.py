import streamlit as st

from src.charts import INDUSTRY_GROUPS, MEASURES
from src.tables import Headline
from src.ui import (
    LAYER_HELP,
    LAYERS,
    build_layer,
    layer_years,
    load_shapes,
    load_tables,
    pick_year,
    show_map,
    show_profile,
)

# each mode's findings, color and icon; blue and orange stay apart for colorblind readers
MODES = {
    "Bright spots": ("bright", "blue", ":material/trending_up:"),
    "Trouble spots": ("trouble", "orange", ":material/warning:"),
}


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


def reset_ranking() -> None:
    st.session_state["ranking_highest"] = True


def card_is_shown(headline: Headline) -> bool:
    """Whether the map's controls currently match this card."""
    state = st.session_state
    layer = headline.layer
    if state.get("layer") != layer or state.get(f"view_{layer}") != headline.view:
        return False
    if headline.view == "growth":
        # a slider a card has just reset isn't drawn yet, so it still has the card's years
        years = state.get(timeframe_key(layer), state.get(f"timeframe_default_{layer}", ()))
        return tuple(years) == (headline.start, headline.end)
    return state.get(f"slider_{layer}") == headline.end


tables = load_tables()

st.title("Mapping Philippine Progress")
st.caption("Where the country is growing, and where it's falling behind, beyond Manila and Cebu.")

mode_name = st.segmented_control(
    "Show",
    list(MODES),
    default="Bright spots",
    format_func=lambda name: f"{MODES[name][2]} {name}",
    required=True,
    key="mode",
)
mode, color, icon = MODES[mode_name]

with st.container(horizontal=True):
    for number, headline in enumerate(tables[mode]):
        shown = card_is_shown(headline)
        with st.container(border=True, height="stretch"):
            st.badge(headline.label, icon=icon, color=color)
            st.markdown(f"#### :{color}[{headline.value}]")
            st.caption(headline.detail)
            st.button(
                "On the map" if shown else "Show on map",
                key=f"card_{mode}_{number}",
                icon=":material/check:" if shown else ":material/map:",
                disabled=shown,
                on_click=show_card_on_map,
                args=(headline,),
            )

st.space("small")

# all the map's controls in one row; the cards above set them too
with st.container(horizontal=True, vertical_alignment="bottom"):
    key = st.selectbox(
        "Layer",
        LAYERS,
        format_func=lambda k: MEASURES[k].name,
        help=LAYER_HELP[st.session_state.get("layer", LAYERS[0])],
        on_change=reset_ranking,
        key="layer",
        width=240,
    )
    view, group = "level", None
    # flood risk has one figure per place and no years, so it has no other view
    if key != "flood_risk":
        names = {
            "level": "Biggest industry" if key == "industry" else "By year",
            "growth": "Change" if MEASURES[key].change == "points" else "Growth",
        }
        # set through session state rather than default=, because the cards set it too
        st.session_state.setdefault(f"view_{key}", "level")
        view = st.segmented_control("View", list(names), format_func=names.get, required=True, key=f"view_{key}")
        if key == "industry" and view == "growth":
            group = st.selectbox("Industry group", list(INDUSTRY_GROUPS), key="industry_group", width=240)

    years = layer_years(tables, key, view)
    start = end = None
    if view == "growth":
        default = st.session_state.get(f"timeframe_default_{key}", (years[0], years[-1]))
        start, end = st.select_slider("Years", years, value=default, key=timeframe_key(key), width=320)
    elif years:
        start = end = pick_year(years, key)

if view == "growth" and start == end:
    st.info("Pick two different years to see growth.")
    st.stop()

layer = build_layer(tables, key, view, start, end, group)
place = show_map(
    layer,
    tables,
    load_shapes(),
    prefix="map",
    highlight_key="map_highlight",
    highest=st.session_state.get("ranking_highest", True),
)
if place:
    show_profile(place, tables, key, prefix="map")
else:
    st.caption("Click a bar or pick a place to see its breakdown.")
