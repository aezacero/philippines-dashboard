import streamlit as st

PSA = "https://openstat.psa.gov.ph"

st.title("Sources and data issues")

st.subheader("Sources")
st.markdown(
    f"""
| Data | Years | From |
|---|---|---|
| GDP, GDP per person, GDP by industry | 2018–2025 | [PSA]({PSA}) |
| Poverty rate | 2018, 2021, 2023, 2025 | [PSA](https://psa.gov.ph/statistics/poverty) |
| Family income | 2018, 2021, 2023, 2025 | [PSA family income survey](https://psa.gov.ph/statistics/income-expenditure/fies) |
| Population and crowding | 2015, 2020, 2024 | [PSA]({PSA}) |
| Flood risk | — | [HeiGIT, via HDX](https://data.humdata.org/dataset/philippines---risk-assessment-indicators) |
| Map | — | [HDX](https://data.humdata.org/dataset/cod-ab-phl) |
"""
)

st.subheader("How to read it")
st.markdown(
    """
- Big cities are counted separately from their province.
- GDP is adjusted for inflation, using 2018 prices. Family income is in pesos of each year, not adjusted for inflation.
- GDP per person is what a place produces per person, not what people earn.
- Growth is the average yearly change. Poverty shows the change in percentage points.
- Poorest 40% = the 4 lowest tenths of families in each place. Middle = the 5th and 6th tenths.
- A drop in poverty only counts as clear if it's bigger than PSA's margin of error.
"""
)

st.subheader("Data issues")
st.markdown(
    """
- Makati and Taguig swapped 10 neighborhoods, so their growth is blank across 2020 (GDP) and 2025 (income).
- No poverty or income figures for the two Maguindanaos before 2023. They were one province until 2022.
- Basilan and Sulu's poverty fell by about 37 points from 2021 to 2025. That's what PSA reports, but it's an unusually
  big drop for four years.
- No Cotabato City: PSA doesn't give it its own GDP.
- Crowding may be off in a few places, like Rizal, where PSA's land area doesn't match the map.
- PSA hides agriculture and mining for Metro Manila.
- Flood risk is by province, so cities show their province's figure. No figure for Basilan, Sulu, Tawi-Tawi or
  Isabela City.
"""
)
