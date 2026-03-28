const pythonCode = `
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import requests
import json
from datetime import datetime, timedelta

# 페이지 설정
st.set_page_config(page_title="GBM 주가 예측", layout="wide")

# 세션 상태 초기화
if 'price' not in st.session_state:
    st.session_state.price = 100.0
if 'ticker_name' not in st.session_state:
    st.session_state.ticker_name = "AAPL"

st.title("📈 실시간 주가 연동 GBM 시뮬레이션")

# --- 사이드바 ---
st.sidebar.header("🔍 데이터 설정")
input_ticker = st.sidebar.text_input("티커 입력 (예: TSLA, NVDA)", value=st.session_state.ticker_name).upper()

# 조회 함수
def get_price(tk):
    try:
        url = f"https://api.allorigins.win/get?url={requests.utils.quote(f'https://query1.finance.yahoo.com/v8/finance/chart/{tk}?interval=1m&range=1d')}"
        res = requests.get(url, timeout=5)
        data = json.loads(res.json()['contents'])
        p = data['chart']['result'][0]['meta']['regularMarketPrice']
        return float(p)
    except:
        return None

# 버튼 클릭 이벤트
if st.sidebar.button("💰 현재가 가져오기", use_container_width=True):
    with st.sidebar:
        with st.spinner("조회 중..."):
            val = get_price(input_ticker)
            if val:
                st.session_state.price = val
                st.session_state.ticker_name = input_ticker
                st.success(f"조회 성공: {val:,.2f}")
            else:
                st.error("조회 실패. 티커를 확인하세요.")

# 시나리오 설정
s_price = st.sidebar.number_input("시작가 ($S_0$)", value=float(st.session_state.price), step=0.01)
mu = st.sidebar.slider("기대 수익률 (%)", -50, 50, 10) / 100
sigma = st.sidebar.slider("변동성 (%)", 1, 100, 20) / 100
t_days = st.sidebar.number_input("예측 기간 (일)", 10, 365, 100)
n_sims = st.sidebar.slider("시뮬레이션 횟수", 10, 300, 50)

# --- 메인 영역 ---
if st.button(f"🚀 {st.session_state.ticker_name} 시뮬레이션 실행", use_container_width=True):
    # 시뮬레이션 로직
    dt = 1/252
    n_steps = int(t_days)
    Z = np.random.standard_normal((n_steps, n_sims))
    drift = (mu - 0.5 * sigma**2) * dt
    diffusion = sigma * np.sqrt(dt) * Z
    paths = np.vstack([np.ones(n_sims), np.exp(drift + diffusion)]).cumprod(axis=0) * s_price
    
    # 시각화
    start_dt = datetime.now()
    dates = [start_dt + timedelta(days=i) for i in range(n_steps + 1)]
    final_p = paths[-1]
    top_i = np.argmax(final_p)
    
    fig = go.Figure()
    for i in range(n_sims):
        if i == top_i: continue
        fig.add_trace(go.Scatter(x=dates, y=paths[:, i], mode='lines', 
                                 line=dict(color='rgba(180,180,180,0.2)', width=1), showlegend=False))
    
    fig.add_trace(go.Scatter(x=dates, y=paths[:, top_i], name="상위 1위 시나리오", 
                             line=dict(color='red', width=3)))
    
    fig.update_layout(
        title=f"<b>{st.session_state.ticker_name}</b> 예측 (현재가: {s_price:,.2f})",
        template="plotly_white", height=600, hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # 요약 지표
    c1, c2, c3 = st.columns(3)
    c1.metric("최종 평균가", f"{np.mean(final_p):,.2f}")
    c2.metric("최종 최고가", f"{np.max(final_p):,.2f}")
    c3.metric("최고 수익률", f"{(np.max(final_p)-s_price)/s_price*100:+.1f}%")

else:
    st.info("왼쪽에서 티커를 입력하고 '현재가 가져오기'를 누른 뒤 시뮬레이션을 시작하세요.")
`;

stlite.mount(
  {
    requirements: ["numpy", "pandas", "plotly", "requests"],
    entrypoint: "app.py",
    files: {
      "app.py": pythonCode,
    },
  },
  document.getElementById("root")
);
