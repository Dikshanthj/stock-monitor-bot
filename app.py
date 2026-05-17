
import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Stock Monitor Bot", layout="wide")

st.title("📈 Short-Term Stock Monitor Bot")
st.write("Track Indian stocks and get basic buy/sell signals for swing trading.")

stocks_input = st.text_input(
    "Enter NSE stock symbols separated by commas",
    value="TATAMOTORS.NS,TATASTEEL.NS,NLCINDIA.NS,COALINDIA.NS"
)

symbols = [s.strip().upper() for s in stocks_input.split(",") if s.strip()]

if st.button("Analyze Stocks"):
    results = []

    for symbol in symbols:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="3mo")

            if hist.empty:
                continue

            hist["SMA20"] = hist["Close"].rolling(20).mean()
            hist["SMA50"] = hist["Close"].rolling(50).mean()

            latest = hist.iloc[-1]
            price = round(latest["Close"], 2)
            sma20 = round(latest["SMA20"], 2)
            sma50 = round(latest["SMA50"], 2)

            signal = "HOLD"

            if sma20 > sma50 and price > sma20:
                signal = "BUY"
            elif sma20 < sma50 and price < sma20:
                signal = "SELL"

            target = round(price * 1.06, 2)
            stoploss = round(price * 0.96, 2)

            results.append({
                "Stock": symbol,
                "Current Price": price,
                "20 DMA": sma20,
                "50 DMA": sma50,
                "Signal": signal,
                "Suggested Target": target,
                "Suggested Stoploss": stoploss
            })

        except Exception as e:
            results.append({
                "Stock": symbol,
                "Error": str(e)
            })

    if results:
        df = pd.DataFrame(results)
        st.dataframe(df, use_container_width=True)

        st.subheader("Charts")

        for symbol in symbols:
            try:
                stock = yf.Ticker(symbol)
                hist = stock.history(period="6mo")

                st.write(f"### {symbol}")
                st.line_chart(hist["Close"])
            except:
                pass

st.markdown("---")
st.caption("Created for short-term educational tracking purposes only.")
