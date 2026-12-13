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
    show_card_on_map,
    show_map,
    show_profile,
    timeframe_key,
)

# each mode's findings, color and icon; blue and orange stay apart for colorblind readers
MODES = {
    "Bright spots": ("bright", "blue", ":material/trending_up:"),
    "Trouble spots": ("trouble", "orange", ":material/warning:"),
}


# one page of the tutorial each: a title and its text
TUTORIAL = [
    (
        "Welcome",
        (
            "See which parts of the Philippines are growing and which are falling behind, beyond Manila and Cebu.\n\n"
            "This takes four short steps. You can skip it and open it again with **Take the tour**."
        ),
    ),
    (
        "Start with a card",
        (
            "Switch between **Bright spots** (blue) and **Trouble spots** (orange).\n\n"
            "Click **Show on map** on a card to see that finding on the map."
        ),
    ),
    (
        "Change the map",
        (
            "Above the map:\n"
            "- **Layer:** GDP, poverty, income, crowding, industry or flood risk\n"
            "- **View:** a single year, or growth between two years\n"
            "- **Years:** drag the slider"
        ),
    ),
    (
        "Explore a place",
        (
            "Click a bar in the ranking, or type a place under **Highlight a place**.\n\n"
            "You'll see its figures, where it ranks among cities or provinces, and what it produces. "
            "Add up to 3 places to compare."
        ),
    ),
]


def change_step(step: int) -> None:
    st.session_state["tutorial_step"] = step


@st.dialog("How to use this map", width="medium")
def show_tutorial() -> None:
    step = st.session_state.get("tutorial_step", 0)
    title, text = TUTORIAL[step]
    st.progress((step + 1) / len(TUTORIAL), text=f"Step {step + 1} of {len(TUTORIAL)}")
    # the same height on every step, so the buttons below never move
    with st.container(height=190, border=False):
        st.subheader(title)
        st.markdown(text)

    last = step == len(TUTORIAL) - 1
    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        with st.container(horizontal=True, width="content"):
            # these buttons only rerun the pop-up, so it stays open on the next step
            st.button("Back", disabled=step == 0, on_click=change_step, args=(step - 1,), key="tutorial_back")
            if last:
                # a full rerun closes the pop-up
                if st.button("Start exploring", type="primary", key="tutorial_close"):
                    st.rerun()
            else:
                st.button("Next", type="primary", on_click=change_step, args=(step + 1,), key="tutorial_next")
        if not last and st.button("Skip", type="tertiary", key="tutorial_skip"):
            st.rerun()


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

st.title("Mapping Philippine :yellow[Progress]")
with st.container(horizontal=True, vertical_alignment="center"):
    st.caption("Where the country is growing, and where it's falling behind, beyond Manila and Cebu.")
    if st.button("New here? Take the tour", icon=":material/school:", type="tertiary", key="tutorial_open"):
        st.session_state["tutorial_step"] = 0
        show_tutorial()

# set through session state rather than default=, because other pages can pick the mode too
st.session_state.setdefault("mode", "Bright spots")
mode_name = st.segmented_control(
    "Show",
    list(MODES),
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
