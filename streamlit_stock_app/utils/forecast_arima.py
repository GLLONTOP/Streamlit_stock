import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
import streamlit as st
import warnings

warnings.filterwarnings("ignore")

@st.cache_resource
def optimize_arima(series):
    """
    Simple Grid Search for ARIMA parameters (p,d,q).
    Returns best model results and order.
    Limited grid to ensure performance.
    """
    best_aic = float("inf")
    best_order = (1,1,1)
    best_model = None
    
    # Define a small grid
    p_values = [0, 1, 2]
    d_values = [0, 1] 
    q_values = [0, 1, 2]
    
    for p in p_values:
        for d in d_values:
            for q in q_values:
                if p == 0 and q == 0:
                    continue
                try:
                    model = ARIMA(series, order=(p,d,q))
                    results = model.fit()
                    if results.aic < best_aic:
                        best_aic = results.aic
                        best_order = (p,d,q)
                        best_model = results
                except:
                    continue
                    
    return best_model, best_order

def train_and_forecast(df, steps=60):
    """
    Trains SARIMAX/ARIMA on 'Adj Close' and forecasts 'steps' ahead.
    """
    if "Adj Close" not in df.columns:
        return None, None, None, "Column 'Adj Close' not found."

    series = df['Adj Close']
    
    # 1. Optimize
    best_model, best_order = optimize_arima(series)
    
    if best_model is None:
        return None, None, None, "Model optimization failed."

    # 2. Forecast
    forecast_result = best_model.get_forecast(steps=steps)
    forecast_mean = forecast_result.predicted_mean
    conf_int = forecast_result.conf_int()
    
    # Create forecast index
    last_date = series.index[-1]
    # Infer frequency from last few points
    try:
        freq = pd.infer_freq(series.index[-10:])
    except:
        freq = 'D'
        
    # If pandas can't infer (common with gaps), default to D or business days
    if freq is None:
        freq = 'D' 

    forecast_index = pd.date_range(start=last_date, periods=steps+1, freq=freq)[1:]
    
    # Ensure lengths match just in case
    if len(forecast_index) != len(forecast_mean):
        # Fallback simplistic index
        forecast_index = pd.RangeIndex(start=0, stop=steps, step=1) # Should not happen ideally

    forecast_mean.index = forecast_index
    conf_int.index = forecast_index
    
    return forecast_mean, conf_int, best_order, None
