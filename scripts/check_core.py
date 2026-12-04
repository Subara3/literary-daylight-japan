"""核になる場面の検算。標準時はtzdata（当時の値）で引く"""
import sys, datetime as D, pathlib
from zoneinfo import ZoneInfo
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sun import event, hm
def run(name, d, lat, lon, zone=None, tz=None):
    off = tz if tz is not None else D.datetime(d.year, d.month, d.day, 12, tzinfo=ZoneInfo(zone)).utcoffset().total_seconds()/3600
    f = lambda r, a=-.833: (lambda v: hm(v) if v is not None else 'なし')(event(d, lat, lon, off, r, a))
    print(f'{name} {d} UTC{off:+.2f} 薄明{f(True,-6)} 日の出{f(True)} 日没{f(False)} 薄明終{f(False,-6)}')
J = 'Asia/Tokyo'
run('百合子 モスクワ', D.date(1928,2,3), 55.75, 37.62, 'Europe/Moscow')
run('藤村 パリ冬至', D.date(1914,12,22), 48.86, 2.35, 'Europe/Paris')
run('藤村 短夜 東京', D.date(1930,6,22), 35.68, 139.77, J)
for d in (D.date(1945,3,21), D.date(1945,9,23), D.date(1940,3,21), D.date(1940,9,23)): run('織田作 天王寺', d, 34.654, 135.516, tz=9)
run('太閤記 賤ヶ岳', D.date(1939,6,10), 35.51, 136.20, tz=9)
run('太閤記 東京なら', D.date(1939,6,10), 35.68, 139.77, tz=9)
run('太閤記 賤ヶ岳 地方時', D.date(1939,6,10), 35.51, 136.20, tz=136.20/15)
run('太閤記 東京 地方時', D.date(1939,6,10), 35.68, 139.77, tz=139.77/15)
run('啄木 旭川', D.date(1908,1,20), 43.76, 142.36, J)
run('山頭火 松山', D.date(1940,8,6), 33.85, 132.77, J)
run('中谷 フェアバンクス冬至', D.date(1949,12,21), 64.84, -147.72, 'America/Anchorage')
run('中谷 フェアバンクス夏至', D.date(1949,6,21), 64.84, -147.72, 'America/Anchorage')
run('蟹工船 夏至', D.date(1926,6,21), 53, 155, tz=9)
run('単独行 富士山(平地換算)', D.date(1933,1,1), 35.3606, 138.7274, J)
