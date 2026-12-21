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
- GDP is adjusted for inflation using 2018 prices, while family income is in pesos of each year.
- GDP per person is what a place produces per person, not what people earn.
- Growth is the average yearly change, except for poverty, which shows the change in percentage points.
- The poorest 40% are the 4 lowest tenths of families in each place, and middle families are the 5th and 6th.
- A drop in poverty only counts as clear if it's bigger than PSA's margin of error.
"""
)

st.subheader("Data issues")
st.markdown(
    """
- Makati and Taguig swapped 10 neighborhoods, so their growth is blank across 2020 (GDP) and 2025 (income).
- PSA writes "*" when fewer than 0.05% of people are poor, usually because its survey found no poor families there,
  so the app shows "<0.05%" (very low, but not proven to be zero) for San Juan, Pateros, Ilocos Norte, Nueva Ecija,
  Aklan and Zamboanga Sibugay in 2025.
- PSA's 2018 poverty rates come rounded to whole numbers, so small changes from 2018 are rough.
- The two Maguindanaos have no poverty or income figures before 2023, because they were one province until 2022.
- Basilan and Sulu's poverty fell by about 37 points from 2021 to 2025, which is what PSA reports but an unusually
  big drop for four years.
- No Cotabato City: PSA doesn't give it its own GDP.
- Crowding may be off in a few places, like Rizal, where PSA's land area doesn't match the map.
- PSA hides agriculture and mining for Metro Manila.
- Flood risk is by province, so cities show their province's figure, and there is none for Basilan, Sulu,
  Tawi-Tawi or Isabela City.
- Flood risk shows as 0% for eight small island provinces, such as Batanes and Camiguin, likely because the flood
  map leaves out small islands.
- GDP per person looks very high in Makati, Pasay and San Juan, because output is counted where people work.
- PSA's GDP per person uses its own population, which differs from the census in Maguindanao del Norte (+23% in
  2020), Basilan (−13% in 2024) and Lapu-Lapu (+11% in 2024).
- Mandaluyong's average family income fell 28.5% in 2021 and recovered by 2023, likely a small survey sample.
- In a few places and years a lower tenth of families earns more than the one above it, which small survey samples
  can produce; grouping tenths into the poorest 40% and middle families smooths most of it.
- Places with any of these problems are kept out of the Overview's cards, and the Places page notes them.
"""
)
