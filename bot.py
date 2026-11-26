import requests
import time
TOKEN = "9149718893:AAGjeH8hSeBrmDs4CD3vhuFgaOj6lArg9bE"
CHAT_ID = "@pumpradar_test123"
def send(msg):
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": msg, "disable_web_page_preview": True}, timeout=10)
    except: pass
def fmt(p):
    if p >= 1: return f"{p:.4f}"
    if p >= 0.01: return f"{p:.6f}"
    return f"{p:.8f}"
def get_klines(symbol):
    try:
        r = requests.get(f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1h&limit=100", timeout=10)
        return r.json()
    except: return []
send("🚀 PUMP RADAR | Bottom Bot is ON!\nBinance Spot - Only Expected > 50%")
sent = set()
while True:
    try:
        tickers = requests.get("https://api.binance.com/api/v3/ticker/24hr", timeout=15).json()
        for t in tickers:
            symbol = t['symbol']
            if not symbol.endswith('USDT'): continue
            if symbol in ['USDCUSDT','FDUSDUSDT','TUSDUSDT','USDPUSDT','EURUSDT']: continue
            vol24 = float(t['quoteVolume'])
            if vol24 < 2000000: continue
            klines = get_klines(symbol)
            if len(klines) < 30: continue
            lows = [float(k[3]) for k in klines]
            highs = [float(k[2]) for k in klines]
            closes = [float(k[4]) for k in klines]
            volumes = [float(k[5]) for k in klines]
            bot = min(lows[-27:-7])
            bot_idx = lows.index(bot, len(lows)-27)
            age = len(lows) - 1 - bot_idx
            if age > 20: continue
            bHi = max(highs[bot_idx-20:bot_idx]) if bot_idx >= 20 else max(highs[:bot_idx+1])
            bLo = min(lows[bot_idx-20:bot_idx]) if bot_idx >= 20 else min(lows[:bot_idx+1])
            bSize = bHi - bLo
            if bot == 0: continue
            block_pct = (bSize / bot) * 100
            last_close = closes[-1]
            last_open = float(klines[-1][1])
            last_vol = volumes[-1]
            vol_avg = sum(volumes[-21:-1]) / 20
            if last_close <= bot: continue
            if last_close <= last_open: continue
            if last_vol < vol_avg * 0.8: continue
            vR = last_vol / vol_avg if vol_avg > 0 else 1
            factor = 2.0 + min(vR, 2.0) + (block_pct / 50.0)
            final_price = bot + bSize * factor
            expected_pct = (final_price - bot) / bot * 100
            if expected_pct < 50: continue
            key = f"{symbol}-{bot:.8f}"
            if key in sent: continue
            sent.add(key)
            entry = last_close
            target = bot + bSize * factor
            stop = bot * 0.95
            msg = f"🚨 PUMP RADAR | BOTTOM CALL\n\nCoin: {symbol}\nMarket: Binance Spot / USDT\nBlock Ratio: {block_pct:.1f}%\nExpected: +{expected_pct:.0f}%\n\nENTRY: {fmt(entry)}\nTARGET: {fmt(target)} (+{expected_pct:.0f}%)\nSTOP: {fmt(stop)} (-5%)"
            send(msg)
        time.sleep(60)
    except Exception as e:
        print("خطأ:", e)
        time.sleep(20)
