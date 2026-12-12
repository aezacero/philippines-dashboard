import streamlit as st

st.title("About this project")

st.markdown(
    """
I grew up in Metro Manila, and like a lot of people there, I saw the country from a Manila-centric point of view.
School taught me Philippine history through a narrow lens, and the rest of the country stayed a bit of a mystery to
me. That's especially true of the places that aren't tourist spots or famous beaches.

So I wanted to look past Metro Manila, Cebu, Davao and the other big cities you always hear about.

**The question:** what's booming?

First I had to decide what "booming" means. I settled on two things:

- **The economy grows:** total GDP and GDP per person, after inflation.
- **Life gets better for poorer families:** poverty falls, and income rises for the poorest 40% and for middle
  families. PSA doesn't publish a median income for most years, so middle families stand in for it.

**Then: why?** Industries are the main clue, along with climate risks like flooding. PSA's data only goes so far,
so some causes are out of reach.

The map shows every province and large city, who's doing well and who isn't.
"""
)

st.subheader("What's on the map")
st.markdown(
    """
| Layer | What it shows | Years |
|---|---|---|
| GDP per person | What a place produces per person, after inflation | 2018–2025 |
| Total GDP | The size of the economy, after inflation | 2018–2025 |
| Poverty rate | Share of people below the poverty line | 2018, 2021, 2023, 2025 |
| Poorest 40%'s income | Yearly income of the poorest 40% of families | 2018, 2021, 2023, 2025 |
| Middle families' income | Income of the families in the middle, close to the median | 2018, 2021, 2023, 2025 |
| Crowding | People per square km | 2015, 2020, 2024 |
| Biggest industry | Each place's largest of 16 industries | 2018–2025 |
| Flood risk | Share of people in flood-prone areas | One figure |

117 places: 82 provinces, 34 cities and Pateros. Big cities are counted separately from their province.
"""
)

st.subheader("How to use it")
st.markdown(
    """
1. Pick **Bright spots** or **Trouble spots**, then click a card.
2. Change the layer, the view (by year or growth) and the years above the map.
3. Click a bar or pick a place to see its breakdown and where it ranks.
4. Add up to three places to compare.
"""
)

with st.container(horizontal=True):
    st.page_link("app_pages/overview.py", label="Go to the map", icon=":material/map:")
    st.page_link("app_pages/sources.py", label="Sources and data issues", icon=":material/description:")

st.caption(
    "Built with Python, GeoPandas and Streamlit, with a lot of help from Claude Code. "
    "[Code on GitHub](https://github.com/aezacero/philippines-dashboard)."
)
