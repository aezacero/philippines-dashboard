import streamlit as st

from src.ui import link_to_card, load_tables

tables = load_tables()
# the cards these questions point to, by their position on the Overview page
fastest, biggest_drop = tables["bright"][1], tables["bright"][2]
slowest = tables["trouble"][0]

st.title("Why this matters")

st.markdown(
    """
This started as curiosity with a business mindset. Metro Manila is the center of business in the Philippines, and
the numbers show it. But I wanted to know which places beyond it are getting better, which could be worth investing
in, and which are struggling.

I hope this teaches you something new, whether you're Filipino or not! It's a small look at where the Philippines stands
today and how it has changed since 2018.
"""
)

st.subheader("Which provinces are getting better?")
st.markdown(
    """
**So far:** Iligan, Guimaras and Puerto Princesa grew fastest after inflation since 2019. Basilan, Sulu and
Zamboanga Sibugay had the biggest drops in poverty since 2021.

*To dig into: what's driving them?*
"""
)
with st.container(horizontal=True):
    link_to_card("Fastest-growing economies", "Bright spots", fastest)
    link_to_card("Biggest drops in poverty", "Bright spots", biggest_drop)

st.subheader("Which cities could be worth investing in?")
st.markdown(
    """
*To dig into: which signals matter? For example growth, size, crowding and the main industry.*
"""
)
st.page_link("app_pages/overview.py", label="Explore the map", icon=":material/map:")

st.subheader("Which places are struggling since the pandemic?")
st.markdown(
    """
**So far:** Palawan's economy shrank, and Aurora and Biliran grew the slowest. Poverty rose in 7 places.
In Palawan, mining was the biggest industry in 2019 (26% of GDP) and has shrunk 11% a year since.

*To dig into: what's behind Aurora and Biliran, and are the poverty rises real or survey noise?*
"""
)
link_to_card("Slowest economies", "Trouble spots", slowest)
