# 2026-12-30 第一批 10 篇查證後的修改。跑一次就好（每一句都要剛好找到一次，找不到會停）。
import json, sys
P = sys.argv[1] + '/catmap/articles.json'
raw = open(P, encoding='utf-8').read(); A = json.loads(raw)
def sub(k, a, b):
    assert A[k].count(a) == 1, (k, A[k].count(a), a[:60]); A[k] = A[k].replace(a, b)
def end(k, html): A[k] = A[k].rstrip() + '\n' + html.strip() + '\n'
def src(k, *l): end(k, '<h3>資料來源</h3>\n<ul>\n' + '\n'.join(f'<li><a target="_blank" rel="noopener" href="{u}">{n}</a></li>' for n, u in l) + '\n</ul>\n<p>班次、票價和規定會變，出發或辦理前請再看一次官方公告。這篇在 2026 年 12 月 30 日查過。</p>')

k = 'houtong-cat-village'
sub(k, '從台北車站搭台鐵區間車，大約一個小時到猴硐站，下車往車站後方走就是貓村。', '從台北車站搭往宜蘭、蘇澳方向的區間車，大約 45 分鐘到 1 小時到猴硐站，出站走貓橋跨過鐵道，就是貓村。不是每班車都停猴硐，上車前先用台鐵 App 看一下。')
sub(k, '<li>開車也可以，但假日停車位不好找。</li>\n</ul>', '<li>開車也可以，但假日停車位不好找。</li>\n</ul>\n<p>貓村<strong>不用門票，全天都能進去</strong>。咖啡廳和小店各有各的營業時間，想喝咖啡就別太晚到。</p>')
sub(k, '從車站通往貓村的那座橋，本身就是拍照點。', '從車站通往貓村的那座橋，裡面還有給貓走的跳台。2025 年 3 月整修完重新開放。')
sub(k, '<p>不想自己查車班、想一次跑好幾個點的話，也可以報名有包含貓村的一日遊行程。</p>', '<h3>Q1：猴硐貓村要門票嗎？</h3>\n<p>不用，全天都能進去。</p>\n<h3>Q2：可以帶罐頭去餵貓嗎？</h3>\n<p>請不要。這裡的貓有居民和志工固定餵，有些還在治療，亂吃會影響牠們。</p>\n<h3>Q3：大概要逛多久？</h3>\n<p>只看貓的話，1 到 3 小時很夠。想連煤礦博物園區一起走，就抓半天。</p>\n<h3>Q4：下雨天適合去嗎？</h3>\n<p>瑞芳一帶常下雨，下雨的時候貓大多會躲起來，看到的會比較少。貓橋裡面有遮蔽，可以先在那邊等雨停。</p>')
src(k, ('猴硐貓村交通整理（引用瑞芳區公所、新北市政府資料）', 'https://twtransitmeow.com.tw/guide/houtong-cat-village/'), ('猴硐車站周邊散步紀錄', 'https://look2uptravel.com/post-353511154/'))

k = 'japan-cat-spots'
sub(k, '<p>從石卷搭船約 50 分鐘</p>', '<p>從石卷搭船約 45 分鐘起</p>')
sub(k, '<p>船班很少，島上沒商店，貓多是老貓</p>', '<p>一天 2 班船，島上沒商店，貓多是老貓</p>')
sub(k, '<p>從石卷搭「網地島ライン」的船，大約 50 分鐘。</p>', '<p>從石卷搭「網地島ライン」的船，快的班次大約 45 分鐘，單程大人 1,250 日圓。想在島上待久一點，要搭早上 9 點那班去。冬天的班次表和島上的故事，寫在 <a href="#" data-art="tashirojima-cat-island">田代島：貓神社和貓島的由來</a>。</p>')
sub(k, '2018 年島上的貓全部做了絕育，現在只剩幾位居民和大約五、六十隻老貓，2024 年起不能進去的地方也變多了。', '2018 年島上的貓全部做了絕育，之後就慢慢變少。到 2026 年底，島上只剩 3 位居民和幾十隻老貓，不能進去的地方也變多了。')
sub(k, '大約 35 分鐘。船班一天很少，旺季可能坐不上，天氣不好也會停駛，要排早一點。', '大約 35 分鐘，單程大人 700 日圓，只收現金。一天只有 2 班、一班最多 34 人，不能預約，旺季可能坐不上，天氣不好也會停駛。')
sub(k, '或是小田急線「豪德寺」站走路大約 10 分鐘。寺裡可以買招財貓帶回家。', '或是小田急線「豪德寺」站走路大約 15 分鐘。參拜不用錢，早上 6 點到下午 5 點開放。')
sub(k, '排滿了一整面架子。照片', '排滿了一整面架子。照片')
sub(k, '<h3>去看貓的禮貌</h3>', '<p>想帶招財貓回家，要在<strong>下午 3 點前</strong>到寺務所（早上 8 點開始）。2026 年 7 月調過價，依大小是 500 到 10,000 日圓，熱門的尺寸有時候會缺貨。</p>\n<h3>去看貓的禮貌</h3>')
src(k, ('石卷市：田代島的介紹', 'https://www.city.ishinomaki.lg.jp/cont/10053500/0050/3639/3639.html'), ('青島的現況與船班（2026 年 12 月）', 'https://mediadogs.jp/2026/12/04/aoshima-cat-island-ehime-now/'), ('豪德寺參拜時間與授與品價格', 'https://thestandardjapan.com/ja/culture/gotokuji-temple-maneki-neko'))

k = 'tashirojima-cat-island'
sub(k, '航程大約 40 到 50 分鐘，看船班和停靠港而定。班次會隨季節改變，天候不好也會停航，出發前請看網地島ライン官網，以官方公告為準。</p>', '快的班次大約 45 分鐘，慢的要 1 小時多，單程大人 1,250 日圓。班次會隨季節改變，天候不好也會停航，出發前請看網地島ライン官網，以官方公告為準。</p>\n<table>\n<thead><tr><th>冬季班次</th><th>開船</th></tr></thead>\n<tbody><tr><td>石卷中央 → 仁斗田</td><td>9:00、12:20、15:00</td></tr>\n<tr><td>仁斗田 → 石卷中央</td><td>7:55、13:40、15:20</td></tr></tbody>\n</table>\n<p>這是 2026 年 11 月 14 日到 2027 年 1 月 31 日的班次，1 月 1 日全部停航、1 月 2 日部分停航。當天來回的話，搭 9:00 去、15:20 回來，在島上大約有 5 個半小時。搭 15:00 那班去，當天就回不來了。</p>')
src(k, ('石卷市：田代島的介紹', 'https://www.city.ishinomaki.lg.jp/cont/10053500/0050/3639/3639.html'), ('石卷飯店整理的船班和票價（2026 年 12 月確認）', 'https://www.sunplazahotel.jp/tashirojima.html'))

k = 'cat-days-around-the-world'
src(k, ('日本各種貓節的整理', 'https://www.comnico.jp/we-love-social/cat-day'), ('JR 東日本：2 月 22 日貓之日的由來', 'https://media.jreast.co.jp/articles/2918'))

k = 'cat-litter-types'
i = A[k].index('<p>越長代表越明顯。</p>'); j = A[k].index('<h3>豆腐砂是什麼')
card = lambda n, a, b, c, d: f'<div><div></div><h4>{n}</h4><p>結塊：{a}</p><p>粉塵：{b}</p><p>重量：{c}</p><p>{d}</p></div>'
A[k] = A[k][:i] + '<div>\n' + '\n'.join([card('豆腐砂', '中等', '低', '輕', '少量分次可以沖，先看包裝和管線'), card('礦砂', '最好', '高', '重', '只能丟垃圾，不能沖'), card('松木砂', '不結塊', '低', '輕', '要搭配雙層砂盆'), card('水晶砂', '不結塊', '低到中', '中等偏輕', '吸尿會變色，不能沖')]) + '\n</div>\n\n' + A[k][j:]
sub(k, '<strong>輕</strong>（同體積約只有礦砂的三分之一到一半）', '<strong>輕</strong>（同樣一包，拿起來明顯比礦砂輕）')
sub(k, '廠商是在實驗室管線測的，你家的管線只有你最清楚。', '廠商不會知道你家管線的狀況。')
sub(k, '建議以丟垃圾為主，真要沖就減到最小量、拉長間隔，或乾脆不要沖——修管線的錢可以買很多包砂。', '建議以丟垃圾為主，修管線的錢可以買很多包砂。')
sub(k, '不要罵貓——那是牠在告訴你新砂有問題。', '不要罵貓，那是牠在告訴你不喜歡新砂。')
sub(k, '<b>第 7 天起：全部新砂</b><span></span><br>', '<b>第 7 天起：全部新砂</b><br>')
sub(k, '<h3>結尾：先想你家最在意什麼</h3>\n<p>怕粉塵、住公寓、想輕一點——豆腐砂很適合你；要結塊最乾淨俐落、不介意重與粉塵——礦砂還是王者；想省錢又環保一點、願意勤清木屑——松木砂可以試；出差多、想拉長清理間隔——水晶砂有它的位置。</p>', '<h3>先想你家最在意什麼</h3>\n<ul>\n<li><strong>怕粉塵、住公寓、想輕一點</strong>：選豆腐砂。</li>\n<li><strong>要結塊乾淨俐落，不介意重和粉塵</strong>：選礦砂。</li>\n<li><strong>想省錢、願意常清木屑</strong>：試試松木砂。</li>\n<li><strong>喜歡吸味強、可以整盆換</strong>：看看水晶砂。</li>\n</ul>')

k = 'night-shift-feeder'
sub(k, '<h3>機器不是萬能</h3>', '<h3>大夜班的一天可以怎麼排</h3>\n<p>這是一個例子，時間照你的班表往前或往後挪就好。重點是<strong>每天差不多時間</strong>，貓比人更在意這件事。</p>\n<table>\n<thead><tr><th>時間</th><th>你</th><th>貓</th></tr></thead>\n<tbody><tr><td>出門前</td><td>陪玩 10 分鐘、換水、看一眼砂盆</td><td>玩累了吃第一餐</td></tr>\n<tr><td>半夜</td><td>上班</td><td>機器出第二餐</td></tr>\n<tr><td>下班回家</td><td>先看牠吃了多少，再鏟砂</td><td>吃第三餐</td></tr>\n<tr><td>白天</td><td>拉上窗簾睡覺</td><td>機器出一小份，免得牠來叫你起床</td></tr></tbody>\n</table>\n<p>一天的總量不變，只是分成幾次。總量要抓多少，看飼料包裝，貓比較胖或有在吃藥的話問獸醫。</p>\n<h3>機器不是萬能</h3>')
sub(k, '<p>第一次用的時候，', '<p>貓如果<strong>超過一天完全不吃</strong>，不要等，直接打電話問動物醫院。</p>\n<p>第一次用的時候，')

k = 'renting-with-cats'
sub(k, '<h3>簽約前</h3>\n<ol>', '<h3>簽約前</h3>\n<ol>\n<li><b>先問大樓規約</b><br>社區規約如果寫了禁止養寵物，房東點頭也沒用。簽約前請房東或管委會讓你看一下。</li>')
sub(k, '<h3>防抓</h3>', '<h3>押金和「寵物押金」</h3>\n<p>住宅租約的押金<strong>最多兩個月租金</strong>，這是《租賃住宅市場發展及管理條例》寫的。房東另外收的「寵物押金」如果退租會還你，性質就是押金，要一起算進這兩個月裡。如果收的是清潔費，先問清楚多少錢、會不會退，寫進租約。</p>\n<p>不知道條款怎麼寫的話，新北市動保處在 2026 年 9 月公布了「住宅租賃寵物飼養參考約款」，可以拿來跟房東討論。</p>\n<h3>防抓</h3>')
src(k, ('租屋養寵物怎麼談：規約、租約與新北參考約款', 'https://petsyoyo.tw/renting-with-pets/'), ('寵物租屋簽約前必知 5 件事', 'https://funnews.tw/n/serv/art/7c91bf6800ab4aad923c465493d00108'))

k = 'new-cat-checklist'
i = A[k].index('<h3>我們家實際花了多少</h3>'); j = A[k].index('<h3>最後</h3>'); A[k] = A[k][:i] + A[k][j:]
sub(k, '出生 4 個月內要辦，2026 年起沒登記會被罰。', '出生 4 個月內要辦。2026 年起沒辦會罰 3,000 到 15,000 元。')
sub(k, '不用一開始就買，之後我們會另外寫一篇值不值得買。', '不用一開始就買，想買之前可以先看 <a href="#" data-art="auto-litter-box">自動貓砂盆值不值得買</a>。')
src(k, ('家貓登記與罰則（2026 年起開罰）', 'https://www.gvm.com.tw/article/127350'))

k = 'ragdoll-cat'
sub(k, '這篇是我們 <a href="#" data-art="cat-breeds-guide">熱門貓咪品種總整理</a> 的布偶貓篇。', '我們地圖上的莉亞就是布偶貓。這篇是 <a href="#" data-art="cat-breeds-guide">熱門貓咪品種總整理</a> 的布偶貓篇。')
sub(k, '中位數大約 12.9 歲，跟一般家貓差不多。', '中位數大約 12.9 歲，比英國先前算出全部貓的 14 歲短一些。')
sub(k, '<li><strong>泌尿道結石</strong>', '<li><strong>牙齒、腸胃和體重</strong>：同一份英國研究提到，布偶常見的狀況還有牙齒疾病、腸胃問題和過胖。</li>\n<li><strong>泌尿道結石</strong>')
src(k, ('英國皇家獸醫學院 VetCompass：布偶貓健康研究（2025）', 'https://www.rvc.ac.uk/vetcompass/news/the-cat-s-out-of-the-bag-new-rvc-research-reveals-most-common-health-disorders-in-popular-ragdoll-cats'))

k = 'british-shorthair'
sub(k, '這篇是我們 <a href="#" data-art="cat-breeds-guide">熱門貓咪品種總整理</a> 的英短篇。', '我們地圖上那隻一臉不想動的阿麗莎就是英短。這篇是 <a href="#" data-art="cat-breeds-guide">熱門貓咪品種總整理</a> 的英短篇。')

# 其他篇：舊站的兩個小工具已經拿掉，連結換掉
import re
for k in A:
    A[k] = re.sub(r'<a target="_blank" rel="noopener" href="https://cats\.pocketjoystudio\.com/breed-finder/"[^>]*>品種速查</a>', '地圖上的「貓咪圖鑑」', A[k])
    A[k] = re.sub(r'想知道你家貓換算成人是幾歲，可以用<a [^>]*cat-age/[^>]*>貓咪年齡換算器</a>算算看。', '', A[k])
    assert 'cats.pocketjoystudio' not in A[k], k
open(P, 'w', encoding='utf-8').write(json.dumps(A, ensure_ascii=False, separators=(',', ':') if '":"' in raw[:200] else (', ', ': ')))
print('ok', sum(len(v) for v in A.values()))
