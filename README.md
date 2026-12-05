# Atlas operating maps

Five interactive, bilingual (English / Russian) web workspaces that help small businesses, agencies and consultants map how a business runs.

| Page | What it covers | Sample company |
| --- | --- | --- |
| `executive.html` | All 8 business areas: Marketing, Sales, Product & Service, Operations, Finance, People & HR, IT & Data, Legal & Compliance | Northwind Studio |
| `people-hr.html` | 8 HR systems, from workforce planning to HR compliance | Brightline Dental |
| `operations.html` | 8 operating systems, from processes to org structure | Greenway Logistics |
| `finance.html` | 8 finance systems, from receivables to capital structure | Sakura Kitchen |
| `marketing.html` | 8 marketing systems, from positioning to analytics | Peak Fitness Studio |

`index.html` links to all five.

## What each map does

- **Metro-style map** of the systems, showing how much of each is filled in and its health score
- **Health check**: score each system 1–5 and see which three to fix first
- **Action plan**: actions per system with owner, due date and status, plus a list of everything open and overdue
- **Per system**: key processes, owners, KPIs with typical ranges, current vs target, a fill-in template and ready AI prompts
- **Country field**: adds the country to every AI prompt; typing Uzbekistan shows sourced local notes on tax, payroll, labour law and personal data
- **Save / load backup** (JSON), **Print / PDF**, **Copy whole map** as Markdown
- English / Russian switch on every page

Answers are stored in the visitor's browser (`localStorage`). Nothing is sent to a server.

## Hosting

The pages are static files with no build step needed to serve them. Upload them to any web host, or turn on GitHub Pages for this repository (Settings → Pages → deploy from branch `main`, folder `/`).

## Editing

The pages are generated from shared sources:

- `src/engine.html` — layout, styles, behaviour and interface text
- `src/data/*.js` — the content of each map (systems, KPIs, templates, prompts, sample company)

After editing, rebuild the five pages from the repository root:

```bash
python3 src/build.py
```

## Notes

The Uzbekistan notes were checked in December 2026 against the sources linked in each note. Tax and legal rules change; confirm with a local accountant or lawyer. AI prompts are a starting point, not legal, tax or financial advice.
