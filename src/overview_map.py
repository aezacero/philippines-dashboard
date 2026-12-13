"""The Overview's picture: a still map of the country with cards on both sides and a line from each card to its place.

Phones get a narrower version, with the cards under the map.
"""

import math
import textwrap
from dataclasses import dataclass
from xml.sax.saxutils import escape

import geopandas as gpd

from src.tables import Headline

# the picture's own units; the browser scales it to the page width
WIDTH, HEIGHT = 1240, 800
CARD_WIDTH, CARD_HEIGHT, CARD_GAP, TOP = 320, 176, 22, 12
SLOTS = 4
# the map sits between the two columns of cards
MAP_LEFT, MAP_RIGHT = CARD_WIDTH + 60, WIDTH - CARD_WIDTH - 60
# Streamlit shows the picture as an image, which cannot load web fonts, so similar system fonts come next
HEADING_FONT = "'Bricolage Grotesque', 'Avenir Next', 'Segoe UI', Helvetica, Arial, sans-serif"
TEXT_FONT = "'Plus Jakarta Sans', 'Avenir Next', 'Segoe UI', Helvetica, Arial, sans-serif"
# mid-tones that read on both the light and the dark page background
LAND, PENDING = "#8a94a8", "#4b5568"


@dataclass
class Outline:
    """Every place as an SVG path, a point inside each one for the lines to end at, and each one's bounding box."""

    paths: dict[str, str]
    points: dict[str, tuple[float, float]]
    # left, top, right, bottom in the picture's units
    boxes: dict[str, tuple[float, float, float, float]]


def build_outline(shapes: dict) -> Outline:
    places = gpd.GeoDataFrame.from_features(shapes["features"])
    # fewer corners keep the picture light; 0.01 degrees is about 1 km
    places["geometry"] = places.simplify(0.01)
    west, south, east, north = places.total_bounds
    # longitude degrees are shorter than latitude degrees this far from the equator
    squeeze = math.cos(math.radians((south + north) / 2))
    scale = min((MAP_RIGHT - MAP_LEFT) / ((east - west) * squeeze), (HEIGHT - 20) / (north - south))
    left = (MAP_LEFT + MAP_RIGHT) / 2 - (east - west) * squeeze * scale / 2

    def project(lon: float, lat: float) -> tuple[float, float]:
        return left + (lon - west) * squeeze * scale, 10 + (north - lat) * scale

    def path(geometry) -> str:
        polygons = geometry.geoms if geometry.geom_type == "MultiPolygon" else [geometry]
        rings = []
        for polygon in polygons:
            corners = [project(lon, lat) for lon, lat in polygon.exterior.coords]
            rings.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in corners) + "Z")
        return "".join(rings)

    inside = places.representative_point()
    boxes = {}
    for code, (min_lon, min_lat, max_lon, max_lat) in zip(places["map_code"], places.bounds.to_numpy()):
        left_x, top_y = project(min_lon, max_lat)
        right_x, bottom_y = project(max_lon, min_lat)
        boxes[code] = (left_x, top_y, right_x, bottom_y)
    return Outline(
        paths=dict(zip(places["map_code"], places.geometry.map(path))),
        points={code: project(point.x, point.y) for code, point in zip(places["map_code"], inside)},
        boxes=boxes,
    )


def card_target(card: Headline, outline: Outline, codes: dict[str, str]) -> tuple[float, float] | None:
    """Where a card's line ends: its place, or the middle of its group of places."""
    if card.place:
        return outline.points[codes[card.place]]
    if card.area:
        points = [point for code, point in outline.points.items() if code.startswith(card.area)]
        return sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points)
    return None


def arrange(cards: list[Headline], targets: list) -> tuple[list[int], list[int]]:
    """Which cards go left and right, top to bottom, so the lines cross as little as possible."""
    pointing = sorted((i for i, t in enumerate(targets) if t), key=lambda i: targets[i][0])
    free = [i for i, t in enumerate(targets) if not t]
    middle = (MAP_LEFT + MAP_RIGHT) / 2
    left = [i for i in pointing if targets[i][0] < middle][:SLOTS]
    right = [i for i in pointing if i not in left]
    # a side that is full sends its extra cards across
    while len(right) > SLOTS:
        left.append(right.pop(0))
    by_height = lambda side: sorted(side, key=lambda i: targets[i][1])
    left, right = by_height(left), by_height(right)
    for i in free:
        (left if len(left) < SLOTS else right).append(i)
    return left, right


def draw_card(
    card: Headline, x: float, y: float, color: str, width: float = CARD_WIDTH, height: float = CARD_HEIGHT, k: float = 1
) -> str:
    """One card: a color block with white text, or a gray dashed block while its analysis is still to come.

    k scales the text, so the phone version can use bigger letters.
    """
    # about 40 characters fit on a line of the wide card
    detail = textwrap.wrap(card.detail, int(40 * width / CARD_WIDTH / k))[:3]
    if card.note:
        box = (
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="18" fill="{PENDING}"/>'
            f'<rect x="{x + 6}" y="{y + 6}" width="{width - 12}" height="{height - 12}" rx="13" '
            f'fill="none" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="6 6"/>'
        )
        ink, value, faint = "#ffffff", card.note, 0.8
    else:
        box = f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="18" fill="{color}"/>'
        ink, value, faint = "#ffffff", card.value, 0.85
    pad = 22 * k
    lines = "".join(
        f'<tspan x="{x + pad}" dy="{0 if n == 0 else 19 * k}">{escape(line)}</tspan>' for n, line in enumerate(detail)
    )
    return (
        f"{box}"
        f'<text x="{x + pad}" y="{y + 34 * k}" fill="{ink}" font-size="{15 * k}" font-weight="600" '
        f'opacity="{faint}">{escape(card.label)}</text>'
        f'<text x="{x + pad}" y="{y + 76 * k}" fill="{ink}" font-size="{31 * k}" font-weight="700" '
        f'font-family="{HEADING_FONT}">{escape(value)}</text>'
        f'<text x="{x + pad}" y="{y + 110 * k}" fill="{ink}" font-size="{14.5 * k}" opacity="{faint}">{lines}</text>'
    )


def draw_land(cards: list[Headline], outline: Outline, codes: dict[str, str], color: str) -> str:
    """The country, with the places the cards point at filled in the cards' color."""
    marked = {codes[card.place] for card in cards if card.place}
    marked |= {code for card in cards if card.area for code in outline.paths if code.startswith(card.area)}
    return "".join(
        f'<path d="{d}" fill="{color if code in marked else LAND}" '
        f'fill-opacity="{0.95 if code in marked else 0.4}" stroke="#ffffff" stroke-opacity="0.35" '
        f'stroke-width="0.5"/>'
        for code, d in outline.paths.items()
    )


def draw_overview(cards: list[Headline], outline: Outline, codes: dict[str, str], color: str) -> str:
    """The whole picture as SVG, in colors that work on both the light and the dark background."""
    targets = [card_target(card, outline, codes) for card in cards]
    left, right = arrange(cards, targets)
    blocks, links = [], []
    for side, order in (("left", left), ("right", right)):
        x = 0 if side == "left" else WIDTH - CARD_WIDTH
        for slot, i in enumerate(order):
            y = TOP + slot * (CARD_HEIGHT + CARD_GAP)
            blocks.append(draw_card(cards[i], x, y, color))
            if targets[i]:
                start_x = x + CARD_WIDTH if side == "left" else x
                end_x, end_y = targets[i]
                bend = 70 if side == "left" else -70
                middle_y = y + CARD_HEIGHT / 2
                links.append(
                    f'<path d="M{start_x},{middle_y} C{start_x + bend},{middle_y} {end_x - bend},{end_y} '
                    f'{end_x},{end_y}" fill="none" stroke="{color}" stroke-width="2.2" stroke-opacity="0.9"/>'
                    f'<circle cx="{start_x}" cy="{middle_y}" r="4" fill="{color}"/>'
                    f'<circle cx="{end_x}" cy="{end_y}" r="6.5" fill="{color}" stroke="#ffffff" stroke-width="2"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'font-family="{TEXT_FONT}">'
        f"<g>{draw_land(cards, outline, codes, color)}</g><g>{''.join(links)}</g><g>{''.join(blocks)}</g></svg>"
    )


# the phone version: the map on top, then the cards one under another
NARROW_WIDTH, NARROW_CARD_HEIGHT, NARROW_GAP, NARROW_TEXT = 640, 240, 18, 1.6


def draw_overview_narrow(cards: list[Headline], outline: Outline, codes: dict[str, str], color: str) -> str:
    """The picture for phones: numbered markers on the map, and the same numbers on the cards below."""
    targets = [card_target(card, outline, codes) for card in cards]
    # numbered from the top of the map down; cards without a place come last, unnumbered
    pointing = sorted((i for i, t in enumerate(targets) if t), key=lambda i: targets[i][1])
    order = pointing + [i for i, t in enumerate(targets) if not t]
    # the wide map is centered between the card columns; move it to the middle of the narrow picture
    shift = NARROW_WIDTH / 2 - (MAP_LEFT + MAP_RIGHT) / 2
    markers, blocks = [], []
    for number, i in enumerate(pointing, start=1):
        x, y = targets[i]
        markers.append(
            f'<circle cx="{x}" cy="{y}" r="17" fill="{color}" stroke="#ffffff" stroke-width="2.5"/>'
            f'<text x="{x}" y="{y + 7}" fill="#ffffff" font-size="20" font-weight="700" '
            f'text-anchor="middle">{number}</text>'
        )
    card_width = NARROW_WIDTH - 40
    for slot, i in enumerate(order):
        y = HEIGHT + 30 + slot * (NARROW_CARD_HEIGHT + NARROW_GAP)
        blocks.append(draw_card(cards[i], 20, y, color, card_width, NARROW_CARD_HEIGHT, NARROW_TEXT))
        if i in pointing:
            # the card's number, in the top right corner
            badge_x = 20 + card_width - 40
            blocks.append(
                f'<circle cx="{badge_x}" cy="{y + 40}" r="22" fill="#ffffff"/>'
                f'<text x="{badge_x}" y="{y + 49}" fill="{color}" font-size="26" font-weight="700" '
                f'text-anchor="middle">{pointing.index(i) + 1}</text>'
            )
    height = HEIGHT + 30 + len(order) * (NARROW_CARD_HEIGHT + NARROW_GAP)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {NARROW_WIDTH} {height}" '
        f'font-family="{TEXT_FONT}">'
        f'<g transform="translate({shift:.1f},0)"><g>{draw_land(cards, outline, codes, color)}</g>'
        f"<g>{''.join(markers)}</g></g><g>{''.join(blocks)}</g></svg>"
    )


def draw_silhouette(outline: Outline, code: str, color: str) -> str:
    """The place alone, filled faintly with a stronger edge, for the background of its breakdown."""
    left, top, right, bottom = outline.boxes[code]
    pad = max(right - left, bottom - top) * 0.04
    view = f"{left - pad:.1f} {top - pad:.1f} {right - left + 2 * pad:.1f} {bottom - top + 2 * pad:.1f}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">'
        f'<path d="{outline.paths[code]}" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-opacity="0.6" '
        f'stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>'
    )


def draw_locator(outline: Outline, code: str, color: str) -> str:
    """The whole country in gray with one place in color, to show where it is."""
    lefts, tops, rights, bottoms = zip(*outline.boxes.values())
    view = f"{min(lefts) - 4:.1f} {min(tops) - 4:.1f} {max(rights) - min(lefts) + 8:.1f} {max(bottoms) - min(tops) + 8:.1f}"
    shapes = "".join(
        f'<path d="{d}" fill="{LAND}" fill-opacity="0.45"/>' for c, d in outline.paths.items() if c != code
    )
    # the place goes last so it sits on top, with a ring so even a tiny city shows
    x, y = outline.points[code]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{shapes}'
        f'<path d="{outline.paths[code]}" fill="{color}"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="none" stroke="{color}" stroke-width="4"/></svg>'
    )
