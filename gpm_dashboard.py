# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# 페이지 설정
st.set_page_config(
    page_title="GPM 인턴 관리 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS
st.markdown("""
<style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #e8eaf0;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stMetric label {
        color: #2c3e50 !important;
        font-weight: 600 !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #1f77b4 !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    .stMetric [data-testid="stMetricDelta"] {
        color: #555 !important;
    }
    h1 {
        color: #1f77b4;
        padding-bottom: 10px;
        border-bottom: 3px solid #1f77b4;
    }
    h2 {
        color: #2c3e50;
        margin-top: 20px;
    }
    h3 {
        color: #2c3e50;
        font-weight: 600;
    }
    .hire-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# 데이터 로드 함수
@st.cache_data
def load_data():
    """새로운 Excel 파일 로드 (GPM_DB/GPM_Dashboard.xlsx)"""
    try:
        excel_path = r'GPM_DB/GPM_Dashboard.xlsx'
        
        # 모든 시트 읽기
        students_df = pd.read_excel(excel_path, sheet_name='학생_Students')
        companies_df = pd.read_excel(excel_path, sheet_name='기업_Companies')
        projects_df = pd.read_excel(excel_path, sheet_name='프로젝트_Projects')
        matches_df = pd.read_excel(excel_path, sheet_name='매칭_Matches')
        weekly_df = pd.read_excel(excel_path, sheet_name='주차별_리포트_WeeklyReports')
        evaluations_df = pd.read_excel(excel_path, sheet_name='평가_Evaluations')
        issues_df = pd.read_excel(excel_path, sheet_name='이슈_Issues')
        attendance_df = pd.read_excel(excel_path, sheet_name='출석_Attendance')
        
        # 데이터 전처리 및 병합
        return prepare_data(students_df, companies_df, projects_df, matches_df,
                           weekly_df, evaluations_df, issues_df, attendance_df)
        
    except Exception as e:
        st.error(f"데이터 로드 실패: {e}")
        return None

def prepare_data(students_df, companies_df, projects_df, matches_df,
                 weekly_df, evaluations_df, issues_df, attendance_df):
    """데이터 전처리 및 병합"""
    
    # 1. Matches를 중심으로 모든 데이터 병합
    # Students 정보 추가
    merged = matches_df.merge(students_df, on='student_id', how='left')
    
    # Companies 정보 추가
    merged = merged.merge(companies_df, on='company_id', how='left')
    
    # Projects 정보 추가
    merged = merged.merge(projects_df, on=['project_id', 'company_id'], how='left')
    
    # 2. 각 매칭별 평가 데이터 집계
    eval_summary = evaluations_df.groupby('match_id').agg({
        'communication': 'mean',
        'understanding': 'mean',
        'diligence': 'mean',
        'initiative': 'mean',
        'skill': 'mean',
        'hiring_intent': 'mean',
        'week_number': 'max'  # 최대 주차
    }).reset_index()
    
    # 종합 성과 점수 계산 (5대 역량 평균)
    eval_summary['overall_score'] = eval_summary[
        ['communication', 'understanding', 'diligence', 'initiative', 'skill']
    ].mean(axis=1)
    
    merged = merged.merge(eval_summary, on='match_id', how='left')
    
    # 3. 출석률 계산
    attendance_summary = attendance_df.groupby('match_id').agg({
        'attended': 'mean'
    }).reset_index()
    attendance_summary.columns = ['match_id', 'attendance_rate']
    attendance_summary['attendance_rate'] = attendance_summary['attendance_rate'] * 100
    
    merged = merged.merge(attendance_summary, on='match_id', how='left')
    
    # 4. 목표 달성률 계산
    weekly_summary = weekly_df.groupby('match_id').agg({
        'goal_achievement_rate': 'mean'
    }).reset_index()
    
    merged = merged.merge(weekly_summary, on='match_id', how='left')
    
    # 5. 이슈 카운트
    issues_count = issues_df.groupby('match_id').size().reset_index(name='issue_count')
    merged = merged.merge(issues_count, on='match_id', how='left')
    merged['issue_count'] = merged['issue_count'].fillna(0)
    
    # NaN 값 처리
    merged['attendance_rate'] = merged['attendance_rate'].fillna(0)
    merged['goal_achievement_rate'] = merged['goal_achievement_rate'].fillna(0)
    
    return {
        'merged': merged,
        'students': students_df,
        'companies': companies_df,
        'projects': projects_df,
        'matches': matches_df,
        'weekly_reports': weekly_df,
        'evaluations': evaluations_df,
        'issues': issues_df,
        'attendance': attendance_df
    }

# 데이터 로드
data = load_data()

if data is None:
    st.error("데이터를 로드할 수 없습니다. 파일 경로를 확인해주세요.")
    st.stop()

# 사이드바 네비게이션
st.sidebar.title("🎯 GPM 인턴 관리 시스템")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "페이지 선택",
    ["📊 Executive Dashboard", 
     "📅 출석 관리", 
     "💡 역량 분석", 
     "🏆 성과 평가", 
     "🔮 예측 대시보드"],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.info("""
**GPM Dashboard v2.0**

Global People Management
인턴십 관리 종합 대시보드
""")

# 필터 (공통)
st.sidebar.markdown("### 🔍 필터")
merged_df = data['merged']

# 기업 필터
all_companies = ['전체'] + sorted(merged_df['company_name'].dropna().unique().tolist())
selected_company = st.sidebar.selectbox("기업 선택", all_companies)

# 필터 적용
if selected_company != '전체':
    filtered_df = merged_df[merged_df['company_name'] == selected_company]
else:
    filtered_df = merged_df.copy()

# ============================================================================
# PAGE 1: Executive Dashboard (경영진 요약)
# ============================================================================
if page == "📊 Executive Dashboard":
    st.title("📊 Executive Dashboard")
    st.markdown("### 한눈에 보는 핵심 지표")
    
    # =================================================================
    # 상단 KPI 카드 - 4개
    # =================================================================
    st.markdown("### 📊 주요 성과 지표 (KPI)")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # 현재 인턴 수 (매칭 상태)
        total_matched = len(filtered_df)
        st.metric(
            "👥 현재 인턴 수",
            f"{total_matched}명",
            "매칭 완료"
        )
    
    with col2:
        # 평균 출석률
        avg_attendance = filtered_df['attendance_rate'].mean()
        st.metric(
            "📅 평균 출석률",
            f"{avg_attendance:.1f}%",
            f"{avg_attendance - 85:.1f}%p"
        )
    
    with col3:
        # 종합 성과 점수 (5대 역량 평균)
        avg_overall = filtered_df['overall_score'].mean()
        st.metric(
            "🎯 종합 성과 점수",
            f"{avg_overall:.2f}/10",
            f"{avg_overall - 7.5:.2f}"
        )
    
    with col4:
        # 평균 채용의사
        avg_hiring = filtered_df['hiring_intent'].mean()
        st.metric(
            "💼 평균 채용의사",
            f"{avg_hiring:.2f}/10",
            f"{avg_hiring - 8:.2f}"
        )
    
    st.markdown("---")
    
    # =================================================================
    # 중앙 차트 - 3개
    # =================================================================
    st.markdown("### 📈 핵심 분석 차트")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # 1. 기업별 인턴 분포 (도넛 차트)
        company_dist = filtered_df['company_name'].value_counts().reset_index()
        company_dist.columns = ['기업', '인원']
        
        fig = px.pie(
            company_dist,
            values='인원',
            names='기업',
            title='🏢 기업별 인턴 분포',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=350, showlegend=True)
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        # 2. 주차별 성과 추이 (라인 차트)
        evaluations_df = data['evaluations']
        
        # 매칭별 주차별 평균 계산
        weekly_performance = evaluations_df.groupby('week_number').agg({
            'communication': 'mean',
            'understanding': 'mean',
            'diligence': 'mean',
            'initiative': 'mean',
            'skill': 'mean'
        }).reset_index()
        
        weekly_performance['overall'] = weekly_performance[
            ['communication', 'understanding', 'diligence', 'initiative', 'skill']
        ].mean(axis=1)
        
        fig = px.line(
            weekly_performance,
            x='week_number',
            y='overall',
            title='📈 주차별 성과 추이',
            markers=True,
            labels={'week_number': '주차', 'overall': '종합 성과'}
        )
        fig.add_hline(y=8.0, line_dash="dash", line_color="green", 
                     annotation_text="목표: 8.0")
        fig.update_layout(height=350, yaxis_range=[0, 10])
        st.plotly_chart(fig, width='stretch')
    
    with col3:
        # 3. 성과 vs 채용의사 (산점도)
        scatter_data = filtered_df[['name', 'company_name', 'overall_score', 'hiring_intent']].dropna()
        
        fig = px.scatter(
            scatter_data,
            x='overall_score',
            y='hiring_intent',
            color='company_name',
            hover_data=['name'],
            title='🎯 성과 vs 채용의사',
            labels={'overall_score': '종합 성과', 'hiring_intent': '채용의사', 'company_name': '기업'}
        )
        fig.add_shape(type="line", x0=8, y0=0, x1=8, y1=10, 
                     line=dict(dash="dash", color="gray"))
        fig.add_shape(type="line", x0=0, y0=8, x1=10, y1=8,
                     line=dict(dash="dash", color="gray"))
        fig.update_layout(height=350, xaxis_range=[0, 10], yaxis_range=[0, 10])
        st.plotly_chart(fig, width='stretch')
    
    st.markdown("---")
    
    # =================================================================
    # 하단 테이블 - 기업별 종합 현황
    # =================================================================
    st.markdown("### 📋 기업별 종합 현황")
    
    company_summary = filtered_df.groupby('company_name').agg({
        'match_id': 'count',
        'attendance_rate': 'mean',
        'communication': 'mean',
        'understanding': 'mean',
        'diligence': 'mean',
        'initiative': 'mean',
        'skill': 'mean',
        'hiring_intent': 'mean',
        'overall_score': 'mean'
    }).reset_index()
    
    company_summary.columns = [
        '기업명', '인원', '출석률(%)', '커뮤니케이션', '과제이해도', 
        '성실도', '주도성', '업무스킬', '채용의사', '종합성과'
    ]
    
    # 스타일 적용
    def color_score(val):
        if pd.isna(val):
            return ''
        if val >= 9.0:
            return 'background-color: #90EE90; color: black'
        elif val >= 8.0:
            return 'background-color: #FFE4B5; color: black'
        elif val >= 7.0:
            return 'background-color: #FFDAB9; color: black'
        else:
            return 'background-color: #FFB6C1; color: black'
    
    styled_df = company_summary.style.format({
        '출석률(%)': '{:.1f}',
        '커뮤니케이션': '{:.2f}',
        '과제이해도': '{:.2f}',
        '성실도': '{:.2f}',
        '주도성': '{:.2f}',
        '업무스킬': '{:.2f}',
        '채용의사': '{:.2f}',
        '종합성과': '{:.2f}'
    })
    
    score_cols = ['커뮤니케이션', '과제이해도', '성실도', '주도성', '업무스킬', '채용의사', '종합성과']
    for col in score_cols:
        styled_df = styled_df.applymap(color_score, subset=[col])
    
    st.dataframe(styled_df, width='stretch', height=300)

# ============================================================================
# PAGE 2: 출석 관리 (Attendance Tracking)
# ============================================================================
elif page == "📅 출석 관리":
    st.title("📅 출석 관리")
    st.markdown("### 출석 패턴 분석 및 관리")
    
    attendance_df = data['attendance']
    
    # 필터
    col1, col2 = st.columns(2)
    
    with col1:
        companies_list = ['전체'] + sorted(attendance_df.merge(
            data['companies'], on='company_id'
        )['company_name'].unique().tolist())
        selected_company_att = st.selectbox("기업 선택", companies_list, key='att_company')
    
    # 필터 적용 - 항상 company 정보를 추가
    filtered_att = attendance_df.merge(data['companies'], on='company_id', how='left')
    
    if selected_company_att != '전체':
        filtered_att = filtered_att[filtered_att['company_name'] == selected_company_att]
    
    # 출석률 게이지
    st.markdown("### 📊 출석률 현황")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        overall_rate = (filtered_att['attended'].mean() * 100) if len(filtered_att) > 0 else 0
        
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=overall_rate,
            title=dict(text="전체 출석률"),
            delta=dict(reference=90),
            gauge=dict(
                axis=dict(range=[None, 100]),
                bar=dict(color="darkblue"),
                steps=[
                    dict(range=[0, 70], color="lightgray"),
                    dict(range=[70, 85], color="lightyellow"),
                    dict(range=[85, 100], color="lightgreen")
                ],
                threshold=dict(
                    line=dict(color="red", width=4),
                    thickness=0.75,
                    value=90
                )
            )
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        # 기업별 출석률
        company_att = filtered_att.groupby('company_name').agg({
            'attended': lambda x: x.mean() * 100
        }).reset_index()
        company_att.columns = ['기업', '출석률']
        
        fig = px.bar(
            company_att,
            x='기업',
            y='출석률',
            title='기업별 출석률',
            color='출석률',
            color_continuous_scale='RdYlGn'
        )
        fig.add_hline(y=90, line_dash="dash", line_color="red")
        fig.update_layout(height=300, showlegend=False, yaxis_range=[0, 100])
        st.plotly_chart(fig, width='stretch')
    
    with col3:
        # 주차별 출석률
        filtered_att_dates = filtered_att.copy()
        filtered_att_dates['week'] = pd.to_datetime(filtered_att_dates['session_date']).dt.isocalendar().week
        
        weekly_att = filtered_att_dates.groupby('week').agg({
            'attended': lambda x: x.mean() * 100
        }).reset_index()
        weekly_att.columns = ['주차', '출석률']
        
        fig = px.line(
            weekly_att,
            x='주차',
            y='출석률',
            title='주차별 출석 패턴',
            markers=True
        )
        fig.update_layout(height=300, yaxis_range=[0, 100])
        st.plotly_chart(fig, width='stretch')
    
    # 상세 테이블
    st.markdown("### 📋 개인별 출석 상세")
    
    # 학생별 출석 집계
    student_att = filtered_att.merge(data['students'], on='student_id').groupby(['student_id', 'name']).agg({
        'attended': ['count', 'sum']
    }).reset_index()
    
    student_att.columns = ['student_id', '이름', '총일수', '출석일수']
    student_att['결석일수'] = student_att['총일수'] - student_att['출석일수']
    student_att['출석률(%)'] = (student_att['출석일수'] / student_att['총일수'] * 100)
    student_att = student_att.sort_values('출석률(%)', ascending=False)
    
    # 색상 코딩
    def color_attendance(val):
        if val >= 95:
            return 'background-color: #90EE90'
        elif val >= 90:
            return 'background-color: #FFE4B5'
        elif val >= 80:
            return 'background-color: #FFD700'
        else:
            return 'background-color: #FFB6C1'
    
    styled_att = student_att[['이름', '총일수', '출석일수', '결석일수', '출석률(%)']].style.format({
        '출석률(%)': '{:.1f}'
    }).applymap(color_attendance, subset=['출석률(%)'])
    
    st.dataframe(styled_att, width='stretch', height=400)

# ============================================================================
# PAGE 3: 역량 분석 (Competency Analysis)
# ============================================================================
elif page == "💡 역량 분석":
    st.title("💡 역량 분석")
    st.markdown("### 5대 역량 심층 분석")
    
    evaluations_df = data['evaluations']
    
    # 역량 명칭
    competencies = {
        'communication': '커뮤니케이션',
        'understanding': '과제 이해도',
        'diligence': '성실도',
        'initiative': '주도성',
        'skill': '업무스킬'
    }
    
    # 전체 평균 계산
    competency_avgs = {
        name_kr: evaluations_df[name_en].mean() 
        for name_en, name_kr in competencies.items()
    }
    
    # 레이더 차트
    st.markdown("### 🎯 5대 역량 레이더 차트")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=list(competency_avgs.values()),
            theta=list(competency_avgs.keys()),
            fill='toself',
            name='현재 평균'
        ))
        
        # 목표값 (8.0)
        fig.add_trace(go.Scatterpolar(
            r=[8.0] * 5,
            theta=list(competency_avgs.keys()),
            fill='toself',
            name='목표',
            line=dict(dash='dash', color='green')
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 10]
                )
            ),
            showlegend=True,
            height=400
        )
        
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.markdown("#### 📊 역량별 점수")
        for name_kr, score in competency_avgs.items():
            delta = score - 8.0
            st.metric(name_kr, f"{score:.2f}/10", f"{delta:+.2f}")
    
    st.markdown("---")
    
    # 주차별 역량 변화
    st.markdown("### 📈 주차별 역량 변화 트렌드")
    
    weekly_competency = evaluations_df.groupby('week_number')[list(competencies.keys())].mean().reset_index()
    
    fig = go.Figure()
    
    for col_en, col_kr in competencies.items():
        fig.add_trace(go.Scatter(
            x=weekly_competency['week_number'],
            y=weekly_competency[col_en],
            mode='lines+markers',
            name=col_kr
        ))
    
    fig.add_hline(y=8.0, line_dash="dash", line_color="green", annotation_text="목표: 8.0")
    fig.update_layout(
        height=400,
        yaxis_range=[0, 10],
        yaxis_title="점수",
        xaxis_title="주차"
    )
    
    st.plotly_chart(fig, width='stretch')
    
    # 기업별 역량 비교
    st.markdown("### 🏢 기업별 역량 비교")
    
    # 기업명 추가 (evaluations_df에 이미 company_id가 있음)
    company_competency = evaluations_df.merge(
        data['companies'], on='company_id', how='left'
    ).groupby('company_name')[list(competencies.keys())].mean().reset_index()
    
    # 데이터 변환
    melted = company_competency.melt(
        id_vars='company_name',
        value_vars=list(competencies.keys()),
        var_name='역량',
        value_name='점수'
    )
    melted['역량'] = melted['역량'].map(competencies)
    
    fig = px.bar(
        melted,
        x='company_name',
        y='점수',
        color='역량',
        barmode='group',
        title='기업별 역량 비교',
        labels={'company_name': '기업'}
    )
    fig.add_hline(y=8.0, line_dash="dash", line_color="green")
    fig.update_layout(height=400, yaxis_range=[0, 10])
    st.plotly_chart(fig, width='stretch')
    
    # 역량 vs 목표달성률 상관관계
    st.markdown("### 🔗 역량 vs 목표달성률 상관관계")
    
    # 매칭별 평균 역량과 목표달성률
    corr_data = evaluations_df.groupby('match_id')[list(competencies.keys())].mean().reset_index()
    corr_data['overall'] = corr_data[list(competencies.keys())].mean(axis=1)
    
    weekly_goals = data['weekly_reports'].groupby('match_id')['goal_achievement_rate'].mean().reset_index()
    corr_data = corr_data.merge(weekly_goals, on='match_id', how='left')
    
    fig = px.scatter(
        corr_data,
        x='overall',
        y='goal_achievement_rate',
        title='종합 성과 vs 목표 달성률',
        trendline='ols',
        labels={'overall': '종합 역량 점수', 'goal_achievement_rate': '목표 달성률(%)'}
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, width='stretch')
    
    # 상관계수
    if len(corr_data.dropna()) > 0:
        correlation = corr_data['overall'].corr(corr_data['goal_achievement_rate'])
        st.info(f"📊 **상관계수**: {correlation:.3f} - "
               f"{'강한 양의 상관관계' if correlation > 0.7 else '양의 상관관계' if correlation > 0.3 else '약한 상관관계'}")

# ============================================================================
# PAGE 4: 성과 평가 (Performance Review)
# ============================================================================
elif page == "🏆 성과 평가":
    st.title("🏆 성과 평가")
    st.markdown("### 우수 인재 발굴 및 성과 추적")
    
    merged_df = data['merged']
    evaluations_df = data['evaluations']
    
    # 역량별 성과 분포
    st.markdown("### 📊 역량별 성과 분포")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 박스플롯
        competencies_en = ['communication', 'understanding', 'diligence', 'initiative', 'skill']
        competencies_kr = ['커뮤니케이션', '과제 이해도', '성실도', '주도성', '업무스킬']
        
        comp_data = evaluations_df[competencies_en].melt(var_name='역량', value_name='점수')
        comp_data['역량'] = comp_data['역량'].map(dict(zip(competencies_en, competencies_kr)))
        
        fig = px.box(
            comp_data,
            x='역량',
            y='점수',
            title='역량별 점수 분포',
            color='역량',
            points='all'
        )
        fig.update_layout(height=400, showlegend=False, yaxis_range=[0, 10])
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        # 채용의사 분포
        fig = px.histogram(
            evaluations_df,
            x='hiring_intent',
            title='채용의사 점수 분포',
            nbins=10,
            labels={'hiring_intent': '채용의사 점수'}
        )
        fig.add_vline(x=9, line_dash="dash", line_color="green", annotation_text="Strong Hire 기준")
        fig.update_layout(height=400)
        st.plotly_chart(fig, width='stretch')
    
    st.markdown("---")
    
    # Top Performers
    st.markdown("### 🏅 Top Performers")
    
    top_performers = merged_df.dropna(subset=['overall_score']).nlargest(10, 'overall_score')
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🥇 종합 성과 Top 10")
        for idx, row in top_performers.iterrows():
            rank = top_performers.index.get_loc(idx) + 1
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
            st.markdown(f"{medal} **{row['name']}** ({row['company_name']}) - {row['overall_score']:.2f}점")
    
    with col2:
        st.markdown("#### 💼 채용의사 Top 10")
        top_hiring = merged_df.dropna(subset=['hiring_intent']).nlargest(10, 'hiring_intent')
        for idx, row in top_hiring.iterrows():
            rank = top_hiring.index.get_loc(idx) + 1
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
            st.markdown(f"{medal} **{row['name']}** - {row['hiring_intent']:.2f}점")
    
    with col3:
        st.markdown("#### 🎯 목표달성률 Top 10")
        top_achievement = merged_df.dropna(subset=['goal_achievement_rate']).nlargest(10, 'goal_achievement_rate')
        for idx, row in top_achievement.iterrows():
            rank = top_achievement.index.get_loc(idx) + 1
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
            st.markdown(f"{medal} **{row['name']}** - {row['goal_achievement_rate']:.1f}%")
    
    st.markdown("---")
    
    # 채용 추천 인재 카드
    st.markdown("### 💎 채용 추천 인재 (채용의사 9점 이상)")
    
    strong_hires = merged_df[merged_df['hiring_intent'] >= 9.0].sort_values('hiring_intent', ascending=False)
    
    if len(strong_hires) > 0:
        cols = st.columns(3)
        for idx, (_, row) in enumerate(strong_hires.iterrows()):
            with cols[idx % 3]:
                # 강점 역량 찾기
                competencies_scores = {
                    '커뮤니케이션': row.get('communication', 0),
                    '과제이해도': row.get('understanding', 0),
                    '성실도': row.get('diligence', 0),
                    '주도성': row.get('initiative', 0),
                    '업무스킬': row.get('skill', 0)
                }
                top_competency = max(competencies_scores.items(), key=lambda x: x[1])
                
                st.markdown(f"""
                <div class="hire-card">
                    <h3>⭐ {row['name']}</h3>
                    <p><b>기업:</b> {row['company_name']}</p>
                    <p><b>전공:</b> {row['major']}</p>
                    <p><b>종합 성과:</b> {row['overall_score']:.2f}/10</p>
                    <p><b>채용의사:</b> {row['hiring_intent']:.2f}/10</p>
                    <p><b>강점 역량:</b> {top_competency[0]} ({top_competency[1]:.2f})</p>
                    <p><b>출석률:</b> {row['attendance_rate']:.1f}%</p>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("현재 채용의사 9점 이상인 인재가 없습니다.")

# ============================================================================
# PAGE 5: 예측 대시보드 (Predictive Analytics)
# ============================================================================
elif page == "🔮 예측 대시보드":
    st.title("🔮 예측 대시보드")
    st.markdown("### 이탈 위험 감지 및 채용 가능성 예측")
    
    merged_df = data['merged']
    
    # 이탈 위험도 매트릭스
    st.markdown("### ⚠️ 이탈 위험도 매트릭스 (성실도 x 주도성)")
    
    risk_data = merged_df[['name', 'company_name', 'diligence', 'initiative', 
                           'overall_score', 'hiring_intent', 'issue_count']].dropna()
    
    # 위험도 분류
    def classify_risk(row):
        if row['diligence'] < 7 and row['initiative'] < 7:
            return '높음'
        elif row['diligence'] < 8 or row['initiative'] < 8:
            return '중간'
        else:
            return '낮음'
    
    risk_data['risk_level'] = risk_data.apply(classify_risk, axis=1)
    
    fig = px.scatter(
        risk_data,
        x='initiative',
        y='diligence',
        size='issue_count',
        color='risk_level',
        hover_data=['name', 'company_name', 'overall_score'],
        title='이탈 위험도 분석 (주도성 x 성실도)',
        labels={'initiative': '주도성', 'diligence': '성실도', 'risk_level': '위험도'},
        color_discrete_map={'높음': 'red', '중간': 'orange', '낮음': 'green'}
    )
    
    # 기준선
    fig.add_shape(type="line", x0=7, y0=0, x1=7, y1=10, line=dict(dash="dash", color="gray"))
    fig.add_shape(type="line", x0=0, y0=7, x1=10, y1=7, line=dict(dash="dash", color="gray"))
    
    # 위험 구역 표시
    fig.add_shape(type="rect", x0=0, y0=0, x1=7, y1=7,
                 fillcolor="red", opacity=0.1, line_width=0)
    
    fig.update_layout(height=500, xaxis_range=[0, 10], yaxis_range=[0, 10])
    st.plotly_chart(fig, width='stretch')
    
    st.markdown("---")
    
    # 채용 추천 모델
    st.markdown("### 🚦 채용 추천 모델 (신호등 시스템)")
    
    def classify_hire(row):
        if row['overall_score'] > 8 and row['hiring_intent'] > 8:
            return 'Strong Hire'
        elif row['overall_score'] > 8 or row['hiring_intent'] > 8:
            return 'Potential Hire'
        else:
            return 'Not Ready'
    
    merged_df['hire_classification'] = merged_df.apply(classify_hire, axis=1)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🟢 Strong Hire")
        st.markdown("**종합성과 > 8 AND 채용의사 > 8**")
        strong = merged_df[merged_df['hire_classification'] == 'Strong Hire']
        st.metric("인원", f"{len(strong)}명")
        
        for _, row in strong.iterrows():
            st.success(f"""
            **{row['name']}** ({row['company_name']})
            - 종합성과: {row['overall_score']:.2f}
            - 채용의사: {row['hiring_intent']:.2f}
            """)
    
    with col2:
        st.markdown("#### 🟡 Potential Hire")
        st.markdown("**종합성과 OR 채용의사 중 하나만 8점 이상**")
        potential = merged_df[merged_df['hire_classification'] == 'Potential Hire']
        st.metric("인원", f"{len(potential)}명")
        
        for _, row in potential.iterrows():
            st.warning(f"""
            **{row['name']}** ({row['company_name']})
            - 종합성과: {row['overall_score']:.2f}
            - 채용의사: {row['hiring_intent']:.2f}
            """)
    
    with col3:
        st.markdown("#### 🔴 Not Ready")
        st.markdown("**두 점수 모두 8점 미만**")
        not_ready = merged_df[merged_df['hire_classification'] == 'Not Ready']
        st.metric("인원", f"{len(not_ready)}명")
        
        for _, row in not_ready.iterrows():
            st.error(f"""
            **{row['name']}** ({row['company_name']})
            - 종합성과: {row['overall_score']:.2f}
            - 채용의사: {row['hiring_intent']:.2f}
            """)
    
    st.markdown("---")
    
    # 조기 경보 리스트
    st.markdown("### 🚨 조기 경보 리스트 (이탈 위험군 + Not Ready)")
    
    alert_list = merged_df[
        (merged_df['hire_classification'] == 'Not Ready') | 
        (merged_df.apply(lambda x: classify_risk(x) == '높음', axis=1))
    ].copy()
    
    if len(alert_list) > 0:
        for _, row in alert_list.iterrows():
            # 부족한 역량 찾기
            weak_competencies = []
            if row['communication'] < 8:
                weak_competencies.append(f"커뮤니케이션({row['communication']:.1f})")
            if row['understanding'] < 8:
                weak_competencies.append(f"과제이해도({row['understanding']:.1f})")
            if row['diligence'] < 8:
                weak_competencies.append(f"성실도({row['diligence']:.1f})")
            if row['initiative'] < 8:
                weak_competencies.append(f"주도성({row['initiative']:.1f})")
            if row['skill'] < 8:
                weak_competencies.append(f"업무스킬({row['skill']:.1f})")
            
            # 이슈 정보
            issues = data['issues'][data['issues']['match_id'] == row['match_id']]
            issue_desc = issues['description'].tolist() if len(issues) > 0 else []
            
            with st.expander(f"⚠️ {row['name']} ({row['company_name']}) - 종합성과: {row['overall_score']:.2f}"):
                st.write(f"**부족한 역량**: {', '.join(weak_competencies) if weak_competencies else '없음'}")
                st.write(f"**출석률**: {row['attendance_rate']:.1f}%")
                st.write(f"**이슈 수**: {int(row['issue_count'])}건")
                if issue_desc:
                    st.write(f"**주요 이슈**: {', '.join(issue_desc)}")
                
                st.markdown("**💡 추천 액션:**")
                if row['diligence'] < 8:
                    st.write("- 📌 성실도 향상: 업무 스케줄 관리 멘토링 강화")
                if row['initiative'] < 8:
                    st.write("- 📌 주도성 향상: 자율 프로젝트 기회 제공")
                if row['attendance_rate'] < 90:
                    st.write("- 📌 출석률 개선: 1:1 면담 실시")
                if row['issue_count'] > 0:
                    st.write("- 📌 이슈 해결: 신속한 지원 및 환경 개선")
    else:
        st.success("✅ 현재 경보 대상자가 없습니다!")

# 푸터
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>🚀 GPM Dashboard v2.0 | Powered by Streamlit & Plotly</p>
    <p>📊 Global People Management System - 인턴십 관리 종합 대시보드</p>
</div>
""", unsafe_allow_html=True)
