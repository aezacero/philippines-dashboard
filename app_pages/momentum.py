import pandas as pd
import streamlit as st

from src.charts import draw_momentum
from src.momentum import EARLY, LATE, load_momentum
from src.story import headline_number, story_placeholder, takeaway
from src.ui import INTERIM, NO_TOOLBAR, show_caveats

GDP = INTERIM / "gdp.csv"
SHOWN = 10
WINDOWS = f"{LATE[0]}–{LATE[1]} against {EARLY[0]}–{EARLY[1]}"


@st.cache_data
def read_momentum(modified: float) -> tuple[pd.DataFrame, dict[str, float]]:
    """Momentum for every place; the file's change time makes the cache reload new data."""
    return load_momentum(INTERIM)


table, country = read_momentum(GDP.stat().st_mtime)
ranked = table[~table["left_out"]].sort_values("momentum", ascending=False)

st.title("Who has momentum?")
story_placeholder("Chapter 2 intro: what momentum tells the reader, and why it matters.")

st.markdown(
    f"""
**Momentum** compares how fast GDP per person grew each year in {LATE[0]}–{LATE[1]} with {EARLY[0]}–{EARLY[1]},
minus the country's own change. Above zero, a place sped up more, or slowed less, than the country. It is a signal,
not a forecast.
"""
)

with st.container(horizontal=True, gap="large"):
    headline_number(
        f"{country['early']:.1f}% → {country['late']:.1f}%",
        "The country's GDP per person growth a year",
        f"{EARLY[0]}–{EARLY[1]}, then {LATE[0]}–{LATE[1]}, constant 2018 prices",
    )
    headline_number(
        f"{(ranked['momentum'] > 0).sum()} of {len(ranked)}",
        "places sped up more than the country",
        "or slowed down less",
    )

st.space("small")
takeaway("Takeaway to come: one line on what the ranking shows.")

end = st.segmented_control(
    "Show", ["Speeding up most", "Slowing most"], default="Speeding up most", required=True, key="momentum_end"
)
shown = ranked.head(SHOWN) if end == "Speeding up most" else ranked.tail(SHOWN).iloc[::-1]

st.subheader(f"Momentum in GDP per person, {WINDOWS}")
st.caption(
    f"Left: the change in each place's yearly growth, in percentage points, minus the country's change "
    f"({country['change']:+.1f} points). Right: its growth a year in {EARLY[0]}–{EARLY[1]}, with the country's "
    f"{country['early']:.1f}% dashed; a fast rebound that cooled down sits high here. GDP per person in constant "
    "2018 prices."
)
st.plotly_chart(
    draw_momentum(shown, country["early"]),
    key="momentum_chart",
    config=NO_TOOLBAR,
    alt=f"{end}: {SHOWN} places ranked by momentum, led by {shown['place'].iloc[0]}, "
    f"next to their {EARLY[0]}–{EARLY[1]} growth",
)
show_caveats(shown["place"].tolist(), "gdp_per_person")
st.caption(
    ":material/info: Left out of the ranking: Makati and Taguig, whose boundaries changed in 2020 and 2022, and "
    "Aklan, Ilocos Norte, Nueva Ecija, Pateros and Zamboanga Sibugay, whose 2025 poverty PSA puts below 0.05%."
)

with st.expander(f"All {len(ranked)} places"):
    st.dataframe(
        ranked.assign(rank=range(1, len(ranked) + 1))[["rank", "place", "momentum", "early", "late"]],
        hide_index=True,
        column_config={
            "rank": st.column_config.NumberColumn("Rank", width="small"),
            "place": st.column_config.TextColumn("Place"),
            "momentum": st.column_config.NumberColumn("Momentum (points)", format="%+.1f"),
            "early": st.column_config.NumberColumn(f"Growth a year, {EARLY[0]}–{EARLY[1]} (%)", format="%.1f"),
            "late": st.column_config.NumberColumn(f"Growth a year, {LATE[0]}–{LATE[1]} (%)", format="%.1f"),
        },
        alt=f"Every ranked place's momentum and its growth in both windows, {WINDOWS}",
    )
