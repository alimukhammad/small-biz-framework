/* Business Maps site script: language switch, phone call-to-action bar, quick health check. */
{
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const bi = (en, ru) => `<span class="en">${en}</span><span class="ru">${ru}</span>`;
  const LV = [["Missing", "Нет"], ["Ad hoc", "Стихийно"], ["Defined", "Описано"], ["Managed", "Управляется"], ["Optimised", "Оптимизировано"]];

  /* language */
  const setLang = l => {
    root.lang = l;
    $$(".lang button").forEach(b => b.setAttribute("aria-pressed", b.dataset.l === l));
    const t = root.dataset["title" + (l === "ru" ? "Ru" : "En")];
    if (t) document.title = t;
    try { localStorage.setItem("atlas-site-lang", l); } catch (e) {}
  };
  let lang = "en";
  try { lang = localStorage.getItem("atlas-site-lang") || ((navigator.language || "").startsWith("ru") ? "ru" : "en"); } catch (e) {}
  setLang(lang);
  $$(".lang button").forEach(b => b.addEventListener("click", () => setLang(b.dataset.l)));

  /* phone bar: shows once the hero buttons scroll away, hides again at the closing buttons */
  const bar = $("#mbar");
  const watched = $$(".hero .ctas, .end .ctas");
  if (bar && watched.length && "IntersectionObserver" in window) {
    const seen = new Set();
    const update = () => {
      const on = seen.size === 0 && window.scrollY > 200;
      bar.classList.toggle("on", on);
      document.body.classList.toggle("baron", on);
      bar.setAttribute("aria-hidden", !on);
      bar.querySelector("a").tabIndex = on ? 0 : -1;
    };
    const io = new IntersectionObserver(es => { es.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)); update(); });
    watched.forEach(w => io.observe(w));
    addEventListener("scroll", update, { passive: true });
  }

  /* quick health check */
  $$(".qz").forEach(qz => {
    const key = qz.dataset.key, rows = $$(".qrow", qz), scores = {};
    const deeper = JSON.parse(qz.dataset.deeper || "{}");
    const storeKey = "atlas-site-check-" + key;
    try { Object.assign(scores, JSON.parse(localStorage.getItem(storeKey) || "{}")); } catch (e) {}
    const name = id => $(".qn", rows.find(r => r.dataset.id === id)).innerHTML;

    const render = () => {
      rows.forEach(r => $$("button", r).forEach(b => b.setAttribute("aria-checked", +b.dataset.v === scores[r.dataset.id])));
      const rated = rows.filter(r => scores[r.dataset.id]);
      const avg = rated.length ? rated.reduce((s, r) => s + scores[r.dataset.id], 0) / rated.length : 0;
      $(".qbig b", qz).textContent = rated.length ? avg.toFixed(1) : "–";
      $(".qcount", qz).innerHTML = bi(`${rated.length} of ${rows.length} rated`, `Оценено ${rated.length} из ${rows.length}`);
      $(".qbars", qz).innerHTML = rows.map(r => {
        const v = scores[r.dataset.id] || 0;
        return `<div class="qb"><span class="qbn">${$(".qn", r).innerHTML}</span><span class="qbt"><i style="width:${v * 20}%"></i></span><span class="qbv">${v || ""}</span></div>`;
      }).join("");
      const low = rated.slice().sort((a, b) => scores[a.dataset.id] - scores[b.dataset.id]).slice(0, 3).map(r => r.dataset.id);
      const fix = $(".qfix", qz), go = $(".qgo", qz), deep = $(".qdeep", qz);
      if (rated.length < 3) {
        fix.innerHTML = bi("Rate at least three to see where to start.", "Оцените хотя бы три, чтобы понять, с чего начать.");
      } else {
        fix.innerHTML = bi("Fix first: ", "Исправить в первую очередь: ") + low.map(name).join(", ");
      }
      go.classList.toggle("ready", rated.length >= 3);
      if (deep) {
        const d = low.map(id => deferredDeep(id)).find(Boolean);
        deep.hidden = !d;
        if (d) { deep.href = d.href; deep.innerHTML = bi(`Go deeper with the ${d.en}`, `Подробнее: ${d.ru}`); }
      }
      try { localStorage.setItem(storeKey, JSON.stringify(scores)); } catch (e) {}
    };
    const deferredDeep = id => deeper[id] || null;

    qz.addEventListener("click", e => {
      const b = e.target.closest(".qseg button");
      if (!b) return;
      const id = b.closest(".qrow").dataset.id, v = +b.dataset.v;
      scores[id] = scores[id] === v ? 0 : v;
      if (!scores[id]) delete scores[id];
      render();
    });
    qz.addEventListener("keydown", e => {
      const b = e.target.closest(".qseg button");
      if (!b || !["ArrowLeft", "ArrowRight"].includes(e.key)) return;
      e.preventDefault();
      const sib = e.key === "ArrowRight" ? b.nextElementSibling : b.previousElementSibling;
      if (sib) { sib.focus(); sib.click(); }
    });

    /* carry the scores into the map itself, so the person picks up where they left off */
    $(".qgo", qz).addEventListener("click", () => {
      if (!Object.keys(scores).length) return;
      const k = `atlas-${key}-v3`;
      let s = null;
      try { s = JSON.parse(localStorage.getItem(k) || "null"); } catch (e) {}
      if (!s || (s.sample && !s.touched)) s = { lang: root.lang, cur: rows[0].dataset.id, p: {}, a: {}, acts: [], sample: false, touched: true };
      s.lang = root.lang;
      for (const id in scores) s.a[id] = Object.assign(s.a[id] || {}, { s: scores[id] });
      try { localStorage.setItem(k, JSON.stringify(s)); } catch (e) {}
    });
    render();
  });

  /* scale legend under each quiz */
  $$(".qlegend").forEach(el => { el.innerHTML = LV.map((l, i) => `<span><b>${i + 1}</b> ${bi(l[0], l[1])}</span>`).join(""); });
}
