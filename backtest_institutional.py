"""
Institutional XAUUSD Sniper Backtester - Enhanced with Session & Trend Filters
"""

import yfinance as yf
import pandas as pd
import numpy as np

def run_institutional_backtest():
    print("=" * 65)
    print("   INSTITUTIONAL XAUUSD SNIPER - WITH SESSION & TREND FILTERS")
    print("=" * 65)
    
    ticker = yf.Ticker("GC=F")
    df = ticker.history(period="60d", interval="5m")
    if df.empty:
        ticker = yf.Ticker("XAUUSD=X")
        df = ticker.history(period="60d", interval="5m")
        
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
        
    df = df[['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
    
    # 50 EMA and 200 EMA for Higher Timeframe Confluence
    df['EMA50'] = df['Close'].ewm(span=50).mean()
    df['EMA200'] = df['Close'].ewm(span=200).mean()
    
    trades = []
    initial_balance = 100.0
    balance = initial_balance
    
    in_trade = False
    trade_type = None
    entry_price = 0.0
    sl_price = 0.0
    tp1_price = 0.0
    trade_lot = 0.01
    be_moved = False
    
    # Filter: Track daily trades (Max 2 trades per day to avoid overtrading)
    current_day = None
    daily_trades_count = 0
    
    for i in range(200, len(df)):
        c_time = df.index[i]
        c_open = df['Open'].iloc[i]
        c_high = df['High'].iloc[i]
        c_low = df['Low'].iloc[i]
        c_close = df['Close'].iloc[i]
        
        # Check day reset
        candle_day = c_time.date()
        if candle_day != current_day:
            current_day = candle_day
            daily_trades_count = 0
            
        # Manage open trade
        if in_trade:
            if trade_type == "BUY":
                # Move to Break-Even at 50% distance to TP
                if c_high >= entry_price + (tp1_price - entry_price) * 0.5 and not be_moved:
                    sl_price = entry_price
                    be_moved = True
                    
                if c_high >= tp1_price:
                    profit = round(trade_lot * (tp1_price - entry_price) * 100, 2)
                    balance += profit
                    trades.append({"time": str(c_time), "type": "BUY", "result": "WIN", "profit": profit, "balance": round(balance, 2)})
                    in_trade = False
                    continue
                elif c_low <= sl_price:
                    if be_moved:
                        trades.append({"time": str(c_time), "type": "BUY", "result": "BREAK-EVEN", "profit": 0.0, "balance": round(balance, 2)})
                    else:
                        loss = round(trade_lot * (entry_price - sl_price) * 100, 2)
                        balance -= loss
                        trades.append({"time": str(c_time), "type": "BUY", "result": "LOSS", "profit": -loss, "balance": round(balance, 2)})
                    in_trade = False
                    continue

            elif trade_type == "SELL":
                if c_low <= entry_price - (entry_price - tp1_price) * 0.5 and not be_moved:
                    sl_price = entry_price
                    be_moved = True
                    
                if c_low <= tp1_price:
                    profit = round(trade_lot * (entry_price - tp1_price) * 100, 2)
                    balance += profit
                    trades.append({"time": str(c_time), "type": "SELL", "result": "WIN", "profit": profit, "balance": round(balance, 2)})
                    in_trade = False
                    continue
                elif c_high >= sl_price:
                    if be_moved:
                        trades.append({"time": str(c_time), "type": "SELL", "result": "BREAK-EVEN", "profit": 0.0, "balance": round(balance, 2)})
                    else:
                        loss = round(trade_lot * (sl_price - entry_price) * 100, 2)
                        balance -= loss
                        trades.append({"time": str(c_time), "type": "SELL", "result": "LOSS", "profit": -loss, "balance": round(balance, 2)})
                    in_trade = False
                    continue

        # Look for New High-Quality Entry
        if not in_trade and daily_trades_count < 2:
            # FILTER 1: Session Timing (Only London 07:00-11:00 UTC & NY 13:00-17:00 UTC)
            hour_utc = c_time.hour
            is_london = (7 <= hour_utc <= 11)
            is_newyork = (13 <= hour_utc <= 17)
            if not (is_london or is_newyork):
                continue
                
            # FILTER 2: Trend Confluence
            ema50 = df['EMA50'].iloc[i]
            ema200 = df['EMA200'].iloc[i]
            
            # Lookback for key liquidity sweep (40 candles)
            window = df.iloc[i-40:i]
            swing_high = window['High'].max()
            swing_low = window['Low'].min()
            
            prev = df.iloc[i-1]
            
            # High-Quality Bullish Setup:
            # 1. Price is in overall Uptrend (EMA50 > EMA200)
            # 2. Sweeps previous swing low and closes with strong green hammer/rejection wick
            if ema50 > ema200:
                if prev['Low'] <= swing_low and prev['Close'] > prev['Low'] + (prev['High'] - prev['Low']) * 0.6:
                    entry_price = round(float(c_open), 2)
                    sl_price = round(float(prev['Low']) - 1.0, 2)
                    sl_dist = round(entry_price - sl_price, 2)
                    
                    if 1.5 <= sl_dist <= 3.8:
                        in_trade = True
                        trade_type = "BUY"
                        tp1_price = round(entry_price + (sl_dist * 2.5), 2) # 1:2.5 R:R
                        daily_trades_count += 1
                        be_moved = False
                        continue

            # High-Quality Bearish Setup:
            # 1. Price is in overall Downtrend (EMA50 < EMA200)
            # 2. Sweeps previous swing high and closes with strong shooting star/rejection wick
            if ema50 < ema200:
                if prev['High'] >= swing_high and prev['Close'] < prev['High'] - (prev['High'] - prev['Low']) * 0.6:
                    entry_price = round(float(c_open), 2)
                    sl_price = round(float(prev['High']) + 1.0, 2)
                    sl_dist = round(sl_price - entry_price, 2)
                    
                    if 1.5 <= sl_dist <= 3.8:
                        in_trade = True
                        trade_type = "SELL"
                        tp1_price = round(entry_price - (sl_dist * 2.5), 2) # 1:2.5 R:R
                        daily_trades_count += 1
                        be_moved = False
                        continue

    print("\n" + "=" * 65)
    print("            FILTERED INSTITUTIONAL BACKTEST RESULTS")
    print("=" * 65)
    
    if not trades:
        print("No trades matched strict filters.")
        return
        
    tdf = pd.DataFrame(trades)
    total = len(tdf)
    wins = len(tdf[tdf['result'] == "WIN"])
    be = len(tdf[tdf['result'] == "BREAK-EVEN"])
    losses = len(tdf[tdf['result'] == "LOSS"])
    net_pnl = round(tdf['profit'].sum(), 2)
    win_rate = round((wins / total) * 100, 1)
    
    print(f"Starting Capital         : ${initial_balance:.2f}")
    print(f"Ending Capital           : ${balance:.2f}")
    print(f"Net Profit / Loss        : {'+$' if net_pnl >= 0 else '-$'}{abs(net_pnl):.2f} ({(net_pnl/initial_balance)*100:.1f}%)")
    print(f"Total High-Grade Trades  : {total} (Disciplined: ~1 trade per 2 days)")
    print(f"Winning Trades (TP)      : {wins} ({win_rate}%)")
    print(f"Break-Even Trades (0 loss): {be} (Capital Saved)")
    print(f"Losing Trades (SL)       : {losses}")
    print("-" * 65)
    print("LAST 6 INSTITUTIONAL TRADES:")
    print(tdf.tail(6).to_string(index=False))
    print("=" * 65)

if __name__ == "__main__":
    run_institutional_backtest()
