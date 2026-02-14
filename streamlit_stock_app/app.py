import streamlit as st
import pandas as pd
import numpy as np

# Import custom utilities
try:
    from utils.data import get_stock_data
    from utils.metrics import calculate_error_metrics, calculate_financial_metrics
    from utils.forecast_arima import train_and_forecast
    from utils.plots import plot_historical_and_forecast, plot_comparison, plot_simulation
except ImportError as e:
    st.error(f"Error importing modules: {e}. Please ensure the 'utils' folder exists and contains __init__.py (if needed) and the modules.")
    st.stop()

# Page Config
st.set_page_config(page_title="Stock Forecast App", layout="wide")

st.title("📈 Stock Analysis & Forecasting App")
st.markdown("Advanced utility for stock analysis using ARIMA/SARIMAX models.")

# Sidebar for global settings (optional, but good for Risk Free Rate)
with st.sidebar:
    st.header("Configuration")
    risk_free_rate = st.number_input("Risk Free Rate (Annual)", value=0.02, step=0.005, format="%.3f")
    st.info("Note: '4h' frequency is approximated from 1h data.")

# Tabs
tab1, tab2, tab3 = st.tabs(["🔎 Individual Analysis", "⚖️ Comparison", "💰 Investment Simulator"])

# --- TAB 1: INDIVIDUAL ANALYSIS ---
with tab1:
    col1, col2 = st.columns([1, 1])
    with col1:
        ticker = st.text_input("Enter Ticker (e.g. AAPL, BTC-USD)", value="AAPL").upper()
    with col2:
        frequency = st.selectbox("Frequency", ["1d (Daily)", "1wk (Weekly)", "4h (4 Hours)"])
        
    freq_map = {"1d (Daily)": "1d", "1wk (Weekly)": "1wk", "4h (4 Hours)": "4h"}
    selected_freq = freq_map[frequency]

    if st.button("Run Analysis", key="btn_analyze"):
        with st.spinner("Fetching data and analyzing..."):
            # 1. Fetch Data
            df, error = get_stock_data(ticker, period="2y", interval=selected_freq)
            
            if error:
                st.error(error)
            else:
                st.session_state['current_ticker'] = ticker
                st.session_state['current_df'] = df
                st.session_state['current_freq'] = selected_freq
                
                # 2. Historical Plot & Metrics
                st.subheader("Historical Data (2 Years)")
                st.line_chart(df['Adj Close'])
                
                # Financial Metrics
                fin_metrics = calculate_financial_metrics(df, risk_free_rate)
                
                # Display Metrics neatly
                m_col1, m_col2, m_col3, m_col4 = st.columns(4)
                m_col1.metric("Total Return", f"{fin_metrics['Total Return']:.2%}")
                m_col2.metric("Volatility (Ann)", f"{fin_metrics['Volatility (Ann)']:.2%}")
                m_col3.metric("Sharpe Ratio", f"{fin_metrics['Sharpe Ratio']:.2f}")
                m_col4.metric("Max Drawdown", f"{fin_metrics['Max Drawdown']:.2%}")
                
                st.info(f"Market Signal (MA20 vs MA50): **{fin_metrics['Trend (MA20 vs MA50)']}**")
                
                # 3. Forecast
                st.subheader(f"Forecast (60 periods - {selected_freq})")
                forecast_mean, conf_int, best_order, f_error = train_and_forecast(df, steps=60)
                
                if f_error:
                    st.error(f"Forecast Error: {f_error}")
                else:
                    st.session_state['forecast_mean'] = forecast_mean # Save for simulator
                    
                    st.success(f"Model Selected: ARIMA{best_order} based on AIC.")
                    
                    # Plot
                    fig = plot_historical_and_forecast(df, forecast_mean, conf_int, ticker)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Forecast Quality (Train/Test split usually needed for true validation, 
                    # but here we can show 'In-sample' or 'Last N' split if we implemented it.
                    # For simplicity, let's calculate basic fit on last 20 points as 'test' proxy if requested,
                    # or just show stats. User requested validation metrics.)
                    
                    # Let's do a quick validation split: Train on all except last 20, predict last 20.
                    # This is heavy to run *again*, but necessary for "metrics".
                    # Alternatively, just report AIC/BIC or In-Sample errors.
                    # User asked for "Calidad del pronóstico (MAE/RMSE/MAPE)".
                    # We'll do a quick validation run on the last N periods.
                    
                    with st.expander("Show Forecast Quality Metrics (Backtest on last 20 periods)"):
                        test_size = 20
                        if len(df) > test_size + 10:
                            train_subset = df.iloc[:-test_size]['Adj Close']
                            test_subset = df.iloc[-test_size:]['Adj Close']
                            
                            # Retrain on subset (might be different params, but we fix logic to re-optimize)
                            f_mean_val, _, _, _ = train_and_forecast(df.iloc[:-test_size], steps=test_size)
                            
                            if f_mean_val is not None:
                                err_metrics = calculate_error_metrics(test_subset, f_mean_val)
                                em_c1, em_c2, em_c3 = st.columns(3)
                                em_c1.metric("MAE", f"{err_metrics['MAE']:.4f}")
                                em_c2.metric("RMSE", f"{err_metrics['RMSE']:.4f}")
                                em_c3.metric("MAPE", f"{err_metrics['MAPE']:.2%}")
                            else:
                                st.warning("Could not run validation.")
                        else:
                            st.warning("Not enough data for validation.")

                    # Methodology
                    with st.expander("How was this prediction made?"):
                        st.markdown("""
                        **Methodology:**
                        1.  **Data Fetching**: We fetch the last 2 years of Adjusted Close prices.
                        2.  **Preprocessing**: Data is cleaned and resampled if necessary (e.g., 4h).
                        3.  **Model Selection**: We use an **ARIMA (AutoRegressive Integrated Moving Average)** model. 
                            - We search for the best combination of parameters (p, d, q) that minimizes the **AIC (Akaike Information Criterion)**. 
                            - AIC estimates the quality of the model relative to others; lower is better.
                        4.  **Forecasting**: The selected model projects the trend 60 periods into the future.
                        5.  **Confidence Intervals**: The shaded area represents the range where the future price is likely to fall (95% confidence).
                        
                        **Limitations:**
                        - Past performance is not indicative of future results.
                        - ARIMA assumes historical patterns repeat and stationarity properties.
                        - External factors (news, earnings) are not included.
                        """)


# --- TAB 2: COMPARISON ---
with tab2:
    st.subheader("Compare Tickers")
    comp_tickers = st.multiselect("Select Tickers (Max 3)", ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "BTC-USD", "ETH-USD"], max_selections=3)
    comp_freq_str = st.selectbox("Frequency for Comparison", ["1d (Daily)", "1wk (Weekly)", "4h (4 Hours)"], key="comp_freq")
    comp_freq = freq_map[comp_freq_str]
    
    if st.button("Compare", key="btn_compare"):
        if not comp_tickers:
            st.warning("Please select at least one ticker.")
        else:
            comp_data = {}
            metrics_list = []
            forecasts = {}
            
            progress_bar = st.progress(0)
            
            for i, t in enumerate(comp_tickers):
                # Fetch
                d, e = get_stock_data(t, period="2y", interval=comp_freq)
                if not e:
                    comp_data[t] = d
                    # Metrics
                    fm = calculate_financial_metrics(d, risk_free_rate)
                    fm['Ticker'] = t
                    
                    # Forecast (quick run)
                    fm_f, _, _, _ = train_and_forecast(d, steps=60)
                    if fm_f is not None:
                        # Expected Return (Forecast End / Last Price - 1)
                        last_p = d['Adj Close'].iloc[-1]
                        end_p = fm_f.iloc[-1]
                        exp_ret = (end_p / last_p) - 1
                        fm['Expected Return (60 per)'] = exp_ret
                        
                        forecasts[t] = fm_f
                    else:
                        fm['Expected Return (60 per)'] = np.nan
                        
                    metrics_list.append(fm)
                progress_bar.progress((i + 1) / len(comp_tickers))
            
            if metrics_list:
                # 1. Comparison Table
                st.markdown("### Comparative Metrics")
                metrics_df = pd.DataFrame(metrics_list).set_index('Ticker')
                # Format for display
                format_dict = {
                    "Total Return": "{:.2%}", 
                    "Volatility (Ann)": "{:.2%}",
                    "Max Drawdown": "{:.2%}",
                    "Sharpe Ratio": "{:.2f}",
                    "Expected Return (60 per)": "{:.2%}"
                }
                st.dataframe(metrics_df.style.format(format_dict, na_rep="N/A"))
                
                # 2. Normalized Plot
                st.markdown("### Historical Performance (Base 100)")
                fig_comp = plot_comparison(comp_data)
                st.plotly_chart(fig_comp, use_container_width=True)
                
                # 3. Forecast Comparison
                st.markdown("### Forecast Trends")
                fig_f = parse_forecast_comparison(forecasts, comp_data) # Helper defined below or inline logic
                # Let's just create a quick figure here
                fig_f_comp = go.Figure()
                colors = ["orange", "green", "red"]
                for j, (t, f_series) in enumerate(forecasts.items()):
                    c = colors[j % len(colors)]
                    fig_f_comp.add_trace(go.Scatter(x=f_series.index, y=f_series, name=f"{t} Forecast", line=dict(dash='dash', color=c)))
                    # Add last bit of history to connect?
                    last_hist = comp_data[t]['Adj Close'].iloc[-5:]
                    fig_f_comp.add_trace(go.Scatter(x=last_hist.index, y=last_hist, showlegend=False, line=dict(color=c)))
                    
                fig_f_comp.update_layout(title="Forecast Comparison", xaxis_title="Date", yaxis_title="Price", template="plotly_dark")
                st.plotly_chart(fig_f_comp, use_container_width=True)


# --- TAB 3: SIMULATOR ---
with tab3:
    st.subheader("Investment Simulator")
    
    # Check if analysis was run in Tab 1
    if 'current_ticker' in st.session_state and 'forecast_mean' in st.session_state:
        ticker_sim = st.session_state['current_ticker']
        forecast_sim = st.session_state['forecast_mean']
        last_price_sim = st.session_state['current_df']['Adj Close'].iloc[-1]
        
        st.markdown(f"**Based on analysis of {ticker_sim}**")
        investment = st.number_input("Investment Amount ($)", value=1000.0, step=100.0, min_value=1.0)
        
        # Calculate Logic
        # New Value = Investment * (Forecast Price / Last Price)
        # We need to compute this for the whole forecast series
        
        simulated_values = forecast_sim / last_price_sim * investment
        
        # Plot
        fig_sim = plot_simulation(simulated_values, investment)
        st.plotly_chart(fig_sim, use_container_width=True)
        
        # Summary
        final_val = simulated_values.iloc[-1]
        pl = final_val - investment
        pl_pct = (final_val / investment) - 1
        
        c1, c2 = st.columns(2)
        c1.metric("Projected Value (End)", f"${final_val:,.2f}")
        c2.metric("Projected P/L", f"${pl:,.2f}", f"{pl_pct:.2%}")
        
        st.warning("⚠️ Disclaimer: This is a simulation based on statistical models. Not financial advice.")
        
    else:
        st.info("Please run an analysis in 'Individual Analysis' first to activate the simulator.")

# Helper for comparison forecast (re-import fix if needed)
import plotly.graph_objects as go
