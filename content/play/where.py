# 每日謎題「莉亞和阿麗莎今天在哪裡？」文字。景點在 where_data.txt，國家在 countries.json（build 時一起放進頁面）
import json, os
H = os.path.dirname(os.path.abspath(__file__))
IDX = {'zh': 0, 'en': 1, 'ja': 2, 'ko': 3}
PLACES = [l.rstrip('\n').split('|') for l in open(H + '/where_data.txt', encoding='utf-8') if l.strip() and l[0] != '#']
CTRY = json.load(open(H + '/countries.json', encoding='utf-8'))
FIRST = ['pisa', 'nyhavn', 'sphinx', 'jiufen', 'goldengate', 'petra', 'windmill', 'panda', 'santorini', 'uluru', 'sagrada', 'moai', 'watarun', 'towerbridge', 'baobab', 'chichen', 'santa', 'cappadocia', 'rio', 'forbidden']
def order():
    """每天一題的順序：前面二十題先排有名的，後面打散，同一國至少隔六天"""
    import random
    r = random.Random(222); c = {p[0]: p[1][:3] for p in PLACES}; out = FIRST[:]; rest = [p[0] for p in PLACES if p[0] not in FIRST]; r.shuffle(rest)
    while rest:
        k = next((x for x in rest if c[x] not in [c[y] for y in out[-6:]]), rest[0]); rest.remove(k); out.append(k)
    return out
T = {
'zh': dict(title='莉亞和阿麗莎今天在哪裡？每天一題的看圖猜國家', desc='一張明信片，六次機會。每猜一次就翻開一格，還會告訴你差多遠、該往哪走。每天半夜換題，全世界都猜同一題。',
  h1='她們今天在哪裡？', lead='莉亞寄了明信片回來，結果忘了寫自己在哪一國。猜一次翻一格，你有六次機會。', no='第 {n} 題', prac='練習題', left='還有 {n} 次',
  ph='打國名，或從下面挑', cont={'as': '亞洲', 'eu': '歐洲', 'af': '非洲', 'na': '北美洲', 'sa': '南美洲', 'oc': '大洋洲'}, pick='先選一個國家', go='猜{x}', none='找不到這個國家欸，換個寫法試試？',
  km='{n} 公里', dirs=['北', '東北', '東', '東南', '南', '西南', '西', '西北'],
  l0='猜猜看我在哪裡！', a0='她連郵票都貼反了。', l=['猜錯了！從那裡再往{dir}邊走 {km} 公里！', '還沒到啦！再往{dir}邊走 {km} 公里！', '快到了快到了！往{dir}邊，剩 {km} 公里！'], a=['不是。', '嗯。你再仔細看看。', '用走的會很累。', '……你在亂猜對吧。', '最後一次。慢慢來。'],
  h2='偷偷跟你說，我們在{c}。', h4='第一個字是「{x}」。我只說一次。', near='很近了！就在旁邊！',
  win=['一次就中？你有偷看吧。', '兩次。可以。', '三次。算你有出過門。', '四次。及格。', '五次。好險。', '最後一次才猜中。差點就要替你緊張了。'], lwin='你找到我們了！', lose='我們在{x}啦！明天再來找我們！', alose='沒關係。她自己都迷路了。',
  ans='答案是', map='去地圖上看看{x}', share='把成績傳給朋友', copied='複製好了', next='下一題', cd='{h} 小時 {m} 分後換新的一題', again='不等了，再玩一題', played='玩過', wins='答對', streak='連續', best='最長', days='天', times='題', dist='幾次猜中',
  shtx='莉亞和阿麗莎今天在哪裡？ #{n} {s}/6', how='怎麼玩', hows=['看圖猜國家。一開始只翻開一格，每猜錯一次再翻一格。', '猜錯會告訴你還差幾公里、往哪個方向。顏色越綠越近。', '第二次沒中，莉亞會說在哪一洲。第四次沒中，阿麗莎會透露第一個字。', '每天半夜十二點換題，全世界同一天都是同一題。'],
  faq=[('需要下載或註冊嗎？', '不用。打開網頁就能玩，成績只存在你自己的手機裡。'), ('圖片是哪裡來的？', '每一張都是我們自己的插畫，總共 {n} 個景點，從金字塔到澎湖的雙心石滬都有。'), ('猜到邊境上的景點怎麼辦？', '像尼加拉瀑布、聖母峰這種站在兩國中間的，兩國都算對。')], mapcredit='小地圖：Natural Earth（公有領域）'),
'en': dict(title='Where Are Liya & Alisa Today? A Daily Picture Guessing Game', desc='One postcard, six guesses. Every guess flips a tile and tells you how far away you are and which way to go. New puzzle at midnight, the same one for everybody.',
  h1='Where are they today?', lead='Liya sent a postcard and forgot to say which country. Every guess flips a tile. You have six.', no='Puzzle #{n}', prac='Practice', left='{n} left',
  ph='Type a country, or pick below', cont={'as': 'Asia', 'eu': 'Europe', 'af': 'Africa', 'na': 'North America', 'sa': 'South America', 'oc': 'Oceania'}, pick='Pick a country first', go='Guess {x}', none='No match. Try another spelling',
  km='{n} km', dirs=['north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest'],
  l0='Guess where I am!', a0='She put the stamp on upside down.', l=['So close! Okay, not really. Go {km} km {dir}!', 'Not yet! {km} km {dir} from there!', 'Nearly! {km} km {dir}!'], a=['No.', 'Hm. Look again.', 'That is a long walk.', '…You are guessing at random, aren’t you.', 'Last one. Take your time.'],
  h2='Psst. We’re in {c}.', h4='It starts with “{x}”. I will not repeat that.', near='So close! It’s right next door!',
  win=['First try? You peeked.', 'Two. Acceptable.', 'Three. You have been outside before.', 'Four. A pass.', 'Five. That was close.', 'On the last one. Nerves of steel.'], lwin='You found us!', lose='We’re in {x}! Come and find us again tomorrow!', alose='It’s fine. She was lost too.',
  ans='The answer is', map='See {x} on the map', share='Share your result', copied='Copied', next='Next puzzle', cd='New puzzle in {h} h {m} min', again='Can’t wait. Another one', played='Played', wins='Won', streak='Streak', best='Best', days='', times='', dist='Guesses it took',
  shtx='Where are Liya & Alisa today? #{n} {s}/6', how='How to play', hows=['Guess the country from the picture. One tile is open at the start, and each miss flips another.', 'A miss tells you how many kilometres off you are and which way to go. Greener means closer.', 'Miss twice and Liya whispers the continent. Miss four times and Alisa gives you the first letter.', 'A new puzzle appears at midnight. It’s the same one for the whole world.'],
  faq=[('Do I need to download or sign up?', 'No. Open the page and play. Your score stays on your own device.'), ('Where do the pictures come from?', 'We drew every one. There are {n} places so far, from the Pyramids to a heart-shaped fish trap in Taiwan.'), ('What about places on a border?', 'For places like Niagara Falls or Mount Everest, either country counts.')], mapcredit='Mini map: Natural Earth (public domain)'),
'ja': dict(title='リアとアリサは今日どこにいる？毎日1問の国あてクイズ', desc='絵はがき1枚、チャンスは6回。答えるたびに1マスめくれて、あと何kmか、どっちの方角かがわかります。毎晩0時に新しい問題、世界じゅうで同じ1問。',
  h1='ふたりは今日、どこにいる？', lead='リアから絵はがきが届きました。国の名前を書き忘れています。1回答えるごとに1マスめくれます。チャンスは6回。', no='第{n}問', prac='れんしゅう', left='あと{n}回',
  ph='国名を入力、または下から選ぶ', cont={'as': 'アジア', 'eu': 'ヨーロッパ', 'af': 'アフリカ', 'na': '北アメリカ', 'sa': '南アメリカ', 'oc': 'オセアニア'}, pick='まず国を選んでね', go='{x}だと思う', none='見つかりません。別の書き方でどうぞ',
  km='{n}km', dirs=['北', '北東', '東', '南東', '南', '南西', '西', '北西'],
  l0='わたしがどこにいるか当ててみて！', a0='切手、逆さまに貼ってた。', l=['おしい！そこから{dir}へ{km}km！', 'まだまだ！{dir}へ{km}km！', 'もうちょっと！{dir}へ{km}km！'], a=['ちがう。', 'ふむ。よく見て。', '歩くと疲れる距離。', '……適当に言ってるでしょ。', '最後の1回。ゆっくりでいい。'],
  h2='こっそり教えるね。{c}にいるよ。', h4='最初の文字は「{x}」。一度しか言わない。', near='すごく近い！すぐとなり！',
  win=['1回で？のぞいたでしょ。', '2回。まあいい。', '3回。旅したことがある人だ。', '4回。合格。', '5回。あぶなかった。', '最後の1回で。心臓が強い。'], lwin='見つかっちゃった！', lose='{x}にいたよ！また明日さがしに来てね！', alose='大丈夫。この子も迷ってたから。',
  ans='こたえは', map='地図で{x}を見る', share='結果を友だちに送る', copied='コピーしました', next='つぎの問題', cd='あと{h}時間{m}分で新しい問題', again='待てない。もう1問', played='プレイ', wins='正解', streak='連続', best='最長', days='日', times='問', dist='何回で当てたか',
  shtx='リアとアリサは今日どこにいる？ #{n} {s}/6', how='あそびかた', hows=['絵を見て国を当てます。最初は1マスだけ。はずれるたびに1マスずつめくれます。', 'はずれると、あと何kmか、どっちの方角かがわかります。緑に近いほど近い場所。', '2回はずれるとリアが大陸を、4回はずれるとアリサが最初の文字を教えてくれます。', '毎晩0時に新しい問題になります。世界じゅうで同じ1問です。'],
  faq=[('ダウンロードや登録は必要？', 'いりません。ページを開けばすぐ遊べます。記録はあなたの端末にだけ残ります。'), ('絵はどこのもの？', 'ぜんぶ自分たちのイラストです。ピラミッドから台湾のハート形の石の罠まで、いま{n}か所あります。'), ('国境にある場所は？', 'ナイアガラの滝やエベレストのように二つの国にまたがる場所は、どちらでも正解です。')], mapcredit='小さな地図：Natural Earth（パブリックドメイン）'),
'ko': dict(title='리야와 알리사는 오늘 어디에 있을까? 매일 한 문제 나라 맞히기', desc='엽서 한 장, 기회는 여섯 번. 답할 때마다 한 칸이 뒤집히고, 얼마나 먼지 어느 쪽인지 알려 줘요. 매일 밤 12시에 새 문제, 전 세계가 같은 문제예요.',
  h1='둘은 오늘 어디에 있을까?', lead='리야가 엽서를 보냈는데 나라 이름을 깜빡했어요. 한 번 답할 때마다 한 칸이 뒤집혀요. 기회는 여섯 번.', no='{n}번째 문제', prac='연습 문제', left='{n}번 남음',
  ph='나라 이름을 쓰거나 아래에서 고르기', cont={'as': '아시아', 'eu': '유럽', 'af': '아프리카', 'na': '북아메리카', 'sa': '남아메리카', 'oc': '오세아니아'}, pick='먼저 나라를 골라요', go='{x} 같아요', none='찾을 수 없어요. 다르게 써 보세요',
  km='{n}km', dirs=['북쪽', '북동쪽', '동쪽', '남동쪽', '남쪽', '남서쪽', '서쪽', '북서쪽'],
  l0='내가 어디 있는지 맞혀 봐!', a0='우표도 거꾸로 붙였어.', l=['아깝다! 거기서 {dir}으로 {km}km!', '아직이야! {dir}으로 {km}km!', '거의 다 왔어! {dir}으로 {km}km!'], a=['아니야.', '음. 다시 잘 봐.', '걸어가면 힘든 거리야.', '……막 찍는 거지?', '마지막이야. 천천히 해.'],
  h2='몰래 알려 줄게. 우리 {c}에 있어.', h4='첫 글자는 ‘{x}’. 한 번만 말해.', near='진짜 가까워! 바로 옆이야!',
  win=['한 번에? 훔쳐봤지.', '두 번. 괜찮네.', '세 번. 여행 좀 해 봤구나.', '네 번. 합격.', '다섯 번. 아슬아슬했어.', '마지막에 맞혔네. 심장이 튼튼해.'], lwin='우리를 찾았어!', lose='우리 {x}에 있었어! 내일 또 찾으러 와!', alose='괜찮아. 얘도 길 잃었었어.',
  ans='정답은', map='지도에서 {x} 보기', share='결과 보내기', copied='복사했어요', next='다음 문제', cd='{h}시간 {m}분 뒤에 새 문제', again='못 기다려. 한 문제 더', played='푼 문제', wins='맞힘', streak='연속', best='최고', days='일', times='개', dist='몇 번 만에 맞혔나',
  shtx='리야와 알리사는 오늘 어디에 있을까? #{n} {s}/6', how='노는 법', hows=['그림을 보고 나라를 맞혀요. 처음엔 한 칸만 열려 있고, 틀릴 때마다 한 칸씩 뒤집혀요.', '틀리면 몇 km 떨어졌는지, 어느 쪽인지 알려 줘요. 초록에 가까울수록 가까운 곳이에요.', '두 번 틀리면 리야가 대륙을, 네 번 틀리면 알리사가 첫 글자를 알려 줘요.', '매일 밤 12시에 새 문제가 나와요. 전 세계가 같은 문제예요.'],
  faq=[('다운로드나 가입이 필요한가요?', '아니요. 페이지를 열면 바로 할 수 있어요. 기록은 내 기기에만 남아요.'), ('그림은 어디서 왔나요?', '모두 저희가 그린 그림이에요. 피라미드부터 대만의 하트 모양 돌그물까지 지금 {n}곳이 있어요.'), ('국경에 있는 곳은요?', '나이아가라 폭포나 에베레스트처럼 두 나라에 걸친 곳은 어느 쪽이든 정답이에요.')], mapcredit='작은 지도: Natural Earth(퍼블릭 도메인)'),
}
