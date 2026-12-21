"""Callouts for the story pages: a big headline number, a pull quote, a takeaway line, and the sources line."""

import re

import streamlit as st

# blue from the bright-spot cards; it reads on both the sand and the near-black background
ACCENT = "#2f6fe0"

# one style block for every callout, keyed by the start of each container's key
CALLOUT_STYLE = f"""<style>
[class*="st-key-callout_value_"] p {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: clamp(2.6rem, 6vw, 4rem);
    font-weight: 700;
    line-height: 1.05;
    margin: 0;
}}
[class*="st-key-callout_quote_"] {{
    border-left: 4px solid {ACCENT};
    padding: 0.25rem 0 0.25rem 1.25rem;
}}
[class*="st-key-callout_quotetext_"] p {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 1.4rem;
    font-weight: 500;
    line-height: 1.35;
}}
</style>"""


def callout_styles() -> None:
    """Add the callout style to the page; called once per run, before the page itself."""
    st.html(CALLOUT_STYLE)


def make_key(kind: str, text: str) -> str:
    """A container key from the callout's text, so each callout on a page gets its own."""
    return f"callout_{kind}_" + re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40]


def headline_number(value: str, label: str, detail: str | None = None) -> None:
    """One big number in the theme's blue, with a line saying what it counts and an optional small note."""
    with st.container(key=make_key("number", f"{value} {label}"), gap="small"):
        # only the inner container's text is set large
        with st.container(key=make_key("value", f"{value} {label}")):
            st.markdown(f":blue[{value}]")
        st.markdown(f"**{label}**")
        if detail:
            st.caption(detail)


def pull_quote(text: str, source: str | None = None) -> None:
    """A sentence set large, with a colored bar on the left."""
    with st.container(key=make_key("quote", text)):
        with st.container(key=make_key("quotetext", text)):
            st.markdown(text)
        if source:
            st.caption(f"— {source}")


def takeaway(text: str) -> None:
    """The one-line point of the chart below it."""
    st.markdown(f":blue[:material/arrow_forward:] **{text}**")


def story_placeholder(what: str) -> None:
    """A clearly marked gap where story text will go."""
    st.info(what, title="Story text to come", icon=":material/edit_note:")


def sources_line() -> None:
    """The short sources line at the bottom of every page."""
    st.divider()
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        st.caption(
            "Sources: Philippine Statistics Authority (GDP, poverty, family income, population); "
            "HDX (map boundaries; flood risk from HeiGIT). GDP is in constant 2018 prices."
        )
        st.page_link(
            "app_pages/sources.py", label="Sources and data issues", icon=":material/description:", width="content"
        )
