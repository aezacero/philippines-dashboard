import streamlit as st

st.title("Who is progressing, and who is falling behind?")

st.markdown(
    """
A place is **progressing** when its economy grows faster than the country's *and* its poverty falls faster than
the country's. It is **falling behind** when it does neither.
"""
)

with st.container(border=True):
    st.markdown("**Four groups, from two questions**")
    st.markdown(
        """
- **Inclusive progress:** faster growth per person and a faster fall in poverty than the country
- **Growth without inclusion:** faster growth, but poverty falls more slowly
- **Inclusive but slow:** poverty falls faster, but growth is slower
- **Falling behind:** slower on both
"""
    )
    st.caption(
        "Growth: GDP per person after inflation, 2019 to 2025. Poverty: change in the poverty rate, 2021 to 2025, "
        "in percentage points. Changes inside the survey's margin of error count as no clear change."
    )

st.info(
    "The groups, the places in each, and what drives them are being worked out. Until then, the bright and "
    "trouble spots on the Overview show the first findings.",
    title="Coming soon",
    icon=":material/hourglass_top:",
)
