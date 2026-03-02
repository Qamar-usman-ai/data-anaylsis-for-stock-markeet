import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

st.set_page_config(page_title="Stock Dashboard", layout="wide")

st.title("📊 Stock Market Dashboard")

# ---------------- Sidebar ----------------
st.sidebar.header("Select Company")

company_options = {
    "Apple": "AAPL",
    "Google": "GOOGL",
    "Tesla": "TSLA",
    "Amazon": "AMZN",
    "Microsoft": "MSFT"
}

selected_company = st.sidebar.selectbox(
    "Choose Company",
    list(company_options.keys())
)

ticker = company_options[selected_company]

start_date = st.sidebar.date_input("Start Date", date(2024, 1, 1))
end_date = st.sidebar.date_input("End Date", date(2025, 1, 1))

# -----------------------------------------
# Download Data
# -----------------------------------------
data = yf.download(ticker, start=start_date, end=end_date)

if not data.empty:

    # Fix MultiIndex issue
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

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

    # ---------------- Dashboard Metrics ----------------
    st.subheader(f"📌 {selected_company} Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Return", f"{total_return:.2f}%")
    col2.metric("Highest Price", f"${highest_price:.2f}")
    col3.metric("Lowest Price", f"${lowest_price:.2f}")
    col4.metric("Average Close", f"${avg_close:.2f}")

    st.markdown("---")

    # ---------------- Charts Section ----------------
    st.subheader("📈 Price Chart")

    fig1, ax1 = plt.subplots()
    ax1.plot(close)
    ax1.set_title(f"{selected_company} Closing Price")
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Price")
    st.pyplot(fig1)

    # Moving Averages
    st.subheader("📉 Moving Averages")

    ma50 = close.rolling(50).mean()
    ma200 = close.rolling(200).mean()

    fig2, ax2 = plt.subplots()
    ax2.plot(close, label="Close")
    ax2.plot(ma50, label="50 MA")
    ax2.plot(ma200, label="200 MA")
    ax2.legend()
    st.pyplot(fig2)

    # Volume
    st.subheader("📊 Volume")

    fig3, ax3 = plt.subplots()
    ax3.bar(data.index, volume)
    ax3.set_title("Trading Volume")
    st.pyplot(fig3)

else:
    st.error("No data found for selected range.")
