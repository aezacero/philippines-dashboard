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
)

tables = load_tables()

# all the controls in one row above the map
with st.container(horizontal=True, vertical_alignment="bottom"):
    key = st.selectbox(
        "Layer",
        LAYERS,
        format_func=lambda k: MEASURES[k].name,
        help=LAYER_HELP[st.session_state.get("layer", LAYERS[0])],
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
        view = st.segmented_control(
            "View", list(names), default="level", format_func=names.get, required=True, key=f"view_{key}"
        )
        if key == "industry" and view == "growth":
            group = st.selectbox("Industry group", list(INDUSTRY_GROUPS), key="industry_group", width=240)

    years = layer_years(tables, key, view)
    start = end = None
    if view == "growth":
        start, end = st.select_slider("Years", years, value=(years[0], years[-1]), key=f"timeframe_{key}", width=320)
    elif years:
        start = end = pick_year(years, key)

if view == "growth" and start == end:
    st.info("Pick two different years to see growth.")
    st.stop()

layer = build_layer(tables, key, view, start, end, group)
place = show_map(layer, tables, load_shapes(), prefix="map", highlight_key="map_highlight")
if place:
    show_profile(place, tables, key, prefix="map")
else:
    st.caption("Click a bar or pick a place to see its breakdown.")
