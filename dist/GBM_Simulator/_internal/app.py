import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(page_title="GBM 주가 시뮬레이션 Pro", layout="wide")

st.title("📈 과거 데이터 연동 & 상위 1위 경로 강조 GBM")

# --- Sidebar Setup ---
st.sidebar.header("🛠️ 시뮬레이션 파라미터")

def get_user_inputs():
    with st.sidebar:
        S0 = st.number_input("현재 주가 ($S_{now}$)", value=100.0, step=1.0)
        mu_pct = st.slider("기대 수익률 (Drift, $\mu$, %)", min_value=-50.0, max_value=50.0, value=10.0, step=1.0)
        sigma_pct = st.slider("변동성 (Volatility, $\sigma$, %)", min_value=1.0, max_value=100.0, value=20.0, step=1.0)
        
        col1, col2 = st.columns(2)
        T_days = col1.number_input("예측 기간 (일)", value=100, min_value=1, step=1)
        num_sims = col2.number_input("시뮬레이션 횟수", value=50, min_value=5, max_value=500, step=5)
        
        st.divider()
        st.caption("참고: 상위 1위 경로가 빨간색으로 표시됩니다.")
        
    return S0, mu_pct/100, sigma_pct/100, T_days, num_sims

S0, mu, sigma, T_days, num_sims = get_user_inputs()
dt = 1/252

# --- Data Generation ---

# 1. Generate Synthetic Historical Data (100 days)
def generate_history(S0, days=100):
    # Reverse GBM to create some realistic-looking history ending at S0
    history = [S0]
    for _ in range(days):
        change = np.random.normal(0.0005, 0.01) # Small drift and vol
        history.append(history[-1] / (1 + change))
    history.reverse()
    
    start_date = datetime.now() - timedelta(days=days)
    dates = [start_date + timedelta(days=i) for i in range(days + 1)]
    return dates, np.array(history)

# 2. Simulation Logic
def simulate_gbm(S0, mu, sigma, T, num_sims, dt):
    n_steps = int(T)
    Z = np.random.standard_normal((n_steps, num_sims))
    drift = (mu - 0.5 * sigma**2) * dt
    diffusion = sigma * np.sqrt(dt) * Z
    returns = np.exp(drift + diffusion)
    paths = np.vstack([np.ones(num_sims), returns]).cumprod(axis=0) * S0
    return paths

# --- Main Action ---
if st.sidebar.button("🚀 시뮬레이션 및 상위 1위 확인", use_container_width=True):
    # 1. History
    hist_dates, hist_prices = generate_history(S0)
    
    # 2. Simulation
    sim_paths = simulate_gbm(S0, mu, sigma, T_days, num_sims, dt)
    sim_dates = [hist_dates[-1] + timedelta(days=i) for i in range(T_days + 1)]
    
    # 3. Find Top 1 Path
    final_prices = sim_paths[-1, :]
    top_idx = np.argmax(final_prices)
    
    # 4. Visualization
    fig = go.Figure()
    
    # A. Plot History
    fig.add_trace(go.Scatter(
        x=hist_dates, y=hist_prices,
        mode='lines', line=dict(color='black', width=2),
        name='과거 주가 데이터'
    ))
    
    # B. Plot All Simulation Paths (Except Top 1)
    for i in range(num_sims):
        if i == top_idx: continue
        fig.add_trace(go.Scatter(
            x=sim_dates, y=sim_paths[:, i],
            mode='lines', line=dict(color='lightgrey', width=0.8),
            opacity=0.4, showlegend=False, hoverinfo='skip'
        ))
        
    # C. Plot Top 1 Path in RED
    fig.add_trace(go.Scatter(
        x=sim_dates, y=sim_paths[:, top_idx],
        mode='lines', line=dict(color='red', width=3),
        name=f'상위 1위 경로 (최종: {final_prices[top_idx]:.2f})'
    ))
    
    # D. Mark Simulation Start Point
    fig.add_trace(go.Scatter(
        x=[hist_dates[-1]], y=[S0],
        mode='markers+text',
        marker=dict(color='blue', size=10, symbol='diamond'),
        text=["시뮬레이션 시작"], textposition="top center",
        name='시작 지점'
    ))

    fig.update_layout(
        title=dict(text=f"주가 예측 시뮬레이션: 상위 1위 강조 (Total {num_sims} paths)", font=dict(size=20)),
        xaxis_title="날짜",
        yaxis_title="주가",
        hovermode="x unified",
        template="plotly_white",
        height=700,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary Tables
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🏆 상위 1위 경로 분석")
        st.write(f"- **최종 도달 가격:** {final_prices[top_idx]:.2f}")
        st.write(f"- **시뮬레이션 내 수익률:** {((final_prices[top_idx]-S0)/S0*100):.2f}%")
        
    with col2:
        st.subheader("📊 전체 시뮬레이션 요약")
        st.write(f"- **평균 최종 가격:** {np.mean(final_prices):.2f}")
        st.write(f"- **중간값 최종 가격:** {np.median(final_prices):.2f}")
        st.write(f"- **최저 도달 가격:** {np.min(final_prices):.2f}")

else:
    st.info("👈 사이드바에서 설정을 확인하고 버튼을 눌러 시뮬레이션을 시작하세요.")
    st.markdown("""
    ### 💡 시각화 설명
    - **검은색 실선**: 과거 100일간의 주가 흐름 (가상 생성)
    - **푸른색 다이아몬드**: 현재 시점(시뮬레이션 시작점)
    - **회색선들**: 각 시나리오별 예측 경로
    - **빨간색 실선**: 모든 시나리오 중 가장 높은 수익을 낸 **상위 1등 경로**
    """)
