"""太陽の出入り時刻（NOAAの近似式）。戻り値はその土地の標準時での分。"""
import math, datetime as D

def event(d, lat, lon, tz=9, rise=False, alt=-0.833):
    """altは太陽中心の高度。-0.833=出入り、-6=市民薄明。起きない日はNone"""
    n = d.timetuple().tm_yday
    g = 2*math.pi/365*(n-1+((6 if rise else 18)-12)/24)
    eq = 229.18*(7.5e-5+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    dc = (.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)
          +.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g))
    r = math.radians
    c = (math.sin(r(alt))-math.sin(r(lat))*math.sin(dc))/(math.cos(r(lat))*math.cos(dc))
    if abs(c) > 1: return None
    h = 4*math.degrees(math.acos(c))
    return 720-4*lon-eq+tz*60+(-h if rise else h)

def hm(m): m = round(m); return f"{m//60}:{m%60:02}"
