import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error, mean_absolute_percentage_error

def calculate_error_metrics(y_true, y_pred):
    """
    Calculates MAE, RMSE, MAPE.
    """
    if len(y_true) == 0 or len(y_pred) == 0:
        return {"MAE": np.nan, "RMSE": np.nan, "MAPE": np.nan}
        
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = mean_absolute_percentage_error(y_true, y_pred)
    
    return {
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape
    }

def calculate_financial_metrics(df, risk_free_rate=0.02):
    """
    Calculates return, volatility, max drawdown, sharpe.
    Assumes df has 'Adj Close'.
    """
    if df is None or df.empty:
        return {}

    # Calculate returns
    df['Returns'] = df['Adj Close'].pct_change().dropna()
    
    # Total accumulated return
    total_return = (df['Adj Close'].iloc[-1] / df['Adj Close'].iloc[0]) - 1
    
    # Annualized Volatility (assuming daily, adjust for others approx)
    # Simple approx: std * sqrt(252) for daily. 
    # For general logic, we'll try to detect frequency or default to 252.
    # If 4h (approx 6 per day? -> 252*6? Let's tick to simple annualization for 1d/1wk)
    
    # Estimate standard annualization factor
    # days = (df.index[-1] - df.index[0]).days
    # if days <= 0: days = 1
    # periods_per_year = len(df) / (days / 365.25)
    
    # Simplified approach for assignment:
    periods_per_year = 252 # Default to daily
    
    volatility = df['Returns'].std() * np.sqrt(periods_per_year)
    
    # Sharpe Ratio
    # Annualized Return approx
    annualized_return = (1 + total_return) ** (1 / (len(df)/periods_per_year)) - 1
    sharpe_ratio = (annualized_return - risk_free_rate) / volatility if volatility != 0 else 0
    
    # Max Drawdown
    cumulative_returns = (1 + df['Returns']).cumprod()
    peak = cumulative_returns.expanding(min_periods=1).max()
    drawdown = (cumulative_returns / peak) - 1
    max_drawdown = drawdown.min()
    
    # Moving Averages Signals
    ma20 = df['Adj Close'].rolling(window=20).mean().iloc[-1]
    ma50 = df['Adj Close'].rolling(window=50).mean().iloc[-1]
    
    trend = "Alcista" if ma20 > ma50 else "Bajista"

    return {
        "Total Return": total_return,
        "Volatility (Ann)": volatility,
        "Sharpe Ratio": sharpe_ratio,
        "Max Drawdown": max_drawdown,
        "Trend (MA20 vs MA50)": trend
    }
