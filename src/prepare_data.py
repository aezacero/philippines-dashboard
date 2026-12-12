"""Turn the raw files into the files the dashboard reads, in data/processed/."""

from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

# PSA spells these places differently in its poverty and population tables
RENAME = {
    "Mt. Province": "Mountain Province",
    "Isabela City": "City of Isabela",
    "City of Cagayan De Oro": "City of Cagayan de Oro",
    "Tawi-tawi": "Tawi-Tawi",
}

# short industry names that fit on a chart
INDUSTRIES = {
    "Agriculture, Forestry, and Fishing": "Agriculture",
    "Mining and Quarrying": "Mining",
    "Electricity, Steam, Water and Waste Management": "Electricity and water",
    "Wholesale and Retail Trade; Repair of Motor Vehicles and Motorcycles": "Trade",
    "Transportation and Storage": "Transport",
    "Accommodation and Food Service Activities": "Hotels and restaurants",
    "Information and Communication": "IT and communication",
    "Financial and Insurance Activities": "Finance",
    "Real Estate and Ownership of Dwellings": "Real estate",
    "Professional and Business Services": "Business services",
    "Public Administration and Defense; Compulsory Social Activities": "Government",
    "Human Health and Social Work Activities": "Health",
    "Other Services": "Other services",
}

# Basilan, Sulu, Tawi-Tawi and Isabela City are missing or incomplete in the cyclone file
NO_FLOOD_DATA = ["PH19007", "PH19066", "PH19070", "PH09097"]


def read_psa(filename: str) -> pd.DataFrame:
    """Read a PSA file, where missing values are written as ".." or "-" and hidden ones as "/s"."""
    return pd.read_csv(RAW / "psa" / filename, encoding="cp1252", na_values=["..", "-", "/s"])


def clean_names(names: pd.Series) -> pd.Series:
    """'....Pampanga (w/o the City of Angeles) 2/, a/' becomes 'Pampanga'."""
    return (
        names.str.lstrip(".")
        .str.replace(r" \(.*", "", regex=True)  # everything from the first bracket
        .str.replace(r"\s+(r?\d|[a-c]/|\*).*", "", regex=True)  # footnotes such as r1, 2/, a/ and *
        .replace(RENAME)
    )


def to_long(table: pd.DataFrame, columns: list[str], measure: str) -> pd.DataFrame:
    """One row per place and year. Each column name must contain its year."""
    long = table.melt(id_vars="place", value_vars=columns, var_name="year", value_name="value")
    # .* takes the last year in the name, since "Constant 2018 Prices 2025" has two
    long["year"] = long["year"].str.extract(r".*(20\d\d)", expand=False).astype(int)
    return long.assign(measure=measure)


def load_gdp(filename: str, measure: str, prices: str = "Constant") -> pd.DataFrame:
    """Constant prices by default, so changes over time are not just inflation."""
    table = read_psa(filename)
    table = table[table["Geolocation"].str.startswith("..")]
    table = table.assign(place=table["Geolocation"].str.lstrip("."))
    return to_long(table, [c for c in table.columns if prices in c], measure)


def load_poverty() -> pd.DataFrame:
    table = read_psa("poverty.csv")
    table = table.assign(place=clean_names(table["Geolocation"]))
    return to_long(table, [c for c in table.columns if c.startswith("Poverty Incidence")], "poverty_rate")


def load_population() -> pd.DataFrame:
    table = read_psa("population.csv")
    location = table["Geographic Location"]

    # four dots mark provinces and large cities, six mark towns; the City of Isabela is listed among the towns
    table = table[location.str.match(r"\.{4}[^.]") | location.str.contains("City of Isabela")]
    table = table.assign(place=clean_names(table["Geographic Location"]))

    population = [c for c in table.columns if c.endswith(" Population")]
    density = [c for c in table.columns if "Population Density (persons" in c]
    return pd.concat([to_long(table, population, "population"), to_long(table, density, "density")])


def build_measures(places: pd.DataFrame) -> pd.DataFrame:
    """Stack every measure into one table: place, map_code, year, measure, value."""
    measures = pd.concat(
        [
            load_gdp("gdp_per_person.csv", "gdp_per_person"),
            load_gdp("gdp_per_person.csv", "gdp_per_person_current", prices="Current"),
            load_gdp("total_gdp.csv", "total_gdp"),
            load_poverty(),
            load_population(),
        ]
    )
    # PSA reports total GDP in thousands of pesos
    measures.loc[measures["measure"] == "total_gdp", "value"] *= 1000

    # inner keeps only the 117 places
    measures = measures.merge(places[["place", "map_code"]], on="place", how="inner", validate="many_to_one")

    # every measure must cover every place in every year, once
    assert not measures.duplicated(["place", "year", "measure"]).any()
    assert (measures.groupby(["measure", "year"])["place"].nunique() == len(places)).all()

    return measures.dropna(subset="value")[["place", "map_code", "year", "measure", "value"]]


def build_national() -> pd.DataFrame:
    """Figures for the whole country: year, measure, value."""
    gdp = pd.concat(
        [
            load_gdp("total_gdp.csv", "total_gdp"),
            load_gdp("total_gdp.csv", "total_gdp_current", prices="Current"),
            load_gdp("gdp_per_person.csv", "gdp_per_person_current", prices="Current"),
        ]
    ).pivot(index=["place", "year"], columns="measure", values="value")
    gdp[["total_gdp", "total_gdp_current"]] *= 1000  # thousands of pesos to pesos

    # GDP per person can't be averaged across places, so rebuild the population behind it and divide the totals
    gdp["people"] = gdp["total_gdp_current"] / gdp["gdp_per_person_current"]
    totals = gdp.groupby("year")[["total_gdp", "total_gdp_current", "people"]].sum()
    totals["gdp_per_person_current"] = totals["total_gdp_current"] / totals["people"]
    totals = totals.drop(columns="people").reset_index().melt(id_vars="year", var_name="measure")

    # the poverty and population tables have a row for the whole country
    poverty = read_psa("poverty.csv")
    poverty = poverty[poverty["Geolocation"].str.startswith("PHILIPPINES")].assign(place="Philippines")
    population = read_psa("population.csv")
    population = population[population["Geographic Location"] == "PHILIPPINES"].assign(place="Philippines")

    return pd.concat(
        [
            totals,
            to_long(poverty, [c for c in poverty.columns if c.startswith("Poverty Incidence")], "poverty_rate"),
            to_long(population, [c for c in population.columns if c.endswith(" Population")], "population"),
        ]
    )[["year", "measure", "value"]]


def build_industries(places: pd.DataFrame) -> pd.DataFrame:
    """Each industry's GDP in each place and in the Philippines, in pesos."""
    table = read_psa("gdp_by_industry.csv")
    table = table[table["Geolocation"].str.startswith("..")]
    table = table.assign(place=table["Geolocation"].str.lstrip("."), industry=table["Sector"].replace(INDUSTRIES))

    long = table.melt(id_vars=["place", "industry"], value_vars=[c for c in table.columns if "Prices" in c])
    long["year"] = long["variable"].str[-4:].astype(int)
    long["prices"] = long["variable"].str.contains("Constant").map({True: "constant", False: "current"})
    long["value"] *= 1000  # thousands of pesos to pesos

    industries = long.pivot(index=["place", "industry", "year"], columns="prices", values="value").reset_index()
    industries = industries.merge(places[["place", "map_code"]], on="place", validate="many_to_one")
    assert len(industries) == 117 * 16 * 8

    national = industries.groupby(["industry", "year"], as_index=False)[["constant", "current"]].sum()
    industries = pd.concat([national.assign(place="Philippines"), industries])

    # current prices, because a share compares industries within one year
    total = industries.groupby(["place", "year"])["current"].transform("sum")
    industries["share"] = industries["current"] / total * 100
    return industries[["place", "map_code", "industry", "year", "share", "constant"]]


def build_flood_risk(places: pd.DataFrame) -> pd.DataFrame:
    """% of people living where a once-in-100-years flood would be deeper than 30 cm."""
    flood = pd.read_csv(RAW / "hazards" / "PHL_ADM2_flood_exposure.csv", index_col="ADM2_PCODE")
    cyclone = pd.read_csv(RAW / "hazards" / "PHL_ADM2_cyclone_exposure.csv", index_col="ADM2_PCODE")

    # only women are counted in both files, so use women for the share
    women = cyclone[[f"kt34_female_pop_cat{level}" for level in [1, 2, 3]]].sum(axis=1)
    risk = (flood["RP100_female_pop_30cm"] / women * 100).drop(NO_FLOOD_DATA)

    # the figures cover whole provinces; a city's map code starts with the 11 characters of its province's code
    provinces = gpd.read_file(
        RAW / "boundaries" / "phl_admin_boundaries.gdb.zip", layer="phl_admin2", ignore_geometry=True
    ).set_index("adm2_pcode")["adm2_srcid"]
    value = places["map_code"].str[:11].map(provinces).map(risk)
    return places[["place", "map_code"]].assign(value=value).dropna()


def build_shapes(places: pd.DataFrame) -> gpd.GeoDataFrame:
    """One map shape per place, with large cities cut out of their provinces."""
    pieces = gpd.read_file(RAW / "boundaries" / "phl_admin_boundaries.gdb.zip", layer="phl_admin3")

    # a city with its own GDP keeps its own code; every other town takes its province's code
    has_own_gdp = pieces["adm3_pcode"].isin(places["map_code"])
    pieces["map_code"] = pieces["adm3_pcode"].where(has_own_gdp, pieces["adm2_pcode"])
    pieces = pieces[pieces["map_code"].isin(places["map_code"])].to_crs("EPSG:32651")

    shapes = pieces[["map_code", "geometry"]].dissolve("map_code").reset_index()
    assert set(shapes["map_code"]) == set(places["map_code"])

    # remove detail smaller than about 200 m, then switch back to longitude and latitude
    shapes["geometry"] = shapes.geometry.simplify_coverage(200)
    return shapes.to_crs("EPSG:4326")


if __name__ == "__main__":
    places = pd.read_csv(ROOT / "src" / "place_codes.csv")
    assert len(places) == 117

    OUT.mkdir(parents=True, exist_ok=True)
    measures = build_measures(places)
    measures.to_csv(OUT / "measures.csv", index=False)
    build_national().to_csv(OUT / "national.csv", index=False)
    build_industries(places).to_csv(OUT / "industries.csv", index=False)
    build_flood_risk(places).to_csv(OUT / "flood_risk.csv", index=False)
    # 4 decimals of a degree is about 11 m, finer than the 200 m detail kept above
    build_shapes(places).to_file(OUT / "shapes.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)
    print(measures.groupby("measure")["year"].agg(["min", "max", "count"]))
