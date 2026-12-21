import streamlit as st

from src.ui import (
    build_comparison,
    clicked_place,
    load_tables,
    pick_on_map,
    remember_places,
    show_caveats,
)

tables = load_tables()
places = sorted(tables["places"]["place"])

st.title("Compare places")
st.caption("Pick two or three places to see them side by side.")


def add_clicked() -> None:
    """Add the place whose dot was clicked, keeping the last three."""
    place = clicked_place("compare_picker")
    chosen = st.session_state.get("compare_places", [])
    if place and place not in chosen:
        st.session_state["compare_places"] = st.session_state["compare_saved"] = [*chosen, place][-3:]
        st.session_state["chosen_place"] = place


# widget values are dropped on other pages, so restore the saved list, or start with the place chosen last
last = st.session_state.get("chosen_place")
st.session_state.setdefault("compare_places", st.session_state.get("compare_saved", [last] if last else []))
chosen = st.multiselect(
    "Places",
    places,
    max_selections=3,
    placeholder="Choose up to 3 places",
    key="compare_places",
    on_change=remember_places,
    args=("compare_places", "compare_saved"),
)

pick_on_map(tables["places"], chosen, "compare_picker", add_clicked)

if len(chosen) < 2:
    st.info("Pick at least two places to compare them.", icon=":material/compare_arrows:")
else:
    st.table(build_comparison(tables, chosen), alt=f"Figures for {', '.join(chosen)} side by side")
    st.caption(
        "Green marks the best place in each row, except for crowding, which is neither good nor bad, and for poverty "
        "when the gap is within the margin of error. Family income is before inflation, and flood risk covers the "
        "whole province."
    )
    show_caveats(chosen)
