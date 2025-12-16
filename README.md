# ⚡ Real-Time Statistical Arbitrage Dashboard

A full-stack quantitative application that streams real-time crypto data, calculates statistical arbitrage signals (Pairs Trading), and visualizes opportunities in a live dashboard.

## 🚀 Key Features
* **Real-Time Ingestion:** Connects to Binance WebSocket (BTCUSDT & ETHUSDT).
* **Quant Analytics:** Calculates Hedge Ratio (OLS), Spread, and Z-Score in real-time.
* **Dynamic Resampling:** Supports 1-Second to 5-Minute timeframe aggregation.
* **Alerting:** Visual cues when Z-Score crosses +/- 2.0 thresholds.

## 🛠 Tech Stack
* **Backend:** Python, SQLite, Websockets, Pandas, Numpy.
* **Frontend:** Streamlit, Plotly.
* **Math:** Statsmodels (OLS Regression), Rolling Statistics.

## 🏃 How to Run

1.  **Install Dependencies:**
    ```bash
    pip install streamlit pandas numpy plotly websockets statsmodels
    ```

2.  **Start Data Ingestion (Terminal 1):**
    ```bash
    python src/ingestion.py
    ```
    *Wait 10 seconds for data to buffer.*

3.  **Launch Dashboard (Terminal 2):**
    ```bash
    streamlit run app.py
    ```
4. **Architecture Diagram**

![Architecture](docs/architecture.png)


## 🤖 AI Usage Transparency Statement
In accordance with the assignment guidelines, I utilized AI tools (ChatGPT/Gemini) to expedite the development process.
* **Boilerplate Code:** Used AI to generate the initial WebSocket connection template and Streamlit UI layout.
* **Debugging:** Used AI to resolve `ModuleNotFoundError` issues regarding Python package imports.
* **Logic Verification:** Verified the OLS regression implementation and Pandas resampling logic using AI to ensure statistical accuracy.
All architectural decisions, database schema designs, and final integration logic were reviewed and finalized manually.

## 🧠 Methodology
We use a **Pairs Trading** strategy based on Mean Reversion:
1.  **Hedge Ratio:** Calculated using Ordinary Least Squares (OLS) regression on the last 60 data points.
2.  **Spread:** `Spread = Price_ETH - (Hedge_Ratio * Price_BTC)`
3.  **Z-Score:** Standardizes the spread to detect statistical anomalies.
    * **Signal:** Z > 2 (Sell Spread), Z < -2 (Buy Spread).
