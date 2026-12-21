import streamlit as st

from src.story import callout_styles, sources_line
from src.ui import check_data

st.set_page_config(page_title="Mapping Philippine Progress", page_icon="🇵🇭", layout="wide")
check_data()
# the eight-ray sun from the flag, in the top bar
st.logo("static/sun.svg", size="large")

# three menu groups: the story in reading order, tools to explore alone, and notes on the project
page = st.navigation(
    {
        "The story": [
            st.Page("app_pages/overview.py", title="Overview", icon=":material/map:", default=True),
            st.Page("app_pages/progressing.py", title="1. Who is progressing", icon=":material/trending_up:"),
            st.Page("app_pages/momentum.py", title="2. Who has momentum", icon=":material/speed:"),
        ],
        "Explore yourself": [
            st.Page("app_pages/explore.py", title="Explore", icon=":material/travel_explore:"),
            st.Page("app_pages/places.py", title="Places", icon=":material/location_on:"),
            st.Page("app_pages/compare.py", title="Compare", icon=":material/compare_arrows:"),
        ],
        "About": [
            st.Page("app_pages/why_this_matters.py", title="Why this matters", icon=":material/help:"),
            st.Page("app_pages/about.py", title="About this project", icon=":material/info:"),
            st.Page("app_pages/sources.py", title="Sources and data issues", icon=":material/description:"),
        ],
    },
    position="top",
)
callout_styles()
page.run()
sources_line()
