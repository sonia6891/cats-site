> **2026-12-30 舊站已下架。** 新的貓咪網站是 https://pocketjoystudio.com/catmap/（在 pocketjoystudio-site）。
> `docs/` 現在只有一頁，把舊網址帶到新地圖。**不要再執行 `npm run build` 後上傳，那會把舊站放回去。**
> 文章和各語言翻譯都還在 `content/`；下架前的完整版本在分支 `backup/full-site-20261230`。

# 這群喵在幹嘛? 推薦網站

- 文章：content/articles/*.md（開頭 --- 設定區：title、description、category、date、draft）
- 固定頁面：content/pages/（about、privacy、disclosure）
- 網站設定：site.json（名稱、分類、網址 url、noindex）
- 現在的用途：文章底稿和翻譯，加上 `tools/build-catmap.py`（把文章做成 pocketjoystudio.com/catmap/ 底下一篇一頁）。舊站的建置（`npm run build`）不要再用。 寄過的明信片網頁版放在 `content/letters/<期>.html`。
- 預覽：node scripts/preview.mjs → preview/index.html

上線前要做：
1. 把黃色【】的地方補上自己的內容
2. 網址是 https://cats.pocketjoystudio.com（site.json 的 url），要公開給 Google 時把 noindex 和 showDrafts 改成 false，文章的 draft 改成 false
3. 部署：GitHub 專案 sonia6891/cats-site，Pages 設成 main 分支的 /docs 資料夾；Cloudflare 加一筆 CNAME：cats → sonia6891.github.io
4. 至少 10 篇文章後，到 Involve Asia 新增網站 property
