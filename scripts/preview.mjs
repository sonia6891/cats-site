// 把網站合成一個可以點來點去的預覽頁（只給自己看，不是正式網站）
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from "node:fs";
const D = process.env.OUT || "docs";

const css = readFileSync(`${D}/style.css`, "utf8");
const img = (name) => "data:image/svg+xml;base64," + readFileSync(`${D}/img/${name}`).toString("base64");
const pages = { home: `${D}/index.html` };
for (const d of readdirSync(D, { withFileTypes: true })) {
  if (d.isDirectory() && !["img", "category"].includes(d.name)) pages[d.name] = `${D}/${d.name}/index.html`;
}
const fix = (h) =>
  h
    .replace(/src="\/img\/([^"]+)"/g, (_, n) => `src="${img(n)}"`)
    .replace(/href="\/category\/[^"]*"/g, 'href="#home"')
    .replace(/href="\/"/g, 'href="#home"')
    .replace(/href="\/([^"/]+)\/"/g, 'href="#$1"');
const body = (p) => fix(readFileSync(p, "utf8").match(/<body>([\s\S]*)<\/body>/)[1]);

const sections = Object.entries(pages)
  .map(([id, p]) => `<section class="pg" id="pg-${id}">${body(p)}</section>`)
  .join("\n");

const html = `<!DOCTYPE html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>貓咪網站雛形預覽</title>
<meta name="claude:search" content="貓咪生活與貓咪景點推薦網站的雛形預覽，可以點首頁、三篇文章草稿和關於、隱私、合作揭露頁。暖色插圖、圖片卡片的部落格排版，虛線框是要放作者自己照片的位置，黃色標示是要作者補的文字。">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700;900&display=swap">
<style>${css}
.pg{display:none}.pg.on{display:block}
.bar-preview{background:#3a2a20;color:#fff8ef;text-align:center;font-size:.85rem;padding:.4rem}
</style></head><body>
<div class="bar-preview">預覽版，還沒公開。虛線框放你的照片，黃色是要你補的文字。</div>
${sections}
<script>{
const show=()=>{const id=(location.hash||"#home").slice(1);const el=document.getElementById("pg-"+id)||document.getElementById("pg-home");document.querySelectorAll(".pg").forEach(s=>s.classList.toggle("on",s===el));window.scrollTo(0,0)};
addEventListener("hashchange",show);show();
}</script>
</body></html>`;
mkdirSync("preview", { recursive: true });
writeFileSync("preview/index.html", html);
console.log("preview/index.html", Math.round(html.length / 1024), "KB");
