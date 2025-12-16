import sqlite3

DB_PATH = 'data/market_data.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Create table for tick data
    c.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            timestamp REAL,
            symbol TEXT,
            price REAL,
            volume REAL
        )
    ''')
    # Create an index on timestamp for fast querying later
    c.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON trades(timestamp)')
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")