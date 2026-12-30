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

## 貓咪地圖的文章和遊戲（2026-12-30）

- 中文文章改 `content/zh/<文章>.html`（第一行「標題|說明|分類|分鐘」；`L>` 莉亞說話，`A>` 阿麗莎說話；`data-w` 是文章裡的小互動）。不要直接改網站的 `articles.json`。
- 英、日、韓文章在 `content/world/<語言>/`。簡體版從繁體自動轉。
- 每日謎題、合唱團、能不能吃、名字：`content/play/where.py`＋`where_data.txt`（景點）＋`countries.json`、`choir.py`、`eat.py`＋`eat_data.txt`、`names.py`。每日謎題第 1 題是 2026-12-30，題目順序由 `where.py` 的 `order()` 固定，**上線後不要改已經出過的順序**，新景點加在 `where_data.txt` 最後、順序另外接在後面。分享圖用 `tools/og-new.py`。
- `eat_data.txt` 是健康資訊，改之前先查獸醫來源（來源在 `eat.py` 的 `SRC`）。
- 其他遊戲文字在 `content/play/`：`passport.py` 貓咪護照、`games.py` 摸貓挑戰和貓齡換算、`widgets.py` 文章裡的小互動。
- 重做網頁：`python3 tools/build-catmap.py ../pocketjoystudio-site && python3 tools/build-play.py ../pocketjoystudio-site`（順序不能反；要 `pip install opencc-python-reimplemented pillow`）。改了程式或樣式，把 `tools/shell.py` 的 `V` 往上加。
- 同畫風的其他貓：`tools/paint/`。`cats.py` 用莉亞、阿麗莎的原畫換毛色、花紋、眼睛，`scenes.py` 拼場景和道具（圖檔開頭是 `la_`），`liya.py` 是補好臉頰的莉亞。不要改莉亞和阿麗莎的長相。`restyle.py` 把故事貓（`tl_`）和品種貓（`br_`）換成同一套眼睛、腮紅和紙的顆粒。日文名字一律寫「リア」「アリサ」。
- 分享圖：`tools/og-articles.py`、`tools/og-play.py`，標題改了才要重做。
- `content/play/work.py`：「你上班是哪一種貓？」（`work-cat/`），跟護照同一支 `games/passport.js`。圖是 `img/w_*.webp`，結果頁接到班表 App。只重做它的分享圖：`python3 tools/og-play.py work`。
- 文章裡放 App：`tools/build-catmap.py` 的 `APPS`，一篇最多一個，要真的用得到。

## 開一篇新文章

1. 底稿在 `content/articles/<代號>.md`，還沒開放的在網站上是 `noindex`。先查證：每個數字、日期、價格、交通、健康說法都要找到原始來源（官網、政府、獸醫學會或醫院）。找不到來源的句子就刪掉。
2. 寫成 `content/zh/<代號>.html`：第一行 `<!-- 標題|說明|分類|分鐘 -->`，`L>` 莉亞說話，`A>` 阿麗莎說話。短句、像在跟朋友講話，看 `night-shift-feeder.html` 的寫法。
3. 有海外的人會搜的題目，加 `content/world/en/<代號>.html`（第一行 `<!-- 標題|說明|圖檔名 -->`），再看要不要 ja、ko。
4. `tools/build-catmap.py`：`OPEN.update` 加一行 `'<代號>': '日期'`；`ART.update` 指定圖（沒有自己的圖才加）。大改舊文章也把日期寫進去。
5. 重做網頁（見上面），再跑 `tools/og-articles.py`、`tools/og-play.py <代號>` 做分享圖，最後再重做一次網頁。
6. 檢查：網站裡沒有斷掉的連結、360 寬的手機畫面不會超出、沒有程式錯誤，才推上去。
