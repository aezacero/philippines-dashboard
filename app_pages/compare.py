import streamlit as st

from src.ui import build_comparison, load_tables, remember_places

tables = load_tables()
places = sorted(tables["places"]["place"])

st.title("Compare places")
st.caption("Pick two or three places to see them side by side.")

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

if len(chosen) < 2:
    st.info("Pick at least two places to compare them.", icon=":material/compare_arrows:")
    st.stop()

st.table(build_comparison(tables, chosen), alt=f"Figures for {', '.join(chosen)} side by side")
st.caption(
    "The best place in each row is in green. Crowding isn't marked, since more people per km² "
    "is neither good nor bad, and poverty only when the gap is bigger than the margin of error. Family income is before inflation, and flood risk covers the whole province."
)
