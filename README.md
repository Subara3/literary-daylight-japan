# あの日の空はどう沈んだか（literary-daylight-japan）

日本の小説・随筆・日記に書かれた「時刻」と「空の明るさ」を、その日その場所の太陽の位置の計算と並べたデータです。

- 画面：https://subara3.github.io/literary-daylight-japan/
- 1,563場面（1,579行）、834作品、255作家
- 形式：CSV、Turtle、JSON-LD（`dist/`）
- 語彙：https://subara3.github.io/literary-daylight-japan/ns
- SPARQLで引く：https://subara3.github.io/literary-daylight-japan/sparql.html

## データの中身
1場面ごとに、引用、時刻、空の言葉（暮れかかる、暗い、日の出など）、場所、日付、出典を持ちます。日付と場所がわかる場面には、その日の日の出・日の入り・薄明の時刻と、書かれた時刻の太陽の高さを計算して付けています。

- 年が本文に無い場面は、根拠の種類（同じ年の語が近くにある、曜日が合う、初出の年など）を付けて推定しています。
- 1888年より前の日本は地方平均時、それ以降は当時の標準時で計算しています。
- 旧暦で書かれた日付は、年がわかるものを今の暦に直しています。換算は HuTime で確かめました（`sora:lunarDate` にもとの日付）。
- 空の言葉ごとの太陽の高さの幅は、薄明の定義（日の出・日の入り -0.833度、市民薄明 -6度、航海薄明 -12度、天文薄明 -18度）に合わせ、境目の前後に2度の余裕を足したものです。
- 計算と合わなかった場面は、1場面ずつ読んで理由（地形、天気、言葉の幅など）を付けています。理由は読んだ者の判断です。
- 場所か日付が欠けている場面と、根拠が本文の明記でない場面（750場面）は、前後およそ1,000字を読み直しました。直した欄と、根拠にした本文の文字列は `data/review.json` にあります。根拠は作品の本文にそのままあることを機械で確かめています。

## URIとつながり
- 場面：`https://subara3.github.io/literary-daylight-japan/scene/A00061`（開くと場面のページ。同じ場所に `.ttl`）
- 作家：`https://subara3.github.io/literary-daylight-japan/person/a000153`
- 語彙：`https://subara3.github.io/literary-daylight-japan/ns#`（クラス、プロパティ、空の言葉10個の定義）

| つなぎ先 | 何を | 数 |
|---|---|---|
| Wikidata | 作家（青空文庫の作家ID P7311 で照合） | 237人 |
| 国立国会図書館の典拠（Web NDL Authorities） | 作家 | 231人 |
| VIAF | 作家 | 235人 |
| Wikidata | 作品（青空文庫の作品ID P7312 で照合） | 49作品 |
| Wikidata | 場面の場所 | 1,172行 |
| HuTime（暦のLOD） | 年月日のそろう場面の日付。旧暦の日付も | 532行 |
| 気象庁「過去の気象データ検索」 | 年月日と日本の場所がそろう場面の、その日の気象台の降水量と気温 | 349行 |
| 青空文庫の図書カード、国立国会図書館デジタルコレクション | 作品 | すべて |

## 出典
- 青空文庫（[globis-university/aozorabunko-clean](https://huggingface.co/datasets/globis-university/aozorabunko-clean)、CC BY 4.0）。2023年7月24日までに公開された16,951作品です。
- そこに入っていない作品（おもに、そのあとに公開されたもの）のうち、著作権の切れている375作品は、[青空文庫](https://www.aozora.gr.jp/)の作品一覧とテキストファイルから取りました（`scripts/aozora_new.py`、2026年12月4日）。
- 国立国会図書館「[次世代デジタルライブラリー](https://lab.ndl.go.jp/dl/)」の全文テキストを加工して作成。国会図書館の本からの引用は、原本の画像で文字を確かめています。
- Wikidata（CC0）
- その日の降水量・気温・積雪は、気象庁ホームページ「[過去の気象データ検索](https://www.data.jma.go.jp/stats/etrn/index.php)」を加工して作成（`scripts/weather.py`）。場面の場所から60kmまでの、その日の観測があるいちばん近い気象台の値です。
- 地図の陸地の形は [Natural Earth](https://www.naturalearthdata.com/)（パブリックドメイン）。`scripts/map.py` で `site/map.json` にしています。

## 作り直す手順
`scripts/` に取得・抽出・計算・出力のスクリプトがあります。全文（`data/raw/`）はリポジトリに入れていないので、取り直してから実行します。ふだんの順は次のとおりです。

```
python scripts/review_apply.py   # 読み直しの結果（data/review/）があるとき
python scripts/merge.py
python scripts/ndl_add.py
python scripts/compute.py
python scripts/weather.py         # その日の気象台の観測（新しい場面のぶんだけ気象庁から取る）
python scripts/weather_check.py   # 本文の天気と観測の突き合わせ
python scripts/wikidata_pick.py
python scripts/authors.py
python scripts/export.py
python scripts/check_rdf.py
```

`main` に push すると、GitHub Actions が `dist/` を GitHub Pages に出します。

## 本文の天気と気象台の記録
年月日と日本の場所がそろう場面に、その日の気象台の降水量・最高気温・最低気温・積雪を付けています（`sora:precipitation` など）。本文に雨・雪か晴れが書かれていて、気象台が30kmまでにある84場面では、77場面（92%）で本文と降水の記録が合いました（`sora:weatherAgrees`）。雨や雪と書かれた日は降水の記録があれば合う、晴れと書かれた日は降水が1mm未満なら合う、としています。気象台の記録は一日の合計なので、場面の時刻に降っていたかどうかまではわかりません。古い年の記録には日照時間と雲量がないので、曇りは突き合わせていません。

## 暦と時計の扱い
同じ月日なら、年がちがっても日の出と日の入りは1分ほどしか変わりません（グレゴリオ暦が季節に合わせてあるためです）。計算では太陽の側の年による差は入れていません。年によって変わるのは暦と時計なので、次のように扱っています。

- 日本の場面は、1887年までは地方平均時、1888年からは標準時で計算します。
- 海外の場面は、その土地の当時の標準時と夏時間（tz database）で計算します。標準時のなかった時代と土地（19世紀のペテルブルク、サモア、エルサレムなど）は地方平均時です。
- 年のわからない場面は1930年として計算し、夏時間は入れません。
- 明治5年までの旧暦の日付は `date` に入れません。年月日がわかるものは HuTime で換算した日付を使います。
- 江戸時代以前の不定時法の時刻（暮六つなど）は採っていません。
- ロシアの旧暦（ユリウス暦）は換算していません。月のわかる場面は『罪と罰』の1つです。
- シベリア鉄道の車中や満洲など、どの時刻を使っていたか確かめられない場面は計算していません（15場面）。

## 続けるしくみ
- 毎月1日に GitHub Actions（`.github/workflows/monthly.yml`）が青空文庫の作品一覧を取り、新しく公開された作品のうち著作権の切れているものから、時刻と空の言葉が近くにある箇所を拾います（`scripts/monthly.py`）。候補があればIssueになります。
- Issueの候補を `data/JUDGE.md` の決まりで読み、採る場面をデータに足します。読んだ作品のIDは `data/aozora_seen.txt` に残るので、同じ作品を二度読みません。
- 足したい場面や誤りは、Issueの「場面の追加・訂正」で受け付けます。このデータを使った作品や記事は「使った例の連絡」で知らせてください。

## 場面を足す・直す
- 国会図書館の本の場面は、原本の画像で文字を確かめてから `scripts/ndl_add.py` の表に1行足します。書誌は `data/ndl_more.json` です。
- 日付や場所の直し、外す場面は `data/fix.json` に書きます。読み直しの結果（`data/review.json`）より、こちらが優先されます。
- 年を補った根拠を手で確かめたものは `data/year_basis_fix.json` に書きます。
- 計算と合わない場面の理由は `data/mismatch.json` です。
- 誤りの指摘や、足したい場面は Issues にどうぞ。

## ライセンス
データは [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) です。
