"""Momentum: whether a place's GDP per person growth sped up or slowed after the rebound, against the country."""

from pathlib import Path

import pandas as pd

# both windows start after the 2020 crash, so momentum doesn't measure the bounce back
EARLY = (2021, 2023)
LATE = (2023, 2025)
# boundary changes (Makati, Taguig) and PSA's "*" poverty values in 2025 keep these places out of the ranking
LEFT_OUT = (
    "City of Makati",
    "City of Taguig",
    "Aklan",
    "Ilocos Norte",
    "Nueva Ecija",
    "Pateros",
    "Zamboanga Sibugay",
)


def yearly_growth(values: pd.DataFrame, window: tuple[int, int]) -> pd.Series:
    """Compound growth per year between the window's two years, in %, for each row (a column per year)."""
    start, end = window
    return ((values[end] / values[start]) ** (1 / (end - start)) - 1) * 100


def national_gdp_per_person(constant: pd.DataFrame) -> pd.Series:
    """The country's GDP per person each year: total GDP over total population, summed over the 117 places."""
    totals = constant.groupby("year")[["total_gdp", "implied_pop"]].sum()
    return totals["total_gdp"] / totals["implied_pop"]


def build_momentum(gdp: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """Each place's growth in both windows and its momentum, plus the same figures for the country.

    Momentum is the change in yearly growth from the early window to the late one, minus the country's change,
    in percentage points: above 0 means the place sped up more (or slowed less) than the country.
    """
    constant = gdp[gdp["prices"] == "constant"]
    per_person = constant.pivot(index="place", columns="year", values="gdp_per_person")
    # one row for the country, laid out like the places' table
    national = national_gdp_per_person(constant).to_frame().T

    country = {"early": float(yearly_growth(national, EARLY).iloc[0]), "late": float(yearly_growth(national, LATE).iloc[0])}
    country["change"] = country["late"] - country["early"]

    table = pd.DataFrame({"early": yearly_growth(per_person, EARLY), "late": yearly_growth(per_person, LATE)})
    table["change"] = table["late"] - table["early"]
    table["momentum"] = table["change"] - country["change"]
    table["left_out"] = table.index.isin(LEFT_OUT)
    return table.dropna(subset="momentum").rename_axis("place").reset_index(), country


def load_momentum(interim: Path) -> tuple[pd.DataFrame, dict[str, float]]:
    return build_momentum(pd.read_csv(interim / "gdp.csv"))
