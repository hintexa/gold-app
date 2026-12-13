import json, os, urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
OZ = 31.1034768
RANGES = {"d": ("1d", "5m"), "w": ("5d", "15m"), "m": ("1mo", "1h"), "y": ("1y", "1d"), "max": ("max", "1wk")}

def yf(sym, rng, iv):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval={iv}"
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))["chart"]["result"][0]
    return [(t * 1000, c) for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c]

def to_eur_gram(gold, fx):
    out, j, last = [], 0, None
    for t, c in gold:
        while j < len(fx) and fx[j][0] <= t:
            last = fx[j][1]; j += 1
        rate = last or (fx[0][1] if fx else None)
        if rate:
            out.append([t, round(c / rate / OZ, 3)])
    return out

old = {}
if os.path.exists("prices.json"):
    try: old = json.load(open("prices.json"))
    except Exception: pass

series, src = dict(old.get("series", {})), old.get("src", "")
for key, (rng, iv) in RANGES.items():
    for sym in ("XAUUSD=X", "GC=F"):
        try:
            gold, fx = yf(sym, rng, iv), yf("EURUSD=X", rng, iv)
            data = to_eur_gram(gold, fx)
            if len(data) > 1:
                series[key] = data
                if key == "y": src = sym
                break
        except Exception as e:
            print(key, sym, "failed:", e)

if not series:
    raise SystemExit("No data fetched")
json.dump({"updated": os.popen("date -u +%FT%TZ").read().strip(), "src": src, "series": series}, open("prices.json", "w"), separators=(",", ":"))
print({k: len(v) for k, v in series.items()}, src)
