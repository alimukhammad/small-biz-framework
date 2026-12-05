# Business Maps

Five interactive, bilingual (English / Russian) web workspaces that help small businesses, agencies and consultants map how a business runs. Live at https://maps.grader.uz.

## Site structure

| Path | What it is |
| --- | --- |
| `index.html` | Landing page with a 1-minute health check across 8 business areas |
| `executive/`, `people-hr/`, `operations/`, `finance/`, `marketing/` | A product page for each map: what's inside, a health check for its 8 systems, the sample business, an example prompt |
| `app/*.html` | The five maps themselves |
| `assets/` | Shared styles and script for the landing and product pages |
| `src/` | Sources the maps and product pages are built from |

Health check scores carry into the matching map, so visitors pick up where they left off.

## What each map does

- **Metro-style map** of its 8 systems, showing how much of each is filled in and its health score
- **Health check**: score each system 1–5 and see which three to fix first
- **Action plan**: actions per system with owner, due date and status, plus a list of everything open and overdue
- **Per system**: key processes, owners, KPIs with typical ranges, current vs target, a fill-in template and ready AI prompts
- **Country field**: adds the country to every AI prompt; typing Uzbekistan shows sourced local notes on tax, payroll, labour law and personal data
- **Save / load backup** (JSON), **Print / PDF**, **Copy whole map** as Markdown
- English / Russian switch on every page

Answers are stored in the visitor's browser (`localStorage`). Nothing is sent to a server.

## Editing

- `src/engine.html`: the map app's layout, styles, behaviour and interface text
- `src/data/*.js`: the content of each map (systems, KPIs, templates, prompts, sample business)
- `src/build.py`: builds `app/*.html` and the five product pages from the above
- `index.html` and `assets/`: edited directly

After editing anything in `src/`, rebuild from the repository root (needs Python 3 and Node.js):

```bash
python3 src/build.py
```

## Notes

The Uzbekistan notes were checked in December 2026 against the sources linked in each note. Tax and legal rules change; confirm with a local accountant or lawyer. AI prompts are a starting point, not legal, tax or financial advice.
