"""Turn the tidy tables from notebooks/01_clean.ipynb into the shapes the dashboard draws."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

# Metro Manila's places share this start of their map code
METRO_MANILA = "PHL.013"


def build_measures(interim: Path, places: pd.DataFrame) -> pd.DataFrame:
    """One row per place, year and measure, with the place's map code."""
    gdp = pd.read_csv(interim / "gdp.csv")
    constant = gdp[gdp["prices"] == "constant"]
    current = gdp[gdp["prices"] == "current"]
    population = pd.read_csv(interim / "population.csv")
    poverty = pd.read_csv(interim / "poverty.csv")
    income = pd.read_csv(interim / "income.csv")

    def long(table: pd.DataFrame, column: str, measure: str) -> pd.DataFrame:
        return table[["place", "year", column]].rename(columns={column: "value"}).assign(measure=measure)

    measures = pd.concat(
        [
            long(constant, "gdp_per_person", "gdp_per_person"),
            long(current, "gdp_per_person", "gdp_per_person_current"),
            long(constant, "total_gdp", "total_gdp"),
            long(current, "total_gdp", "total_gdp_current"),
            long(population, "population", "population"),
            long(population, "density", "density"),
            long(poverty, "poverty_rate", "poverty_rate"),
            long(poverty, "standard_error", "poverty_error"),
            long(income, "poorest_40_income", "poorest_40_income"),
            long(income, "middle_income", "middle_income"),
            long(income, "average_income", "average_income"),
        ]
    ).dropna(subset="value")
    return measures.merge(places[["place", "map_code"]], on="place", validate="many_to_one")


def build_industries(interim: Path, places: pd.DataFrame) -> pd.DataFrame:
    """Each industry's share of GDP (current prices) and its GDP after inflation, plus the whole country."""
    industry = pd.read_csv(interim / "industries.csv")
    wide = industry.pivot(index=["place", "industry", "year"], columns="prices", values="gdp").reset_index()
    wide = wide.merge(places[["place", "map_code"]], on="place", validate="many_to_one")

    national = wide.groupby(["industry", "year"], as_index=False)[["constant", "current"]].sum()
    wide = pd.concat([national.assign(place="Philippines"), wide])

    # current prices, because a share compares industries within one year
    wide["share"] = wide["current"] / wide.groupby(["place", "year"])["current"].transform("sum") * 100
    return wide[["place", "map_code", "industry", "year", "share", "constant"]]


def build_flood_risk(interim: Path, places: pd.DataFrame) -> pd.DataFrame:
    """Each place's flood risk; a city gets the figure for the province around it."""
    flood = pd.read_csv(interim / "flood.csv", index_col="province")["flood_risk"]
    return places[["place", "map_code"]].assign(value=places["province"].map(flood)).dropna()


@dataclass(frozen=True)
class Headline:
    """One finding for the top of the page, and what the map should show for it."""

    label: str
    value: str
    detail: str
    layer: str
    start: int
    end: int
    place: str | None = None


def find_headlines(measures: pd.DataFrame) -> list[Headline]:
    """Four findings that point a first-time visitor to places worth a look."""
    wide = {
        name: rows.pivot(index="place", columns="year", values="value") for name, rows in measures.groupby("measure")
    }
    in_manila = set(measures.loc[measures["map_code"].str.startswith(METRO_MANILA), "place"])

    # Metro Manila's share of the country's output and people
    gdp = wide["total_gdp_current"]
    last_gdp = int(gdp.columns.max())
    people = wide["population"]
    last_census = int(people.columns.max())
    gdp_share = gdp.loc[gdp.index.isin(in_manila), last_gdp].sum() / gdp[last_gdp].sum() * 100
    people_share = people.loc[people.index.isin(in_manila), last_census].sum() / people[last_census].sum() * 100

    # yearly growth after inflation since 2019, the last year before the pandemic
    real = wide["total_gdp"]
    yearly = ((real[last_gdp] / real[2019]) ** (1 / (last_gdp - 2019)) - 1) * 100
    country = ((real[last_gdp].sum() / real[2019].sum()) ** (1 / (last_gdp - 2019)) - 1) * 100
    outside = yearly.drop(in_manila, errors="ignore").sort_values(ascending=False)

    # a fall counts only if it is bigger than its 95% error margin
    rate, error = wide["poverty_rate"], wide["poverty_error"]
    last_poverty = int(rate.columns.max())
    fall = rate[last_poverty] - rate[2021]
    margin = 1.96 * (error[last_poverty] ** 2 + error[2021] ** 2) ** 0.5
    clear_falls = fall[(fall < 0) & (fall.abs() > margin)].sort_values()

    # the poorest 40% against all families, before inflation, which affects both the same way
    last_income = int(wide["poorest_40_income"].columns.max())
    poorest = wide["poorest_40_income"][last_income] / wide["poorest_40_income"][2021]
    average = wide["average_income"][last_income] / wide["average_income"][2021]
    compared = (poorest - average).dropna()

    return [
        Headline(
            label="The Manila gap",
            value=f"{gdp_share:.0f}% of GDP",
            detail=f"Metro Manila produces {gdp_share:.0f}% of the country's GDP with {people_share:.0f}% of its "
            f"people ({last_gdp} and {last_census}).",
            layer="total_gdp",
            start=2019,
            end=last_gdp,
        ),
        Headline(
            label="Fastest-growing economy",
            value=f"{outside.index[0]}",
            detail=f"{outside.iloc[0]:.1f}% a year after inflation, 2019–{last_gdp}, against {country:.1f}% for the "
            f"country. Next: {outside.index[1]} and {outside.index[2]}.",
            layer="total_gdp",
            start=2019,
            end=last_gdp,
            place=outside.index[0],
        ),
        Headline(
            label="Biggest fall in poverty",
            value=f"{clear_falls.index[0]}",
            detail=f"{clear_falls.iloc[0]:+.0f} points, 2021–{last_poverty}, as reported by PSA. "
            f"{len(clear_falls)} places had a fall larger than its error margin.",
            layer="poverty_rate",
            start=2021,
            end=last_poverty,
            place=clear_falls.index[0],
        ),
        Headline(
            label="Who gained more",
            value=f"{(compared > 0).sum()} of {len(compared)} places",
            detail=f"The poorest 40% of families gained faster than the average family, 2021–{last_income}.",
            layer="poorest_40_income",
            start=2021,
            end=last_income,
        ),
    ]
