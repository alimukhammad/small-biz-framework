"""Build Business Maps: the five map apps (app/*.html) and a product page per map (<map>/index.html).

Content lives in src/data/*.js; the app shell in src/engine.html; product pages are rendered here.
Run from the repository root (needs Node.js to read the data files):  python3 src/build.py
"""
import html
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

# key, folder / app file stem, name, tagline, who it's for
MAPS = [
    ("exec", "executive", ("Executive map", "Executive-карта"), ("The whole company on one page.", "Вся компания на одной странице."),
     ("Owners, leadership teams and consultants running a first review of a business.", "Собственники, команды руководителей и консультанты на первом обзоре бизнеса.")),
    ("hr", "people-hr", ("People & HR map", "Карта персонала и HR"), ("Hire, grow and keep the people your plan needs.", "Нанимайте, развивайте и удерживайте нужных людей."),
     ("Owners and people leads in teams of about 10 to 200.", "Собственники и HR-руководители в командах примерно от 10 до 200 человек.")),
    ("ops", "operations", ("Operations map", "Карта операций"), ("Deliver the same quality every time, at the right cost.", "Одинаковое качество каждый раз и по правильной цене."),
     ("Operations managers, and founders who still run delivery themselves.", "Операционные менеджеры и основатели, которые сами управляют исполнением.")),
    ("fin", "finance", ("Finance map", "Финансовая карта"), ("Know your numbers and keep cash healthy.", "Знайте свои цифры и берегите деньги."),
     ("Founders, finance leads and the bookkeepers who work with them.", "Основатели, финансовые руководители и бухгалтеры, которые с ними работают.")),
    ("mkt", "marketing", ("Marketing map", "Маркетинговая карта"), ("Bring in the right customers and keep them coming back.", "Привлекайте нужных клиентов и возвращайте их снова."),
     ("Owners and small marketing teams without a full-time marketing director.", "Собственники и небольшие маркетинговые команды без директора по маркетингу.")),
]
UZ_TOPICS = {
    "tax": (("Taxes", "Налоги"), ("General and simplified regimes, VAT and turnover tax, and pre-filled returns from 2026.", "Общий и упрощённый режимы, НДС и налог с оборота, предзаполненные отчёты с 2026 года.")),
    "payroll": (("Payroll", "Зарплата"), ("Personal income tax withheld from salaries and the employer's social tax.", "НДФЛ, удерживаемый из зарплаты, и социальный налог работодателя.")),
    "labour": (("Labour law", "Трудовое право"), ("The Labour Code in force since 2023, minimum annual leave and written contracts.", "Трудовой кодекс с 2023 года, минимальный ежегодный отпуск и письменные договоры.")),
    "data": (("Personal data", "Персональные данные"), ("Database registration, 2026 storage rules and cross-border transfers.", "Регистрация баз данных, правила хранения 2026 года и трансграничная передача.")),
}
UZMAP = {"exec": ["tax", "payroll", "labour", "data"], "hr": ["payroll", "labour", "data"], "ops": ["data"], "fin": ["tax", "payroll"], "mkt": ["data"]}

e = html.escape


def bi(pair, esc=True):
    en, ru = pair
    if esc:
        en, ru = e(en), e(ru)
    return f'<span class="en">{en}</span><span class="ru">{ru}</span>'


def load(key):
    js = (SRC / "data" / f"{key}.js").read_text(encoding="utf-8")
    out = subprocess.run(["node", "-e", "const L=(en,ru)=>[en,ru];\n" + js + "\nconsole.log(JSON.stringify({M,A,SAMPLE}))"],
                         capture_output=True, text=True, check=True).stdout
    return js, json.loads(out)


def tx(v, i):
    return v[i] if isinstance(v, list) else v


# ---------- apps ----------
engine = (SRC / "engine.html").read_text(encoding="utf-8")
(ROOT / "app").mkdir(exist_ok=True)
data = {}
for key, folder, name, *_ in MAPS:
    js, d = load(key)
    data[key] = d
    links = '<a href="../" data-i="home">Home</a>' + f'<a href="../{folder}/" data-i="about">About this map</a>' + "".join(
        f'<a href="{f}.html"{" aria-current=\"page\"" if k == key else ""}>{e(n[0].replace(" map", ""))}</a>' for k, f, n, *_ in MAPS)
    page = (engine.replace("/*MAPDATA*/", js)
            .replace("{{TITLE}}", f"{name[0]} | Business Maps")
            .replace("{{H1}}", e(d["M"]["title"][0]))
            .replace("<!--SUITE-->", '<nav class="suite" aria-label="All maps"><span data-i="suite">All maps</span>' + links + "</nav>"))
    (ROOT / "app" / f"{folder}.html").write_text(page, encoding="utf-8")
    print("built app/" + folder + ".html")


# ---------- product pages ----------
def route_svg(A):
    val = [a for a in A if not a["line"]]
    sup = [a for a in A if a["line"]]
    step, x, top = 54, 44, 34
    ys = [top + i * step for i in range(len(val))] + [top + (len(val) + i) * step + 18 for i in range(len(sup))]
    H = ys[-1] + 34
    g = [f'<svg viewBox="0 0 520 {H}" role="img" aria-label="The {len(A)} systems of this map on one route">']
    g.append(f'<line x1="{x}" y1="{ys[0]}" x2="{x}" y2="{ys[len(val)-1]}" stroke="#000" stroke-width="16"/>')
    g.append(f'<line x1="{x}" y1="{ys[len(val)-1]}" x2="{x}" y2="{ys[-1]}" stroke="#000" stroke-width="14"/>')
    g.append(f'<line x1="{x}" y1="{ys[len(val)-1]+16}" x2="{x}" y2="{ys[-1]}" stroke="#fff" stroke-width="5"/>')
    for a, y in zip(val + sup, ys):
        r = 13 if not a["line"] else 11
        g.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#000" stroke-width="6"/>')
        g.append(f'<text x="{x+34}" y="{y+6}" font-size="18" font-weight="{750 if not a["line"] else 600}" fill="#000">'
                 f'<tspan class="en">{e(a["n"][0])}</tspan><tspan class="ru">{e(a["n"][1])}</tspan></text>')
    g.append("</svg>")
    return "".join(g)


def days(n, i):
    if i == 0:
        return f"in {n} days" if n > 0 else (f"{-n} days late" if n < 0 else "today")
    return f"через {n} дн." if n > 0 else (f"просрочено на {-n} дн." if n < 0 else "сегодня")


def example_prompt(d):
    s = d["SAMPLE"]
    for a in d["A"]:
        f = s["a"].get(a["id"], {}).get("f", [])
        for q in a["q"]:
            need = [int(m) for m in re.findall(r"\{f(\d)\}", q[0])]
            if need and all(len(f) > n and f[n] for n in need):
                def fill(i, q=q, f=f):
                    out = q[i]
                    for k in ("company", "industry", "size", "goal"):
                        out = out.replace("{" + k + "}", tx(s["p"][k], i))
                    return re.sub(r"\{f(\d)\}", lambda m: tx(f[int(m.group(1))], i), out)
                return a, (fill(0), fill(1))
    return None, None


STATUS = [("To do", "К выполнению"), ("Doing", "В работе"), ("Done", "Готово")]
head_tpl = '''<!DOCTYPE html>
<html lang="en" data-title-en="{ten}" data-title-ru="{tru}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ten}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/site.css">
</head>
<body>
'''
for key, folder, name, tagline, who in MAPS:
    d = data[key]
    A, S, M = d["A"], d["SAMPLE"], d["M"]
    app = f"../app/{folder}.html"
    nval = sum(1 for a in A if not a["line"])
    p = [head_tpl.format(ten=e(f"{name[0]} | Business Maps"), tru=e(f"{name[1]} | Business Maps"), desc=e(tagline[0] + " " + M["lede"][0]))]
    p.append(f'''<header class="hd">
 <div class="wrap">
  <a class="mark" href="../" aria-label="Business Maps home"><svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><rect x="0" y="14" width="34" height="6" fill="#000"/><circle cx="9" cy="17" r="6" fill="#fff" stroke="#000" stroke-width="3"/><circle cx="25" cy="17" r="6" fill="#fff" stroke="#000" stroke-width="3"/></svg>Business Maps</a>
  <nav class="nav" aria-label="Sections">
   <a href="#check">{bi(("Health check", "Проверка"))}</a>
   <a href="#inside">{bi(("What's inside", "Что внутри"))}</a>
   <a href="#sample">{bi(("Sample", "Пример"))}</a>
   <a href="../#maps">{bi(("All maps", "Все карты"))}</a>
  </nav>
  <a class="hcta" href="{app}">{bi(("Start free", "Начать бесплатно"))}</a>
  <div class="lang" role="group" aria-label="Language"><button data-l="en" aria-pressed="true">EN</button><button data-l="ru" aria-pressed="false">RU</button></div>
 </div>
</header>
<main id="top">
<section class="hero">
 <div class="wrap">
  <div>
   <a class="crumb" href="../#maps">{bi(("All maps", "Все карты"))}</a>
   <h1>{bi(name)}</h1>
   <p class="lede"><b>{bi(tagline)}</b> {bi(M["lede"])}</p>
   <p class="for"><b>{bi(("Made for:", "Для кого:"))}</b> {bi(who)}</p>
   <div class="ctas">
    <a class="b k xl" href="{app}">{bi(("Open the " + name[0] + ", free", "Открыть карту бесплатно"))}</a>
    <a class="b xl" href="#check">{bi(("Take the 1-minute check", "Пройти проверку за минуту"))}</a>
   </div>
   <p class="note">{bi(("Free to use. No sign-up. Works in your browser, in English or Russian.", "Бесплатно. Без регистрации. Работает в браузере на русском или английском."))}</p>
  </div>
  <figure class="route comp" style="margin:0">
   {route_svg(A)}
   <figcaption>{bi(("Solid line: " + M["valueLine"][0] + ". Outlined line: " + M["supportLine"][0] + ".", "Сплошная линия: " + M["valueLine"][1] + ". Контурная линия: " + M["supportLine"][1] + "."))}</figcaption>
  </figure>
 </div>
</section>
''')
    rows = "\n".join(
        f'    <div class="qrow" data-id="{a["id"]}"><div class="qn">{bi(a["n"])}</div><div class="qseg" role="radiogroup" aria-label="{e(a["n"][0])}">'
        + "".join(f'<button type="button" role="radio" aria-checked="false" data-v="{v}">{v}</button>' for v in range(1, 6)) + "</div></div>"
        for a in A)
    p.append(f'''
<section class="sec" id="check">
 <div class="wrap">
  <div class="sh">
   <h2>{bi(("How strong is each system today?", "Насколько сильна каждая система сейчас?"))}</h2>
   <p>{bi(("Rate the " + str(len(A)) + " systems from 1 (missing) to 5 (optimised). Your scores carry straight into the map.", "Оцените " + str(len(A)) + " систем от 1 (нет) до 5 (оптимизировано). Оценки сразу перенесутся в карту."))}</p>
  </div>
  <div class="qz" data-key="{key}">
   <div>
    <div class="qrows">
{rows}
    </div>
    <div class="qlegend"></div>
   </div>
   <aside class="qres" aria-live="polite">
    <p class="qhd">{bi(("Your score", "Ваша оценка"))}</p>
    <div class="qbig"><b>–</b><span>/ 5</span></div>
    <p class="qcount"></p>
    <div class="qbars"></div>
    <p class="qfix"></p>
    <a class="b xl qgo" href="{app}">{bi(("Open the map with my scores", "Открыть карту с моими оценками"))}</a>
    <p class="note">{bi(("Scores are saved in your browser only.", "Оценки сохраняются только в вашем браузере."))}</p>
   </aside>
  </div>
 </div>
</section>
''')
    cards = "\n".join(
        f'''   <div class="sy{' sup' if a['line'] else ''}"><span class="ln">{bi(("Value line", "Линия ценности") if not a["line"] else ("Support line", "Линия поддержки"))}</span><h3>{bi(a["n"])}</h3><p>{bi(a["p"])}</p>'''
        f'''<p class="kp"><b>{bi(("Numbers to watch:", "Показатели:"))}</b> {bi((", ".join(k[0][0] for k in a["k"]), ", ".join(k[0][1] for k in a["k"])))}</p></div>'''
        for a in A)
    p.append(f'''
<section class="sec how" id="inside">
 <div class="wrap">
  <div class="sh">
   <h2>{bi(("What's inside", "Что внутри"))}</h2>
   <p>{bi((f"{len(A)} systems, {nval} on the value line and {len(A)-nval} on the support line. Each one comes with its key processes, owners, KPIs with typical ranges, a fill-in template, actions and ready AI prompts.", f"{len(A)} систем: {nval} на линии ценности и {len(A)-nval} на линии поддержки. Для каждой есть ключевые процессы, ответственные, показатели с ориентирами, шаблон для заполнения, действия и готовые промпты для ИИ."))}</p>
  </div>
  <div class="sysg">
{cards}
  </div>
 </div>
</section>
''')
    prof = "".join(f'<div><dt>{bi(lab)}</dt><dd>{bi((tx(S["p"][k],0), tx(S["p"][k],1)))}</dd></div>'
                   for k, lab in [("company", ("Business", "Компания")), ("industry", ("Industry", "Отрасль")), ("size", ("Size", "Размер")), ("goal", ("12-month goal", "Цель на 12 месяцев"))])
    acts = "".join(
        f'<li><span class="pill st{x[4]}">{bi(STATUS[x[4]])}</span><span>{bi((x[1][0], x[1][1]))}</span><span class="ow">{bi((x[2][0] + ", " + days(x[3],0), x[2][1] + ", " + days(x[3],1)))}</span></li>'
        for x in S.get("acts", []))
    p.append(f'''
<section class="sec" id="sample">
 <div class="wrap">
  <div class="sh">
   <h2>{bi(("See it working before you start", "Посмотрите карту в работе"))}</h2>
   <p>{bi(("The map opens with a sample business already part-filled, so you can click around first. Clear it whenever you are ready to add your own.", "Карта открывается с примером компании, уже частично заполненным, чтобы сначала можно было всё посмотреть. Очистите его, когда будете готовы внести свои данные."))}</p>
  </div>
  <div class="smp2">
   <div><h3 class="h3s">{bi(("The sample business", "Пример компании"))}</h3><dl class="prof">{prof}</dl></div>
   <div><h3 class="h3s">{bi(("Its action plan", "Её план действий"))}</h3><ul class="acts2">{acts}</ul></div>
  </div>
 </div>
</section>
''')
    sysa, pr = example_prompt(d)
    if pr:
        p.append(f'''
<section class="sec" id="prompt" style="padding-top:0">
 <div class="wrap">
  <div class="sh">
   <h2>{bi(("Prompts that already know your business", "Промпты, которые уже знают ваш бизнес"))}</h2>
   <p>{bi(("Every prompt fills in your own answers. Copy it into any AI assistant and get a first draft in seconds.", "Каждый промпт подставляет ваши ответы. Скопируйте его в любого ИИ-ассистента и получите черновик за секунды."))}</p>
  </div>
  <div class="pbox"><span class="from">{bi(("From " + sysa["n"][0] + ", with the sample business:", "Из раздела «" + sysa["n"][1] + "» на примере компании:"))}</span><p>{bi(pr)}</p></div>
 </div>
</section>
''')
    topics = UZMAP.get(key, [])
    if topics:
        items = "".join(f'<li><b>{bi(UZ_TOPICS[t][0])}:</b> {bi(UZ_TOPICS[t][1])}</li>' for t in topics)
        p.append(f'''
<div class="bands"><section class="band cons"><h2>{bi(("Working in Uzbekistan?", "Работаете в Узбекистане?"))}</h2><p>{bi(("Type Uzbekistan in the map's Country field to see local notes in the systems they affect, each linked to its source.", "Укажите Узбекистан в поле «Страна», и в нужных системах появятся местные особенности со ссылками на источники."))}</p>
<a class="b" href="{app}">{bi(("Open the map", "Открыть карту"))}</a></section>
<section class="band uz"><ul class="uzl">{items}</ul><small>{bi(("Notes were checked in December 2026. Rules change, so confirm with a local accountant or lawyer.", "Сведения проверены в декабре 2026 года. Правила меняются, поэтому уточняйте у местного бухгалтера или юриста."))}</small></section></div>
''')
    others = "".join(f'<a href="../{f}/"><b>{bi(n)}</b><span>{bi(t)}</span></a>' for k, f, n, t, _ in MAPS if k != key)
    p.append(f'''
<section class="sec">
 <div class="wrap">
  <div class="sh"><h2>{bi(("The other maps", "Другие карты"))}</h2><p>{bi(("Same tools, same way of working, a different part of the business.", "Те же инструменты и тот же подход для другой части бизнеса."))}</p></div>
  <div class="others">{others}</div>
 </div>
</section>
<section class="end">
 <div class="wrap">
  <div><h2>{bi(("Map it this afternoon.", "Опишите всё уже сегодня."))}</h2>
  <p class="note">{bi(("Free to use. No sign-up. Your answers stay in your browser.", "Бесплатно. Без регистрации. Ответы остаются в вашем браузере."))}</p></div>
  <div class="ctas"><a class="b k xl" href="{app}">{bi(("Start free", "Начать бесплатно"))}</a><a class="b xl" href="#check">{bi(("Take the check", "Пройти проверку"))}</a></div>
 </div>
</section>
</main>
<div class="mbar" id="mbar" aria-hidden="true"><a class="b k" href="{app}" tabindex="-1">{bi(("Open the " + name[0], "Открыть карту"))}</a></div>
<footer class="ft">
 <div class="wrap">
  <p>© 2026 Business Maps, maps.grader.uz</p>
  <nav aria-label="All maps"><a href="../">{bi(("Home", "Главная"))}</a>{"".join(f'<a href="../{f}/">{e(n[0].replace(" map",""))}</a>' for k,f,n,*_ in MAPS)}</nav>
  <p>{bi(("Your answers stay in your own browser.", "Ваши ответы остаются в вашем браузере."))}</p>
 </div>
</footer>
<script src="../assets/site.js"></script>
</body>
</html>
''')
    (ROOT / folder).mkdir(exist_ok=True)
    (ROOT / folder / "index.html").write_text("".join(p), encoding="utf-8")
    print(f"built {folder}/index.html")
