import requests
import time
import sys

url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=5m&range=5d"
headers = {"User-Agent": "Mozilla/5.0"}
data = requests.get(url, headers=headers).json()

result = data["chart"]["result"][0]
ts = result["timestamp"]
quote = result["indicators"]["quote"][0]

candles = []
for i in range(len(ts)):
    if quote["close"][i] is None:
        continue
    candles.append((ts[i], quote["high"][i], quote["low"][i], quote["close"][i], quote["open"][i]))

if time.time() - candles[-1][0] < 300:
    candles = candles[:-1]

umur_menit = (time.time() - candles[-1][0]) / 60
if umur_menit > 20:
    print(f"Data basi ({umur_menit:.0f} menit), pasar tutup. Diam saja.")
    sys.exit()

high = [c[1] for c in candles]
low = [c[2] for c in candles]
close = [c[3] for c in candles]

periode = 10
mult = 3

tr = [high[0] - low[0]]
for i in range(1, len(close)):
    tr.append(max(high[i] - low[i], abs(high[i] - close[i-1]), abs(low[i] - close[i-1])))

atr = [sum(tr[:periode]) / periode]
for i in range(periode, len(tr)):
    atr.append((atr[-1] * (periode - 1) + tr[i]) / periode)
atr = [0] * (periode - 1) + atr

upper = []
lower = []
trend = []
for i in range(len(close)):
    hl2 = (high[i] + low[i]) / 2
    up = hl2 + mult * atr[i]
    dn = hl2 - mult * atr[i]
    if i == 0:
        upper.append(up)
        lower.append(dn)
        trend.append(1)
    else:
        lower.append(dn if dn > lower[-1] or close[i-1] < lower[-1] else lower[-1])
        upper.append(up if up < upper[-1] or close[i-1] > upper[-1] else upper[-1])
        if trend[-1] == 1 and close[i] < lower[-1]:
            trend.append(-1)
        elif trend[-1] == -1 and close[i] > upper[-1]:
            trend.append(1)
        else:
            trend.append(trend[-1])

harga = close[-1]
atr_now = atr[-1]
sinyal = "BUY" if trend[-1] == 1 else "SELL"

def ema(p):
    k = 2 / (p + 1)
    e = close[0]
    for x in close[1:]:
        e = x * k + e * (1 - k)
    return e

ema21 = ema(21)
ema50 = ema(50)

if sinyal == "BUY" and not (harga > ema21 > ema50):
    print("SKIP BUY lawan trend EMA", harga, round(ema21, 2), round(ema50, 2))
    sys.exit()
if sinyal == "SELL" and not (harga < ema21 < ema50):
    print("SKIP SELL lawan trend EMA", harga, round(ema21, 2), round(ema50, 2))
    sys.exit()

garis = lower[-1] if sinyal == "BUY" else upper[-1]
jarak = abs(harga - garis)
if jarak > 0.5 * atr_now:
    print("SKIP, harga kejauhan dari garis retest", harga, round(garis, 2))
    sys.exit()

buka = candles[-1][4]
if sinyal == "BUY" and not (harga > buka):
    print("SKIP, belum ada candle mantul naik")
    sys.exit()
if sinyal == "SELL" and not (harga < buka):
    print("SKIP, belum ada candle nolak turun")
    sys.exit()

if sinyal == "BUY":
    sl = harga - 1.5 * atr_now
    tp = harga + 2.25 * atr_now
else:
    sl = harga + 1.5 * atr_now
    tp = harga - 2.25 * atr_now

print("Harga Emas:", harga)
print("BOZZ:", sinyal)
print("ATR:", round(atr_now, 2))
print("TP:", round(tp, 2))
print("SL:", round(sl, 2))
print("Garis:", round(garis, 2))

pesan = f"BOZZ {sinyal} {harga:.2f}\nTP: {tp:.2f}\nSL: {sl:.2f}"
requests.post("https://ntfy.sh/bozz-gold-3ch0-x7k9p2", data=pesan.encode())
print("Notifikasi terkirim")

import json, datetime
data = {"signal": sinyal, "price": round(harga, 2), "tp": round(tp, 2), "sl": round(sl, 2), "atr": round(atr_now, 2), "time": datetime.datetime.now(datetime.timezone.utc).isoformat()}
with open("signal.json", "w") as f:
    json.dump(data, f)
