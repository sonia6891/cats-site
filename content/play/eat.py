# 貓可以吃這個嗎？資料在 eat_data.txt。0 馬上問獸醫 1 不要 2 一點點 3 可以
import os
H = os.path.dirname(os.path.abspath(__file__))
ROWS = [l.rstrip('\n').split('|') for l in open(H + '/eat_data.txt', encoding='utf-8') if l.strip() and l[0] != '#']
IDX = {'zh': 0, 'en': 1, 'ja': 2, 'ko': 3}
SRC = [('ASPCA', 'https://www.aspca.org/pet-care/aspca-poison-control/people-foods-avoid-feeding-your-pets'), ('ASPCA plant list', 'https://www.aspca.org/pet-care/animal-poison-control/cats-plant-list'), ('Cornell Feline Health Center', 'https://www.vet.cornell.edu/sites/default/files/CatConLA-FactSheet1.pdf'),
       ('PetMD', 'https://www.petmd.com/cat/nutrition/what-human-foods-can-cats-eat'), ('Merck Veterinary Manual', 'https://www.merckvetmanual.com/toxicology/toxicoses-from-household-hazards/toxicoses-from-essential-oils-in-animals'), ('dvm360', 'https://www.dvm360.com/view/cvc-highlight-your-toolbox-troublesome-toxicoses-cats')]
T = {
'zh': dict(send='傳給也養貓的朋友', top='最危險的，先記起來', title='貓可以吃這個嗎？{n} 種食物、植物和家用品，打字就查得到', desc='香蕉、起司、小魚乾、百合花、普拿疼……打個名字就能查到貓能不能吃、能吃多少、吃下去了怎麼辦。資料都有跟獸醫機構的資訊核對過。',
  h1='貓可以吃這個嗎？', lead='牠正盯著你的碗。先查一下再決定。', ph='例如：香蕉、百合、起司', cats={'': '全部', 'm': '肉和蛋奶', 'v': '蔬菜水果', 's': '人的零食', 'p': '植物', 'h': '藥和家用品'},
  vd=['馬上問獸醫', '不要給', '一點點可以', '可以'], vp=['馬上問獸醫', '不要放家裡', '偶爾玩可以', '可以放家裡'], none='這個還沒查到。不確定的東西，先不要給。',
  l='那我可以吃什麼！', a='我已經吃了。在你查以前。',
  sos='已經吃下去了？', sost=['紅色「馬上問獸醫」的，不要等牠有症狀。先打電話給動物醫院，半夜就找有急診的。', '把剩下的東西、包裝或照片帶去。記下吃了多少、幾點吃的。', '不要自己催吐，也不要灌牛奶或鹽水。獸醫說要才做。'],
  how='怎麼看這張表', hows=['「可以」也只是點心。大人吃的東西加起來，不要超過牠一天熱量的一成，正餐還是貓飼料。', '「一點點可以」是給健康的成貓。幼貓、老貓、有腎臟病或糖尿病的貓，先問你的獸醫。', '我們不是獸醫，這張表不能代替看診。每一條都對過下面這些獸醫機構的資料。'], src='資料來源', chk='2026 年 12 月 30 日查過。'),
'en': dict(send='Send it to another cat person', top='Remember these first. They’re the worst', title='Can My Cat Eat This? Look Up {n} Foods, Plants and Household Items', desc='Banana, cheese, lilies, Tylenol… type it in and see whether it’s safe for cats, how much is OK, and what to do if your cat already ate it. Checked against veterinary sources.',
  h1='Can my cat eat this?', lead='Your cat is staring at your plate. Check first.', ph='Try: banana, lily, cheese', cats={'': 'All', 'm': 'Meat, eggs, dairy', 'v': 'Fruit and veg', 's': 'People snacks', 'p': 'Plants', 'h': 'Medicine and home'},
  vd=['Call a vet now', 'No', 'Just a little', 'Yes'], vp=['Call a vet now', 'Keep it out', 'Now and then', 'Cat-friendly'], none='We don’t have that one yet. If you’re not sure, don’t share it.',
  l='Then what CAN I have?!', a='I already ate it. Before you looked it up.',
  sos='Did your cat already eat it?', sost=['For anything red, don’t wait for symptoms. Call your vet, or an emergency clinic at night. In the US, ASPCA Poison Control is (888) 426-4435 and Pet Poison Helpline is 855-289-0358. A fee may apply.', 'Bring the leftovers, the packet or a photo. Note how much was eaten and when.', 'Don’t make your cat vomit, and don’t give milk or salt water, unless a vet tells you to.'],
  how='How to read this list', hows=['“Yes” still means a treat. Keep all extras under about 10% of the day’s calories. Real meals should be cat food.', '“Just a little” is for healthy adult cats. For kittens, seniors, or cats with kidney disease or diabetes, ask your vet first.', 'We’re not vets, and this page can’t replace one. Every entry was checked against the veterinary sources below.'], src='Sources', chk='Checked on 30 December 2026.'),
'ja': dict(send='猫と暮らす友だちに送る', top='まず覚えておきたい、いちばん危険なもの', title='猫にあげても大丈夫？食べ物・植物・家の中のもの{n}項目をすぐ検索', desc='バナナ、チーズ、煮干し、ユリ、痛み止め……名前を入れるだけで、猫に安全か、どのくらいならいいか、食べてしまったらどうするかがわかります。獣医系の資料で確認済み。',
  h1='これ、猫にあげても大丈夫？', lead='おちゃわんをじっと見られています。あげる前に、まず確認。', ph='例：バナナ、ユリ、チーズ', cats={'': 'ぜんぶ', 'm': '肉・卵・乳製品', 'v': '野菜と果物', 's': '人のおやつ', 'p': '植物', 'h': '薬と家のもの'},
  vd=['すぐ獣医師へ', 'だめ', '少しなら', '大丈夫'], vp=['すぐ獣医師へ', '置かないで', 'たまになら', '置いて大丈夫'], none='まだ載っていません。わからないものは、あげないでおきましょう。',
  l='じゃあ、なにならいいの！', a='もう食べた。調べる前に。',
  sos='もう食べてしまった？', sost=['赤い「すぐ獣医師へ」は、症状を待たないでください。動物病院に電話を。夜なら救急のある病院へ。', '残り、袋、写真を持って行きましょう。どのくらい、何時に食べたかもメモ。', '自分で吐かせない。牛乳や塩水も飲ませない。獣医師に言われたときだけ。'],
  how='この表の見かた', hows=['「大丈夫」でも、おやつの量です。ごはん以外は1日のカロリーの1割まで。主食はキャットフードで。', '「少しなら」は健康な大人の猫の話です。子猫、シニア、腎臓病や糖尿病の子は、先に獣医師に相談を。', '私たちは獣医師ではなく、このページは診察の代わりにはなりません。どの項目も下の獣医系の資料で確認しました。'], src='参考', chk='2026年12月30日に確認しました。'),
'ko': dict(send='고양이 키우는 친구에게 보내기', top='가장 위험한 것부터 기억해요', title='고양이가 먹어도 될까? 음식·식물·생활용품 {n}가지 바로 찾기', desc='바나나, 치즈, 멸치, 백합, 타이레놀… 이름만 쓰면 고양이에게 안전한지, 얼마나 괜찮은지, 이미 먹었다면 어떻게 할지 알려 줘요. 수의학 자료로 확인했어요.',
  h1='이거 고양이가 먹어도 될까?', lead='고양이가 내 그릇을 빤히 보고 있어요. 주기 전에 먼저 확인해요.', ph='예: 바나나, 백합, 치즈', cats={'': '전부', 'm': '고기·달걀·유제품', 'v': '채소와 과일', 's': '사람 간식', 'p': '식물', 'h': '약과 생활용품'},
  vd=['바로 수의사에게', '안 돼요', '조금만', '괜찮아요'], vp=['바로 수의사에게', '집에 두지 마세요', '가끔은 괜찮아요', '함께 둬도 돼요'], none='아직 없는 항목이에요. 잘 모르겠으면 주지 마세요.',
  l='그럼 난 뭘 먹을 수 있어!', a='벌써 먹었어. 네가 찾아보기 전에.',
  sos='이미 먹었나요?', sost=['빨간 ‘바로 수의사에게’는 증상을 기다리지 마세요. 동물병원에 전화하고, 밤이면 응급 진료 병원으로 가세요.', '남은 것, 포장지, 사진을 가져가세요. 얼마나, 몇 시에 먹었는지도 적어 두세요.', '직접 토하게 하지 말고 우유나 소금물도 먹이지 마세요. 수의사가 시킬 때만 하세요.'],
  how='표 보는 법', hows=['‘괜찮아요’도 간식만큼이에요. 사료 말고 주는 건 하루 열량의 10% 안으로. 끼니는 고양이 사료로 주세요.', '‘조금만’은 건강한 어른 고양이 기준이에요. 새끼, 노묘, 신장병이나 당뇨가 있다면 먼저 수의사에게 물어보세요.', '저희는 수의사가 아니고 이 페이지가 진료를 대신할 수 없어요. 모든 항목은 아래 수의학 자료로 확인했어요.'], src='참고 자료', chk='2026년 12월 30일에 확인했어요.'),
}
