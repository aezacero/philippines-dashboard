import streamlit as st

from src.ui import check_data

st.set_page_config(page_title="Philippines Dashboard", page_icon="🇵🇭", layout="wide")
check_data()

page = st.navigation(
    [
        st.Page("app_pages/findings.py", title="Findings", icon=":material/lightbulb:", default=True),
        st.Page("app_pages/map.py", title="Map", icon=":material/map:"),
        st.Page("app_pages/so_what.py", title="So what", icon=":material/help:"),
        st.Page("app_pages/about.py", title="About this project", icon=":material/info:"),
        st.Page("app_pages/sources.py", title="Sources and data issues", icon=":material/description:"),
    ],
    position="top",
)
page.run()
