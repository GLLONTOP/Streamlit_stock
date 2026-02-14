import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

def plot_historical_and_forecast(df_hist, forecast_mean, conf_int, ticker):
    """
    Plots historical data (solid) and forecast (dashed) with confidence intervals.
    """
    fig = go.Figure()
    
    # Historical
    fig.add_trace(go.Scatter(
        x=df_hist.index, 
        y=df_hist['Adj Close'],
        mode='lines',
        name='Historical',
        line=dict(color='blue')
    ))
    
    # Forecast
    fig.add_trace(go.Scatter(
        x=forecast_mean.index, 
        y=forecast_mean,
        mode='lines',
        name='Forecast',
        line=dict(color='orange', dash='dash')
    ))
    
    # Confidence Intervals
    fig.add_trace(go.Scatter(
        x=conf_int.index, 
        y=conf_int.iloc[:, 0], # Lower
        mode='lines',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    fig.add_trace(go.Scatter(
        x=conf_int.index, 
        y=conf_int.iloc[:, 1], # Upper
        mode='lines',
        line=dict(width=0),
        fill='tonexty',
        fillcolor='rgba(255, 165, 0, 0.2)',
        name='Confidence Interval'
    ))
    
    fig.update_layout(
        title=f"Analysis & Forecast: {ticker}",
        xaxis_title="Date",
        yaxis_title="Price",
        template="plotly_dark", 
        hovermode="x unified"
    )
    
    return fig

def plot_comparison(tickers_data):
    """
    Plot normalized comparison (Base 100).
    tickers_data: dict {ticker: df}
    """
    fig = go.Figure()
    
    for ticker, df in tickers_data.items():
        if df.empty: continue
        # Normalize
        first_val = df['Adj Close'].iloc[0]
        norm_series = (df['Adj Close'] / first_val) * 100
        
        fig.add_trace(go.Scatter(
            x=df.index,
            y=norm_series,
            mode='lines',
            name=ticker
        ))
        
    fig.update_layout(
        title="Comparison (Base 100)",
        xaxis_title="Date",
        yaxis_title="Normalized Price",
        template="plotly_dark"
    )
    return fig

def plot_simulation(simulated_values, investment_amount):
    """
    Plots the projected value of the investment.
    """
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=simulated_values.index,
        y=simulated_values,
        mode='lines',
        name='Projected Value',
        line=dict(color='green', dash='dash')
    ))
    
    # Baseline
    fig.add_hline(y=investment_amount, line_dash="dot", annotation_text="Initial Investment")
    
    fig.update_layout(
        title="Investment Simulation",
        xaxis_title="Future Date",
        yaxis_title="Value ($)",
        template="plotly_dark"
    )
    return fig
