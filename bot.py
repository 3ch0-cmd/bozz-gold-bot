import requests

url = "https://data-api.binance.vision/api/v3/klines?symbol=PAXGUSDT&interval=5m&limit=200"
data = requests.get(url).json()
high = [float(c[2]) for c in data]
low = [float(c[3]) for c in data]
close = [float(c[4]) for c in data]

period = 10
mult = 3

tr = [high[0] - low[0]]
for i in range(1, len(close)):
    tr.append(max(high[i] - low[i], abs(high[i] - close[i-1]), abs(low[i] - close[i-1])))

atr = [sum(tr[:period]) / period]
for i in range(period, len(tr)):
    atr.append((atr[-1] * (period - 1) + tr[i]) / period)
atr = [0] * (period - 1) + atr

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

print("Harga Emas:", close[-1])
print("BOZZ: BUY" if trend[-1] == 1 else "BOZZ: SELL")
print("Garis:", round(lower[-1] if trend[-1] == 1 else upper[-1], 2))
pesan = f"BOZZ Gold: {'BUY' if trend[-1] == 1 else 'SELL'} harga {close[-1]}"
requests.post("https://ntfy.sh/bozz-gold-3ch0-x7k9p2", data=pesan.encode())
print("Notif terkirim")


