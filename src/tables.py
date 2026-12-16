"""Turn the tidy tables from notebooks/01_clean.ipynb into the shapes the dashboard draws."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

# Metro Manila's places share this start of their map code
METRO_MANILA = "PHL.013"
# growth is measured from the last year before the pandemic
GROWTH_START = 2019
INCOME = ("average_income", "middle_income", "poorest_40_income")


@dataclass(frozen=True)
class Caveat:
    """A known problem with some places' figures: shown wherever they appear, and kept out of the cards."""

    places: tuple[str, ...]
    # the measures it affects
    measures: tuple[str, ...]
    text: str


CAVEATS = (
    Caveat(
        ("Aklan", "Ilocos Norte", "Nueva Ecija", "Pateros", "Zamboanga Sibugay"),
        ("poverty_rate", *INCOME),
        "PSA puts poverty here below 0.05% in 2025. That is the official figure, but a surprisingly sharp fall for "
        "a survey, so this place's 2025 poverty and income figures are left out of the Overview's cards.",
    ),
    Caveat(
        ("City of San Juan",),
        ("poverty_rate",),
        "PSA puts poverty here below 0.05% in every survey year; a small survey sample makes this hard to confirm.",
    ),
    Caveat(
        ("City of Makati", "City of Taguig"),
        ("gdp_per_person", "total_gdp", "population", "density"),
        "Neighborhoods moved from Makati to Taguig, so population and GDP per person jump in 2020, and Taguig's "
        "GDP in 2022. Changes across those years aren't comparable.",
    ),
    Caveat(
        ("City of Makati", "Pasay City", "City of San Juan"),
        ("gdp_per_person",),
        "GDP per person looks very high because output is counted where people work, and many workers live "
        "elsewhere.",
    ),
    Caveat(
        ("Maguindanao del Norte",),
        ("gdp_per_person",),
        "PSA's GDP per person here uses a population 23% above the 2020 census, after the province split in two.",
    ),
    Caveat(("Basilan",), ("gdp_per_person",), "PSA's GDP per person here uses a population 13% below the 2024 census."),
    Caveat(
        ("City of Lapu-Lapu",),
        ("gdp_per_person",),
        "PSA's GDP per person here uses a population 11% above the 2024 census.",
    ),
    Caveat(
        ("Batanes", "Biliran", "Camiguin", "Catanduanes", "Dinagat Islands", "Marinduque", "Romblon", "Southern Leyte"),
        ("flood_risk",),
        "Flood risk shows as 0%, likely because the flood map leaves out small islands, not because there is no risk.",
    ),
    Caveat(
        ("City of Mandaluyong",),
        INCOME,
        "Average family income fell 28.5% in 2021 and recovered by 2023: the pandemic plus a small survey sample.",
    ),
)


def caveats_for(places: list[str], measure: str | None = None) -> list[str]:
    """The caveat texts for these places, for one measure or all of them, each once."""
    return [
        caveat.text
        for caveat in CAVEATS
        if set(places) & set(caveat.places) and (measure is None or measure in caveat.measures)
    ]


def flagged(measure: str) -> list[str]:
    """Places with a caveat on this measure, which the cards skip."""
    return [place for caveat in CAVEATS if measure in caveat.measures for place in caveat.places]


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
    """One finding for a card, and the map that goes with it."""

    label: str
    value: str
    detail: str
    layer: str
    # "level" shows the end year; "growth" shows the change from start to end
    view: str
    start: int
    end: int
    # which end of the ranking to show next to the map
    highest: bool = True
    place: str | None = None
    # a group of places to point at instead of one place, by the start of their map codes
    area: str | None = None
    # shown instead of a value while the analysis behind the card is still being written
    note: str | None = None


def pivot_measures(measures: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """One table per measure: a row per place, a column per year."""
    return {
        name: rows.pivot(index="place", columns="year", values="value") for name, rows in measures.groupby("measure")
    }


def yearly_growth(table: pd.DataFrame, start: int, end: int) -> pd.Series:
    return ((table[end] / table[start]) ** (1 / (end - start)) - 1) * 100


def poverty_change(wide: dict[str, pd.DataFrame], start: int, end: int) -> tuple[pd.Series, pd.Series]:
    """Each place's change in poverty rate, and whether it is bigger than its 95% error margin."""
    rate, error = wide["poverty_rate"], wide["poverty_error"]
    change = rate[end] - rate[start]
    margin = 1.96 * (error[end] ** 2 + error[start] ** 2) ** 0.5
    return change.dropna(), change.abs() > margin


def income_gap(wide: dict[str, pd.DataFrame], start: int, end: int) -> pd.Series:
    """How much faster the poorest 40%'s income grew than the average family's, before inflation."""
    poorest = wide["poorest_40_income"][end] / wide["poorest_40_income"][start]
    average = wide["average_income"][end] / wide["average_income"][start]
    return (poorest - average).dropna()


def find_bright_spots(measures: pd.DataFrame) -> list[Headline]:
    wide = pivot_measures(measures)
    in_manila = set(measures.loc[measures["map_code"].str.startswith(METRO_MANILA), "place"])

    gdp, people = wide["total_gdp_current"], wide["population"]
    last_gdp, last_census = int(gdp.columns.max()), int(people.columns.max())
    gdp_share = gdp.loc[gdp.index.isin(in_manila), last_gdp].sum() / gdp[last_gdp].sum() * 100
    people_share = people.loc[people.index.isin(in_manila), last_census].sum() / people[last_census].sum() * 100

    real = wide["total_gdp"]
    growth = yearly_growth(real, GROWTH_START, last_gdp).drop([*in_manila, *flagged("total_gdp")], errors="ignore")
    growth = growth.sort_values(ascending=False)
    country = yearly_growth(real.sum().to_frame().T, GROWTH_START, last_gdp).iloc[0]

    last_poverty = int(wide["poverty_rate"].columns.max())
    change, clear = poverty_change(wide, 2021, last_poverty)
    falls = change[clear & (change < 0)].drop(flagged("poverty_rate"), errors="ignore").sort_values()

    last_income = int(wide["poorest_40_income"].columns.max())
    gap = income_gap(wide, 2021, last_income).drop(flagged("poorest_40_income"), errors="ignore")

    return [
        Headline(
            label="The Manila gap",
            value=f"{gdp_share:.0f}% of GDP",
            detail=f"from {people_share:.0f}% of the people",
            layer="total_gdp",
            view="level",
            start=last_gdp,
            end=last_gdp,
            area=METRO_MANILA,
        ),
        Headline(
            label="Fastest-growing economy",
            value=growth.index[0],
            detail=f"{growth.iloc[0]:.1f}% a year since {GROWTH_START} (country: {country:.1f}%)",
            layer="total_gdp",
            view="growth",
            start=GROWTH_START,
            end=last_gdp,
            place=growth.index[0],
        ),
        Headline(
            label="Biggest drop in poverty",
            value=falls.index[0],
            detail=f"Poverty down {-falls.iloc[0]:.0f} points since 2021, one of {len(falls)} places "
            f"where the fall is beyond the margin of error",
            layer="poverty_rate",
            view="growth",
            start=2021,
            end=last_poverty,
            highest=False,
            place=falls.index[0],
        ),
        Headline(
            label="Poorest families caught up",
            value=f"{(gap > 0).sum()} of {len(gap)} places",
            detail=f"where the poorest 40%'s income grew faster than average from 2021 to {last_income}, "
            f"most of all in {gap.idxmax()}",
            layer="poorest_40_income",
            view="growth",
            start=2021,
            end=last_income,
            place=gap.idxmax(),
        ),
    ]


def find_trouble_spots(measures: pd.DataFrame) -> list[Headline]:
    wide = pivot_measures(measures)
    in_manila = set(measures.loc[measures["map_code"].str.startswith(METRO_MANILA), "place"])

    real = wide["total_gdp"]
    last_gdp = int(real.columns.max())
    growth = yearly_growth(real, GROWTH_START, last_gdp).drop([*in_manila, *flagged("total_gdp")], errors="ignore")
    growth = growth.sort_values()

    rate = wide["poverty_rate"]
    last_poverty = int(rate.columns.max())
    poorest = rate[last_poverty].drop(flagged("poverty_rate"), errors="ignore").sort_values(ascending=False)
    change, clear = poverty_change(wide, 2021, last_poverty)
    rises = change[change > 0].drop(flagged("poverty_rate"), errors="ignore").sort_values(ascending=False)
    clear_rises = rises[clear.reindex(rises.index, fill_value=False)]

    last_income = int(wide["poorest_40_income"].columns.max())
    gap = income_gap(wide, 2021, last_income).drop(flagged("poorest_40_income"), errors="ignore").sort_values()

    people = wide["population"]
    first_census, last_census = 2020, int(people.columns.max())
    shrinking = (people[last_census] / people[first_census] - 1).mul(100).drop(flagged("population"), errors="ignore")
    shrinking = shrinking.sort_values()

    rise_detail = (
        f"where poverty rose since 2021, though only {clear_rises.index[0]}'s rise "
        f"({clear_rises.iloc[0]:+.1f} points) is beyond the margin of error"
    )
    if len(clear_rises) != 1:
        rise_detail = f"where poverty rose since 2021, with {len(clear_rises)} rises beyond the margin of error"
    return [
        Headline(
            label="Slowest economy",
            value=growth.index[0],
            detail=f"{growth.iloc[0]:+.1f}% a year since {GROWTH_START}",
            layer="total_gdp",
            view="growth",
            start=GROWTH_START,
            end=last_gdp,
            highest=False,
            place=growth.index[0],
        ),
        Headline(
            label="Poorest place",
            value=poorest.index[0],
            detail=f"{poorest.iloc[0]:.0f}% below the poverty line in {last_poverty}",
            layer="poverty_rate",
            view="level",
            start=last_poverty,
            end=last_poverty,
            place=poorest.index[0],
        ),
        Headline(
            label="Poverty went up",
            value=f"{len(rises)} places",
            detail=rise_detail,
            layer="poverty_rate",
            view="growth",
            start=2021,
            end=last_poverty,
            place=clear_rises.index[0] if len(clear_rises) else rises.index[0],
        ),
        Headline(
            label="Poorest families fell behind",
            value=f"{(gap < 0).sum()} of {len(gap)} places",
            detail=f"where the average family's income grew faster from 2021 to {last_income}, "
            f"with the widest gap in {gap.index[0]}",
            layer="poorest_40_income",
            view="growth",
            start=2021,
            end=last_income,
            highest=False,
            place=gap.index[0],
        ),
        Headline(
            label="Losing people",
            value=shrinking.index[0],
            detail=f"{shrinking.iloc[0]:.1f}% since {first_census}",
            layer="density",
            view="growth",
            start=first_census,
            end=last_census,
            highest=False,
            place=shrinking.index[0],
        ),
    ]


def find_more_bright_spots(measures: pd.DataFrame) -> list[Headline]:
    """The Overview's other bright cards, including ones whose analysis is still to come."""
    wide = pivot_measures(measures)
    in_manila = set(measures.loc[measures["map_code"].str.startswith(METRO_MANILA), "place"])
    real = wide["total_gdp"]
    last_gdp = int(real.columns.max())
    total = real[last_gdp].sum() / 1e9
    country = yearly_growth(real.sum().to_frame().T, GROWTH_START, last_gdp).iloc[0]
    rich = wide["gdp_per_person"][last_gdp].drop([*in_manila, *flagged("gdp_per_person")], errors="ignore")
    rich = rich.sort_values(ascending=False)
    return [
        Headline(
            label="The whole economy",
            value=f"₱{total / 1000:.1f} trillion",
            detail=f"GDP in {last_gdp} at 2018 prices, up {country:.1f}% a year since {GROWTH_START}",
            layer="total_gdp",
            view="level",
            start=last_gdp,
            end=last_gdp,
        ),
        Headline(
            label="Richest beyond Manila",
            value=rich.index[0],
            detail=f"₱{rich.iloc[0]:,.0f} of GDP per person in {last_gdp}",
            layer="gdp_per_person",
            view="level",
            start=last_gdp,
            end=last_gdp,
            place=rich.index[0],
        ),
        Headline(
            label="Best all-round performer",
            value="",
            detail="The top place on one score for growth, people, poverty and the poorest families' income",
            layer="total_gdp",
            view="growth",
            start=GROWTH_START,
            end=last_gdp,
            note="Coming soon",
        ),
        Headline(
            label="Fastest-growing industry",
            value="",
            detail="The industries that added the most to growth, place by place",
            layer="industry",
            view="level",
            start=last_gdp,
            end=last_gdp,
            note="Coming soon",
        ),
    ]


def find_more_trouble_spots(measures: pd.DataFrame, flood_risk: pd.DataFrame) -> list[Headline]:
    """The Overview's other trouble cards, including one whose analysis is still to come."""
    wide = pivot_measures(measures)
    last_gdp = int(wide["gdp_per_person"].columns.max())
    poorest = wide["gdp_per_person"][last_gdp].drop(flagged("gdp_per_person"), errors="ignore").sort_values()
    flood = flood_risk.set_index("place")["value"].drop(flagged("flood_risk"), errors="ignore")
    flood = flood.sort_values(ascending=False)
    return [
        Headline(
            label="Lowest output per person",
            value=poorest.index[0],
            detail=f"₱{poorest.iloc[0]:,.0f} of GDP per person in {last_gdp}",
            layer="gdp_per_person",
            view="level",
            start=last_gdp,
            end=last_gdp,
            highest=False,
            place=poorest.index[0],
        ),
        Headline(
            label="Most exposed to floods",
            value=flood.index[0],
            detail=f"{flood.iloc[0]:.0f}% of people live where a 1-in-100-year flood goes above 30 cm",
            layer="flood_risk",
            view="level",
            start=last_gdp,
            end=last_gdp,
            place=flood.index[0],
        ),
        Headline(
            label="Weakest all-round performer",
            value="",
            detail="The bottom place on the same score for growth, people, poverty and income",
            layer="total_gdp",
            view="growth",
            start=GROWTH_START,
            end=last_gdp,
            highest=False,
            note="Coming soon",
        ),
    ]


def ordinal(number: int) -> str:
    suffix = "th" if 10 <= number % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    return f"{number}{suffix}"


def rank_place(measures: pd.DataFrame, places: pd.DataFrame, place: str, key: str) -> str:
    """'3rd highest of 35 cities': the place's latest rank among places of its own kind."""
    kind = places.set_index("place")["kind"].get(place)
    peers = places.loc[places["kind"] == kind, "place"]
    rows = measures[(measures["measure"] == key) & measures["place"].isin(peers)]
    if place not in set(rows["place"]):
        return ""
    year = rows.loc[rows["place"] == place, "year"].max()
    values = rows[rows["year"] == year].set_index("place")["value"]
    from_top = int(values.rank(ascending=False, method="min")[place])
    from_bottom = int(values.rank(ascending=True, method="min")[place])
    # count from whichever end is closer, so it reads "2nd lowest" rather than "81st highest"
    rank, word = (from_top, "highest") if from_top <= from_bottom else (from_bottom, "lowest")
    group = "cities" if kind == "city" else "provinces"
    position = word.capitalize() if rank == 1 else f"{ordinal(rank)} {word}"
    return f"{position} of {len(values)} {group}"
