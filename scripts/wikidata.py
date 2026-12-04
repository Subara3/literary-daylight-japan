"""地名ごとの正式名と代表点から、Wikidata Query Service の画面に貼る問い合わせ文を作る→data/wd_query_N.txt"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
G = {r['geo']['key']: r['geo'] for r in json.loads((R/'data/result.json').read_text(encoding='utf-8')) if r['geo']}
# 広すぎる・途中・複合の地点は番号を付けない
SKIP = '淀川堤 今井橋 鬼怒川上流 ポーランド西部 小樽から樺太 室蘭から 十勝・石狩国境 豊原から敷香 豊真線 カムチャツカ沖 上新田 大越 加茂村 坂折 水の尾 女良 差切 所ノ沢 山口県島田 長次郎 土們嶺 江角 斗満 桜山 神崎 長者町 ベールエック 石狩 設楽'.split()
N = dict(江戸='東京', 蘆屋='芦屋', 蝦夷富士='羊蹄山', マッカリヌプリ='羊蹄山', サンクトペテルブルク='サンクトペテルブルク', レーニングラード='サンクトペテルブルク', ヴャトカ='キーロフ', ゴルロフカ='ホルリウカ', マンチュリヤ='満洲里市', イルクーツク='イルクーツク', 黒竜江='アムール川', 平壌='平壌直轄市', ラショワ='羅処和島', 安別='安別', 真岡='ホルムスク', 本斗='ネヴェリスク', 豊原='ユジノサハリンスク', 知取='マカロフ', 敷香='ポロナイスク', 海豹島='海豹島', 樺太='樺太', 上斜里='清里町', 音調津='広尾町', カニュー='カーニュ＝シュル＝メール', 宇治山田='伊勢市', 日光湯本='日光湯元温泉', 大宮町='富士宮市', 船津='富士河口湖町', 初狩='初狩駅', 小郡='小郡町', 国府津='国府津駅', 信濃追分='信濃追分駅', 篠ノ井='篠ノ井市', 門司='門司区', 若松='若松区', 須磨='須磨区', 銀座='銀座', 浅草='浅草', 立山='立山', 上野動物園='恩賜上野動物園', 石狩='石狩市', 大沼='大沼', 十勝='十勝総合振興局', 香川='香川県', 阿蘇='阿蘇山', 黒部='黒部峡谷', 那須='那須町', 槍沢='槍ヶ岳', 戸台='伊那市', 船津_='', 弟子屈='弟子屈町', 桂離宮='桂離宮', 巨椋='巨椋池', 暗峠='暗峠', 木曽福島='木曽福島町', 設楽='設楽町', 箱根='箱根町', 宮崎='宮崎市', 八ヶ岳='八ヶ岳', 水無瀬='島本町', 津軽半島='津軽半島', 湯ノ平='湯平温泉', 氷ノ山='氷ノ山', 壱岐='壱岐島', エイヴォン='ストラトフォード＝アポン＝エイヴォン', マウナ・ロア='マウナ・ロア', リギ='リギ山', 山口県='山口県', 比婆郡='比婆郡', 陸別='陸別町')
items = []
for k, g in G.items():
    if k in SKIP: continue
    b = N.get(k, k); names = {b} if k in N and b[-1] in '市町区県駅山' else {b, b+'市', b+'町'} if g['zone'] == 'Asia/Tokyo' else {b}
    for n in names: items.append(f'("{n}"@ja {g["lat"]:.1f} {g["lon"]:.1f})')
items = sorted(set(items)); m = 130
for i in range(0, len(items), m):
    q = 'SELECT (GROUP_CONCAT(DISTINCT ?x;separator=";") AS ?r) WHERE{VALUES(?n ?a ?o){'+''.join(items[i:i+m])+'}?i rdfs:label ?n;p:P625/psv:P625 ?v.?v wikibase:geoLatitude ?la;wikibase:geoLongitude ?lo.FILTER(ABS(?la-?a)<0.4&&ABS(?lo-?o)<0.5)BIND(CONCAT(STR(?n),",",STRAFTER(STR(?i),"entity/"),",",STR(ROUND(?la*1000)/1000),",",STR(ROUND(?lo*1000)/1000)) AS ?x)}'
    f = R/f'data/wd_query_{i//m+1}.txt'; f.write_text(q, encoding='utf-8'); print(f.name, len(q))
