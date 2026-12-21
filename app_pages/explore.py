import streamlit as st

from src.charts import INDUSTRY_GROUPS, MEASURES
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
    timeframe_key,
)


def reset_ranking() -> None:
    st.session_state["ranking_highest"] = True


tables = load_tables()

st.title("Explore the map")
st.caption("Pick a layer and years, then click a bar or a place to see its breakdown.")

# all the map's controls in one row; the Overview's cards set them too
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
else:
    layer = build_layer(tables, key, view, start, end, group)
    place = show_map(
        layer,
        tables,
        load_shapes(),
        prefix="map",
        highlight_key="map_highlight",
        highest=st.session_state.pop("ranking_highest", True),
    )
    if place:
        show_profile(place, tables, key, prefix="map")
    else:
        st.caption("Click a bar or pick a place to see its breakdown.")
