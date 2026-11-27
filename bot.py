import requests
import time
import threading
from flask import Flask

TOKEN = "9149718893:AAGjeH8hSeBrmDs4CD3vhuFgaOj6lArg9bE"
CHAT_ID = "@pumpradar_test123"
URL = f"https://api.telegram.org/bot{TOKEN}"

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

def send(msg):
    try:
        requests.post(f"{URL}/sendMessage", data={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except:
        pass

def check_price():
    try:
        r = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd", timeout=10).json()
        price = r["bitcoin"]["usd"]
        return price
    except:
        return None

def bot_loop():
    send("✅ Bottom Bot is ON!")
    last_alert = 0
    while True:
        try:
            price = check_price()
            if price:
                print(f"BTC: {price}", flush=True)
                if price < 85000 and time.time() - last_alert > 3600:
                    send(f"🚨 BTC نزل تحت 85000!\nالسعر الحالي: {price}$")
                    last_alert = time.time()
            time.sleep(60)
        except:
            time.sleep(60)

threading.Thread(target=bot_loop, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)