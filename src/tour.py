"""Small drawings of the app for the tour, each with an arrow to the part a step talks about.

They are drawn rather than screenshots, so they stay true when the app's data changes.
"""

from xml.sax.saxutils import escape

WIDTH, HEIGHT = 560, 230
# a light "screen", so each drawing reads like a screenshot on both the light and the dark background
SCREEN, INK, FAINT, LINE = "#fbf8f1", "#10182b", "#6b7385", "#e2d9c6"
BLUE, CORAL, ARROW = "#2f6fe0", "#d9482f", "#e0a100"
FONT = "'Plus Jakarta Sans', 'Avenir Next', 'Segoe UI', Helvetica, Arial, sans-serif"


def text(x: float, y: float, words: str, size: float = 14, color: str = INK, weight: int = 500) -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(words)}</text>'


def pill(x: float, y: float, width: float, label: str, fill: str = SCREEN, ink: str = INK, line: str = LINE) -> str:
    """A rounded button or chip with its label in the middle."""
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="32" rx="16" fill="{fill}" stroke="{line}" stroke-width="1.5"/>'
        f'<text x="{x + width / 2}" y="{y + 21}" font-size="13.5" fill="{ink}" font-weight="600" '
        f'text-anchor="middle">{escape(label)}</text>'
    )


def arrow(x1: float, y1: float, x2: float, y2: float, label: str = "", label_x: float = 0, label_y: float = 0) -> str:
    """A thick curved arrow from (x1, y1) to the point it shows, with an optional note at its tail."""
    bend_x, bend_y = (x1 + x2) / 2 + (y2 - y1) * 0.25, (y1 + y2) / 2 - (x2 - x1) * 0.25
    note = text(label_x, label_y, label, 14, INK, 700) if label else ""
    return (
        f'<path d="M{x1},{y1} Q{bend_x},{bend_y} {x2},{y2}" fill="none" stroke="{ARROW}" stroke-width="4" '
        f'stroke-linecap="round" marker-end="url(#head)"/>{note}'
    )


def frame(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" font-family="{FONT}">'
        f'<defs><marker id="head" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="{ARROW}"/></marker></defs>'
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="16" fill="{SCREEN}" stroke="{LINE}" '
        f'stroke-width="2"/>{body}</svg>'
    )


def card(x: float, y: float, color: str, label: str, value: str) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="150" height="70" rx="10" fill="{color}"/>'
        + text(x + 12, y + 22, label, 11, "#ffffff", 600)
        + text(x + 12, y + 50, value, 19, "#ffffff", 700)
    )


def draw_welcome() -> str:
    """The Overview: cards on both sides of the map, each with a line to its place."""
    land = (
        '<path d="M262,30 L290,26 L298,60 L286,92 L300,120 L322,128 L330,150 L314,160 L290,146 L280,170 '
        'L300,190 L330,184 L344,206 L300,214 L262,196 L254,160 L268,128 L250,96 Z" fill="#c9cfdb"/>'
    )
    lines = (
        f'<path d="M174,60 C220,60 240,70 270,74" stroke="{BLUE}" stroke-width="2.5" fill="none"/>'
        f'<circle cx="270" cy="74" r="6" fill="{BLUE}" stroke="#ffffff" stroke-width="2"/>'
        f'<path d="M386,150 C350,150 340,190 318,196" stroke="{BLUE}" stroke-width="2.5" fill="none"/>'
        f'<circle cx="318" cy="196" r="6" fill="{BLUE}" stroke="#ffffff" stroke-width="2"/>'
    )
    return frame(
        land
        + lines
        + card(24, 26, BLUE, "Fastest-growing", "Iligan")
        + card(386, 116, BLUE, "Drop in poverty", "Basilan")
        + arrow(500, 40, 470, 108, "Each card is a finding", 380, 30)
        + arrow(110, 190, 262, 82, "the line shows where", 24, 210)
    )


def draw_modes() -> str:
    """The Bright spots / Trouble spots switch, and the row of cards to open on the map."""
    return frame(
        text(24, 40, "Show", 13, FAINT)
        + pill(24, 50, 130, "Bright spots", "#e5ecfb", BLUE, BLUE)
        + pill(160, 50, 130, "Trouble spots")
        + arrow(400, 50, 300, 66, "Switch the story", 390, 40)
        + text(24, 140, "See a card on the map", 13, FAINT)
        + pill(24, 150, 140, "The Manila gap")
        + pill(170, 150, 170, "Fastest-growing economy")
        + pill(346, 150, 130, "Poverty drop")
        + arrow(470, 212, 260, 186, "Opens it on Explore", 320, 222)
    )


def draw_explore() -> str:
    """The Explore page's controls above its map."""
    slider = (
        f'<line x1="372" y1="66" x2="520" y2="66" stroke="{LINE}" stroke-width="5" stroke-linecap="round"/>'
        f'<line x1="400" y1="66" x2="500" y2="66" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>'
        f'<circle cx="400" cy="66" r="8" fill="{BLUE}"/><circle cx="500" cy="66" r="8" fill="{BLUE}"/>'
    )
    bars = "".join(
        f'<rect x="300" y="{122 + n * 18}" width="{200 - n * 34}" height="12" rx="3" fill="{BLUE}" '
        f'fill-opacity="{1 - n * 0.15}"/>'
        for n in range(5)
    )
    return frame(
        text(24, 36, "Layer", 13, FAINT)
        + f'<rect x="24" y="46" width="160" height="34" rx="10" fill="#f1eadb" stroke="{LINE}"/>'
        + text(36, 68, "Poverty rate  ▾", 13.5)
        + text(196, 36, "View", 13, FAINT)
        + pill(196, 48, 70, "By year")
        + pill(270, 48, 70, "Change", "#e5ecfb", BLUE, BLUE)
        + text(372, 36, "Years", 13, FAINT)
        + slider
        + '<path d="M40,120 L90,112 L120,150 L100,200 L60,210 L34,170 Z" fill="#c9cfdb"/>'
        + bars
        + arrow(150, 150, 104, 92, "1. What to show", 140, 172)
        + arrow(270, 196, 296, 134, "2. Click a bar for a place", 150, 214)
    )


def draw_places() -> str:
    """The menu at the top, with Places and Compare."""
    menu = ["Overview", "Explore", "Places", "Compare"]
    items = "".join(
        pill(24 + n * 110, 30, 100, name, "#e5ecfb" if name in ("Places", "Compare") else SCREEN, INK)
        for n, name in enumerate(menu)
    )
    table = "".join(
        f'<rect x="{240 + col * 100}" y="{120 + row * 26}" width="92" height="20" rx="4" '
        f'fill="{"#d7f0e0" if (row, col) in ((0, 1), (1, 0), (2, 2)) else "#f1eadb"}"/>'
        for row in range(3)
        for col in range(3)
    )
    return frame(
        items
        + table
        + text(240, 110, "Up to 3 places side by side", 12, FAINT)
        + text(30, 130, "One place:", 13, FAINT)
        + text(30, 152, "figures, ranks,", 13)
        + text(30, 172, "industries, photo", 13)
        + arrow(120, 196, 290, 70, "Places", 60, 214)
        + arrow(470, 200, 400, 70, "Compare", 470, 218)
    )
