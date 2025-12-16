import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
import time
from src.database import DB_PATH

def get_data(minutes=60):
    import sqlite3
    conn = sqlite3.connect(DB_PATH)
    cutoff = time.time() - (minutes * 60)
    query = f"SELECT * FROM trades WHERE timestamp > {cutoff}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    if df.empty: return pd.DataFrame()
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
    return df

def process_market_data(df, timeframe='1T', window_size=30):
    df['symbol'] = df['symbol'].str.upper()
    df_pivot = df.pivot_table(index='timestamp', columns='symbol', values='price', aggfunc='last')
    df_resampled = df_pivot.resample(timeframe).last().ffill().dropna()
    
    if 'BTCUSDT' not in df_resampled.columns or 'ETHUSDT' not in df_resampled.columns:
        return df_resampled, 0, None
    
    # 1. Hedge Ratio (OLS)
    Y = df_resampled['ETHUSDT']
    X = df_resampled['BTCUSDT']
    X_const = sm.add_constant(X)
    
    if len(Y) < window_size: return df_resampled, 0, None

    try:
        model = sm.OLS(Y, X_const).fit()
        hedge_ratio = model.params.get('BTCUSDT', 0)
    except:
        hedge_ratio = 0
    
    # 2. Spread
    df_resampled['spread'] = df_resampled['ETHUSDT'] - (hedge_ratio * df_resampled['BTCUSDT'])
    
    # 3. Z-Score
    rolling_mean = df_resampled['spread'].rolling(window=window_size).mean()
    rolling_std = df_resampled['spread'].rolling(window=window_size).std()
    df_resampled['z_score'] = (df_resampled['spread'] - rolling_mean) / rolling_std
    
    # 4. Rolling Correlation (NEW REQUIREMENT)
    df_resampled['correlation'] = df_resampled['BTCUSDT'].rolling(window=window_size).corr(df_resampled['ETHUSDT'])

    # 5. ADF Test
    adf_pvalue = None
    if len(df_resampled) > 50:
        try:
            adf_result = adfuller(df_resampled['spread'].values, autolag='AIC')
            adf_pvalue = adf_result[1]
        except:
            pass

    return df_resampled, hedge_ratio, adf_pvalue