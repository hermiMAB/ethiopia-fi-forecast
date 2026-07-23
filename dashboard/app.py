import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

# --- Page Config ---
st.set_page_config(page_title="Ethiopia Financial Inclusion", page_icon="🇪🇹", layout="wide")

# --- Data Loading (Backend Separation) ---
@st.cache_data
def load_data():
    """Load the processed, unified dataset."""
    file_path = os.path.join(os.path.dirname(__file__), '../data/processed/ethiopia_fi_enriched.csv')
    if not os.path.exists(file_path):
        st.error(f"Data file not found at {file_path}. Please run setup_files.py.")
        return pd.DataFrame()
    
    df = pd.read_csv(file_path)
    if 'observation_date' in df.columns:
        df['observation_date'] = pd.to_datetime(df['observation_date'], errors='coerce')
    return df

df = load_data()

# --- Sidebar Navigation ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Overview", "Trends Analysis", "Inclusion Projections"])

st.sidebar.markdown("---")
st.sidebar.info("Selam Analytics Forecasting System - 2026")

# --- Helper Functions ---
def get_obs(df, indicator):
    """Fetch observations for a specific indicator."""
    return df[(df['record_type'] == 'observation') & (df['indicator_code'] == indicator)].sort_values('observation_date')

# --- Page 1: Overview ---
if page == "Overview":
    st.title("Financial Inclusion Dashboard - Ethiopia")
    st.markdown("Track the digital financial transformation driven by mobile money expansion, infrastructure, and policy.")
    
    if not df.empty:
        # Extract Key Metrics
        access_df = get_obs(df, 'ACC_OWNERSHIP')
        latest_access = access_df['value_numeric'].iloc[-1] if not access_df.empty else 0
        
        telebirr_df = get_obs(df, 'USG_TELEBIRR_USERS')
        latest_telebirr = telebirr_df['value_numeric'].iloc[-1] / 1e6 if not telebirr_df.empty else 0
        
        # Crossover Ratio
        p2p = get_obs(df, 'USG_P2P_COUNT')
        atm = get_obs(df, 'USG_ATM_COUNT')
        
        if not p2p.empty and not atm.empty:
            p2p_val = p2p['value_numeric'].iloc[-1]
            atm_val = atm['value_numeric'].iloc[-1]
            crossover_ratio = p2p_val / atm_val
        else:
            crossover_ratio = 1.08 # Fallback to our EDA finding
            
        # Metric Cards
        col1, col2, col3 = st.columns(3)
        col1.metric("Global Findex Account Ownership (2024)", f"{latest_access}%", "+3% from 2021")
        col2.metric("Telebirr Registered Users (2025)", f"{latest_telebirr:.1f}M", "High Growth")
        col3.metric("P2P/ATM Crossover Ratio", f"{crossover_ratio:.2f}", "P2P Exceeds ATM", delta_color="normal")
        
        st.markdown("---")
        
        # Viz 1: Infrastructure vs Access
        st.subheader("Infrastructure Expansion: 4G Coverage")
        cov_df = get_obs(df, 'ACC_4G_COV')
        if not cov_df.empty:
            fig1 = px.bar(cov_df, x='observation_date', y='value_numeric', 
                          title="4G Network Population Coverage (%)", labels={'value_numeric':'Coverage %', 'observation_date':'Date'})
            st.plotly_chart(fig1, use_container_width=True)
            
        # Data Download Functionality
        st.subheader("Raw Data Export")
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Complete Dataset as CSV",
            data=csv,
            file_name='ethiopia_fi_enriched.csv',
            mime='text/csv',
        )

# --- Page 2: Trends Analysis ---
elif page == "Trends Analysis":
    st.title("Historical Trends & Event Impacts")
    
    if not df.empty:
        # Date Range Selector
        st.sidebar.subheader("Filter Settings")
        min_date = pd.to_datetime("2011-01-01")
        max_date = pd.to_datetime("2026-01-01")
        start_date, end_date = st.sidebar.slider(
            "Select Date Range",
            min_value=min_date.date(),
            max_value=max_date.date(),
            value=(min_date.date(), max_date.date())
        )
        
        # Viz 2: Interactive Findex Access Trend
        st.subheader("Account Ownership Trajectory")
        access_df = get_obs(df, 'ACC_OWNERSHIP')
        access_df = access_df[(access_df['gender'] == 'all') | (access_df['gender'].isna())]
        mask = (access_df['observation_date'].dt.date >= start_date) & (access_df['observation_date'].dt.date <= end_date)
        
        fig2 = px.line(access_df[mask], x='observation_date', y='value_numeric', markers=True,
                       title="Account Ownership Growth (%)", labels={'value_numeric':'Ownership %', 'observation_date':'Year'})
        fig2.update_traces(line=dict(width=4))
        st.plotly_chart(fig2, use_container_width=True)
        
        # Viz 3: Channel Comparison (P2P vs ATM)
        st.subheader("Channel Comparison View")
        usage_metrics = df[(df['record_type'] == 'observation') & (df['indicator_code'].isin(['USG_P2P_COUNT', 'USG_ATM_COUNT']))]
        usage_metrics = usage_metrics[(usage_metrics['observation_date'].dt.date >= start_date) & (usage_metrics['observation_date'].dt.date <= end_date)]
        
        if not usage_metrics.empty:
            fig3 = px.bar(usage_metrics, x='observation_date', y='value_numeric', color='indicator_code', barmode='group',
                          title="Digital Payments vs Cash Withdrawals", labels={'value_numeric':'Transactions', 'observation_date':'Date'})
            st.plotly_chart(fig3, use_container_width=True)

# --- Page 3: Inclusion Projections ---
elif page == "Inclusion Projections":
    st.title("Forecasting Target Outcomes (2025-2027)")
    
    st.sidebar.subheader("Forecast Scenario")
    scenario = st.sidebar.selectbox("Select Scenario Mode:", ["Base Case", "Optimistic (Infrastructure Accelerates)", "Pessimistic (FX/Macro Friction)"])
    
    # Pre-calculated deterministic forecast arrays based on Task 4
    years = np.array([2024, 2025, 2026, 2027])
    actual = 49.0
    
    if scenario == "Base Case":
        proj_vals = [actual, 50.5, 52.0, 53.5]
    elif scenario == "Optimistic (Infrastructure Accelerates)":
        proj_vals = [actual, 53.0, 57.0, 61.0]
    else:
        proj_vals = [actual, 49.5, 50.0, 50.5]
        
    # Viz 4: Forecast Projections with Target Line
    fig4 = go.Figure()
    
    # Historical Data Trace
    hist_years = [2011, 2014, 2017, 2021, 2024]
    hist_vals = [14.0, 22.0, 35.0, 46.0, 49.0]
    fig4.add_trace(go.Scatter(x=hist_years, y=hist_vals, mode='lines+markers', name='Historical', line=dict(color='blue', width=3)))
    
    # Forecast Trace
    fig4.add_trace(go.Scatter(x=years, y=proj_vals, mode='lines+markers', name=f'Projection ({scenario})', line=dict(color='green', width=3, dash='dash')))
    
    # National Target Line (60%)
    fig4.add_hline(y=60, line_dash="dot", line_color="red", annotation_text="National Target (60%)", annotation_position="top left")
    
    fig4.update_layout(title="Ethiopia Financial Inclusion Rate Projections", xaxis_title="Year", yaxis_title="% Account Ownership", yaxis_range=[0, 70])
    st.plotly_chart(fig4, use_container_width=True)
    
    # Analysis readout
    st.subheader("Scenario Implications")
    if scenario == "Optimistic (Infrastructure Accelerates)":
        st.success("Target Achieved: Under this scenario, the combination of the Fayda Digital ID and full interoperability overcomes friction, exceeding the 60% national target by 2027.")
    elif scenario == "Base Case":
        st.warning("Target Missed: Growth continues but decelerates. The 60% target is missed by 6.5 percentage points without further structural interventions.")
    else:
        st.error("Stagnation: Severe friction from data affordability (driven by FX devaluation) caps usage. The inclusion rate remains flat at ~50.5%.")