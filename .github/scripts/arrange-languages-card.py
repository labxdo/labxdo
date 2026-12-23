import re
import sys
from pathlib import Path

COLUMNS = 3
COLUMN_WIDTH = 135
ROW_HEIGHT = 25
CARD_WIDTH = 400
HEIGHT_WITHOUT_ROWS = 60

ITEM = re.compile(r'<g transform="translate\(0, \d+\)">(\s*<g class="stagger")')
SIZE = re.compile(r'width="\d+"\s+height="\d+"\s+viewBox="[^"]*"')


def replace_required(svg: str, old: str, new: str) -> str:
    if old not in svg:
        raise SystemExit(f"Card layout changed, not found: {old}")
    return svg.replace(old, new)


def arrange(svg: str) -> str:
    count = len(ITEM.findall(svg))
    if count == 0:
        raise SystemExit("Card layout changed, no languages found")

    positions = iter(range(count))

    def place(match: re.Match[str]) -> str:
        row, column = divmod(next(positions), COLUMNS)
        return f'<g transform="translate({column * COLUMN_WIDTH}, {row * ROW_HEIGHT})">{match[1]}'

    svg = ITEM.sub(place, svg)
    svg = replace_required(svg, 'translate(150, 0)', 'translate(0, 0)')
    svg = replace_required(svg, 'data-testid="lang-items" x="25"', 'data-testid="lang-items" x="0"')
    svg = replace_required(svg, "opacity: 0;", "opacity: 1;")

    rows = -(-count // COLUMNS)
    height = HEIGHT_WITHOUT_ROWS + rows * ROW_HEIGHT
    size = f'width="{CARD_WIDTH}" height="{height}" viewBox="0 0 {CARD_WIDTH} {height}"'
    return SIZE.sub(size, svg, count=1)


path = Path(sys.argv[1])
path.write_text(arrange(path.read_text()))
