import streamlit as st

from src.ui import clicked_place, load_tables, pick_on_map, remember_place, show_profile

tables = load_tables()
places = tables["places"]

st.title("Places")
st.caption("Everything about one province or city, ranked against the others.")

ALL = "All regions"


def pick_clicked() -> None:
    """Open the place whose dot was clicked, showing every region so it is in the list."""
    place = clicked_place("places_picker")
    if place:
        st.session_state["places_region"] = ALL
        st.session_state["places_place"] = st.session_state["chosen_place"] = place


# Region I, II, III… in the order of their map codes, not alphabetically
by_code = places.assign(code=places["map_code"].str[:7]).drop_duplicates("region").sort_values("code")
regions = [ALL, *by_code["region"]]
with st.container(horizontal=True):
    region = st.selectbox("Region", regions, key="places_region", width=360)
    names = sorted(places["place"] if region == ALL else places.loc[places["region"] == region, "place"])
    # start from the place chosen last, on this page or another, if it is in this region
    if st.session_state.get("places_place") not in names:
        last = st.session_state.get("chosen_place")
        st.session_state["places_place"] = last if last in names else names[0]
        st.session_state["chosen_place"] = st.session_state["places_place"]
    place = st.selectbox(
        "Place", names, key="places_place", on_change=remember_place, args=("places_place",), width=360
    )

pick_on_map(places, [place], "places_picker", pick_clicked)

show_profile(place, tables, "gdp_per_person", prefix="places")
