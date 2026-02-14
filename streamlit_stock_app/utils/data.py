import yfinance as yf
import pandas as pd
import streamlit as st

@st.cache_data(ttl=3600)
def get_stock_data(ticker, period="2y", interval="1d"):
    """
    Fetches stock data from yfinance.
    Handles '4h' interval by fetching '1h' and resampling.
    """
    original_interval = interval
    
    # yfinance doesn't support 4h directly. Fetch 1h and resample.
    if interval == "4h":
        fetch_interval = "1h"
        # 1h data in yfinance is limited to 730 days (2 years), which matches our requirement.
    else:
        fetch_interval = interval

    try:
        df = yf.download(ticker, period=period, interval=fetch_interval, progress=False)
        
        if df.empty:
            return None, f"No data found for ticker {ticker}."

        # Flatten columns if MultiIndex (common in new yfinance)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
            
        # Rename columns to standard names just in case
        df = df.rename(columns={
            "Date": "Datetime", 
            "Open": "Open", 
            "High": "High", 
            "Low": "Low", 
            "Close": "Close", 
            "Adj Close": "Adj Close",
            "Volume": "Volume"
        })

        if "Adj Close" not in df.columns and "Close" in df.columns:
             df["Adj Close"] = df["Close"]

        # Resample logic for 4h
        if interval == "4h":
            # Ensure index is DatetimeIndex
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index)
            
            # Resample: Take last Close, sum Volume, etc.
            agg_dict = {
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last',
                'Adj Close': 'last',
                'Volume': 'sum'
            }
            # Drop columns not in agg_dict (if any extra exist)
            valid_cols = {k: v for k, v in agg_dict.items() if k in df.columns}
            
            df_resampled = df.resample("4h").agg(valid_cols).dropna()
            
            if df_resampled.empty:
                 return None, "Resampling to 4h resulted in empty data (likely insufficient intraday data)."
            
            df = df_resampled

        return df, None

    except Exception as e:
        return None,str(e)
