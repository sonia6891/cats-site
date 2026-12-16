# 這群喵在幹嘛? 推薦網站

- 文章：content/articles/*.md（開頭 --- 設定區：title、description、category、date、draft）
- 固定頁面：content/pages/（about、privacy、disclosure）
- 網站設定：site.json（名稱、分類、網址 url、noindex）
- 建置：npm install --no-bin-links，然後 npm run build，輸出在 docs/（GitHub Pages 直接讀這個資料夾，改完文章要重新 build 再上傳）
- 預覽：node scripts/preview.mjs → preview/index.html

上線前要做：
1. 把黃色【】的地方補上自己的內容
2. 網址是 https://cats.pocketjoystudio.com（site.json 的 url），要公開給 Google 時把 noindex 和 showDrafts 改成 false，文章的 draft 改成 false
3. 部署：GitHub 專案 sonia6891/cats-site，Pages 設成 main 分支的 /docs 資料夾；Cloudflare 加一筆 CNAME：cats → sonia6891.github.io
4. 至少 10 篇文章後，到 Involve Asia 新增網站 property
