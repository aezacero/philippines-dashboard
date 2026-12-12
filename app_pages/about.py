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

Built with Python, GeoPandas and Streamlit, with a lot of help from Claude Code.
[Code on GitHub](https://github.com/aezacero/philippines-dashboard).
"""
)
