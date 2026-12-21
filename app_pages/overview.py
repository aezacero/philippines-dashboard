import streamlit as st

from src.overview_map import draw_overview, draw_overview_narrow
from src.tour import draw_explore, draw_modes, draw_places, draw_welcome
from src.ui import load_outline, load_tables, show_card_on_map

# each mode's findings, the color of its cards and lines, and its icon; blue and coral stay apart for colorblind readers
MODES = {
    "Bright spots": ("bright", "#2f6fe0", ":material/trending_up:"),
    "Trouble spots": ("trouble", "#d9482f", ":material/warning:"),
}


# one page of the tutorial each: a title, a short line, and a drawing with arrows
TUTORIAL = [
    (
        "Welcome",
        "These four quick steps show you where the Philippines is growing and where it is falling behind.",
        draw_welcome,
    ),
    ("Pick a story", "Switch between Bright spots and Trouble spots, and open any card on the full map.", draw_modes),
    ("Explore the map", "Choose what to show and which years, then click a bar to see a place.", draw_explore),
    (
        "Dig into places",
        "**Places** shows everything about one province or city, and **Compare** puts up to 3 side by side.",
        draw_places,
    ),
]


def change_step(step: int) -> None:
    st.session_state["tutorial_step"] = step


@st.dialog("How to use this map", width="medium")
def show_tutorial() -> None:
    step = st.session_state.get("tutorial_step", 0)
    title, text, draw = TUTORIAL[step]
    st.progress((step + 1) / len(TUTORIAL), text=f"Step {step + 1} of {len(TUTORIAL)}")
    # the same height on every step, so the buttons below never move
    with st.container(height=380, border=False):
        st.subheader(title)
        st.markdown(text)
        st.image(draw(), width="stretch", alt=f"Drawing of the app for the step: {title}")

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


tables = load_tables()

st.title("Mapping Philippine :yellow[Progress]")
with st.container(horizontal=True, vertical_alignment="center"):
    st.subheader("Which places in the Philippines are progressing, and which are falling behind?")
    if st.button("New here? Take the tour", icon=":material/school:", type="tertiary", key="tutorial_open"):
        st.session_state["tutorial_step"] = 0
        show_tutorial()

# TODO: stand-in intro; replace with the final intention sentence and subtitle
st.markdown(
    "A first look at the 117 provinces and cities, built from official statistics: how their economies grew, "
    "whether poverty fell, and how they compare with the country as a whole."
)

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
cards = tables[mode]

codes = tables["places"].set_index("place")["map_code"].to_dict()
outline = load_outline()
# both versions are sent; the style below shows the wide one on computers and the narrow one on phones
with st.container(key="overview_wide"):
    st.image(
        draw_overview(cards, outline, codes, color),
        width="stretch",
        alt=f"Map of the Philippines with {len(cards)} {mode_name.lower()} cards, each linked to its place by a line",
    )
with st.container(key="overview_narrow"):
    st.image(
        draw_overview_narrow(cards, outline, codes, color),
        width="stretch",
        alt=f"Map of the Philippines with numbered markers, and {len(cards)} {mode_name.lower()} cards below it",
    )
st.html(
    """<style>
    .st-key-overview_narrow { display: none; }
    @media (max-width: 760px) {
        .st-key-overview_wide { display: none; }
        .st-key-overview_narrow { display: block; }
    }
    </style>"""
)
st.caption("Dashed cards are still being worked on: an all-round score and which industries drive growth.")

# the picture can't be clicked, so each finished card gets a button that opens it on the Explore map
ready = [card for card in cards if not card.note]
picked = st.pills(
    "See a card on the map",
    range(len(ready)),
    format_func=lambda i: ready[i].label,
    key=f"open_{mode}",
)
if picked is not None:
    show_card_on_map(ready[picked])
    st.switch_page("app_pages/explore.py")
