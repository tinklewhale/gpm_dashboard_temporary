# GPM Dashboard v2.0 📊

Global People Management - 인턴십 관리 종합 대시보드

## 🌟 주요 기능

### 5개 대시보드 페이지

1. **📊 Executive Dashboard** - 경영진 요약 (KPI, 차트, 기업별 현황)
2. **📅 출석 관리** - 출석률 분석 및 패턴 추적
3. **💡 역량 분석** - 5대 역량 심층 분석
4. **🏆 성과 평가** - Top Performers 및 채용 추천 인재
5. **🔮 예측 대시보드** - 이탈 위험 감지 및 채용 가능성 예측

## 🎯 5대 역량 평가

- 커뮤니케이션
- 과제 이해도
- 성실도
- 주도성
- 업무스킬

## 🚀 실행 방법

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 대시보드 실행

```bash
streamlit run gpm_dashboard.py
```

### 3. 브라우저 접속

자동으로 브라우저가 열립니다. 수동 접속: http://localhost:8501

## 📁 데이터 구조

```
GPM_DB/
└── GPM_Dashboard.xlsx
    ├── 학생_Students
    ├── 기업_Companies
    ├── 프로젝트_Projects
    ├── 매칭_Matches
    ├── 주차별_리포트_WeeklyReports
    ├── 평가_Evaluations
    ├── 이슈_Issues
    └── 출석_Attendance
```

## 🛠 기술 스택

- Python 3.13
- Streamlit
- Pandas
- Plotly
- NumPy
- Statsmodels

## 📊 주요 지표

- **현재 인턴 수**: 매칭 완료 인원
- **평균 출석률**: 전체 출석률
- **종합 성과 점수**: 5대 역량 평균
- **평균 채용의사**: 채용 추천 점수

## 🎨 특징

- 반응형 레이아웃
- 실시간 데이터 시각화
- 인터랙티브 차트
- 이탈 위험 예측
- 채용 추천 시스템

---

**Powered by Streamlit & Plotly** 🚀
