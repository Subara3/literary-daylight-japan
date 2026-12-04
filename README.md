# あの日の空はどう沈むか（literary-daylight-japan）

日本の小説・随筆・日記に書かれた「時刻」と「空の明るさ」を、その日その場所の太陽の位置の計算と並べたデータです。

- 画面：https://subara3.github.io/literary-daylight-japan/
- 1,424場面（1,437行）、761作品、243作家
- 形式：CSV、Turtle、JSON-LD（`dist/`）

## データの中身
1場面ごとに、引用、時刻、空の言葉（暮れかかる、暗い、日の出など）、場所、日付、出典を持ちます。日付と場所がわかる場面には、その日の日の出・日の入り・薄明の時刻と、書かれた時刻の太陽の高さを計算して付けています。

- 場所は Wikidata の項目に結びつけています（わかるものだけ）。
- 年が本文に無い場面は、根拠の種類（同じ年の語が近くにある、曜日が合う、初出の年など）を付けて推定しています。
- 1888年より前の日本は地方平均時、それ以降は当時の標準時で計算しています。
- 空の言葉ごとの太陽の高さの幅は仮の値です。「合う」「合わない」は目安で、精度を表す数字ではありません。

## 出典
- 青空文庫（[globis-university/aozorabunko-clean](https://huggingface.co/datasets/globis-university/aozorabunko-clean)、CC BY 4.0）
- 国立国会図書館「[次世代デジタルライブラリー](https://lab.ndl.go.jp/dl/)」の全文テキストを加工して作成。国会図書館の本からの引用は、原本の画像で文字を確かめています。
- Wikidata（CC0）

## 作り直す手順
`scripts/` に取得・抽出・計算・出力のスクリプトがあります。全文（`data/raw/`）はリポジトリに入れていないので、取り直してから実行します。ふだんの順は次のとおりです。

```
python scripts/merge.py
python scripts/ndl_add.py
python scripts/compute.py
python scripts/wikidata_pick.py
python scripts/export.py
python scripts/check_rdf.py
```

## ライセンス
データは [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) です。
