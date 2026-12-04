"""人が読むかわりにClaudeが1回目の選別をした結果。候補番号→selected.json（場所・日付はまだ空）"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
KEEP = """5 9 13 15 17 19 22 27 28 29 38 41 47 49 51 56 57 60 70 72 96 99 101 103 110 112 113 115 117 124 126 142 149 159 160 161 162
169 172 180 181 185 188 189 192 193 194 202 205 207 211 220 221 222 224 230 232 233 239 242 247 252 255 257 259 262 267 269 271 275 277 282 283 284
293 294 295 297 299 300 301 303 306 337 339 347 360 374 376 377 396 406 408 410 411 412 414 416 421 424 425 426 427 433 435
442 473 475 476 487 492 495""".split()
H = {str(h['id']): h for h in json.loads((R/'data/candidates.json').read_text(encoding='utf-8'))}
S = [H[k] for k in KEEP]
(R/'data/selected.json').write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(S), '場面', len({s['title'] for s in S}), '作品', len({s['author'] for s in S}), '作家')
