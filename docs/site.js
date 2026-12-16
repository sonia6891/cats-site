// 這群喵在幹嘛? 網站的小功能：手機選單、語言提示、搜尋、複製連結、目錄、回到上面
(() => {
  const S = window.SITE || { langs: [], t: {} };
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const here = document.body.dataset.lang;
  const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };

  // 手機左側選單
  const btn = $(".menu-btn"), side = $("#side"), scrim = $(".scrim");
  const setOpen = (open) => {
    document.body.classList.toggle("side-open", open);
    btn && btn.setAttribute("aria-expanded", String(open));
    if (scrim) scrim.hidden = !open;
  };
  btn && btn.addEventListener("click", () => setOpen(!document.body.classList.contains("side-open")));
  scrim && scrim.addEventListener("click", () => setOpen(false));
  addEventListener("keydown", (e) => e.key === "Escape" && setOpen(false));
  side && side.addEventListener("click", (e) => e.target.closest("a") && setOpen(false));

  // 選了語言就記住，不再提示
  $$(".langs a").forEach((a) => a.addEventListener("click", () => store.set("lang", a.dataset.lang)));

  // 瀏覽器語言和這頁不同時，上方出現一條小提示（不會自動跳轉）
  const pick = () => {
    for (const raw of navigator.languages || [navigator.language || ""]) {
      const l = raw.toLowerCase();
      if (/^zh-(tw|hk|mo)|^zh-hant/.test(l)) return "zh-hant";
      if (l.startsWith("zh")) return "zh-hans";
      for (const c of ["en", "ja", "ko"]) if (l.startsWith(c)) return c;
    }
    return null;
  };
  const want = store.get("lang") ? null : pick();
  const tip = $(".lang-tip");
  if (tip && want && want !== here) {
    const target = $(`.langs a[data-lang="${want}"]`);
    const info = S.langs.find((l) => l.code === want);
    if (target && info) {
      $(".msg", tip).textContent = (S.t.alsoIn || "").replace("{lang}", info.label);
      const go = $(".go", tip);
      go.href = target.getAttribute("href");
      go.textContent = `${S.t.switch} → ${info.label}`;
      go.addEventListener("click", () => store.set("lang", want));
      $(".no", tip).addEventListener("click", () => { store.set("lang", here); tip.hidden = true; });
      tip.hidden = false;
    }
  }

  // 複製連結
  $$(".copy").forEach((b) =>
    b.addEventListener("click", async () => {
      const u = b.dataset.url || location.href;
      if (navigator.share && matchMedia("(pointer:coarse)").matches) { try { await navigator.share({ url: u, title: document.title }); return; } catch {} }
      try { await navigator.clipboard.writeText(u); } catch { const i = document.createElement("input"); i.value = u; document.body.append(i); i.select(); document.execCommand("copy"); i.remove(); }
      const old = b.textContent; b.textContent = S.t.copied; setTimeout(() => (b.textContent = old), 1600);
    })
  );

  // 回到上面
  const top = $(".to-top");
  if (top) {
    addEventListener("scroll", () => (top.hidden = scrollY < 700), { passive: true });
    top.addEventListener("click", () => scrollTo({ top: 0, behavior: "smooth" }));
  }

  // 目錄：讀到哪一段就亮哪一段
  const tocLinks = $$(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    const map = new Map(tocLinks.map((a) => [a.getAttribute("href").slice(1), a]));
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { tocLinks.forEach((a) => a.classList.remove("on")); map.get(e.target.id)?.classList.add("on"); }
    }), { rootMargin: "-20% 0px -70% 0px" });
    map.forEach((_, id) => { const h = document.getElementById(id); h && io.observe(h); });
  }

  // 搜尋頁
  const results = $(".search-results");
  if (results) {
    const q = (new URLSearchParams(location.search).get("q") || "").trim();
    $$('input[name="q"]').forEach((i) => (i.value = q));
    const count = $(".search-count");
    if (q) {
      const base = here === "zh-hant" ? "" : `/${here}`;
      fetch(`${base}/search-index.json`).then((r) => r.json()).then((items) => {
        const words = q.toLowerCase().split(/\s+/).filter(Boolean);
        const scored = items.map((it) => {
          const fields = [[it.t, 6], [it.k, 5], [it.d, 3], [it.c, 2], [it.x, 1]];
          let score = 0;
          for (const w of words) {
            let hit = 0;
            for (const [f, wgt] of fields) if ((f || "").toLowerCase().includes(w)) hit += wgt;
            if (!hit) return { it, score: 0 };
            score += hit;
          }
          return { it, score };
        }).filter((s) => s.score > 0).sort((a, b) => b.score - a.score);
        count.textContent = scored.length ? `${scored.length} ${S.t.results}` : S.t.noResults;
        const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
        results.innerHTML = scored.map(({ it }) => `<li class="card"><a href="${esc(it.u)}"><div class="card-img">${it.i ? `<img src="${esc(it.i)}" alt="" loading="lazy">` : ""}</div><div class="card-body"><small class="tag-cat">${esc(it.c)}</small><strong>${esc(it.t)}</strong><p>${esc(it.d)}</p><span class="meta">${it.m} ${esc(S.t.minRead)}</span></div></a></li>`).join("");
      }).catch(() => (count.textContent = S.t.noResults));
    }
  }
})();

// breed finder
(() => {
  const f = document.getElementById("finder"); if (!f) return;
  const cards = [...document.querySelectorAll(".breed")], out = document.querySelector(".finder-count b");
  const run = () => {
    const d = new FormData(f); let n = 0;
    cards.forEach((c) => {
      const ok = ["size", "coat", "energy", "grooming"].every((k) => !d.get(k) || c.dataset[k] === d.get(k)) && (!d.get("kids") || c.dataset.kids === "1");
      c.hidden = !ok; if (ok) n++;
    });
    if (out) out.textContent = n;
  };
  f.addEventListener("change", run);
  f.addEventListener("reset", () => setTimeout(run, 0));
})();
