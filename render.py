#!/usr/bin/env python3
"""Render an e-ink dashboard PNG (Kindle Paperwhite 4: 1072x1448, 8-bit grey).
Usage: python3 render.py out.png            # live data from Yahoo chart API
       python3 render.py out.png --sample   # offline sample data (layout test)
"""
import sys, json, urllib.request, datetime, random
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

W, H = 1072, 1448
TICKERS = [("VALL.L", "VALL", "Vanguard FTSE Global All-Cap (Acc)"),
           ("VOO", "VOO", "Vanguard S&P 500 ETF")]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# Weather location: set LAT/LON (Open-Meteo, free, no API key). TODO: confirm with Kai.
LAT, LON, PLACE = 51.590, -0.255, "NW9"  # approx. NW9 district centroid
CUR = {"GBp": "p", "GBP": "£", "USD": "$"}

def fetch(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    r = json.load(urllib.request.urlopen(req, timeout=20))["chart"]["result"][0]
    m = r["meta"]
    closes = [c for c in r["indicators"]["quote"][0]["close"] if c is not None]
    price = m["regularMarketPrice"]
    # The latest daily bar can be missing/None; make sure the series ends at the current price
    if not closes or abs(closes[-1] - price) > 1e-6 * price:
        closes.append(price)
    return {"price": price,
            "prev_day": closes[-2] if len(closes) > 1 else price,
            "cur": m.get("currency", ""), "series": closes, "time": m.get("regularMarketTime")}

def sample(sym):
    random.seed(sym); p = 100.0 if sym == "VOO" else 6.0
    s = [p]
    for _ in range(21): s.append(s[-1] * (1 + random.uniform(-0.012, 0.013)))
    return {"price": s[-1], "prev_day": s[-2], "cur": "USD" if sym == "VOO" else "GBP",
            "series": s, "time": None}

def fetch_weather():
    url = (f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum"
           "&hourly=precipitation_probability&current=temperature_2m&timezone=Europe%2FLondon&forecast_days=1")
    r = json.load(urllib.request.urlopen(url, timeout=20))
    dd = r["daily"]
    return {"now": r["current"]["temperature_2m"], "max": dd["temperature_2m_max"][0],
            "min": dd["temperature_2m_min"][0], "pop": dd["precipitation_probability_max"][0],
            "mm": dd["precipitation_sum"][0], "hourly": r["hourly"]["precipitation_probability"]}

def sample_weather():
    return {"now": 6.4, "max": 9.1, "min": 3.2, "pop": 70, "mm": 3.4,
            "hourly": [10,10,5,5,5,10,20,30,45,60,70,65,50,40,30,30,20,15,10,10,5,5,5,5]}

def weather(d, y, h, w):
    d.rectangle([40, y, W - 40, y + h], outline=0, width=3)
    rain = w["pop"] >= 50
    d.text((70, y + 25), "RAIN LIKELY" if rain else ("Rain possible" if w["pop"] >= 20 else "Dry"), font=f(BOLD, 60), fill=0)
    d.text((70, y + 105), f"Rain {w['pop']}%  ·  {w['mm']:.1f} mm  ·  {PLACE}", font=f(FONT, 32), fill=40)
    d.text((W - 70, y + 20), f"{w['now']:.0f}°C", font=f(BOLD, 80), fill=0, anchor="ra")
    d.text((W - 70, y + 115), f"L {w['min']:.0f}°  H {w['max']:.0f}°", font=f(FONT, 34), fill=0, anchor="ra")
    # hourly rain-probability bars 00-23
    x0, x1, yb, top = 70, W - 70, y + h - 45, y + 170
    bw = (x1 - x0) / 24
    for i, v in enumerate(w["hourly"][:24]):
        if v: d.rectangle([x0 + i * bw + 3, yb - (yb - top) * v / 100, x0 + (i + 1) * bw - 3, yb], fill=0 if v >= 50 else 140)
    d.line([(x0, yb), (x1, yb)], fill=0, width=2)
    for hr in (0, 6, 12, 18):
        d.text((x0 + hr * bw, yb + 6), f"{hr:02d}", font=f(FONT, 24), fill=60)

def f(path, size): return ImageFont.truetype(path, size)

def card(d, y, h, short, name, q):
    d.rectangle([40, y, W - 40, y + h], outline=0, width=3)
    d.text((70, y + 25), short, font=f(BOLD, 72), fill=0)
    d.text((70, y + 115), name, font=f(FONT, 30), fill=60)
    sym = CUR.get(q["cur"], q["cur"] + " ")
    price = f"{sym}{q['price']:,.2f}" if sym != "p" else f"{q['price']:,.2f}p"
    d.text((W - 70, y + 30), price, font=f(BOLD, 80), fill=0, anchor="ra")
    chg = q["price"] - q["prev_day"]; pct = chg / q["prev_day"] * 100
    arrow = "▲" if chg >= 0 else "▼"
    d.text((W - 70, y + 130), f"{arrow} {chg:+,.2f}  ({pct:+.2f}%)", font=f(BOLD, 40), fill=0, anchor="ra")
    s = q["series"]; lo, hi = min(s), max(s)
    x0, x1, y0, y1 = 70, W - 70, y + 200, y + h - 55
    pts = [(x0 + i * (x1 - x0) / (len(s) - 1), y1 - (v - lo) / ((hi - lo) or 1) * (y1 - y0)) for i, v in enumerate(s)]
    d.line([(x0, y1), (x1, y1)], fill=170, width=2)
    d.line(pts, fill=0, width=5, joint="curve")
    m30 = (s[-1] / s[0] - 1) * 100
    d.text((x0, y1 + 12), f"1M  {m30:+.2f}%    Low {lo:,.2f}    High {hi:,.2f}", font=f(FONT, 28), fill=60)

def main():
    out = sys.argv[1]; use_sample = "--sample" in sys.argv
    img = Image.new("L", (W, H), 255); d = ImageDraw.Draw(img)
    now = datetime.datetime.now(ZoneInfo("Europe/London"))
    d.text((40, 40), "Today", font=f(BOLD, 56), fill=0)
    d.text((W - 40, 52), now.strftime("%a %d %b %Y"), font=f(FONT, 40), fill=0, anchor="ra")
    d.line([(40, 130), (W - 40, 130)], fill=0, width=3)
    try: wx = sample_weather() if use_sample else fetch_weather()
    except Exception as e: wx = None
    if wx: weather(d, 160, 330, wx)
    else: d.text((70, 200), "Weather: data error", font=f(FONT, 36), fill=0)
    y = 520
    for sym, short, name in TICKERS:
        try: q = sample(sym) if use_sample else fetch(sym)
        except Exception as e:
            d.text((70, y + 40), f"{short}: data error ({type(e).__name__})", font=f(FONT, 36), fill=0); y += 430; continue
        card(d, y, 400, short, name, q); y += 430
    foot = "SAMPLE DATA — layout test" if use_sample else "Prices: Yahoo Finance (delayed) · Weather: Open-Meteo · updated " + now.strftime("%H:%M %Z")
    d.text((W // 2, H - 60), foot, font=f(FONT, 28), fill=90, anchor="mm")
    img.save(out)

if __name__ == "__main__": main()
