import pandas as pd
import streamlit as st

from src.ui import (
    INTERIM,
    clicked_place,
    load_tables,
    pick_on_map,
    remember_place,
    show_profile,
)

PHOTOS = INTERIM / "photos.csv"

tables = load_tables()
places = tables["places"]

st.title("Places")
st.caption("Everything about one province or city, ranked against the others.")

ALL = "All regions"


@st.cache_data
def read_photos(modified: float) -> pd.DataFrame:
    """Photo links and credits by place; the file's change time makes the cache reload a new run of fetch_photos."""
    return pd.read_csv(PHOTOS).dropna(subset=["image_url"]).set_index("place")


def show_photo(place: str) -> None:
    """The place's Wikipedia photo with its author and licence, or nothing when there is none."""
    if not PHOTOS.exists():
        return
    photos = read_photos(PHOTOS.stat().st_mtime)
    if place not in photos.index:
        return
    photo = photos.loc[place]
    st.image(
        photo["image_url"],
        caption=f"Photo: {photo['author']}, {photo['licence']}, via Wikimedia Commons",
        width=640,
        alt=f"Photo of {place}",
    )
    licence = f"[{photo['licence']}]({photo['licence_url']})" if pd.notna(photo["licence_url"]) else photo["licence"]
    st.caption(f"[Photo page on Wikimedia Commons]({photo['file_page']}) · Licence: {licence}")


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

show_photo(place)

show_profile(place, tables, "gdp_per_person", prefix="places")
