import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# 페이지 기본 설정
st.set_page_config(page_title="로스팅 프로파일 분석 대시보드", layout="wide")
st.title("☕ 로스팅 데이터 및 RoR 분석")

# 1. 파일 업로드
uploaded_file = st.file_uploader("로스팅 데이터 CSV 파일을 업로드하세요", type=['csv'])

if uploaded_file is not None:
    # 데이터 로드
    df = pd.read_csv(uploaded_file)
    
    # 시간(Time) 데이터를 초(Seconds)로 변환하는 함수
    def time_to_seconds(t_str):
        if pd.isna(t_str):
            return np.nan
        parts = str(t_str).split(':')
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        return np.nan

    df['Seconds'] = df['Time'].apply(time_to_seconds)
    
    # 빈 온도 데이터 보간(Interpolation)
    df['Temp(C)'] = df['Temp(C)'].interpolate()
    
    # 2. RoR(Rate of Rise) 계산 (30초 간격 기준)
    # 온도 변화량을 시간 변화량(분 단위)으로 나누어 분당 온도 상승률 계산
    df['Temp_Diff'] = df['Temp(C)'].diff()
    df['Time_Diff'] = df['Seconds'].diff() / 60.0
    df['Calculated_RoR'] = df['Temp_Diff'] / df['Time_Diff']
    
    # 노이즈를 줄이기 위한 이동 평균(Moving Average) 적용
    df['Smoothed_RoR'] = df['Calculated_RoR'].rolling(window=2, min_periods=1).mean()

    # 3. 로스팅 페이즈(Phase) 분석 입력
    st.sidebar.header("이벤트 마커 설정 (분:초)")
    tp_time = st.sidebar.text_input("Turning Point (TP)", "1:00")
    yellow_time = st.sidebar.text_input("Yellowing (Color Change)", "4:30")
    fc_time = st.sidebar.text_input("First Crack (1 Pop)", "7:20")
    drop_time = st.sidebar.text_input("Drop Time", "9:27")
    
    # 4. 차트 시각화 (온도 곡선 + RoR 곡선)
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 빈(Bean) 온도 곡선
    fig.add_trace(
        go.Scatter(x=df['Seconds'] / 60, y=df['Temp(C)'], name="Bean Temp", line=dict(color="#d35400", width=3)),
        secondary_y=False,
    )

    # RoR 곡선
    fig.add_trace(
        go.Scatter(x=df['Seconds'] / 60, y=df['Smoothed_RoR'], name="RoR", line=dict(color="#2980b9", width=2, dash='dot')),
        secondary_y=True,
    )

    # 레이아웃 설정
    fig.update_layout(
        title_text="로스팅 프로파일 및 RoR",
        xaxis_title="Time (Minutes)",
        hovermode="x unified",
        plot_bgcolor='white'
    )
    
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(title_text="Temperature (°C)", secondary_y=False, showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(title_text="RoR (°C / min)", secondary_y=True, showgrid=False)

    st.plotly_chart(fig, use_container_width=True)
    
    # 5. 페이즈 비율 및 요약 데이터 표시
    st.subheader("로스팅 페이즈 요약")
    
    try:
        tp_sec = time_to_seconds(tp_time)
        yellow_sec = time_to_seconds(yellow_time)
        fc_sec = time_to_seconds(fc_time)
        drop_sec = time_to_seconds(drop_time)
        
        total_roast_time = drop_sec
        drying_time = yellow_sec
        maillard_time = fc_sec - yellow_sec
        dev_time = drop_sec - fc_sec
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Time", drop_time)
        col2.metric("Drying Phase", f"{drying_time/60:.1f} min ({drying_time/total_roast_time*100:.1f}%)")
        col3.metric("Maillard Phase", f"{maillard_time/60:.1f} min ({maillard_time/total_roast_time*100:.1f}%)")
        col4.metric("Development", f"{dev_time/60:.1f} min ({dev_time/total_roast_time*100:.1f}%)")
        
    except Exception as e:
        st.warning("사이드바에 올바른 이벤트 시간(예: 7:20)을 입력하면 페이즈 비율이 자동 계산됩니다.")

    # 원본 데이터 테이블 표시
    with st.expander("원본 데이터 및 계산된 RoR 보기"):
        st.dataframe(df[['Time', 'Temp(C)', 'Smoothed_RoR', 'Notes']].fillna(""))
else:
    st.info("왼쪽 상단의 '로스팅 데이터 CSV 파일을 업로드하세요' 메뉴를 통해 데이터를 넣어주세요.")
