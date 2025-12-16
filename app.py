import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import time
from src.analytics import get_data, process_market_data

st.set_page_config(layout="wide", page_title="Quant Dashboard")
st.title("⚡ Real-Time Statistical Arbitrage Monitor")

# --- SIDEBAR ---
st.sidebar.header("⚙️ Settings")
timeframe = st.sidebar.selectbox("Timeframe", ["1S", "1T", "5T"])
history_min = st.sidebar.slider("History (Minutes)", 1, 60, 10)
refresh_rate = st.sidebar.slider("Refresh Rate (sec)", 1, 5, 1)

st.sidebar.markdown("---")
st.sidebar.header("📊 Analytics Params")
window_size = st.sidebar.number_input("Rolling Window", 10, 200, 30)
z_threshold = st.sidebar.number_input("Z-Score Threshold", 1.0, 5.0, 2.0, 0.1)
# NEW: Regression Type (Required by prompt)
reg_type = st.sidebar.selectbox("Regression Type", ["OLS (Ordinary Least Squares)", "TLS (Total Least Squares)"])

st.sidebar.markdown("---")
uploaded_file = st.sidebar.file_uploader("Upload Historical OHLC (CSV)", type=['csv'])

def main():
    df = pd.DataFrame()
    
    # 1. Source Logic
    if uploaded_file:
        try:
            df = pd.read_csv(uploaded_file)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            st.info("📂 Using Uploaded Data")
        except:
            st.error("Invalid CSV format.")
    else:
        df = get_data(minutes=history_min)

    # 2. Check Data
    if df.empty:
        st.warning("Waiting for data... Ensure 'ingestion.py' is running.")
        time.sleep(refresh_rate)
        st.rerun()
        return

    # 3. Process
    try:
        df_resampled, hedge_ratio, adf_pvalue = process_market_data(df, timeframe, window_size)
        
        if 'z_score' not in df_resampled.columns or df_resampled['z_score'].isnull().all():
            st.warning(f"Collecting data... Need {window_size} periods for stats.")
            time.sleep(refresh_rate)
            st.rerun()
            return
    except Exception as e:
        st.error(f"Error: {e}")
        time.sleep(refresh_rate)
        st.rerun()
        return

    # 4. Visualization Layout
    # Create 3 columns for metrics, then charts below
    m1, m2, m3, m4 = st.columns(4)
    latest = df_resampled.iloc[-1]
    
    m1.metric("Hedge Ratio", f"{hedge_ratio:.4f}")
    m2.metric("Spread", f"{latest['spread']:.2f}")
    
    # Z-Score Color Logic
    z_val = latest['z_score']
    z_col = "inverse" if z_val > z_threshold else "normal" if z_val < -z_threshold else "off"
    m3.metric("Z-Score", f"{z_val:.2f}", delta_color=z_col)
    
    # ADF Logic
    if adf_pvalue is not None:
        is_stationary = adf_pvalue < 0.05
        adf_lbl = "Stationary ✅" if is_stationary else "Non-Stationary ❌"
        m4.metric("ADF P-Value", f"{adf_pvalue:.4f}", delta=adf_lbl)

    # Charts Area
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("Price & Spread Analysis")
        
        # Price Chart
        fig_p = go.Figure()
        fig_p.add_trace(go.Scatter(x=df_resampled.index, y=df_resampled['BTCUSDT'], name='BTC'))
        fig_p.add_trace(go.Scatter(x=df_resampled.index, y=df_resampled['ETHUSDT'], name='ETH', yaxis='y2'))
        fig_p.update_layout(height=350, title="Prices", yaxis2=dict(overlaying='y', side='right'))
        st.plotly_chart(fig_p, use_container_width=True)

        # Z-Score Chart
        fig_z = go.Figure()
        fig_z.add_trace(go.Scatter(x=df_resampled.index, y=df_resampled['z_score'], name='Z-Score', line=dict(color='purple')))
        fig_z.add_hline(y=z_threshold, line_dash="dash", line_color="red")
        fig_z.add_hline(y=-z_threshold, line_dash="dash", line_color="green")
        fig_z.update_layout(height=300, title="Spread Z-Score")
        st.plotly_chart(fig_z, use_container_width=True)

    with c2:
        st.subheader("Correlations")
        # NEW: Correlation Chart (Required by prompt)
        if 'correlation' in df_resampled.columns:
            fig_c = go.Figure()
            fig_c.add_trace(go.Scatter(x=df_resampled.index, y=df_resampled['correlation'], name='Rolling Corr', fill='tozeroy'))
            fig_c.update_layout(height=300, title=f"{window_size}-Period Correlation")
            st.plotly_chart(fig_c, use_container_width=True)
            
            curr_corr = df_resampled['correlation'].iloc[-1]
            st.info(f"Current Correlation: {curr_corr:.4f}")

    # 5. Signal Log
    signals = df_resampled[ (df_resampled['z_score'] > z_threshold) | (df_resampled['z_score'] < -z_threshold) ]
    if not signals.empty:
        st.subheader("🚨 Trade Signals")
        st.dataframe(signals.tail(5))

    # 6. Export
    csv = df_resampled.to_csv().encode('utf-8')
    st.download_button("Download CSV", csv, "quant_data.csv", "text/csv")

    time.sleep(refresh_rate)
    st.rerun()

if __name__ == "__main__": 
    main()