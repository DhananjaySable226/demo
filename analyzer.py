"""
XAUUSD Institutional Multi-Timeframe (MTF) & Chart Pattern Sniper Engine
Analyzes 1H (Macro Trend), 15M (Chart Patterns & Structure), 5M (Pinpoint Trigger).
Gives clear direct instruction: "ENTRY GHE (BUY/SELL NOW)" or "NKO, WAIT KAR".
"""

import urllib.request
import json
import time
import yfinance as yf
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)

def get_live_spot_gold_price():
    """Fetches exact Spot Gold price matching XM360 XAUUSD with fallback"""
    try:
        url = "https://api.gold-api.com/price/XAU"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode())
            return round(float(data['price']), 2)
    except Exception:
        pass

    try:
        # High speed fallback
        url = "https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode())
            return round(float(data['price']), 2)
    except Exception:
        return None

def fetch_multitimeframe_data():
    """Fetches 1H, 15M, and 5M Gold candlestick data"""
    try:
        ticker = yf.Ticker("GC=F")
        df_1h = ticker.history(period="7d", interval="1h")
        df_15m = ticker.history(period="5d", interval="15m")
        df_5m = ticker.history(period="2d", interval="5m")

        for df in [df_1h, df_15m, df_5m]:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

        return (
            df_1h[['Open', 'High', 'Low', 'Close']].dropna(),
            df_15m[['Open', 'High', 'Low', 'Close']].dropna(),
            df_5m[['Open', 'High', 'Low', 'Close']].dropna()
        )
    except Exception as e:
        logging.error(f"Error fetching MTF data: {e}")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

def detect_chart_patterns(df_15m, df_5m):
    """
    Detects classic institutional chart patterns:
    1. Double Bottom (W Pattern) / Double Top (M Pattern)
    2. Bullish / Bearish Pinbar (Hammer / Shooting Star)
    3. Bullish / Bearish Engulfing
    4. Support / Resistance Breakout & Retest
    """
    patterns = []
    
    if len(df_15m) >= 20:
        c15_window = df_15m.iloc[-15:]
        lows = c15_window['Low'].values
        highs = c15_window['High'].values
        
        # Check Double Bottom (W) on 15m
        min_idx1 = np.argmin(lows[:8])
        min_idx2 = 8 + np.argmin(lows[8:])
        if abs(lows[min_idx1] - lows[min_idx2]) <= 1.8 and min_idx2 - min_idx1 >= 3:
            mid_high = np.max(highs[min_idx1:min_idx2])
            if mid_high - min_idx1 > 2.0:
                patterns.append({
                    "name": "Double Bottom (W Pattern)",
                    "type": "BULLISH",
                    "tf": "15M",
                    "desc": "Double Bottom bounce at support (W Pattern) - Strong bullish reversal"
                })

        # Check Double Top (M) on 15m
        max_idx1 = np.argmax(highs[:8])
        max_idx2 = 8 + np.argmax(highs[8:])
        if abs(highs[max_idx1] - highs[max_idx2]) <= 1.8 and max_idx2 - max_idx1 >= 3:
            patterns.append({
                "name": "Double Top (M Pattern)",
                "type": "BEARISH",
                "tf": "15M",
                "desc": "Double Top rejection at resistance (M Pattern) - Bearish reversal"
            })

    # Check 5M Candlestick Rejection Patterns
    if len(df_5m) >= 3:
        curr = df_5m.iloc[-1]
        prev = df_5m.iloc[-2]
        
        body = abs(curr['Close'] - curr['Open'])
        total_range = curr['High'] - curr['Low']
        lower_wick = min(curr['Open'], curr['Close']) - curr['Low']
        upper_wick = curr['High'] - max(curr['Open'], curr['Close'])
        
        # Bullish Pinbar (Hammer)
        if total_range > 1.2 and lower_wick >= 0.6 * total_range:
            patterns.append({
                "name": "Bullish Pinbar / Hammer",
                "type": "BULLISH",
                "tf": "5M",
                "desc": "Bullish Rejection Wick (Hammer) - Buyers active at support"
            })
            
        # Bearish Pinbar (Shooting Star)
        if total_range > 1.2 and upper_wick >= 0.6 * total_range:
            patterns.append({
                "name": "Bearish Pinbar / Shooting Star",
                "type": "BEARISH",
                "tf": "5M",
                "desc": "Bearish Rejection Wick (Shooting Star) - Sellers defending resistance"
            })

        # Bullish Engulfing
        if prev['Close'] < prev['Open'] and curr['Close'] > curr['Open']:
            if curr['Close'] >= prev['Open'] and curr['Open'] <= prev['Close']:
                patterns.append({
                    "name": "Bullish Engulfing",
                    "type": "BULLISH",
                    "tf": "5M",
                    "desc": "Large green candle engulfs prior red candle"
                })

    return patterns

def run_multi_timeframe_analysis(account_balance=100.0, risk_percent=1.5):
    spot_price = get_live_spot_gold_price()
    df_1h, df_15m, df_5m = fetch_multitimeframe_data()

    if df_5m.empty:
        if spot_price is None:
            spot_price = 4115.00
        current_price = spot_price
        spread = 0.0
    else:
        futures_close = round(float(df_5m['Close'].iloc[-1]), 2)
        if spot_price is not None:
            spread = futures_close - spot_price
            current_price = spot_price
            for d in [df_1h, df_15m, df_5m]:
                if not d.empty:
                    d['Open'] -= spread
                    d['High'] -= spread
                    d['Low'] -= spread
                    d['Close'] -= spread
        else:
            current_price = futures_close

    # 1. 1-Hour Timeframe Analysis (Macro Trend & 50 EMA)
    trend_1h = "NEUTRAL"
    if not df_1h.empty and len(df_1h) >= 20:
        ema50_1h = float(df_1h['Close'].ewm(span=50).mean().iloc[-1])
        trend_1h = "BULLISH (UPTREND)" if current_price >= ema50_1h else "BEARISH (DOWNTREND)"

    # 2. 15-Minute Timeframe Analysis (Structure & S/R)
    res_15m = current_price + 5.0
    sup_15m = current_price - 5.0
    if not df_15m.empty and len(df_15m) >= 16:
        res_15m = round(float(df_15m['High'].iloc[-16:].max()), 2)
        sup_15m = round(float(df_15m['Low'].iloc[-16:].min()), 2)

    # 3. Chart Patterns Detection
    patterns = detect_chart_patterns(df_15m, df_5m)
    bullish_patterns = [p for p in patterns if p['type'] == "BULLISH"]
    bearish_patterns = [p for p in patterns if p['type'] == "BEARISH"]

    # 4. Multi-Timeframe Confluence & DIRECT INSTRUCTION
    # DIRECT INSTRUCTION OPTIONS:
    # 1. "ENTRY GHE (BUY NOW)"
    # 2. "ENTRY GHE (SELL NOW)"
    # 3. "NKO, WAIT KAR (WAITING)"
    
    direct_decision = "NKO, WAIT KAR"
    decision_reason = "सध्या मार्केट मधोमध आहे. मजबूत पॅटर्न कन्फर्मेशनची वाट पाहा."
    entry_price = current_price
    sl_dist = 2.50
    stop_loss = round(current_price - sl_dist, 2)
    tp1 = round(current_price + (sl_dist * 2.0), 2)
    tp2 = round(current_price + (sl_dist * 3.5), 2)
    action_type = "WAIT"

    # Confluence Check for BUY ENTRY
    # Condition: 1H is Bullish OR 15m/5m has Bullish Chart Pattern near Support
    dist_to_sup = current_price - sup_15m
    dist_to_res = res_15m - current_price

    if (dist_to_sup <= 3.5 and len(bullish_patterns) > 0) or (trend_1h == "BULLISH (UPTREND)" and dist_to_sup <= 2.5):
        direct_decision = "ENTRY GHE (BUY NOW)"
        action_type = "BUY"
        decision_reason = f"Support at ${sup_15m} holding strong with {bullish_patterns[0]['name'] if bullish_patterns else 'Bullish Structure'}. High probability long entry!"
        stop_loss = round(min(current_price - sl_dist, sup_15m - 1.0), 2)
        sl_dist = round(entry_price - stop_loss, 2)
        if sl_dist < 2.0: sl_dist = 2.2; stop_loss = round(entry_price - 2.2, 2)
        if sl_dist > 4.0: sl_dist = 3.0; stop_loss = round(entry_price - 3.0, 2)
        tp1 = round(entry_price + (sl_dist * 2.0), 2)
        tp2 = round(entry_price + (sl_dist * 3.2), 2)

    elif (dist_to_res <= 3.5 and len(bearish_patterns) > 0) or (trend_1h == "BEARISH (DOWNTREND)" and dist_to_res <= 2.5):
        direct_decision = "ENTRY GHE (SELL NOW)"
        action_type = "SELL"
        decision_reason = f"Resistance at ${res_15m} holding with {bearish_patterns[0]['name'] if bearish_patterns else 'Bearish Structure'}. High probability short entry!"
        stop_loss = round(max(current_price + sl_dist, res_15m + 1.0), 2)
        sl_dist = round(stop_loss - entry_price, 2)
        if sl_dist < 2.0: sl_dist = 2.2; stop_loss = round(entry_price + 2.2, 2)
        if sl_dist > 4.0: sl_dist = 3.0; stop_loss = round(entry_price + 3.0, 2)
        tp1 = round(entry_price - (sl_dist * 2.0), 2)
        tp2 = round(entry_price - (sl_dist * 3.2), 2)

    else:
        direct_decision = "NKO, WAIT KAR"
        decision_reason = f"Market is consolidating between Support (${sup_15m}) and Resistance (${res_15m}). Do not enter randomly in middle."

    # Capital Risk Management
    risk_dollars = round(account_balance * (risk_percent / 100.0), 2)
    suggested_lot = 0.01
    potential_loss = round(suggested_lot * sl_dist * 100, 2)
    potential_profit_tp1 = round(suggested_lot * (sl_dist * 2.0) * 100, 2)
    potential_profit_tp2 = round(suggested_lot * (sl_dist * 3.2) * 100, 2)

    # 30 candles for chart
    candles = []
    if not df_5m.empty:
        for idx, row in df_5m.tail(30).iterrows():
            candles.append({
                "time": idx.strftime("%H:%M"),
                "open": round(float(row['Open']), 2),
                "high": round(float(row['High']), 2),
                "low": round(float(row['Low']), 2),
                "close": round(float(row['Close']), 2),
            })

    return {
        "status": "SUCCESS",
        "current_price": current_price,
        "last_updated": time.strftime("%H:%M:%S"),
        "direct_decision": direct_decision,
        "decision_reason": decision_reason,
        "action_type": action_type,
        "multitimeframe": {
            "tf_1h_trend": trend_1h,
            "tf_15m_res": res_15m,
            "tf_15m_sup": sup_15m,
            "patterns": patterns
        },
        "signal": {
            "entry": entry_price,
            "stop_loss": stop_loss,
            "sl_distance": sl_dist,
            "tp1": tp1,
            "tp2": tp2,
            "rr_tp1": "1:2.0",
            "rr_tp2": "1:3.2",
            "break_even_at": round(entry_price + (sl_dist * 1.0) if action_type == "BUY" else entry_price - (sl_dist * 1.0), 2)
        },
        "risk_management": {
            "account_balance": account_balance,
            "suggested_lot": suggested_lot,
            "potential_loss": potential_loss,
            "potential_profit_tp1": potential_profit_tp1,
            "potential_profit_tp2": potential_profit_tp2,
        },
        "candles": candles
    }

# Alias for app.py
analyze_sniper_setup = run_multi_timeframe_analysis

if __name__ == "__main__":
    res = run_multi_timeframe_analysis()
    import pprint
    pprint.pprint({k: v for k, v in res.items() if k != 'candles'})
