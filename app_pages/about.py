import streamlit as st

st.title("About this project")

st.markdown(
    """
Most talk about the Philippine economy is about Metro Manila and Cebu. I wanted to see the rest of the
country: which provinces and cities are growing, which are getting less poor, and which are being left behind.

The data covers all 117 places PSA reports GDP for: 82 provinces, 34 cities and Pateros.

### The questions
1. **What** is booming?
2. **Why?** Industries, flood risk, room to grow.
3. **How?** A closer look at a few places.
4. **So what?** What it means if you want to invest, move or start a business.

The app covers the first two so far.

### What "booming" means here
Two things, both taken from how economists measure regional growth:

- **The economy grows:** GDP after inflation, and population.
- **Life gets better for poorer families:** poverty falls, and the poorest 40% of families earn more.

A place can do one without the other, and that's often the interesting part.

### Built with
Python, pandas, GeoPandas, Plotly and Streamlit.
[Code on GitHub](https://github.com/aezacero/philippines-dashboard).
"""
)
