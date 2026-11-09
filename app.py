"""
FastAPI Server for Gold Sniper Pro (XAUUSD Pinpoint Strategy & Risk Guardian)
"""

import os
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from analyzer import analyze_sniper_setup

app = FastAPI(title="Gold Sniper Pro - XAUUSD Guardian")

# Ensure static folder exists
os.makedirs("static", exist_ok=True)

@app.get("/api/status")
def get_status(balance: float = Query(100.0), risk: float = Query(1.5)):
    """Fetch current market analysis and trade signals"""
    try:
        data = analyze_sniper_setup(account_balance=balance, risk_percent=risk)
        return JSONResponse(content=data)
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})

@app.get("/api/demo_sniper_setup")
def get_demo_sniper_setup(balance: float = Query(100.0), risk: float = Query(1.5)):
    """
    Returns an active high-probability Institutional Sniper Setup example
    so the user can immediately learn and practice trade entry and risk calculation.
    """
    try:
        data = analyze_sniper_setup(account_balance=balance, risk_percent=risk)
        cur_price = data.get("current_price", 2732.50)
        
        # Calculate simulated high-probability sniper long setup around current price
        entry = round(cur_price, 2)
        sl = round(entry - 2.80, 2)
        sl_dist = 2.80
        tp1 = round(entry + (sl_dist * 2.0), 2)
        tp2 = round(entry + (sl_dist * 3.5), 2)
        
        risk_dollars = round(balance * (risk / 100.0), 2)
        # Gold standard lot: $1 move = $100 per 1.0 lot -> $1 per 0.01 lot
        suggested_lot = max(0.01, round(risk_dollars / (sl_dist * 100), 2))
        
        data["has_signal"] = True
        data["signal"] = {
            "type": "BUY / LONG (SNIPER ENTRY)",
            "action": "BUY MARKET / BUY LIMIT on XM360",
            "entry": entry,
            "stop_loss": sl,
            "sl_distance": sl_dist,
            "tp1": tp1,
            "tp2": tp2,
            "rr_tp1": "1:2.0",
            "rr_tp2": "1:3.5",
            "pattern": "Asian Low Sweep + Bullish FVG Retest",
            "confidence": "HIGH (A+ Institutional Sniper Setup)"
        }
        data["risk_management"]["suggested_lot"] = suggested_lot
        data["risk_management"]["potential_loss"] = round(suggested_lot * sl_dist * 100, 2)
        data["risk_management"]["potential_profit_tp1"] = round(suggested_lot * (sl_dist * 2.0) * 100, 2)
        data["risk_management"]["potential_profit_tp2"] = round(suggested_lot * (sl_dist * 3.5) * 100, 2)
        
        return JSONResponse(content=data)
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_index():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
