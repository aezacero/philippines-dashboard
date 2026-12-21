"""Find a photo of each place on Wikipedia and save its link and credit to data/interim/photos.csv.

The app shows the photos straight from Wikimedia, so only links are saved. Run: uv run python src/fetch_photos.py
"""

import re
import time
from pathlib import Path

import pandas as pd
import requests

INTERIM = Path("data/interim")
API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "PhilippinesDashboard/0.1 (personal data project)"}
# pictures that are seals, flags, maps or icons rather than photos
NOT_PHOTOS = re.compile(r"seal|flag|logo|map|locator|ph_|coat|icon|emblem|commons-logo", re.IGNORECASE)
COLUMNS = ["place", "article", "image_url", "file_page", "author", "licence", "licence_url"]


def ask(**params) -> dict:
    """One call to Wikipedia's API, waiting when it asks us to slow down."""
    while True:
        response = requests.get(API, params={"format": "json", **params}, headers=HEADERS, timeout=30)
        if response.status_code == 429:
            time.sleep(int(response.headers.get("retry-after", 20)) + 1)
            continue
        response.raise_for_status()
        # one request a second keeps well under Wikipedia's limits
        time.sleep(1)
        return response.json()


def titles(place: str, kind: str) -> list[str]:
    """Wikipedia article titles to try, most likely first: 'City of Iligan' is 'Iligan'."""
    name = re.sub(r"^City of ", "", place)
    if kind == "province":
        return [f"{name} (province)", name]
    return [name, f"{name} City", f"{name}, Metro Manila"]


def is_match(description: str, kind: str) -> bool:
    """A Philippine place of the right kind: 'Cebu' is the province's article, so the city must be 'Cebu City'."""
    if kind == "city" and description.startswith("Province"):
        return False
    return "Philippines" in description


def find_article(place: str, kind: str) -> tuple[str, str | None] | None:
    """The article's title and its lead image (picked by Wikipedia, free licences only), if the article exists."""
    for title in titles(place, kind):
        pages = ask(
            action="query", titles=title, redirects=1, prop="description|pageimages", piprop="name", pilicense="free"
        )["query"]["pages"]
        page = next(iter(pages.values()))
        if "missing" not in page and is_match(page.get("description", ""), kind):
            return page["title"], page.get("pageimage")
    return None


def is_photo(file_name: str) -> bool:
    return file_name.lower().endswith((".jpg", ".jpeg")) and not NOT_PHOTOS.search(file_name)


def first_photo(article: str) -> str | None:
    """The first JPEG in the article that is not a seal, flag or map."""
    for name in ask(action="parse", page=article, prop="images")["parse"]["images"]:
        if is_photo(name):
            return name
    return None


def describe(file_name: str) -> dict:
    """An 800-pixel link to the photo, its page on Wikimedia Commons, and who took it under which licence."""
    pages = ask(action="query", titles=f"File:{file_name}", prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=800)[
        "query"
    ]["pages"]
    info = next(iter(pages.values()))["imageinfo"][0]
    meta = info.get("extmetadata", {})
    # the author is stored as HTML, often a link to their user page
    author = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()
    return {
        "image_url": info["thumburl"],
        "file_page": info["descriptionurl"],
        "author": author or "Unknown",
        "licence": meta.get("LicenseShortName", {}).get("value", ""),
        "licence_url": meta.get("LicenseUrl", {}).get("value", ""),
    }


def photo_row(place: str, kind: str) -> dict:
    """One row of photos.csv; only the place name is filled when no usable photo is found."""
    found = find_article(place, kind)
    if found is None:
        return {"place": place}
    article, lead = found
    photo = lead if lead and is_photo(lead) else first_photo(article)
    if photo is None:
        return {"place": place, "article": article}
    return {"place": place, "article": article, **describe(photo)}


def main() -> None:
    places = pd.read_csv(INTERIM / "places.csv")
    rows = [photo_row(place, kind) for place, kind in zip(places["place"], places["kind"])]
    photos = pd.DataFrame(rows, columns=COLUMNS)
    photos.to_csv(INTERIM / "photos.csv", index=False)

    missing = photos.loc[photos["image_url"].isna(), "place"]
    print(f"Found photos for {len(photos) - len(missing)} of {len(photos)} places")
    if len(missing):
        print("No usable photo:", ", ".join(missing))


if __name__ == "__main__":
    main()
