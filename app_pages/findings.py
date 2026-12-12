import streamlit as st

from src.tables import Headline
from src.ui import build_layer, load_shapes, load_tables, show_map, show_profile

MODES = {"Bright spots": "bright", "Lagging behind": "lagging"}


def open_finding(mode: str, number: int, headline: Headline) -> None:
    """Show this card's map, or close it if it is already open."""
    if st.session_state.get("finding") == (mode, number):
        st.session_state["finding"] = None
        return
    st.session_state["finding"] = (mode, number)
    st.session_state["findings_highlight"] = headline.place


tables = load_tables()

st.title("Philippines Dashboard")
st.caption("Where the country is growing, and where it's falling behind, beyond Manila and Cebu.")

mode = MODES[st.segmented_control("Show", list(MODES), default="Bright spots", required=True, key="mode")]
headlines = tables[mode]
opened = st.session_state.get("finding")

with st.container(horizontal=True):
    for number, headline in enumerate(headlines):
        is_open = opened == (mode, number)
        with st.container(border=True, height="stretch"):
            st.caption(headline.label)
            st.markdown(f"#### {headline.value}")
            st.caption(headline.detail)
            st.button(
                "Hide map" if is_open else "Show on map",
                key=f"card_{mode}_{number}",
                icon=":material/close:" if is_open else ":material/map:",
                type="primary" if is_open else "secondary",
                on_click=open_finding,
                args=(mode, number, headline),
            )

if not (opened and opened[0] == mode):
    st.caption("Pick a card to see it on the map.")
else:
    headline = headlines[opened[1]]
    layer = build_layer(tables, headline.layer, headline.view, headline.start, headline.end)
    # the number in the prefix gives each card its own ranking controls
    place = show_map(
        layer,
        tables,
        load_shapes(),
        prefix=f"findings_{mode}_{opened[1]}",
        highlight_key="findings_highlight",
        highest=headline.highest,
    )
    if place:
        show_profile(place, tables, headline.layer, prefix="findings")
