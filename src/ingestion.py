import asyncio
import json
import sqlite3
import time
import os
import sys
from websockets import connect, ConnectionClosed

# --- IMPORTS FIX ---
# Handle imports whether run as script or module
try:
    from src.database import DB_PATH, init_db
except ModuleNotFoundError:
    # If run directly, add parent dir to path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    sys.path.append(parent_dir)
    from src.database import DB_PATH, init_db

# Binance WebSocket URL (Streams for BTC and ETH)
BINANCE_WS_URL = "wss://stream.binance.com:9443/stream?streams=btcusdt@trade/ethusdt@trade"

def save_trade(trade_data):
    """Parses WS message and saves to SQLite"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        data = trade_data['data']
        
        # 'E': Event time, 's': Symbol, 'p': Price, 'q': Quantity
        timestamp = data['E'] / 1000.0
        symbol = data['s']
        price = float(data['p'])
        volume = float(data['q'])
        
        c.execute("INSERT INTO trades VALUES (?, ?, ?, ?)", (timestamp, symbol, price, volume))
        conn.commit()
        conn.close()
        print(f"Saved {symbol} at {price}")
    except Exception as e:
        print(f"Error saving data: {e}")

async def listen():
    """Connects to Binance with auto-reconnect logic"""
    print(f"Starting ingestion engine...")
    print(f"Database: {DB_PATH}")

    while True:  # <--- SUPER IMPORTANT: The Reconnection Loop
        try:
            # ping_interval=None disables the strict "keepalive" check that was crashing your script
            async with connect(BINANCE_WS_URL, ping_interval=None) as websocket:
                print("✅ Connected to Binance WebSocket.")
                while True:
                    message = await websocket.recv()
                    data = json.loads(message)
                    save_trade(data)
                    
        except ConnectionClosed:
            print("⚠️ Connection lost. Reconnecting in 2 seconds...")
            await asyncio.sleep(2)
        except Exception as e:
            print(f"❌ Error: {e}. Reconnecting in 5 seconds...")
            await asyncio.sleep(5)

if __name__ == "__main__":
    # Ensure DB exists
    init_db()
    
    # Start the infinite loop
    try:
        asyncio.run(listen())
    except KeyboardInterrupt:
        print("Stopped by user.")