# Gold Sniper Pro (XAUUSD Multi-Timeframe Institutional Engine)

Gold Sniper Pro is an institutional-grade Forex trading & analysis engine designed specifically for **XAUUSD (Gold)** on platforms like **XM / XM360**.

It performs Multi-Timeframe Analysis (1H, 15M, 5M) combined with Smart Money Concepts (SMC) and Chart Pattern recognition to deliver direct, unambiguous trade decisions:
- 🟢 **ENTRY GHE (BUY NOW)**
- 🔴 **ENTRY GHE (SELL NOW)**
- ⏸️ **NKO, WAIT KAR (WAIT)**

---

## 🚀 Key Features

1. **Multi-Timeframe Engine (MTF):**
   - **1-Hour (1H):** Determines overarching trend bias (Bullish / Bearish).
   - **15-Minute (15M):** Identifies institutional Support / Resistance zones and major chart patterns (Double Bottom/Top).
   - **5-Minute (5M):** Pinpoint trigger candles (Rejection Pinbars, Hammers, Engulfing).

2. **Live Spot Price Feed:**
   - Real-time Spot Gold price feed directly matching broker quotes (XM360 XAUUSD).
   - Automatic spread adjustment between Spot Gold and Futures contracts.

3. **Capital Guardian & Zero-Loss Protection:**
   - **Tight Stop Loss:** Minimized risk ($2.00 - $3.00 max).
   - **High Risk-to-Reward:** 1:2.0 (TP1) and 1:3.2 (TP2).
   - **Break-Even Rule:** Automatic guidance to shift Stop Loss to Entry price as soon as price moves +1R in profit.
   - **Lot Size Calculator:** Automatically suggests safe 0.01 lot sizing based on account equity.

---

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/DhananjaySable226/demo.git
   cd demo
   ```

2. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn pandas yfinance requests
   ```

3. **Launch the Application:**
   - **Option A (Web Dashboard):** Double-click `run_sniper.bat` or run:
     ```bash
     python -m uvicorn app:app --host 127.0.0.1 --port 8000
     ```
     Open `http://127.0.0.1:8000` in your web browser.

   - **Option B (Terminal Scanner with Audio Alerts):** Double-click `START_SNIPER.bat` or run:
     ```bash
     python sniper_signal.py
     ```

---

## 📁 Project Structure

```
demo/
├── analyzer.py                 # Multi-timeframe strategy engine & pattern scanner
├── app.py                      # FastAPI server
├── static/
│   └── index.html              # Responsive trading dashboard (Dark theme)
├── sniper_signal.py            # Standalone terminal scanner with sound alerts
├── backtest_institutional.py   # Historical backtest engine (60-day testing)
├── run_sniper.bat              # One-click dashboard launcher
├── START_SNIPER.bat            # One-click terminal scanner launcher
└── README.md                   # Documentation
```

---

## ⚠️ Risk Disclaimer
Trading Forex and Gold (XAUUSD) involves substantial risk of loss. Always practice risk management, never risk more than 1-2% of your account per trade, and thoroughly test strategies on a Demo Account before trading with real capital.
