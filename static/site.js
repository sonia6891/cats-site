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

// ---------- 動態效果：浮現、卡片微傾、閱讀進度、點擊爪印、首頁光點 ----------
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  // 閱讀進度條（文章頁）
  const post = document.querySelector("article.post .prose");
  if (post) {
    const bar = document.createElement("div"); bar.className = "read-bar"; document.body.appendChild(bar);
    const upd = () => { const r = post.getBoundingClientRect(); const total = r.height - innerHeight * .6; const p = Math.min(1, Math.max(0, (-r.top + innerHeight * .2) / Math.max(total, 1))); bar.style.transform = `scaleX(${p})`; };
    addEventListener("scroll", upd, { passive: true }); addEventListener("resize", upd); upd();
  }
  if (reduce) return;
  // 往下滑時一個個浮出來（不靠 IntersectionObserver，捲動時自己檢查，背景分頁也不會卡住看不到）
  if (document.visibilityState !== "hidden") {
    let pending = $$(".cards > li, .topic, .breed, .tool, .prose > figure, .prose > h2, .map-wrap, .age-result, .feat .sec-title");
    pending.forEach((el) => {
      const sib = el.parentElement ? [...el.parentElement.children].indexOf(el) : 0;
      el.style.setProperty("--d", `${Math.min(sib % 6, 5) * 70}ms`);
    });
    pending = pending.filter((el) => el.getBoundingClientRect().top > innerHeight * .92);
    pending.forEach((el) => el.classList.add("rv"));
    let queued = false;
    const check = () => {
      queued = false;
      pending = pending.filter((el) => { if (el.getBoundingClientRect().top < innerHeight * .92) { el.classList.add("in"); return false; } return true; });
      if (!pending.length) { removeEventListener("scroll", onScroll); removeEventListener("resize", onScroll); }
    };
    const onScroll = () => { if (!queued) { queued = true; setTimeout(check, 60); } };
    addEventListener("scroll", onScroll, { passive: true }); addEventListener("resize", onScroll);
    const tick = setInterval(() => (pending.length ? check() : clearInterval(tick)), 500);
    // 保險：分頁被切到背景或跳到頁中間時，全部直接顯示
    document.addEventListener("visibilitychange", () => { pending.forEach((el) => el.classList.add("in")); pending = []; });
    addEventListener("hashchange", () => { pending.forEach((el) => el.classList.add("in")); pending = []; });
    if (location.hash) { pending.forEach((el) => el.classList.add("in")); pending = []; }
  }
  // 滑鼠移到卡片上微微傾斜（有滑鼠的裝置才有）
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) {
    $$(".card > a, .topic, .tool").forEach((el) => {
      el.addEventListener("pointermove", (e) => { const r = el.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; el.style.transform = `perspective(700px) rotateX(${(-y * 6).toFixed(2)}deg) rotateY(${(x * 7).toFixed(2)}deg) translateY(-4px)`; });
      el.addEventListener("pointerleave", () => (el.style.transform = ""));
    });
  }
  // 點一下留下一個小爪印
  const PAWD = "M12 13.5c-3.3 0-5.6 2-5.6 4.2 0 1.9 1.8 2.7 3.3 2.3 1.3-.3 1.5-.8 2.3-.8s1 .5 2.3.8c1.5.4 3.3-.4 3.3-2.3 0-2.2-2.3-4.2-5.6-4.2zM5.6 9.4a2 2.5 0 1 0 0 .1zM9.4 6.6a2 2.5 0 1 0 0 .1zM14.6 6.6a2 2.5 0 1 0 0 .1zM18.4 9.4a2 2.5 0 1 0 0 .1z";
  addEventListener("pointerdown", (e) => {
    if (e.target.closest("input, select, textarea, .world")) return;
    const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "tap-paw"); s.innerHTML = `<path d="${PAWD}"/>`;
    s.style.left = `${e.clientX}px`; s.style.top = `${e.clientY}px`; s.style.setProperty("--r", `${Math.round(Math.random() * 50 - 25)}deg`);
    document.body.appendChild(s); setTimeout(() => s.remove(), 900);
  }, { passive: true });
  // 首頁大圖上的發光小點
  const hero = document.querySelector(".hero");
  if (hero) {
    const box = document.createElement("div"); box.className = "sparks"; box.setAttribute("aria-hidden", "true");
    for (let i = 0; i < 14; i++) { const d = document.createElement("i"); d.style.left = `${Math.random() * 100}%`; d.style.animationDelay = `${(Math.random() * 9).toFixed(2)}s`; d.style.animationDuration = `${(7 + Math.random() * 6).toFixed(2)}s`; d.style.setProperty("--s", (0.5 + Math.random()).toFixed(2)); box.appendChild(d); }
    hero.appendChild(box);
  }
})();

// ---------- 世界貓咪地圖 ----------
(() => {
  const svg = document.querySelector("svg.world"); if (!svg) return;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const full = svg.getAttribute("viewBox").split(" ").map(Number);
  let cur = full.slice(), anim;
  const setVB = (v) => { cur = v; svg.setAttribute("viewBox", v.map((n) => n.toFixed(2)).join(" ")); svg.style.setProperty("--k", (v[2] / full[2]).toFixed(3)); };
  const zoomTo = (to) => {
    cancelAnimationFrame(anim); const from = cur.slice(), t0 = performance.now(), dur = reduce ? 1 : 750;
    const step = (now) => { const p = Math.min(1, (now - t0) / dur), e = p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; setVB(from.map((f, i) => f + (to[i] - f) * e)); if (p < 1) anim = requestAnimationFrame(step); };
    anim = requestAnimationFrame(step);
  };
  setVB(full);
  const tabs = [...document.querySelectorAll(".map-tabs button")];
  const pickTab = (b) => { tabs.forEach((x) => x.setAttribute("aria-pressed", String(x === b))); zoomTo(b.dataset.vb.split(" ").map(Number)); };
  tabs.forEach((b) => b.addEventListener("click", () => pickTab(b)));
  const card = document.querySelector(".map-card"), hint = document.querySelector(".map-hint");
  const pins = [...svg.querySelectorAll(".pin")];
  const show = (pin) => {
    pins.forEach((p) => p.classList.toggle("on", p === pin));
    card.querySelector("b").textContent = pin.dataset.name;
    card.querySelector("small").textContent = pin.dataset.title;
    const img = card.querySelector("img"); img.src = pin.dataset.img || "/img/favicon.svg";
    card.querySelector(".btn").href = pin.getAttribute("href");
    card.hidden = false; hint && (hint.hidden = true);
    card.classList.remove("pop"); void card.offsetWidth; card.classList.add("pop");
  };
  pins.forEach((p) => p.addEventListener("click", (e) => {
    if (!p.classList.contains("on")) { e.preventDefault(); show(p);
      const tab = { eu: tabs[1], ea: tabs[2] }[p.dataset.region];
      if (tab && cur[2] >= full[2] * .99) pickTab(tab);
    }
  }));
  card.querySelector(".x").addEventListener("click", () => { card.hidden = true; pins.forEach((p) => p.classList.remove("on")); });
  document.querySelectorAll(".map-list a").forEach((a) => {
    const pin = pins.find((p) => p.dataset.slug === a.dataset.slug); if (!pin) return;
    a.addEventListener("mouseenter", () => pin.classList.add("hl")); a.addEventListener("mouseleave", () => pin.classList.remove("hl"));
  });
  // 爪印依序掉下來
  pins.forEach((p, i) => p.style.setProperty("--d", `${200 + i * 60}ms`));
  svg.classList.add("ready");
})();

// ---------- 貓咪年齡換算 ----------
(() => {
  const f = document.getElementById("age-form"); if (!f) return;
  const T = JSON.parse(f.dataset.t);
  const num = document.querySelector(".age-num b"), stage = document.querySelector(".age-stage b"), tip = document.querySelector(".age-tip"), yOut = f.querySelector(".y-out"), cat = document.querySelector(".age-cat");
  const segs = [...document.querySelectorAll(".age-track .seg")];
  const lerp = (pts, x) => { for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [a, b] = [pts[i - 1], pts[i]]; return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); } return pts.at(-1)[1]; };
  const human = (m) => m <= 12 ? lerp([[0, 0], [1, 1], [3, 4], [6, 10], [12, 15]], m) : m <= 24 ? 15 + (m - 12) * 9 / 12 : 24 + (m - 24) * 4 / 12;
  const pos = (m) => m < 12 ? m / 12 * 20 : m < 84 ? 20 + (m - 12) / 72 * 30 : m <= 120 ? 50 + (m - 84) / 36 * 20 : Math.min(100, 70 + (m - 120) / 180 * 30);
  let shown = 0, raf;
  const run = () => {
    const y = +f.y.value, m = y * 12 + +f.m.value; yOut.textContent = y;
    const target = Math.round(human(m)), st = m < 12 ? 0 : m < 84 ? 1 : m <= 120 ? 2 : 3;
    stage.textContent = T.st[st]; tip.textContent = T.tip[st];
    segs.forEach((s, i) => s.classList.toggle("on", i === st));
    cat.style.left = `${pos(m)}%`;
    cancelAnimationFrame(raf); const from = shown, t0 = performance.now();
    const step = (now) => { const p = Math.min(1, (now - t0) / 500); shown = Math.round(from + (target - from) * (1 - Math.pow(1 - p, 3))); num.textContent = shown; if (p < 1) raf = requestAnimationFrame(step); };
    raf = requestAnimationFrame(step);
    const r = (+f.y.value) / 25 * 100; f.y.style.setProperty("--p", `${r}%`);
  };
  f.addEventListener("input", run); run();
})();
