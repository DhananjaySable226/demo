"""
XAUUSD Sniper Strategy - Quantitative Backtester
Tests Institutional SMC Pinpoint Strategy on Historical 5M Data
"""

import yfinance as yf
import pandas as pd
import numpy as np

def run_backtest():
    print("=" * 65)
    print("      XAUUSD (GOLD) SNIPER STRATEGY - BACKTEST ENGINE")
    print("=" * 65)
    print("1. Fetching historical 5-minute Gold data...")
    
    ticker = yf.Ticker("GC=F")
    df = ticker.history(period="60d", interval="5m")
    if df.empty:
        ticker = yf.Ticker("XAUUSD=X")
        df = ticker.history(period="60d", interval="5m")
        
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
        
    df = df[['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
    print(f"Total 5-min Candles Loaded: {len(df)}")
    
    # EMA for Trend Filter
    df['EMA20'] = df['Close'].ewm(span=20).mean()
    df['EMA50'] = df['Close'].ewm(span=50).mean()
    
    trades = []
    initial_balance = 100.0  # $100 starting capital
    balance = initial_balance
    risk_per_trade_pct = 0.015 # 1.5% Risk ($1.50 on $100)
    
    # Track open trade
    in_trade = False
    trade_type = None
    entry_price = 0.0
    sl_price = 0.0
    tp1_price = 0.0
    tp2_price = 0.0
    trade_lot = 0.01
    entry_time = None
    be_moved = False
    
    print("\n2. Scanning for Pinpoint Sniper Setups (Sweeps + Rejections)...")
    
    for i in range(50, len(df)):
        c_time = df.index[i]
        c_open = df['Open'].iloc[i]
        c_high = df['High'].iloc[i]
        c_low = df['Low'].iloc[i]
        c_close = df['Close'].iloc[i]
        
        # If currently in a trade, check SL / TP / Break-Even
        if in_trade:
            if trade_type == "BUY":
                # Check Break-Even trigger (when price hits 50% distance to TP1)
                halfway = entry_price + (tp1_price - entry_price) * 0.5
                if c_high >= halfway and not be_moved:
                    sl_price = entry_price # Move SL to Cost (Zero Loss!)
                    be_moved = True
                    
                # Check Take Profit
                if c_high >= tp1_price:
                    profit = round(trade_lot * (tp1_price - entry_price) * 100, 2)
                    balance += profit
                    trades.append({
                        "time": str(c_time),
                        "type": "BUY",
                        "result": "WIN (TP1 HIT)",
                        "profit": profit,
                        "balance": round(balance, 2)
                    })
                    in_trade = False
                    continue
                # Check Stop Loss
                elif c_low <= sl_price:
                    if be_moved:
                        # Break-even exit
                        trades.append({
                            "time": str(c_time),
                            "type": "BUY",
                            "result": "BREAK-EVEN (0 LOSS)",
                            "profit": 0.0,
                            "balance": round(balance, 2)
                        })
                    else:
                        loss = round(trade_lot * (entry_price - sl_price) * 100, 2)
                        balance -= loss
                        trades.append({
                            "time": str(c_time),
                            "type": "BUY",
                            "result": "LOSS",
                            "profit": -loss,
                            "balance": round(balance, 2)
                        })
                    in_trade = False
                    continue

            elif trade_type == "SELL":
                halfway = entry_price - (entry_price - tp1_price) * 0.5
                if c_low <= halfway and not be_moved:
                    sl_price = entry_price
                    be_moved = True
                    
                if c_low <= tp1_price:
                    profit = round(trade_lot * (entry_price - tp1_price) * 100, 2)
                    balance += profit
                    trades.append({
                        "time": str(c_time),
                        "type": "SELL",
                        "result": "WIN (TP1 HIT)",
                        "profit": profit,
                        "balance": round(balance, 2)
                    })
                    in_trade = False
                    continue
                elif c_high >= sl_price:
                    if be_moved:
                        trades.append({
                            "time": str(c_time),
                            "type": "SELL",
                            "result": "BREAK-EVEN (0 LOSS)",
                            "profit": 0.0,
                            "balance": round(balance, 2)
                        })
                    else:
                        loss = round(trade_lot * (sl_price - entry_price) * 100, 2)
                        balance -= loss
                        trades.append({
                            "time": str(c_time),
                            "type": "SELL",
                            "result": "LOSS",
                            "profit": -loss,
                            "balance": round(balance, 2)
                        })
                    in_trade = False
                    continue

        # Look for new Setup if not in trade
        if not in_trade:
            # Check last 20 candles swing
            window = df.iloc[i-20:i]
            swing_high = window['High'].max()
            swing_low = window['Low'].min()
            
            # Setup A: Bullish Liquidity Sweep & Strong Close Rejection
            prev_candle = df.iloc[i-1]
            if prev_candle['Low'] <= swing_low and prev_candle['Close'] > prev_candle['Low'] + (prev_candle['High'] - prev_candle['Low']) * 0.5:
                # Long Pinpoint Entry
                entry_price = round(float(c_open), 2)
                sl_price = round(float(prev_candle['Low']) - 1.2, 2)
                sl_dist = round(entry_price - sl_price, 2)
                
                if 1.5 <= sl_dist <= 4.0:
                    in_trade = True
                    trade_type = "BUY"
                    tp1_price = round(entry_price + (sl_dist * 2.2), 2)
                    tp2_price = round(entry_price + (sl_dist * 3.5), 2)
                    trade_lot = 0.01
                    be_moved = False
                    entry_time = str(c_time)
                    continue

            # Setup B: Bearish Liquidity Sweep & Strong Close Rejection
            if prev_candle['High'] >= swing_high and prev_candle['Close'] < prev_candle['High'] - (prev_candle['High'] - prev_candle['Low']) * 0.5:
                entry_price = round(float(c_open), 2)
                sl_price = round(float(prev_candle['High']) + 1.2, 2)
                sl_dist = round(sl_price - entry_price, 2)
                
                if 1.5 <= sl_dist <= 4.0:
                    in_trade = True
                    trade_type = "SELL"
                    tp1_price = round(entry_price - (sl_dist * 2.2), 2)
                    tp2_price = round(entry_price - (sl_dist * 3.5), 2)
                    trade_lot = 0.01
                    be_moved = False
                    entry_time = str(c_time)
                    continue

    print("\n" + "=" * 65)
    print("                    BACKTEST RESULTS SUMMARY")
    print("=" * 65)
    
    if not trades:
        print("No trades found in test period.")
        return
        
    trades_df = pd.DataFrame(trades)
    total_trades = len(trades_df)
    wins = len(trades_df[trades_df['result'] == "WIN (TP1 HIT)"])
    losses = len(trades_df[trades_df['result'] == "LOSS"])
    break_evens = len(trades_df[trades_df['result'] == "BREAK-EVEN (0 LOSS)"])
    
    total_profit = round(trades_df['profit'].sum(), 2)
    win_rate = round((wins / total_trades) * 100, 1)
    
    print(f"Starting Capital       : ${initial_balance:.2f}")
    print(f"Ending Capital         : ${balance:.2f}")
    print(f"Net Profit / Loss      : {'+$' if total_profit >= 0 else '-$'}{abs(total_profit):.2f} ({(total_profit/initial_balance)*100:.1f}%)")
    print(f"Total Trades Taken     : {total_trades}")
    print(f"Winning Trades (TP)    : {wins} ({win_rate}%)")
    print(f"Break-Even Trades (0)  : {break_evens} (Protected Capital)")
    print(f"Losing Trades (SL)     : {losses}")
    print("-" * 65)
    print("SAMPLE RECENT TRADES:")
    print(trades_df.tail(8).to_string(index=False))
    print("=" * 65)

if __name__ == "__main__":
    run_backtest()
