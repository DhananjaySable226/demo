"""
XAUUSD Pinpoint Sniper Signal Engine
Delivers pure, high-probability Entry, Tight Stop Loss, and High-Reward Targets.
No auto-trading, no fluff - pure pinpoint signals.
"""

import time
import winsound
from datetime import datetime, timezone
import yfinance as yf
import pandas as pd
import os

LOG_FILE = "signals_history.txt"

def log_signal(text):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {text}\n")

def sound_alert():
    try:
        # 3 loud distinct beeps for sniper signal
        for _ in range(3):
            winsound.Beep(1200, 300)
            time.sleep(0.1)
    except Exception:
        pass

def fetch_data():
    try:
        ticker = yf.Ticker("GC=F")
        df = ticker.history(period="5d", interval="5m")
        if df.empty:
            ticker = yf.Ticker("XAUUSD=X")
            df = ticker.history(period="5d", interval="5m")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df[['Open', 'High', 'Low', 'Close']].dropna()
    except Exception:
        return pd.DataFrame()

def scan_market(force_display=False):
    df = fetch_data()
    if df.empty or len(df) < 50:
        print("[!] Market data currently unavailable (Weekend or Market Closed).")
        return None

    # Trend calculation
    df['EMA50'] = df['Close'].ewm(span=50).mean()
    df['EMA200'] = df['Close'].ewm(span=200).mean()

    curr_price = round(float(df['Close'].iloc[-1]), 2)
    curr_time = df.index[-1]
    
    # Check Session
    # UTC Hour
    utc_now = datetime.now(timezone.utc)
    hour = utc_now.hour
    is_london = (7 <= hour <= 12)
    is_ny = (12 <= hour <= 21)
    session_name = "NEW YORK" if is_ny else ("LONDON" if is_london else "ASIAN / OFF-HOURS")

    # Swing lookback (last 40 candles = ~3.5 hours)
    window = df.iloc[-40:-1]
    swing_high = round(float(window['High'].max()), 2)
    swing_low = round(float(window['Low'].min()), 2)
    
    prev_candle = df.iloc[-2]
    curr_candle = df.iloc[-1]
    
    ema50 = float(df['EMA50'].iloc[-1])
    ema200 = float(df['EMA200'].iloc[-1])
    trend = "UPTREND (BUY ONLY)" if ema50 > ema200 else "DOWNTREND (SELL ONLY)"

    signal = None

    # 1. Bullish Pinpoint Setup (Buy Dip after Low Sweep in Uptrend)
    if ema50 > ema200:
        if prev_candle['Low'] <= swing_low:
            candle_range = prev_candle['High'] - prev_candle['Low']
            if candle_range > 0 and prev_candle['Close'] > prev_candle['Low'] + (candle_range * 0.55):
                entry = curr_price
                sl = round(float(prev_candle['Low']) - 1.0, 2)
                sl_dist = round(entry - sl, 2)
                if 1.5 <= sl_dist <= 4.0:
                    tp1 = round(entry + (sl_dist * 2.5), 2)
                    tp2 = round(entry + (sl_dist * 3.5), 2)
                    be_trigger = round(entry + (sl_dist * 1.0), 2)
                    signal = {
                        "action": "BUY",
                        "entry": entry,
                        "sl": sl,
                        "sl_dist": sl_dist,
                        "tp1": tp1,
                        "tp2": tp2,
                        "be_trigger": be_trigger,
                        "rr": "1:2.5",
                        "trend": trend
                    }

    # 2. Bearish Pinpoint Setup (Sell Rally after High Sweep in Downtrend)
    if not signal and ema50 < ema200:
        if prev_candle['High'] >= swing_high:
            candle_range = prev_candle['High'] - prev_candle['Low']
            if candle_range > 0 and prev_candle['Close'] < prev_candle['High'] - (candle_range * 0.55):
                entry = curr_price
                sl = round(float(prev_candle['High']) + 1.0, 2)
                sl_dist = round(sl - entry, 2)
                if 1.5 <= sl_dist <= 4.0:
                    tp1 = round(entry - (sl_dist * 2.5), 2)
                    tp2 = round(entry - (sl_dist * 3.5), 2)
                    be_trigger = round(entry - (sl_dist * 1.0), 2)
                    signal = {
                        "action": "SELL",
                        "entry": entry,
                        "sl": sl,
                        "sl_dist": sl_dist,
                        "tp1": tp1,
                        "tp2": tp2,
                        "be_trigger": be_trigger,
                        "rr": "1:2.5",
                        "trend": trend
                    }

    if signal:
        sound_alert()
        print("\n" + "#" * 60)
        print("         🎯 [XAUUSD PINPOINT SNIPER ENTRY DETECTED]")
        print("#" * 60)
        print(f" ACTION         : {signal['action']} (XM360 Order)")
        print(f" PAIR           : XAUUSD (Gold)")
        print(f" PINPOINT ENTRY : ${signal['entry']:.2f}")
        print(f" TIGHT SL       : ${signal['sl']:.2f} (Max Risk: ${signal['sl_dist']:.2f})")
        print(f" TARGET 1 (TP1) : ${signal['tp1']:.2f} (Reward R:R 1:2.5)")
        print(f" TARGET 2 (TP2) : ${signal['tp2']:.2f} (Reward R:R 1:3.5)")
        print("-" * 60)
        print(f" ZERO-LOSS RULE : Move SL to Entry (${signal['entry']:.2f}) when price hits ${signal['be_trigger']:.2f}!")
        print(f" SAFE LOT SIZE  : 0.01 Lot")
        print("#" * 60 + "\n")
        log_signal(f"SIGNAL: {signal['action']} @ {signal['entry']} | SL: {signal['sl']} | TP1: {signal['tp1']}")
        return signal

    if force_display:
        print("\n" + "=" * 55)
        print(f" XAUUSD Live Price   : ${curr_price:.2f}")
        print(f" Current Session     : {session_name}")
        print(f" Market Structure    : {trend}")
        print(f" Key Swing Resistance: ${swing_high:.2f}")
        print(f" Key Swing Support   : ${swing_low:.2f}")
        print(" Status              : WAITING FOR PINPOINT SWEEP SETUP")
        print("=" * 55 + "\n")
        
    return None

def main():
    print("=" * 60)
    print("      GOLD PINPOINT SNIPER SCANNER IS RUNNING")
    print("      (Watching XAUUSD for High-Probability Setups)")
    print("=" * 60)
    print("Press Ctrl+C to stop.\n")
    
    # Run once with details
    scan_market(force_display=True)
    
    while True:
        try:
            time.sleep(30)
            scan_market(force_display=False)
        except KeyboardInterrupt:
            print("\nScanner stopped by user.")
            break
        except Exception as e:
            time.sleep(10)

if __name__ == "__main__":
    main()
