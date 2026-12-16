// 把 content/ 裡的 Markdown 文章做成靜態網站，輸出到 docs/（GitHub Pages 讀這個資料夾）
// 用法：npm run build
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, cpSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { marked } from "marked";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const site = JSON.parse(readFileSync(join(root, "site.json"), "utf8"));
const outDir = process.env.OUT || "docs";
const dist = join(root, outDir);

rmSync(dist, { recursive: true, force: true });
mkdirSync(dist, { recursive: true });
if (existsSync(join(root, "static"))) cpSync(join(root, "static"), dist, { recursive: true });

// 讀 --- 開頭的設定區（title、description、category、date、draft）
function parse(file) {
  const raw = readFileSync(file, "utf8");
  const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) throw new Error(`${file} 缺少開頭的 --- 設定區`);
  const meta = {};
  for (const line of m[1].split("\n")) {
    const i = line.indexOf(":");
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim().replace(/^"|"$/g, "");
  }
  return { meta, body: m[2] };
}

const esc = (s = "") => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

function layout({ title, description, path, body }) {
  const fullTitle = title ? `${title}｜${site.name}` : site.name;
  const nav = site.categories
    .map((c) => `<a href="/category/${c.slug}/">${esc(c.name)}</a>`)
    .join("");
  return `<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(fullTitle)}</title>
<meta name="description" content="${esc(description || site.description)}">
<link rel="canonical" href="${site.url}${path}">
<meta property="og:title" content="${esc(fullTitle)}">
<meta property="og:description" content="${esc(description || site.description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="${site.url}${path}">
${site.noindex ? '<meta name="robots" content="noindex">' : ""}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700;900&display=swap">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header class="top">
  <a class="logo" href="/">${esc(site.name)}</a>
  <nav>${nav}<a href="/about/">關於我們</a></nav>
</header>
<main>
${body}
</main>
<footer>
  <p>${esc(site.disclosureShort)} <a href="/disclosure/">了解更多</a></p>
  <p><a href="/privacy/">隱私權政策</a> · <a href="/disclosure/">合作揭露</a> · <a href="/about/">關於我們</a></p>
  <p>© ${new Date().getFullYear()} ${esc(site.name)}</p>
</footer>
</body>
</html>`;
}

function write(path, html) {
  const dir = join(dist, path);
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), html);
}

// 文章
const artDir = join(root, "content", "articles");
const articles = readdirSync(artDir)
  .filter((f) => f.endsWith(".md"))
  .map((f) => {
    const { meta, body } = parse(join(artDir, f));
    return { ...meta, slug: f.replace(/\.md$/, ""), html: marked.parse(body) };
  })
  .filter((a) => a.draft !== "true" || site.showDrafts)
  .sort((a, b) => (b.date || "").localeCompare(a.date || ""));

const catName = (slug) => (site.categories.find((c) => c.slug === slug) || {}).name || "";

for (const a of articles) {
  const path = `/${a.slug}/`;
  const cover = a.cover ? `<img class="cover" src="${a.cover}" alt="${esc(a.title)}">` : "";
  const body = `${cover}<article>
<p class="crumb"><a href="/category/${a.category}/">${esc(catName(a.category))}</a></p>
<h1>${esc(a.title)}</h1>
<p class="date">${esc(a.date || "")}${a.draft === "true" ? ' <span class="draft">草稿</span>' : ""}</p>
<p class="notice">${esc(site.disclosureShort)}</p>
${a.html}
</article>`;
  write(path, layout({ title: a.title, description: a.description, path, body }));
}

const card = (a) => `<li><a href="/${a.slug}/">${a.cover ? `<img src="${a.cover}" alt="" loading="lazy">` : ""}<div><small>${esc(catName(a.category))}</small><strong>${esc(a.title)}</strong></div></a></li>`;

// 首頁
const home = `<section class="hero"><img src="/img/hero-world.webp" alt="三隻戴絲巾的貓坐在行李箱上，背景是霧藍與鼠尾草綠的世界地圖"><div><h1>${esc(site.name)}</h1><p>${esc(site.tagline)}</p></div></section>
<nav class="tiles">${site.categories.map((c) => `<a href="/category/${c.slug}/"><img src="/img/icon-${c.slug}.svg" alt=""><span>${esc(c.name)}</span></a>`).join("")}</nav>
<section class="wide feature-pick"><h2>🌍 全球貓景點精選</h2><ul class="cards">${articles.filter((a)=>["world-cat-destinations","istanbul-cats","japan-cat-spots","houtong-cat-village"].includes(a.slug)).map(card).join("")}</ul></section>
<section class="wide feature-pick"><h2>🧺 世界好物精選</h2><ul class="cards">${articles.filter((a)=>["global-cat-goods","cat-litter-types"].includes(a.slug)).map(card).join("")}</ul></section>
<section class="wide"><h2>最新文章</h2><ul class="cards">${articles.map(card).join("")}</ul></section>`;
write("/", layout({ path: "/", body: home }));

// 分類頁
for (const c of site.categories) {
  const list = articles.filter((a) => a.category === c.slug);
  const body = `<section class="cat-head"><img src="/img/icon-${c.slug}.svg" alt=""><div><h1>${esc(c.name)}</h1><p>${esc(c.description)}</p></div></section><section class="wide">${
    list.length ? `<ul class="cards">${list.map(card).join("")}</ul>` : '<p class="empty">文章準備中</p>'
  }</section>`;
  write(`/category/${c.slug}/`, layout({ title: c.name, description: c.description, path: `/category/${c.slug}/`, body }));
}

// 固定頁面（關於、隱私、揭露）
const pageDir = join(root, "content", "pages");
for (const f of readdirSync(pageDir).filter((f) => f.endsWith(".md"))) {
  const { meta, body } = parse(join(pageDir, f));
  const path = `/${f.replace(/\.md$/, "")}/`;
  write(path, layout({ title: meta.title, description: meta.description, path, body: `<article><h1>${esc(meta.title)}</h1>${marked.parse(body)}</article>` }));
}

// sitemap 與 robots
const urls = ["/", ...site.categories.map((c) => `/category/${c.slug}/`), ...articles.filter((a) => a.draft !== "true").map((a) => `/${a.slug}/`)];
writeFileSync(
  join(dist, "sitemap.xml"),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `  <url><loc>${site.url}${u}</loc></url>`).join("\n")}\n</urlset>\n`
);
writeFileSync(join(dist, "robots.txt"), site.noindex ? "User-agent: *\nDisallow: /\n" : `User-agent: *\nAllow: /\nSitemap: ${site.url}/sitemap.xml\n`);

console.log(`完成：${articles.length} 篇文章 → ${outDir}/`);
