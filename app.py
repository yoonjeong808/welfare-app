import streamlit as st
import pandas as pd

st.set_page_config(layout="wide")

# 타이틀 및 학업 탐구 배경
st.title("🤝 조건부확률 기반 복지 사각지대 위기가구 발굴 및 예산 배분 시스템")
st.markdown("""
본 시스템은 **긴급복지지원법 제5조(위기상황에 처한 사람의 발굴)** 집행의 실효성을 높이기 위해 개발된 대시보드입니다.  
한정된 복지 예산과 인력을 효율적으로 쓰기 위해, 교과과정의 **'조건부확률'**과 **'이산확률분포의 기댓값'**을 활용합니다.
""")

st.markdown("---")

# 1. 사이드바: 확률 및 행정 변수 설정
st.sidebar.header("🧮 1. 교과서 기반 확률 설정")

# P(A): 해당 지역의 평상시 위기가구 발생 확률
p_crisis = st.sidebar.slider("지역 평상시 위기가구 확률 P(A)", 0.01, 0.20, 0.04, step=0.01)

st.sidebar.markdown("---")
st.sidebar.header("🔍 2. 복지부 위기 징후 시스템 정확도")
# 실제 위기 가구일 때 빅데이터 시스템(단전/단수 등)에 포착될 확률
p_system_true = st.sidebar.slider("실제 위기일 때 시스템이 올바르게 포착할 확률", 0.50, 0.99, 0.80)
# 정상 가구인데 일시적 착오나 연체로 잘못 포착될 확률 (오경보)
p_system_false = st.sidebar.slider("정상 가구인데 오작동으로 포착될 확률", 0.01, 0.20, 0.05)

st.sidebar.markdown("---")
st.sidebar.header("📋 3. 복지 공무원 인력")
officers = st.sidebar.number_input("현장 실사 가용 인력 (명)", min_value=1, max_value=50, value=6)

# 2. 데이터 시나리오 구성 (3개 가상 자치구 가구 유형)
households = {
    "가구 분류 및 특징": ["🏠 A 가구 (단전, 단수 동시 발생)", "🏢 B 가구 (건강보험료 6개월 체납)", "🏚️ C 가구 (통신비 장기 연체)"],
    "포착된 위기 징후": ["에너지 공급 중단 데이터 감지", "국민건강보험공단 연체 데이터 연동", "통신사 요금 미납 데이터 연동"],
    "긴급 지원 필요 금액 (만원)": [300, 500, 200] # 가구원 수 및 위기 심각도에 따른 지원금
}
df = pd.DataFrame(households)

# 자치구/가구별 특성에 맞춰 평상시 확률 미세 조정
df["지역 기본 위기확률 P(A)"] = [p_crisis + 0.03, p_crisis, p_crisis - 0.02]
df["징후 포착 시 조건부확률 P(A|B)"] = ""
df["필요 예산 기댓값 E(X) (만원)"] = 0.0

conditional_probs = []
expected_budgets = []

# 3. 조건부확률 공식 연산 프로세스
for i in range(len(df)):
    pa = df.iloc[i, 3]          # P(A): 실제 위기가구일 확률
    pa_c = 1.0 - pa             # P(A^c): 정상 가구일 확률
    
    # 분자: P(A ∩ B) = 실제로 위기이고 시스템에도 포착될 확률
    intersection = pa * p_system_true
    
    # 분모: P(B) = 시스템에 포착될 총 확률 (진짜 위기 포착 + 정상인데 오작동 포착)
    p_b = (pa * p_system_true) + (pa_c * p_system_false)
    
    # 조건부확률: P(A|B) = P(A ∩ B) / P(B)
    p_cond = intersection / p_b
    
    # 기댓값 계산: E(X) = 조건부확률 * 긴급 지원금
    exp_budget = p_cond * df.iloc[i, 2]
    
    conditional_probs.append(f"{round(p_cond * 100, 2)}%")
    expected_budgets.append(int(exp_budget))

df["징후 포착 시 조건부확률 P(A|B)"] = conditional_probs
df["필요 예산 기댓값 E(X) (만원)"] = expected_budgets

# 위험도(예산 기댓값) 순으로 행정 우선순위 정렬
df = df.sort_values(by="필요 예산 기댓값 E(X) (만원)", ascending=False).reset_index(drop=True)

# 4. 화면 출력
st.subheader("📊 조건부확률 연산 및 복지 자원 배정 우선순위 결과")
st.markdown("빅데이터 시스템에 '위기 징후(사건 B)'가 감지되었을 때, 이 가구가 진짜 복지 사각지대 가구일 '조건부확률 P(A|B)'과 예산 기댓값을 계산했습니다.")

st.dataframe(df, use_container_width=True)
st.markdown("---")

col1, col2 = st.columns(2)
with col1:
    st.subheader("💡 교과서 수식 검증")
    st.markdown("""
    **1. 위기 징후가 감지될 총 확률 P(B) :** P(B) = P(A ∩ B) + P(A^c ∩ B)  
    *(진짜 위기라서 포착 + 단순 연체/행정 착오로 포착)*
    
    **2. 징후 감지 시 실제 위기 가구일 조건부확률 P(A|B) :** P(A|B) = P(A ∩ B) / P(B)
    
    **3. 복지 예산 소요 기댓값 E(X) :** E(X) = 긴급 지원금 × P(A|B)
    """)

with col2:
    st.subheader("🏛️ 데이터 행정학적 의사결정 제언")
    top_household = df.iloc[0]["가구 분류 및 특징"]
    st.success(f"📌 **사회복지 공무원 최우선 방문 대상:** **{top_household}**")
    st.write(f"현재 복지 인력 **{officers}명**을 예산 기댓값이 높은 순서대로 긴급 배치하여 사각지대를 해소합니다.")
    st.caption("""
    - **정책적 시사점:** 모든 가구를 일일이 전수조사하는 것은 행정 인력 한계상 불가능합니다. 
    따라서 복잡한 징후를 조건부확률로 정량화하고, 복지 예산의 '기댓값'이 높은 가구를 우선 타겟팅하는 것이 수원세모녀 사건 같은 복지 사각지대 비극을 막는 가장 과학적인 행정 대안임을 증명합니다.
    """)