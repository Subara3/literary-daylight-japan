# あの日の空はどう沈むか（literary-daylight-japan）

日本の小説・随筆・日記に書かれた「時刻」と「空の明るさ」を、その日その場所の太陽の位置の計算と並べたデータです。

- 画面：https://subara3.github.io/literary-daylight-japan/
- 1,431場面（1,444行）、774作品、247作家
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

## URIとつながり
- 場面：`https://subara3.github.io/literary-daylight-japan/scene/A00061`（開くと場面のページ。同じ場所に `.ttl`）
- 作家：`https://subara3.github.io/literary-daylight-japan/person/a000153`
- 語彙：`https://subara3.github.io/literary-daylight-japan/ns#`（クラス、プロパティ、空の言葉10個の定義）

| つなぎ先 | 何を | 数 |
|---|---|---|
| Wikidata | 作家（青空文庫の作家ID P7311 で照合） | 230人 |
| 国立国会図書館の典拠（Web NDL Authorities） | 作家 | 224人 |
| VIAF | 作家 | 228人 |
| Wikidata | 作品（青空文庫の作品ID P7312 で照合） | 45作品 |
| Wikidata | 場面の場所 | 1,038行 |
| HuTime（暦のLOD） | 年月日のそろう場面の日付。旧暦の日付も | 479行 |
| 青空文庫の図書カード、国立国会図書館デジタルコレクション | 作品 | すべて |

## 出典
- 青空文庫（[globis-university/aozorabunko-clean](https://huggingface.co/datasets/globis-university/aozorabunko-clean)、CC BY 4.0）
- 国立国会図書館「[次世代デジタルライブラリー](https://lab.ndl.go.jp/dl/)」の全文テキストを加工して作成。国会図書館の本からの引用は、原本の画像で文字を確かめています。
- Wikidata（CC0）
- 地図の陸地の形は [Natural Earth](https://www.naturalearthdata.com/)（パブリックドメイン）。`scripts/map.py` で `site/map.json` にしています。

## 作り直す手順
`scripts/` に取得・抽出・計算・出力のスクリプトがあります。全文（`data/raw/`）はリポジトリに入れていないので、取り直してから実行します。ふだんの順は次のとおりです。

```
python scripts/merge.py
python scripts/ndl_add.py
python scripts/compute.py
python scripts/wikidata_pick.py
python scripts/authors.py
python scripts/export.py
python scripts/check_rdf.py
```

`main` に push すると、GitHub Actions が `dist/` を GitHub Pages に出します。

## 場面を足す・直す
- 国会図書館の本の場面は、原本の画像で文字を確かめてから `scripts/ndl_add.py` の表に1行足します。書誌は `data/ndl_more.json` です。
- 日付や場所の直し、外す場面は `data/fix.json` に書きます。
- 計算と合わない場面の理由は `data/mismatch.json` です。
- 誤りの指摘や、足したい場面は Issues にどうぞ。

## ライセンス
データは [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) です。
