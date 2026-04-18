import os
import requests
import telebot
import time

TOKEN = os.getenv(8639445293:AAHWySWMBVHLdMmIUSElnbxsP3L54ssanWU)
CHAT_ID = os.getenv(7758398544)
API_KEY= os.getenv(78f7f18e9a324ff8a7608eb6f6ffb5db)

bot = telebot.TeleBot(TOKEN)

PAIRS = ["EUR/USD", "GBP/USD", "XAU/USD"]

# 📊 Fetch data
def get_data(pair):
    url = f"https://api.twelvedata.com/time_series?symbol={pair}&interval=5min&outputsize=100&apikey={API_KEY}"
    data = requests.get(url).json()
    closes = [float(x['close']) for x in data['values']]
    return closes[::-1]

# EMA
def ema(data, period):
    k = 2 / (period + 1)
    ema_values = [sum(data[:period]) / period]
    for price in data[period:]:
        ema_values.append(price * k + ema_values[-1] * (1 - k))
    return ema_values

# RSI
def rsi(data, period=14):
    gains, losses = [], []
    for i in range(1, len(data)):
        diff = data[i] - data[i-1]
        gains.append(max(diff, 0))
        losses.append(abs(min(diff, 0)))

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    rs = avg_gain / avg_loss if avg_loss != 0 else 0
    return 100 - (100 / (1 + rs))

# MACD
def macd(data):
    ema12 = ema(data, 12)
    ema26 = ema(data, 26)

    macd_line = [a - b for a, b in zip(ema12[-len(ema26):], ema26)]
    signal_line = ema(macd_line, 9)

    return macd_line[-1], signal_line[-1]

# 🧠 Smart analysis
def analyze(pair):
    data = get_data(pair)

    ema9 = ema(data, 9)[-1]
    ema21 = ema(data, 21)[-1]
    rsi_val = rsi(data)
    macd_val, macd_sig = macd(data)

    price = data[-1]

    # BUY
    if ema9 > ema21 and rsi_val > 55 and macd_val > macd_sig:
        sl = price - 0.002
        tp = price + 0.004

        return f"""
📈 BUY {pair}
Entry: {price}
SL: {sl:.5f}
TP: {tp:.5f}
RSI: {rsi_val:.2f}
"""

    # SELL
    elif ema9 < ema21 and rsi_val < 45 and macd_val < macd_sig:
        sl = price + 0.002
        tp = price - 0.004

        return f"""
📉 SELL {pair}
Entry: {price}
SL: {sl:.5f}
TP: {tp:.5f}
RSI: {rsi_val:.2f}
"""

    return None

# 🔁 Run loop
def run_bot():
    last_signals = {}

    while True:
        try:
            print("Bot running...")

            for pair in PAIRS:
                signal = analyze(pair)

                if signal and last_signals.get(pair) != signal:
                    bot.send_message(CHAT_ID, signal)
                    last_signals[pair] = signal

            time.sleep(300)

        except Exception as e:
            print("Error:", e)
            time.sleep(60)

run_bot()