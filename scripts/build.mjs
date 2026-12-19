// 把 content/ 裡的 Markdown 文章做成五種語言的靜態網站，輸出到 docs/（GitHub Pages 讀這個資料夾）
// 繁中放在網站根目錄，其他語言放在 /zh-hans/、/en/、/ja/、/ko/
// 簡中由繁中自動轉換（標題可在 content/i18n/zh-hans/meta.json 另外寫）；英日韓讀 content/i18n/<語言>/
// 用法：npm run build
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, cpSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { marked } from "marked";

const require = createRequire(import.meta.url);
const OpenCC = require("opencc-js");
const toHans = OpenCC.Converter({ from: "twp", to: "cn" });

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const readJSON = (p) => JSON.parse(readFileSync(join(root, p), "utf8"));
const site = readJSON("site.json");
const i18n = readJSON("i18n.json");
const keywords = readJSON("content/keywords.json");
const breeds = readJSON("content/breeds.json");
const worldMap = readJSON("content/map.json");
const photos = readJSON("content/photos.json");
const capts = readJSON("content/photo-captions.json");
const PH = { "zh-hant": ["照片", "封面照片", "公有領域", "：", "／", ""], "zh-hans": ["照片", "封面照片", "公有领域", "：", "／", ""], en: ["Photo", "Cover photo", "Public domain", ": ", " / ", " "], ja: ["写真", "カバー写真", "パブリックドメイン", "：", "／", ""], ko: ["사진", "표지 사진", "퍼블릭 도메인", ": ", " / ", " "] };
const credit = (lang, p, cover = false) => { const [ph, cv, pd, c, s] = PH[lang.code]; return `${cover ? cv : ph}${c}${p.artist.replace(/[&<>"]/g, (x) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[x])}${s}<a href="${p.lic_url}">${p.lic === "PD" ? pd : p.lic}</a>${s}<a href="${p.page}">Wikimedia Commons</a>`; };
const CATPH = { supplies: photos.covers["cat-scratcher-guide"], places: photos.covers["houtong-cat-village"], life: photos.inline["taiwan-cat-summer-winter-2"], breeds: photos.covers["ragdoll-cat"], stories: photos.covers["maneki-neko-legend"] };
const XT = { "zh-hant": { studio: "Pocket Joy Studio 官網", fullMap: "看完整地圖", mapHome: "世界貓咪地圖" }, "zh-hans": { studio: "Pocket Joy Studio 官网", fullMap: "看完整地图", mapHome: "世界猫咪地图" }, en: { studio: "Pocket Joy Studio", fullMap: "Open the full map", mapHome: "World cat map" }, ja: { studio: "Pocket Joy Studio", fullMap: "地図を全部見る", mapHome: "世界ねこマップ" }, ko: { studio: "Pocket Joy Studio", fullMap: "전체 지도 보기", mapHome: "세계 고양이 지도" } };
const ICON = { home: photos.icons.home.sm, supplies: photos.covers["cat-scratcher-guide"].sm, places: photos.covers["houtong-cat-village"].sm, life: photos.inline["taiwan-cat-summer-winter-2"].sm, breeds: photos.covers["ragdoll-cat"].sm, stories: photos.covers["maneki-neko-legend"].sm, map: photos.covers["greek-island-cats"].sm, age: photos.icons.age.sm };
const hansMeta = existsSync(join(root, "content/i18n/zh-hans/meta.json")) ? readJSON("content/i18n/zh-hans/meta.json") : {};
const outDir = process.env.OUT || "docs";
const dist = join(root, outDir);
const LANGS = i18n.languages;
const catSlugs = site.categories.map((c) => c.slug);
const catImg = { supplies: "liya-music", places: "liya-street", life: "liya-sunset", breeds: "liya-sunset", stories: "liya-moon" };
const year = new Date().getFullYear();
const buildId = Date.now().toString(36);

rmSync(dist, { recursive: true, force: true });
mkdirSync(dist, { recursive: true });
cpSync(join(root, "static"), dist, { recursive: true });

// ---------- 讀檔 ----------
function parseRaw(raw, file) {
  const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) throw new Error(`${file} 缺少開頭的 --- 設定區`);
  const meta = {};
  for (const line of m[1].split("\n")) {
    const i = line.indexOf(":");
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim().replace(/^"|"$/g, "");
  }
  return { meta, body: m[2] };
}
const parse = (file) => parseRaw(readFileSync(file, "utf8"), file);

function source(lang, kind, slug) {
  const orig = join(root, "content", kind, `${slug}.md`);
  if (lang.code === "zh-hant") return parse(orig);
  if (lang.code === "zh-hans") {
    const own = join(root, "content/i18n/zh-hans", kind, `${slug}.md`);
    if (existsSync(own)) return parse(own);
    const p = parseRaw(toHans(readFileSync(orig, "utf8")), orig);
    const o = parse(orig).meta;
    for (const k of ["cover", "category", "date", "draft"]) if (o[k] !== undefined) p.meta[k] = o[k];
    if (hansMeta[slug]) Object.assign(p.meta, hansMeta[slug]);
    if (keywords[slug]) p.meta.keywords = keywords[slug]["zh-hans"].join(", ");
    p.body = p.body.replace(/\]\(\/(?!img\/|zh-hans\/)/g, "](/zh-hans/").replace(/href="\/(?!img\/|zh-hans\/)/g, 'href="/zh-hans/');
    return p;
  }
  const f = join(root, "content/i18n", lang.code, kind, `${slug}.md`);
  return existsSync(f) ? parse(f) : null;
}

// ---------- 小工具 ----------
const esc = (s = "") => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const T = (lang) => i18n.strings[lang.code];
const url = (lang, path) => `${lang.prefix}${path}`;
const abs = (lang, path) => `${site.url}${url(lang, path)}`;
const strip = (html) => html.replace(/<!--[\s\S]*?-->/g, "").replace(/<[^>]+>/g, " ").replace(/&[a-z#0-9]+;/gi, " ").replace(/\s+/g, " ").trim();
function readMinutes(lang, html) {
  const text = strip(html);
  const n = lang.code === "en" ? text.split(" ").length / 220 : text.replace(/\s/g, "").length / (lang.code === "ko" ? 500 : 450);
  return Math.max(1, Math.round(n));
}
const fmtDate = (lang, d) => (d ? new Intl.DateTimeFormat(T(lang).dateFmt, { year: "numeric", month: "long", day: "numeric" }).format(new Date(d)) : "");
const kwList = (s = "") => s.split(",").map((x) => x.trim()).filter(Boolean);
const pic = (name, alt, cls = "", eager = false) =>
  `<img class="${cls}" src="/img/${name}-960.webp" srcset="/img/${name}-560.webp 560w, /img/${name}-960.webp 960w" sizes="(max-width: 700px) 92vw, 480px" alt="${esc(alt)}" ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`;
const PAW = `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="6" cy="9" r="2.3"/><circle cx="10" cy="5.5" r="2.3"/><circle cx="14" cy="5.5" r="2.3"/><circle cx="18" cy="9" r="2.3"/><path d="M12 11c-3.6 0-6.5 3.4-6.5 6.2 0 2 1.6 2.8 3.4 2.8 1.3 0 2-.6 3.1-.6s1.8.6 3.1.6c1.8 0 3.4-.8 3.4-2.8 0-2.8-2.9-6.2-6.5-6.2z"/></svg>`;

function popular(lang) {
  const list = [...keywords.site[lang.code], ...Object.entries(keywords).filter(([k]) => !["site", "_note"].includes(k)).map(([, v]) => v[lang.code][0])];
  return [...new Set(list)].slice(0, 12);
}
const chip = (lang, k, cls = "", hash = "") => `<a class="chip ${cls}" href="${url(lang, "/search/")}?q=${encodeURIComponent(k)}">${hash}${esc(k)}</a>`;

// ---------- 文章資料 ----------
const slugs = readdirSync(join(root, "content/articles")).filter((f) => f.endsWith(".md")).map((f) => f.replace(/\.md$/, ""));
const pageSlugs = readdirSync(join(root, "content/pages")).filter((f) => f.endsWith(".md")).map((f) => f.replace(/\.md$/, ""));
const articlesBy = {};
for (const lang of LANGS) {
  articlesBy[lang.code] = slugs
    .map((slug) => {
      const s = source(lang, "articles", slug);
      if (!s) return null;
      let n = 0;
      const toc = [];
      const html = marked.parse(s.body).replace(/<h2>([\s\S]*?)<\/h2>/g, (_, inner) => {
        const id = `s${++n}`;
        toc.push({ id, text: strip(inner) });
        return `<h2 id="${id}">${inner}</h2>`;
      });
      const fix = html
        .replace(/<img src="\/img\/i-[a-z-]+\.svg" alt="">/g, "")
        .replace(/<figure class="illust( wide)?"><img src="\/img\/ill-([a-z0-9-]+)\.svg" alt="([^"]*)"[^>]*><\/figure>/g, (m, w, key, alt) => {
          const p = photos.inline[key];
          if (!p) throw new Error(`${slug}: 插圖 ${key} 沒有對應照片`);
          let cap = (capts[key] || {})[lang.code === "zh-hans" ? "zh-hant" : lang.code] || alt;
          if (lang.code === "zh-hans") cap = toHans(cap);
          return `<figure class="photo-real"><img src="${p.img}" alt="${esc(cap)}" loading="lazy" decoding="async"><figcaption>${esc(cap)}${PH[lang.code][5]}${credit(lang, p)}</figcaption></figure>`;
        });
      if (/\/img\/(ill|i)-[a-z0-9-]+\.svg/.test(fix)) throw new Error(`${lang.code}/${slug} 還有插畫`);
      const pc = photos.covers[slug];
      return { ...s.meta, slug, html: fix, toc, minutes: readMinutes(lang, fix), coverPhoto: pc, cover: pc ? pc.mid : s.meta.cover };
    })
    .filter((a) => a && (a.draft !== "true" || site.showDrafts))
    .sort((a, b) => (b.date || "").localeCompare(a.date || "") || a.slug.localeCompare(b.slug));
}
const has = (code, slug) => articlesBy[code].some((a) => a.slug === slug);
const sameEverywhere = (path) => Object.fromEntries(LANGS.map((l) => [l.code, path]));

// ---------- 版型 ----------
function layout(lang, { title, description, path, body, alt, jsonld = [], ogImage = "/img/og-liya-sunset.jpg", type = "website", active = "", canonical = true }) {
  const t = T(lang);
  const altMap = alt || sameEverywhere(path);
  const sep = ["en", "ko"].includes(lang.code) ? " | " : "｜";
  const fullTitle = title ? `${title}${sep}${t.name}` : `${t.name}${sep}${t.tagline}`;
  const desc = description || t.description;
  const langLinks = LANGS.map(
    (l) => `<a href="${url(l, altMap[l.code] ?? "/")}" hreflang="${l.hreflang}" lang="${l.html}" data-lang="${l.code}"${l.code === lang.code ? ' aria-current="true"' : ""}>${esc(l.short)}</a>`
  ).join("");
  const alternates = canonical
    ? [
        ...LANGS.filter((l) => altMap[l.code]).map((l) => `<link rel="alternate" hreflang="${l.hreflang}" href="${abs(l, altMap[l.code])}">`),
        ...(altMap[i18n.xDefault] ? [`<link rel="alternate" hreflang="x-default" href="${abs(LANGS.find((l) => l.code === i18n.xDefault), altMap[i18n.xDefault])}">`] : []),
      ].join("\n")
    : "";
  const counts = Object.fromEntries(catSlugs.map((c) => [c, articlesBy[lang.code].filter((a) => a.category === c).length]));
  const side = `<aside class="side" id="side" aria-label="${esc(t.categories)}">
  <div class="side-in">
    <form class="search patch" action="${url(lang, "/search/")}" role="search"><label class="sr" for="q-side">${esc(t.search)}</label><input id="q-side" name="q" type="search" placeholder="${esc(t.searchPlaceholder)}"><button aria-label="${esc(t.search)}"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></button></form>
    <nav class="cats patch"><h2>${esc(t.categories)}</h2>
      <a href="${url(lang, "/")}"${active === "home" ? ' aria-current="page"' : ""}><img src="/img/icon-home.svg" alt=""><span>${esc(t.home)}</span></a>
      ${site.categories.map((c) => `<a href="${url(lang, `/category/${c.slug}/`)}"${active === c.slug ? ' aria-current="page"' : ""}><img src="/img/icon-${c.slug}.svg" alt=""><span>${esc(t.cat[c.slug].name)}</span><em>${counts[c.slug]}</em></a>`).join("")}
      <a class="finder-link" href="${url(lang, "/breed-finder/")}"${active === "finder" ? ' aria-current="page"' : ""}><img src="/img/icon-breeds.svg" alt=""><span>${esc(t.finder)}</span><em>✦</em></a>
      <a class="finder-link" href="${url(lang, "/map/")}"${active === "map" ? ' aria-current="page"' : ""}><img src="/img/icon-map.svg" alt=""><span>${esc(t.mapNav)}</span><em>✦</em></a>
      <a class="finder-link" href="${url(lang, "/cat-age/")}"${active === "age" ? ' aria-current="page"' : ""}><img src="/img/icon-age.svg" alt=""><span>${esc(t.ageNav)}</span><em>✦</em></a>
    </nav>
    <div class="patch chips-box"><h2>${esc(t.popular)}</h2><div class="chips">${popular(lang).map((k) => chip(lang, k)).join("")}</div></div>
    <div class="patch liya"><div class="liya-img">${pic("liya-moon", "Liya")}</div><h2><span class="script">Liya ♡</span> ${esc(t.meet)}</h2><p>${esc(t.meetText)}</p><a class="more" href="${url(lang, "/about/")}">${esc(t.about)} →</a></div>
  </div>
</aside>`;
  return `<!DOCTYPE html>
<html lang="${lang.html}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(fullTitle)}</title>
<meta name="description" content="${esc(desc)}">
${canonical ? `<link rel="canonical" href="${abs(lang, path)}">` : ""}
${alternates}
<meta property="og:site_name" content="${esc(t.name)}">
<meta property="og:title" content="${esc(fullTitle)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:type" content="${type}">
<meta property="og:url" content="${abs(lang, path)}">
<meta property="og:image" content="${ogImage.startsWith("http") ? ogImage : site.url + ogImage}">
<meta property="og:locale" content="${lang.og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#234b8a">
${site.noindex ? '<meta name="robots" content="noindex">' : ""}
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=${lang.font}:wght@400;500;700;900&family=Dancing+Script:wght@600;700&display=swap">
<link rel="stylesheet" href="/style.css?v=${buildId}">
${jsonld.map((j) => `<script type="application/ld+json">${JSON.stringify(j).replace(/</g, "\\u003c")}</script>`).join("\n")}
</head>
<body data-lang="${lang.code}">
<a class="skip" href="#main">↓</a>
<header class="top">
  <button class="menu-btn" aria-controls="side" aria-expanded="false" aria-label="${esc(t.menu)}"><span></span><span></span><span></span></button>
  <a class="brand" href="${url(lang, "/")}"><span class="paw">${PAW}</span><span class="glow">${esc(t.name)}</span></a>
  <a class="studio" href="https://pocketjoystudio.com/" target="_blank" rel="noopener"><img src="/img/studio-paw.webp" alt="" width="26" height="26"><span>${esc(XT[lang.code].studio)}</span><i aria-hidden="true">↗</i></a>
  <nav class="langs" aria-label="${esc(t.language)}"><svg class="globe" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/></svg>${langLinks}</nav>
</header>
<div class="lang-tip" hidden><span class="msg"></span><a class="go"></a><button class="no" type="button">${esc(t.dismiss)}</button></div>
<div class="shell">
${side}
<div class="scrim" hidden></div>
<main id="main">
${body}
</main>
</div>
<footer class="foot">
  <p class="disc">${esc(t.disclosureShort)} <a href="${url(lang, "/disclosure/")}">${esc(t.learnMore)}</a></p>
  <p><a href="${url(lang, "/about/")}">${esc(t.about)}</a> · <a href="${url(lang, "/privacy/")}">${esc(t.privacy)}</a> · <a href="${url(lang, "/disclosure/")}">${esc(t.disclosure)}</a></p>
  <p class="copy">© ${year} ${esc(t.name)}</p>
</footer>
<button class="to-top" type="button" aria-label="${esc(t.backToTop)}" hidden>↑</button>
<script>window.SITE=${JSON.stringify({ langs: LANGS.map((l) => ({ code: l.code, label: l.label })), t: { alsoIn: t.alsoIn, switch: t.switch, copied: t.copied, noResults: t.noResults, results: t.results, minRead: t.minRead } }).replace(/</g, "\\u003c")};</script>
<script src="/site.js?v=${buildId}" defer></script>
</body>
</html>`;
}

function write(path, html) {
  const dir = join(dist, path);
  mkdirSync(dir, { recursive: true });
  html = html.replace(/\/img\/icon-([a-z]+)\.svg/g, (m, k) => ICON[k] || m).replace('class="age-cat" src="/img/favicon.svg"', `class="age-cat" src="${ICON.age}"`);
  if (/\/img\/(icon|ill|i)-[a-z0-9-]+\.svg/.test(html)) throw new Error(`${path} 還有插畫圖示`);
  writeFileSync(join(dir, "index.html"), html);
}

const card = (lang, a, big = false) => `<li class="card${big ? " big" : ""}"><a href="${url(lang, `/${a.slug}/`)}">
<div class="card-img">${a.cover ? `<img src="${a.cover}" alt="" loading="lazy" decoding="async">` : ""}</div>
<div class="card-body"><small class="tag-cat">${esc(T(lang).cat[a.category]?.name || "")}</small><strong>${esc(a.title)}</strong>${big ? `<p>${esc(a.description || "")}</p>` : ""}<span class="meta">${a.minutes} ${esc(T(lang).minRead)}${a.draft === "true" ? ` · <b class="draft">${esc(T(lang).draft)}</b>` : ""}</span></div></a></li>`;

const orgLd = (lang) => ({ "@type": "Organization", name: T(lang).name, url: abs(lang, "/"), logo: `${site.url}/img/favicon.svg` });

// ---------- 產生每個語言的頁面 ----------
for (const lang of LANGS) {
  const t = T(lang);
  const list = articlesBy[lang.code];
  const feat = (lg, title, slugs) => { const items = slugs.map((s) => list.find((a) => a.slug === s)).filter(Boolean); return items.length ? `<section class="feat"><h2 class="sec-title">${esc(title)}</h2><ul class="cards">${items.map((a) => card(lg, a)).join("")}</ul></section>` : ""; };

  // 文章
  for (const a of list) {
    const path = `/${a.slug}/`;
    const alt = Object.fromEntries(LANGS.filter((l) => has(l.code, a.slug)).map((l) => [l.code, path]));
    const related = [...list.filter((x) => x.slug !== a.slug && x.category === a.category), ...list.filter((x) => x.slug !== a.slug && x.category !== a.category)].slice(0, 3);
    const kws = kwList(a.keywords);
    const shareUrl = encodeURIComponent(abs(lang, path));
    const body = `<nav class="crumb" aria-label="breadcrumb"><a href="${url(lang, "/")}">${esc(t.home)}</a><span>›</span><a href="${url(lang, `/category/${a.category}/`)}">${esc(t.cat[a.category].name)}</a></nav>
<article class="post">
<header class="post-head patch">
  <h1>${esc(a.title)}</h1>
  <p class="lede">${esc(a.description || "")}</p>
  <p class="meta"><time datetime="${esc(a.date || "")}">${esc(fmtDate(lang, a.date))}</time> · ${a.minutes} ${esc(t.minRead)}${a.draft === "true" ? ` · <b class="draft">${esc(t.draft)}</b>` : ""}</p>
</header>
${a.coverPhoto ? `<figure class="cover photo-cover"><img src="${a.coverPhoto.img}" alt="${esc(a.title)}" fetchpriority="high"><figcaption>${credit(lang, a.coverPhoto, true)}</figcaption></figure>` : a.cover ? `<figure class="cover"><img src="${a.cover}" alt="${esc(a.title)}" fetchpriority="high"></figure>` : ""}
<p class="notice">${esc(t.disclosureShort)}</p>
${a.toc.length > 1 ? `<details class="toc patch" open><summary>${esc(t.toc)}</summary><ol>${a.toc.map((x) => `<li><a href="#${x.id}">${esc(x.text)}</a></li>`).join("")}</ol></details>` : ""}
<div class="prose">
${a.html}
</div>
${kws.length ? `<div class="chips post-tags">${kws.map((k) => chip(lang, k, "", "#")).join("")}</div>` : ""}
<div class="share patch"><b>${esc(t.share)}</b>
  <a class="sh line" href="https://social-plugins.line.me/lineit/share?url=${shareUrl}" target="_blank" rel="noopener">LINE</a>
  <a class="sh fb" href="https://www.facebook.com/sharer/sharer.php?u=${shareUrl}" target="_blank" rel="noopener">Facebook</a>
  <a class="sh x" href="https://twitter.com/intent/tweet?url=${shareUrl}&amp;text=${encodeURIComponent(a.title)}" target="_blank" rel="noopener">X</a>
  <button class="sh copy" type="button" data-url="${abs(lang, path)}">${esc(t.copyLink)}</button>
</div>
</article>
${related.length ? `<section class="related"><h2 class="sec-title">${esc(t.related)}</h2><ul class="cards">${related.map((r) => card(lang, r)).join("")}</ul></section>` : ""}`;
    const og = a.coverPhoto ? a.coverPhoto.img : `/img/og-${catImg[a.category]}.jpg`;
    const jsonld = [
      { "@context": "https://schema.org", "@type": "BlogPosting", headline: a.title, description: a.description, inLanguage: lang.html, datePublished: a.date, dateModified: a.date, image: og.startsWith("http") ? og : `${site.url}${og}`, keywords: kws.join(", "), mainEntityOfPage: abs(lang, path), author: orgLd(lang), publisher: orgLd(lang) },
      { "@context": "https://schema.org", "@type": "BreadcrumbList", itemListElement: [
        { "@type": "ListItem", position: 1, name: t.home, item: abs(lang, "/") },
        { "@type": "ListItem", position: 2, name: t.cat[a.category].name, item: abs(lang, `/category/${a.category}/`) },
        { "@type": "ListItem", position: 3, name: a.title, item: abs(lang, path) } ] },
    ];
    write(url(lang, path), layout(lang, { title: a.title, description: a.description, path, body, alt, jsonld, type: "article", ogImage: og, active: a.category }));
  }

  const M = (() => {
    const pins = worldMap.pins.filter((p) => has(lang.code, p.slug));
    const [vx, vy, vw, vh] = worldMap.viewBox.split(" ").map(Number);
    const pad = (b) => { const w = b[2] - b[0], h = b[3] - b[1], cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2; const W = Math.max(w * 1.5, (h * 1.5) * vw / vh, 90); const H = W * vh / vw; return `${(cx - W / 2).toFixed(1)} ${(cy - H / 2).toFixed(1)} ${W.toFixed(1)} ${H.toFixed(1)}`; };
    const regions = [["world", t.rWorld, worldMap.viewBox], ["eu", t.rEu, pad(worldMap.boxes.eu)], ["ea", t.rEa, pad(worldMap.boxes.ea)]];
    const pinSvg = pins.map((p) => { const a = list.find((x) => x.slug === p.slug); return `<a class="pin ${p.kind}" href="${url(lang, `/${p.slug}/`)}" data-slug="${p.slug}" data-name="${esc(p.name[lang.code])}" data-title="${esc(a.title)}" data-img="${esc(a.cover || "")}" data-region="${p.region}" transform="translate(${p.x} ${p.y})"><g class="pin-s"><circle class="halo" r="9"/><circle class="ring" r="6.4"/><image href="/img/pin-paw.webp" x="-5.6" y="-5.6" width="11.2" height="11.2"/></g><title>${esc(p.name[lang.code])}</title></a>`; }).join("");
    const listHtml = ["place", "story"].map((k) => `<div class="map-col"><h3><i class="dot ${k}"></i>${esc(k === "place" ? t.kPlace : t.kStory)}</h3><ul>${pins.filter((p) => p.kind === k).map((p) => `<li><a href="${url(lang, `/${p.slug}/`)}" data-slug="${p.slug}">${esc(p.name[lang.code])}</a></li>`).join("")}</ul></div>`).join("");
    const tabsHtml = `<div class="map-tabs" role="group">${regions.map(([k, n, vb], i) => `<button type="button" data-vb="${vb}"${i === 0 ? ' aria-pressed="true"' : ' aria-pressed="false"'}>${esc(n)}</button>`).join("")}</div>`;
    const wrapHtml = `<div class="map-wrap patch"><svg class="world" viewBox="${worldMap.viewBox}" role="img" aria-label="${esc(t.mapNav)}"><defs><pattern id="sea" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#2a5698"/><rect width="2" height="8" fill="#305fa3"/></pattern></defs><rect x="${vx - 2000}" y="${vy - 2000}" width="${vw + 4000}" height="${vh + 4000}" fill="url(#sea)"/><image href="/img/world-land.svg" x="${vx}" y="${vy}" width="${vw}" height="${vh}"/>${pinSvg}</svg>
<div class="map-card" hidden><img alt=""><div><b></b><small></small><a class="btn">${esc(t.go)} →</a></div><button type="button" class="x" aria-label="×">×</button></div>
<p class="map-hint">${esc(t.mapTap)}</p>
<p class="legend"><span><i class="dot place"></i>${esc(t.kPlace)}</span><span><i class="dot story"></i>${esc(t.kStory)}</span></p></div>`;
    return { pins, regions, tabsHtml, wrapHtml, listHtml };
  })();
  // 首頁
  const topicCard = (c) => `<a class="topic" href="${url(lang, `/category/${c.slug}/`)}"><span class="topic-ph"><img src="${CATPH[c.slug].mid}" alt="" loading="lazy" decoding="async"></span><span class="topic-label"><b>${esc(t.cat[c.slug].name)}</b><small>${esc(t.cat[c.slug].description)}</small></span></a>`;
  const home = `<section class="intro">
  <div class="intro-text">
    <p class="script">meow ♡</p>
    <h1 class="glow">${esc(t.name)}</h1>
    <p class="tag">${esc(t.tagline)}</p>
  </div>
  <form class="search big" action="${url(lang, "/search/")}" role="search"><label class="sr" for="q-hero">${esc(t.search)}</label><input id="q-hero" name="q" type="search" placeholder="${esc(t.searchPlaceholder)}"><button>${esc(t.search)}</button></form>
  <div class="chips">${popular(lang).slice(0, 5).map((k) => chip(lang, k, "light")).join("")}</div>
</section>
<section class="home-map"><div class="home-map-head"><h2 class="sec-title">${esc(XT[lang.code].mapHome)}</h2>${M.tabsHtml}</div>
${M.wrapHtml}<p class="map-more"><a class="btn" href="${url(lang, "/map/")}">${esc(XT[lang.code].fullMap)} →</a></p></section>
<section><h2 class="sec-title">${esc(t.browse)}</h2>
<div class="topics">${site.categories.map(topicCard).join("")}</div></section>
${feat(lang, t.featWorld, ["world-cat-destinations","istanbul-cats","japan-cat-spots","houtong-cat-village"])}${feat(lang, t.featGoods, ["global-cat-goods","cat-litter-types"])}${feat(lang, t.featBreeds, ["cat-breeds-guide","ragdoll-cat","british-shorthair","mixed-breed-cats"])}<p class="finder-cta"><a class="btn" href="${url(lang, "/breed-finder/")}">${esc(t.finderTitle)} →</a></p>${feat(lang, t.featStories, ["maneki-neko-legend","ancient-egypt-cats","japanese-cat-yokai","famous-cats-in-history"])}<section class="tools"><h2 class="sec-title">${esc(t.toolsTitle)}</h2><div class="tool-row">${[["/map/","icon-map",t.mapNav,t.toolMapD],["/cat-age/","icon-age",t.ageNav,t.toolAgeD],["/breed-finder/","icon-breeds",t.finder,t.toolFinderD]].map(([h,i,n,d]) => `<a class="tool patch" href="${url(lang, h)}"><img src="/img/${i}.svg" alt=""><b>${esc(n)}</b><small>${esc(d)}</small></a>`).join("")}</div></section><section><h2 class="sec-title">${esc(t.latest)}</h2><ul class="cards">${list.map((a, i) => card(lang, a, i === 0)).join("")}</ul></section>`;
  const homeLd = [{ "@context": "https://schema.org", "@type": "WebSite", name: t.name, url: abs(lang, "/"), inLanguage: lang.html, description: t.description, potentialAction: { "@type": "SearchAction", target: `${abs(lang, "/search/")}?q={search_term_string}`, "query-input": "required name=search_term_string" } }];
  write(url(lang, "/"), layout(lang, { path: "/", body: home, jsonld: homeLd, active: "home" }));

  // 分類頁
  for (const c of site.categories) {
    const path = `/category/${c.slug}/`;
    const cl = list.filter((a) => a.category === c.slug);
    const body = `<nav class="crumb"><a href="${url(lang, "/")}">${esc(t.home)}</a><span>›</span><span>${esc(t.cat[c.slug].name)}</span></nav>
<section class="cat-head patch"><img src="${CATPH[c.slug].mid}" alt="" fetchpriority="high" decoding="async"><div><h1>${esc(t.cat[c.slug].name)}</h1><p>${esc(t.cat[c.slug].description)}</p><p class="meta">${cl.length} ${esc(t.articles)}</p></div></section>${c.slug === "breeds" ? `<p class="finder-cta"><a class="btn" href="${url(lang, "/breed-finder/")}">${esc(t.finderTitle)} →</a></p>` : ""}
<section>${cl.length ? `<ul class="cards">${cl.map((a) => card(lang, a)).join("")}</ul>` : `<p class="empty">${esc(t.empty)}</p>`}</section>`;
    const ld = [{ "@context": "https://schema.org", "@type": "CollectionPage", name: t.cat[c.slug].name, description: t.cat[c.slug].description, inLanguage: lang.html, url: abs(lang, path) }];
    write(url(lang, path), layout(lang, { title: t.cat[c.slug].name, description: t.cat[c.slug].description, path, body, jsonld: ld, ogImage: CATPH[c.slug].img, active: c.slug }));
  }

  // 固定頁面
  for (const slug of pageSlugs) {
    const s = source(lang, "pages", slug);
    if (!s) continue;
    const path = `/${slug}/`;
    const alt = Object.fromEntries(LANGS.filter((l) => source(l, "pages", slug)).map((l) => [l.code, path]));
    const extra = slug === "about" ? `<figure class="about-art">${pic("liya-music", "Liya", "", true)}${pic("liya-moon", "Liya")}</figure>` : "";
    write(url(lang, path), layout(lang, { title: s.meta.title, description: s.meta.description, path, alt, body: `<article class="post"><header class="post-head patch"><h1>${esc(s.meta.title)}</h1></header>${extra}<div class="prose">${marked.parse(s.body)}</div></article>` }));
  }

  // 搜尋頁與索引
  const idx = list.map((a) => ({ u: url(lang, `/${a.slug}/`), t: a.title, d: a.description || "", c: t.cat[a.category]?.name || "", k: a.keywords || "", x: strip(a.html).slice(0, 3000), i: a.cover || "", m: a.minutes }));
  writeFileSync(join(dist, url(lang, "/search-index.json")), JSON.stringify(idx));
  // 品種速查
  {
    const units = { "zh-hant": "年", "zh-hans": "年", en: " years", ja: "年", ko: "년" };
    const lv = (n) => [t.low, t.mid, t.high][n - 1];
    const radios = (name, label, opts) => `<fieldset class="ff"><legend>${esc(label)}</legend><label><input type="radio" name="${name}" value="" checked><span>${esc(t.any)}</span></label>${opts.map(([v, l]) => `<label><input type="radio" name="${name}" value="${v}"><span>${esc(l)}</span></label>`).join("")}</fieldset>`;
    const cardsHtml = breeds.map((b) => {
      const plus = { "zh-hant": (n) => `${n} 年以上`, "zh-hans": (n) => `${n} 年以上`, en: (n) => `${n}+ years`, ja: (n) => `${n}年以上`, ko: (n) => `${n}년 이상` };
      const varies = { "zh-hant": "因貓而異", "zh-hans": "因猫而异", en: "Varies", ja: "個体差あり", ko: "개체마다 달라요" }[lang.code];
      const m1 = b.life.match(/^(\d+)\s*[–-]\s*(\d+)\s*年$/), m2 = b.life.match(/^(\d+)\s*年以上$/);
      const life = m1 ? `${m1[1]}–${m1[2]}${units[lang.code]}` : m2 ? plus[lang.code](m2[1]) : varies;
      const weight = /kg/.test(b.weight) ? b.weight : varies;
      const art = b.article && list.find((a) => a.slug === b.article);
      return `<li class="breed patch" data-size="${b.size}" data-coat="${b.coat}" data-energy="${b.energy}" data-grooming="${b.grooming}" data-kids="${b.kids ? 1 : 0}">
<h3>${esc(b.name[lang.code])}</h3><p class="b-note">${esc(b.note[lang.code])}</p>
<dl><dt>${esc(t.fSize)}</dt><dd>${esc(t[b.size])}</dd><dt>${esc(t.fCoat)}</dt><dd>${esc(t[b.coat])}</dd><dt>${esc(t.fEnergy)}</dt><dd class="dots" data-n="${b.energy}">${esc(lv(b.energy))}</dd><dt>${esc(t.fGrooming)}</dt><dd class="dots" data-n="${b.grooming}">${esc(lv(b.grooming))}</dd><dt>${esc(t.origin)}</dt><dd>${esc(b.origin[lang.code])}</dd><dt>${esc(t.weight)}</dt><dd>${esc(weight)}</dd><dt>${esc(t.life)}</dt><dd>${esc(life)}</dd></dl>
${art ? `<a class="more" href="${url(lang, `/${art.slug}/`)}">${esc(t.readMore)} →</a>` : ""}</li>`;
    }).join("");
    const body = `<section class="patch finder-head"><img class="cat-icon" src="/img/icon-breeds.svg" alt=""><h1>${esc(t.finderTitle)}</h1><p>${esc(t.finderIntro)}</p>
<form class="finder" id="finder">${radios("size", t.fSize, [["small", t.small], ["medium", t.medium], ["large", t.large]])}${radios("coat", t.fCoat, [["short", t.short], ["long", t.long], ["hairless", t.hairless]])}${radios("energy", t.fEnergy, [["1", t.low], ["2", t.mid], ["3", t.high]])}${radios("grooming", t.fGrooming, [["1", t.low], ["2", t.mid], ["3", t.high]])}<fieldset class="ff"><legend>${esc(t.fKids)}</legend><label><input type="checkbox" name="kids" value="1"><span>${esc(t.yes)}</span></label></fieldset><button type="reset" class="reset">${esc(t.reset)}</button></form></section>
<p class="finder-count" aria-live="polite">${esc(t.shown).replace("{n}", `<b>${breeds.length}</b>`)}</p><ul class="breeds">${cardsHtml}</ul>`;
    const ld = [{ "@context": "https://schema.org", "@type": "ItemList", name: t.finderTitle, itemListElement: breeds.map((b, i) => ({ "@type": "ListItem", position: i + 1, name: b.name[lang.code] })) }];
    write(url(lang, "/breed-finder/"), layout(lang, { title: t.finderTitle, description: t.finderIntro, path: "/breed-finder/", body, jsonld: ld, ogImage: "/img/og-liya-sunset.jpg", active: "finder" }));
  }
  // 世界貓咪地圖
  {
    const { pins, regions, tabsHtml, wrapHtml, listHtml } = M;
    const body = `<section class="patch finder-head map-head"><img class="cat-icon" src="/img/icon-map.svg" alt=""><h1>${esc(t.mapTitle)}</h1><p>${esc(t.mapIntro)}</p>
${tabsHtml}</section>
${wrapHtml}<section class="patch map-list"><h2>${esc(t.mapList)}</h2><div class="map-cols">${listHtml}</div></section>`;
    const ld = [{ "@context": "https://schema.org", "@type": "ItemList", name: t.mapTitle, itemListElement: pins.map((p, i) => ({ "@type": "ListItem", position: i + 1, name: p.name[lang.code], url: abs(lang, `/${p.slug}/`) })) }];
    write(url(lang, "/map/"), layout(lang, { title: t.mapTitle, description: t.mapIntro, path: "/map/", body, jsonld: ld, active: "map" }));
  }
  // 貓咪年齡換算
  {
    const opts = (n, unit) => Array.from({ length: n }, (_, i) => `<option value="${i}">${i} ${esc(unit)}</option>`).join("");
    const body = `<section class="patch finder-head age-head"><img class="cat-icon" src="/img/icon-age.svg" alt=""><h1>${esc(t.ageTitle)}</h1><p>${esc(t.ageIntro)}</p>
<form class="age-form" id="age-form" data-t='${esc(JSON.stringify({ st: [t.st1, t.st2, t.st3, t.st4], tip: [t.tip1, t.tip2, t.tip3, t.tip4] }))}'>
<label class="age-slider"><span><b class="y-out">3</b> ${esc(t.ageYears)}</span><input type="range" name="y" min="0" max="25" value="3"></label>
<label class="age-mo"><select name="m">${opts(12, t.ageMonths)}</select></label></form></section>
<section class="age-result patch" aria-live="polite"><p class="age-lead">${esc(t.ageCatIs)}</p><p class="age-num"><b>28</b> <span>${esc(t.ageHuman)}</span></p>
<div class="age-track"><span class="seg s1">${esc(t.st1)}</span><span class="seg s2">${esc(t.st2)}</span><span class="seg s3">${esc(t.st3)}</span><span class="seg s4">${esc(t.st4)}</span><img class="age-cat" src="/img/favicon.svg" alt=""></div>
<p class="age-stage">${esc(t.ageStage)} <b></b></p><p class="age-tip"></p></section>
<p class="age-note">${esc(t.ageNote)}</p>`;
    write(url(lang, "/cat-age/"), layout(lang, { title: t.ageTitle, description: t.ageIntro, path: "/cat-age/", body, active: "age" }));
  }
  write(url(lang, "/search/"), layout(lang, { title: t.searchTitle, path: "/search/", body: `<section class="patch search-page"><h1>${esc(t.searchTitle)}</h1><form class="search big" action="${url(lang, "/search/")}" role="search"><label class="sr" for="q-main">${esc(t.search)}</label><input id="q-main" name="q" type="search" placeholder="${esc(t.searchPlaceholder)}"><button>${esc(t.search)}</button></form><div class="chips">${popular(lang).map((k) => chip(lang, k)).join("")}</div></section><p class="search-count" aria-live="polite"></p><ul class="cards search-results"></ul>` }));
}

// 404（GitHub Pages 只讀根目錄的 404.html，所以五種語言寫在一起）
{
  const msgs = LANGS.map((l) => `<p lang="${l.html}"><b>${esc(T(l).notFound)}</b> · <a href="${url(l, "/")}">${esc(T(l).goHome)}</a></p>`).join("");
  writeFileSync(join(dist, "404.html"), layout(LANGS[0], { title: "404", path: "/", canonical: false, body: `<section class="patch nf">${pic("liya-moon", "Liya", "", true)}<div><h1 class="glow-dark">404</h1>${msgs}</div></section>` }));
  { const f = join(dist, "404.html"); writeFileSync(f, readFileSync(f, "utf8").replace(/\/img\/icon-([a-z]+)\.svg/g, (m, k) => ICON[k] || m)); }
}

// sitemap（每頁附上各語言版本）與 robots
const entries = [];
const add = (path, codes) => {
  const ls = LANGS.filter((x) => codes.includes(x.code));
  for (const l of ls) entries.push(`  <url><loc>${abs(l, path)}</loc>${ls.map((x) => `<xhtml:link rel="alternate" hreflang="${x.hreflang}" href="${abs(x, path)}"/>`).join("")}</url>`);
};
const all = LANGS.map((l) => l.code);
add("/", all);
for (const c of catSlugs) add(`/category/${c}/`, all);
for (const slug of slugs) {
  const codes = all.filter((c) => articlesBy[c].some((a) => a.slug === slug && a.draft !== "true"));
  if (codes.length) add(`/${slug}/`, codes);
}
for (const p of pageSlugs) add(`/${p}/`, all);
add("/breed-finder/", all);
add("/map/", all);
add("/cat-age/", all);
writeFileSync(join(dist, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${entries.join("\n")}\n</urlset>\n`);
writeFileSync(join(dist, "robots.txt"), site.noindex ? "User-agent: *\nDisallow: /\n" : `User-agent: *\nAllow: /\nSitemap: ${site.url}/sitemap.xml\n`);

console.log(`完成：${LANGS.map((l) => `${l.code} ${articlesBy[l.code].length} 篇`).join("、")} → ${outDir}/`);
