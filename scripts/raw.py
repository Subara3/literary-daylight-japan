"""青空文庫の全文を1行ずつ返す。整形済みデータ（aozora.jsonl.gz）と、そのあとに公開された作品（aozora_new.jsonl.gz、scripts/aozora_new.py）"""
import gzip, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
def lines():
    for f in ('aozora.jsonl.gz', 'aozora_new.jsonl.gz'):
        p = R/'data/raw'/f
        if p.exists():
            with gzip.open(p, 'rt', encoding='utf-8') as g: yield from g
