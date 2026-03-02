import streamlit as st
import yfinance as yf
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(page_title="Stock AI Dashboard", layout="wide")

st.title("📊 Advanced Stock Dashboard")

# -------------------------------
# Sidebar Inputs
# -------------------------------
st.sidebar.header("Stock Settings")

company_map = {
    "Apple": "AAPL",
    "Google": "GOOGL",
    "Tesla": "TSLA",
    "Amazon": "AMZN",
    "Microsoft": "MSFT"
}

company_name = st.sidebar.selectbox(
    "Select Company",
    list(company_map.keys())
)

ticker = company_map[company_name]

start_date = st.sidebar.date_input("Start Date", date(2024, 1, 1))
end_date = st.sidebar.date_input("End Date", date(2025, 1, 1))

# -------------------------------
# Session Fix for Yahoo Finance
# -------------------------------
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})

# -------------------------------
# Download Data
# -------------------------------
@st.cache_data
def load_data(ticker, start_date, end_date):
    try:
        data = yf.download(
            ticker,
            start=start_date,
            end=end_date,
            session=session,
            progress=False,
            threads=False
        )

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        return data

    except Exception as e:
        st.error(f"Data download error: {e}")
        return pd.DataFrame()

# -------------------------------
# Load Stock Data
# -------------------------------
data = load_data(ticker, start_date, end_date)

if not data.empty:

    close = data["Close"]
    high = data["High"]
    low = data["Low"]
    volume = data["Volume"]

    start_price = float(close.iloc[0])
    end_price = float(close.iloc[-1])
    total_return = ((end_price - start_price) / start_price) * 100

    highest_price = float(high.max())
    lowest_price = float(low.min())
    avg_close = float(close.mean())

    # -------------------------------
    # Metrics Dashboard
    # -------------------------------
    st.subheader(f"{company_name} Stock Metrics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Return", f"{total_return:.2f}%")
    col2.metric("Highest Price", f"${highest_price:.2f}")
    col3.metric("Lowest Price", f"${lowest_price:.2f}")
    col4.metric("Average Close", f"${avg_close:.2f}")

    st.markdown("---")

    # -------------------------------
    # Price Chart
    # -------------------------------
    st.subheader("Price Trend")

    fig1, ax1 = plt.subplots()
    ax1.plot(close)
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Price")
    ax1.set_title(f"{company_name} Closing Price")

    st.pyplot(fig1)

    # -------------------------------
    # Moving Average Chart
    # -------------------------------
    st.subheader("Moving Average Analysis")

    ma50 = close.rolling(50).mean()
    ma200 = close.rolling(200).mean()

    fig2, ax2 = plt.subplots()
    ax2.plot(close, label="Close")
    ax2.plot(ma50, label="50 MA")
    ax2.plot(ma200, label="200 MA")
    ax2.legend()

    st.pyplot(fig2)

    # -------------------------------
    # Volume Chart
    # -------------------------------
    st.subheader("Trading Volume")

    fig3, ax3 = plt.subplots()
    ax3.bar(data.index, volume)

    st.pyplot(fig3)

else:
    st.warning("No data found. Try another date range or ticker.")
