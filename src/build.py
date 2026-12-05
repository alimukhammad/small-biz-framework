"""Build the five Atlas map pages from src/engine.html and src/data/*.js.

Run from the repository root:  python3 src/build.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
MAPS = [
    # key, output file, <title>, heading, suite label
    ("exec", "executive.html", "Atlas Executive Map", "Executive map of your business", "Executive"),
    ("hr", "people-hr.html", "Atlas People Map", "People & HR map", "People & HR"),
    ("ops", "operations.html", "Atlas Operations Map", "Operations map", "Operations"),
    ("fin", "finance.html", "Atlas Finance Map", "Finance map", "Finance"),
    ("mkt", "marketing.html", "Atlas Marketing Map", "Marketing map", "Marketing"),
]

engine = (SRC / "engine.html").read_text(encoding="utf-8")
for key, out, title, h1, _ in MAPS:
    data = (SRC / "data" / f"{key}.js").read_text(encoding="utf-8")
    links = "".join(
        f'<a href="{o}"{" aria-current=\"page\"" if k == key else ""}>{label}</a>'
        for k, o, _, _, label in MAPS
    )
    page = (
        engine.replace("/*MAPDATA*/", data)
        .replace("{{TITLE}}", title)
        .replace("{{H1}}", h1)
        .replace(
            "<!--SUITE-->",
            '<nav class="suite" aria-label="Atlas maps"><span data-i="suite">Atlas suite</span>' + links + "</nav>",
        )
    )
    (ROOT / out).write_text(page, encoding="utf-8")
    print("built", out)
