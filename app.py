import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO
import gspread
from google.oauth2.service_account import Credentials

# ------------------------------------------------------------------------------
# [설정] 배포 후 생성된 새 Streamlit 앱 주소를 여기에 입력하세요.
# ------------------------------------------------------------------------------
APP_URL = "https://bycxmgtuqxh65ipzp8btmm.streamlit.app"

# 1. 페이지 기본 설정 (모바일 최적화)
st.set_page_config(
    page_title="물속에서 드러나는 나 - 수영 간이 MBTI",
    page_icon="🏊",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 2. 모바일 친화적 아쿠아 블루 UI CSS
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

    .stApp {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 50%, #dbeafe 100%);
        font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #0f172a;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 640px !important;
    }

    .title-container {
        text-align: center;
        padding: 8px 0 20px 0;
    }
    .badge-pill {
        display: inline-block;
        background: #e0f2fe;
        color: #0369a1;
        font-size: 0.82rem;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 999px;
        margin-bottom: 10px;
        border: 1px solid #bae6fd;
    }
    .main-title {
        color: #0f172a;
        font-size: 2.02rem;
        font-weight: 800;
        margin-bottom: 6px;
        letter-spacing: -0.7px;
        word-break: keep-all;
    }
    .sub-title {
        color: #475569;
        font-size: 0.96rem;
        font-weight: 500;
        word-break: keep-all;
    }

    .guide-box {
        background-color: #f8fafc;
        border-left: 4px solid #0284c7;
        padding: 13px 15px;
        border-radius: 10px;
        font-size: 0.92rem;
        color: #334155;
        font-weight: 600;
        margin-bottom: 18px;
        line-height: 1.52;
        word-break: keep-all;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.9) !important;
        border-radius: 22px !important;
        padding: 24px 20px !important;
        box-shadow: 0 12px 24px -6px rgba(15, 23, 42, 0.07) !important;
        margin-bottom: 18px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        background-color: rgba(255, 255, 255, 0.78);
        padding: 5px;
        border-radius: 14px;
        gap: 4px;
        margin-bottom: 18px;
    }
    .stTabs [data-baseweb="tab"] {
        flex: 1;
        height: 44px;
        border-radius: 10px !important;
        font-size: 0.9rem !important;
        font-weight: 700 !important;
        color: #64748b !important;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        color: #0284c7 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    label[data-testid="stWidgetLabel"] p {
        color: #1e293b !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
    }
    div[data-baseweb="input"] > div {
        border-radius: 12px !important;
        border-color: #cbd5e1 !important;
        background-color: #f8fafc !important;
        min-height: 46px !important;
    }

    .question-badge {
        display: inline-block;
        background-color: #e0f2fe;
        color: #0284c7;
        font-weight: 800;
        font-size: 0.88rem;
        padding: 4px 12px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .question-title {
        font-size: 1.32rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 20px;
        line-height: 1.45;
        word-break: keep-all;
    }

    div[role="radiogroup"] {
        gap: 12px;
    }
    div[role="radiogroup"] > label {
        background-color: #f8fafc !important;
        border: 2px solid #e2e8f0 !important;
        padding: 18px 16px !important;
        border-radius: 16px !important;
        transition: all 0.18s ease !important;
        cursor: pointer;
        margin: 0 !important;
    }
    div[role="radiogroup"] > label:hover {
        border-color: #38bdf8 !important;
        background-color: #f0f9ff !important;
    }
    div[role="radiogroup"] > label:has(input:checked) {
        border-color: #0284c7 !important;
        background-color: #f0f9ff !important;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.15) !important;
    }
    div[role="radiogroup"] label p {
        font-size: 1.06rem !important;
        font-weight: 600 !important;
        color: #1e293b !important;
        line-height: 1.48 !important;
        word-break: keep-all;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284c7 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        min-height: 50px !important;
        border: none !important;
        box-shadow: 0 6px 14px -3px rgba(2, 132, 199, 0.35) !important;
    }
    .stButton > button[kind="secondary"] {
        background-color: #f1f5f9 !important;
        color: #334155 !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 1.02rem !important;
        min-height: 50px !important;
        border: 1px solid #cbd5e1 !important;
    }

    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #0284c7, #2563eb) !important;
    }

    .report-hero {
        background: linear-gradient(135deg, #e0f2fe 0%, #dbeafe 100%);
        border-radius: 18px;
        padding: 24px 16px;
        text-align: center;
        margin-bottom: 18px;
    }
    .report-mbti {
        color: #0369a1;
        font-size: 3.6rem;
        font-weight: 900;
        letter-spacing: 3px;
        margin: 4px 0;
        line-height: 1.1;
    }
    .report-alias {
        color: #0f172a;
        font-size: 1.25rem;
        font-weight: 800;
        margin-bottom: 10px;
        word-break: keep-all;
    }
    .tag-chip {
        display: inline-block;
        background-color: #ffffff;
        color: #0369a1;
        font-size: 0.82rem;
        font-weight: 700;
        padding: 4px 11px;
        border-radius: 999px;
        margin: 3px;
    }
    .info-section {
        background-color: #f8fafc;
        border-left: 4px solid #0284c7;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    .info-section-title {
        font-size: 1rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 5px;
    }
    .info-section-text {
        font-size: 0.94rem;
        color: #334155;
        line-height: 1.58;
        margin: 0;
        word-break: keep-all;
    }
    .notice-box {
        background-color: #f0f9ff;
        border-left: 4px solid #0ea5e9;
        border-radius: 12px;
        padding: 13px 15px;
        margin-top: 14px;
        font-size: 0.88rem;
        color: #0c4a6e;
        line-height: 1.55;
        word-break: keep-all;
    }
</style>
""", unsafe_allow_html=True)

# 3. 정제된 20개 수영 문항 데이터 (글머리 번호, 영역 라벨, Ⓐ/Ⓑ 기호 제거 완료)
QUESTIONS = [
    # E / I (1~5번)
    {"q": "수영장에 가는 이유는", "a": "강습반 사람들 만나는 재미가 반이다.", "b": "물속에서 혼자만의 시간을 갖는 게 좋다.", "type_a": "E", "type_b": "I"},
    {"q": "레인에서 쉬는 동안 나는", "a": "옆 사람과 \"오늘 물 차갑죠?\" 하며 이야기를 나눈다.", "b": "숨 고르며 조용히 다음 바퀴를 준비한다.", "type_a": "E", "type_b": "I"},
    {"q": "강습반에 새로 온 회원이 있으면", "a": "먼저 말을 걸고 순서나 분위기를 알려 준다.", "b": "눈인사 정도 하고 자연스럽게 친해지길 기다린다.", "type_a": "E", "type_b": "I"},
    {"q": "강습 끝나고 \"커피 한잔 하실래요?\"라는 말을 들으면", "a": "좋다! 수영 후 뒤풀이가 진짜 낙이다.", "b": "가끔은 좋지만 대개는 바로 집에 가서 쉬고 싶다.", "type_a": "E", "type_b": "I"},
    {"q": "나에게 맞는 수영 방식은", "a": "여럿이 함께하는 강습반이나 동호회다.", "b": "내 페이스대로 하는 자유수영이다.", "type_a": "E", "type_b": "I"},
    # S / N (6~10번)
    {"q": "새로운 영법을 배울 때 나는", "a": "강사님이 알려 주는 동작을 하나하나 정확히 따라 한다.", "b": "전체 리듬과 느낌부터 잡고 나서 세부를 다듬는다.", "type_a": "S", "type_b": "N"},
    {"q": "강사님 설명 중 더 와닿는 건", "a": "\"팔꿈치를 세우고 손끝부터 물에 넣으세요.\"", "b": "\"물을 잡아서 몸 뒤로 밀어낸다고 생각하세요.\"", "type_a": "S", "type_b": "N"},
    {"q": "수영 실력을 확인하는 방법은", "a": "100m 기록이나 스트로크 수 같은 숫자로 본다.", "b": "\"오늘 물을 잘 탔다\"는 몸의 느낌으로 안다.", "type_a": "S", "type_b": "N"},
    {"q": "수영 영상을 볼 때 주로", "a": "발차기 횟수, 손 위치 같은 구체적인 동작을 본다.", "b": "선수의 전체 흐름과 물 위를 미끄러지는 느낌을 본다.", "type_a": "S", "type_b": "N"},
    {"q": "수영하면서 드는 생각은", "a": "지금 몇 바퀴째인지, 남은 거리가 얼마인지다.", "b": "오만 가지 생각이 떠올랐다가 흘러간다.", "type_a": "S", "type_b": "N"},
    # T / F (11~15번)
    {"q": "레인에서 느린 분이 앞에서 계속 막으면", "a": "실력 순서대로 출발하자고 정리하는 게 맞다고 본다.", "b": "그분 마음 상할까 봐 그냥 맞춰서 천천히 간다.", "type_a": "T", "type_b": "F"},
    {"q": "동료 회원이 \"제 자유형 어때요?\"라고 물으면", "a": "고칠 점을 정확히 짚어 준다.", "b": "좋아진 점부터 칭찬하고 조심스럽게 조언한다.", "type_a": "T", "type_b": "F"},
    {"q": "강습반을 고를 때 중요한 건", "a": "강사의 실력과 체계적인 커리큘럼이다.", "b": "반 분위기와 사람들과의 궁합이다.", "type_a": "T", "type_b": "F"},
    {"q": "마스터즈 대회에서 기록이 아쉽게 나오면", "a": "어디서 시간을 잃었는지 구간별로 분석한다.", "b": "함께 응원해 준 사람들 덕분에 즐거웠으면 됐다.", "type_a": "T", "type_b": "F"},
    {"q": "수영장 규칙(수모 착용, 샤워 후 입수 등)을 안 지키는 사람을 보면", "a": "규칙은 모두를 위한 것이니 지켜야 한다고 생각한다.", "b": "사정이 있겠지 하고 일단 넘어간다.", "type_a": "T", "type_b": "F"},
    # J / P (16~20번)
    {"q": "수영 가는 날은", "a": "요일과 시간이 정해져 있고 웬만하면 빠지지 않는다.", "b": "그날 컨디션과 일정 봐서 간다.", "type_a": "J", "type_b": "P"},
    {"q": "자유수영 할 때 나는", "a": "\"워밍업 200, 자유형 인터벌 10회\" 식으로 계획을 세워 간다.", "b": "물에 들어가서 기분 따라 영법과 거리를 정한다.", "type_a": "J", "type_b": "P"},
    {"q": "수영 가방은", "a": "전날 미리 챙겨 두고, 물건마다 자리가 정해져 있다.", "b": "나가기 직전에 급히 챙기다가 가끔 수경을 두고 온다.", "type_a": "J", "type_b": "P"},
    {"q": "강습 중 강사님이 갑자기 \"오늘은 오리발 데이!\"라고 하면", "a": "계획에 없던 거라 살짝 당황스럽다.", "b": "오히려 신나고 재미있다.", "type_a": "J", "type_b": "P"},
    {"q": "대회나 장거리 수영 도전을 앞두면", "a": "몇 주 전부터 훈련 계획표를 짜서 준비한다.", "b": "평소대로 하다가 가까워지면 집중해서 준비한다.", "type_a": "J", "type_b": "P"},
]

# 4. 16가지 유형별 "물속의 나" 별명 & 수영 스타일 리포트
MBTI_DESC = {
    "ISTJ": {
        "alias": "오차 없는 성실한 메트로놈",
        "tags": ["#출석왕", "#정석자세장인", "#흔들림없는페이스"],
        "summary": "정해진 요일과 시간에 어김없이 레인에 들어서는 성실파 스위머입니다. 강사님의 기본기 교정 포인트를 묵묵히 반복하며, 기복 없이 일정한 랩타임을 유지하는 탄탄한 실력자입니다.",
        "tip": "기록과 자세의 완성도만큼 가끔은 오리발이나 스노클을 끼고 물속의 여유로운 글라이딩도 즐겨 보세요.",
        "match": "ESFP, ESTP (지루할 수 있는 반복 훈련에 유쾌한 활력을 불어넣어 주는 레인 짝꿍)"
    },
    "ISFJ": {
        "alias": "레인의 질서를 지키는 따뜻한 배려왕",
        "tags": ["#안전거리유지", "#조용한실력자", "#세심한챙김"],
        "summary": "레인 에티켓을 누구보다 잘 지키며 앞뒤 회원 간격과 컨디션을 세심하게 배려하는 스위머입니다. 말없이 꾸준히 연습해 어느새 영법이 가장 단정하게 잡혀 있는 숨은 고수입니다.",
        "tip": "앞사람 속도에 맞춰주느라 내 페이스를 계속 양보하지 말고, 가끔은 빠른 레인에서 시원하게 물살을 갈라 보세요.",
        "match": "ESFP, ESTP (나의 조용한 배려에 밝은 웃음으로 보답해 주는 레인 짝꿍)"
    },
    "INFJ": {
        "alias": "물속에서 내면을 닦는 고요한 순례자",
        "tags": ["#물멍힐링", "#깊은호흡", "#부드러운스트로크"],
        "summary": "물살을 가르는 규칙적인 호흡 속에서 하루의 생각을 정리하고 마음의 평화를 얻는 스위머입니다. 거칠게 힘을 쓰기보다 물의 흐름과 하나가 되는 우아한 영법을 추구합니다.",
        "tip": "혼자 깊이 몰입하는 수영도 좋지만, 가끔은 강습반 동료들과 자세 팁을 나누면 새로운 돌파구가 열립니다.",
        "match": "ENFP, ENTP (나의 고요한 수영 루틴에 신선한 재미를 더해 주는 레인 짝꿍)"
    },
    "INTJ": {
        "alias": "유체역학을 설계하는 레인의 전략가",
        "tags": ["#스트로크수계산", "#효율극대화", "#독립적훈련"],
        "summary": "수영을 가장 과학적이고 효율적으로 분석하는 전략가입니다. 한 번의 스트로크로 얼마나 멀리 미끄러질지(DPS) 끊임없이 연구하며, 나만의 체계적인 훈련 루틴으로 기록을 단축합니다.",
        "tip": "완벽한 자세 교정에 집중하다가 어깨나 허리에 힘이 들어가지 않도록 힘을 빼는 연습을 곁들여 보세요.",
        "match": "ENFP, ENTP (나의 치밀한 훈련 계획에 즐거운 에너지를 더해 주는 레인 짝꿍)"
    },
    "ISTP": {
        "alias": "군더더기 없는 실전형 물개",
        "tags": ["#힘빼기고수", "#감각적실전파", "#쿨한자유수영"],
        "summary": "불필요한 동작 없이 최소한의 힘으로 가장 효율적으로 나아가는 실전파 물개입니다. 복잡한 이론보다 물속에서 직접 몸으로 부딪히며 빠르게 감각을 익힙니다.",
        "tip": "혼자 자유수영으로 충분히 잘 타시지만, 가끔 원포인트 레슨이나 영상 촬영을 해보면 기록이 한 단계 더 뜁니다.",
        "match": "ESFJ, ESTJ (나의 자유로움을 존중하며 강습 일정을 챙겨 주는 레인 짝꿍)"
    },
    "ISFP": {
        "alias": "물결을 즐기는 자유로운 인어",
        "tags": ["#유연한글라이딩", "#감성스위머", "#기분따라영법선택"],
        "summary": "기록 경쟁보다 물속에 떠 있는 포근함과 유영하는 자유로움 자체를 사랑하는 스위머입니다. 물의 저항을 부드럽게 흘려보내는 유연한 몸놀림과 감각이 뛰어납니다.",
        "tip": "컨디션 좋은 날엔 평소보다 200m만 더 길게 완주해 보면 지구력이 놀라울 만큼 자라납니다.",
        "match": "ENFJ, ESFJ (나의 감성을 이해하고 따뜻하게 응원해 주는 레인 짝꿍)"
    },
    "INFP": {
        "alias": "물속의 시인이자 평화로운 명상가",
        "tags": ["#물속명상가", "#나만의속도", "#힐링스위머"],
        "summary": "수영장 레인이 세상에서 가장 아늑한 나만의 안식처인 명상가입니다. 몇 바퀴를 돌았는지 잊을 만큼 깊은 상념과 평온함 속에서 지친 마음을 회복합니다.",
        "tip": "가방 챙기기가 귀찮아 망설여질 땐 '일단 샤워만 하고 물에 들어가자'고 가볍게 출발해 보세요.",
        "match": "ENFJ, ENTJ (나의 페이스를 응원하며 목표 완주를 도와주는 레인 짝꿍)"
    },
    "INTP": {
        "alias": "부력과 추진력을 탐구하는 물속 과학자",
        "tags": ["#원리탐구왕", "#수영영상분석가", "#호기심만렙"],
        "summary": "'왜 여기서 물을 눌러야 몸이 뜨는지' 원리가 납득되어야 직성이 풀리는 탐구형 스위머입니다. 유튜브 수영 분석 영상을 섭렵하며 새로운 드릴을 실험해 보는 재미에 푹 빠져 있습니다.",
        "tip": "머릿속으로 완벽한 폼을 그리느라 멈추기보다, 일단 50m씩 끊어서 몸에 익히는 반복 훈련을 더해 보세요.",
        "match": "ENTJ, ESTJ (나의 분석과 아이디어를 실전 훈련으로 연결해 주는 레인 짝꿍)"
    },
    "ESTP": {
        "alias": "거침없이 물살을 가르는 스프린터",
        "tags": ["#폭발적스피드", "#오리발데이환영", "#현장실전파"],
        "summary": "긴 설명보다 일단 물에 뛰어들어 시원하게 질주할 때 살아 있음을 느끼는 스프린터입니다. 오리발 데이나 대시 훈련처럼 박진감 넘치는 순간에 가장 빛나는 에너지를 발휘합니다.",
        "tip": "전력 질주도 멋지지만, 가끔은 아주 천천히 호흡을 가다듬는 이지 스윔(Easy Swim)으로 지구력을 길러 보세요.",
        "match": "ISFJ, ISTJ (나의 폭발적인 추진력에 안정적인 페이스를 더해 주는 레인 짝꿍)"
    },
    "ESFP": {
        "alias": "강습반의 인간 비타민 돌고래",
        "tags": ["#강습반인싸", "#뒤풀이총무", "#즐거운물놀이"],
        "summary": "강습반 회원들과 인사하고 웃으며 수영하는 시간이 하루 중 가장 행복한 분위기 메이커입니다. 신나는 에너지로 레인 전체의 텐션을 끌어올리는 타고난 돌고래입니다.",
        "tip": "즐거운 수다와 뒤풀이만큼, 한 바퀴 돌 때는 호흡과 킥 리듬에 온전히 집중하는 구간도 만들어 보세요.",
        "match": "ISTJ, ISFJ (나의 자유분방함을 든든하게 받쳐 주는 레인 짝꿍)"
    },
    "ENFP": {
        "alias": "물 위를 날아오르는 열정 아쿠아리스트",
        "tags": ["#긍정에너지", "#접영도전러", "#리액션장인"],
        "summary": "새로운 영법과 도전에 눈이 반짝이며, 동료들의 작은 발전에도 진심으로 박수를 보내는 열정파입니다. 물속에서의 상쾌한 느낌을 온몸으로 표현하는 즐거운 스위머입니다.",
        "tip": "접영·턴·스타트 등 배우고 싶은 게 많을수록 이번 달 집중할 핵심 동작 한 가지만 정해 완성해 보세요.",
        "match": "INFJ, INTJ (나의 넘치는 열정에 차분한 방향을 잡아 주는 레인 짝꿍)"
    },
    "ENTP": {
        "alias": "새로운 영법과 챌린지를 즐기는 개척자",
        "tags": ["#변칙훈련매니아", "#호기심스위머", "#재치만점입담"],
        "summary": "똑같은 자유형 1,000m보다 개인혼영(IM), 스컬링, 수중 턴 같은 다채로운 시도를 즐기는 혁신가입니다. 쉬는 시간 재치 있는 한마디로 레인의 긴장을 단번에 풀어 줍니다.",
        "tip": "새로운 드릴을 시도하는 재미만큼 기본 지구력 훈련을 꾸준히 쌓으면 마스터즈 대회에서도 다크호스가 됩니다.",
        "match": "INFJ, INTJ (나의 새로운 시도를 흥미롭게 지켜보고 조언해 주는 레인 짝꿍)"
    },
    "ESTJ": {
        "alias": "레인 질서와 페이스메이킹의 반장",
        "tags": ["#레인의반장", "#인터벌칼준수", "#확실한목표달성"],
        "summary": "출발 간격, 레인 규칙, 인터벌 시간을 칼같이 지키며 팀 전체의 훈련 효율을 끌어올리는 든든한 리더입니다. 목표 거리를 정하면 무슨 일이 있어도 끝까지 완주해 냅니다.",
        "tip": "초보 회원이나 속도가 느린 분들에게도 따뜻한 격려 한마디를 건네면 모두가 따르는 최고의 반장이 됩니다.",
        "match": "ISFP, ISTP (나의 추진력에 유연함과 여유를 선물해 주는 레인 짝꿍)"
    },
    "ESFJ": {
        "alias": "모두를 챙기는 강습반의 다정한 반장",
        "tags": ["#새회원환영왕", "#따뜻한케어", "#화합의중심"],
        "summary": "새로 온 회원이 레인 순서에 당황하지 않도록 먼저 챙겨 주고, 강습 후 커피 한잔으로 공동체를 하나로 묶는 따뜻한 소통가입니다. 함께 수영하는 기쁨을 가장 잘 압니다.",
        "tip": "다른 회원들을 배려하느라 내 운동량이 부족해지지 않도록 자유수영 시간엔 오롯이 나만을 위한 거리도 채워 보세요.",
        "match": "ISFP, ISTP (나의 세심한 배려를 부담 없이 편하게 받아 주는 레인 짝꿍)"
    },
    "ENFJ": {
        "alias": "동료의 완주를 이끌어 주는 영적 페이스메이커",
        "tags": ["#동기부여장인", "#진심어린응원", "#함께성장하는레인"],
        "summary": "동료 회원의 자세가 좋아지면 누구보다 기뻐하며 진심으로 칭찬하고 북돋아 주는 따뜻한 리더입니다. 지칠 때 옆 레인에서 건네는 응원 한마디로 모두에게 힘을 줍니다.",
        "tip": "주변 사람들을 챙기느라 오버페이스하지 않도록 내 심박수와 컨디션도 세심하게 돌봐 주세요.",
        "match": "INFP, ISFP (나의 진심을 깊이 이해하고 따뜻하게 지지해 주는 레인 짝꿍)"
    },
    "ENTJ": {
        "alias": "목표 기록을 돌파하는 레인의 사령관",
        "tags": ["#마스터즈승부사", "#체계적기록단축", "#강철체력"],
        "summary": "대회 출전이나 장거리 완주 같은 명확한 목표를 세우고 치밀한 훈련 계획으로 돌파해 내는 승부사입니다. 힘든 인터벌 구간에서도 흔들리지 않는 강한 정신력을 자랑합니다.",
        "tip": "기록 단축을 향한 열정만큼 충분한 스트레칭과 회복 루틴을 챙기면 부상 없이 오래도록 정상을 지킬 수 있습니다.",
        "match": "INFP, INTP (나의 추진력에 깊은 통찰과 여유를 더해 주는 레인 짝꿍)"
    }
}

# 5. 데이터 저장·조회·엑셀 생성 모듈
COLUMNS = ["검사일시", "참여자 이름", "비밀번호", "E/I", "S/N", "T/F", "J/P", "최종 MBTI"]

def get_gspread_worksheet():
    try:
        if "connections" not in st.secrets or "gsheets" not in st.secrets["connections"]:
            return None
        gs_cfg = dict(st.secrets["connections"]["gsheets"])
        spreadsheet_url = gs_cfg.get("spreadsheet", "")
        if not spreadsheet_url:
            return None
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = Credentials.from_service_account_info(gs_cfg, scopes=scopes)
        gc = gspread.authorize(creds)
        sh = gc.open_by_url(spreadsheet_url)
        ws = sh.sheet1
        if not ws.row_values(1):
            ws.append_row(COLUMNS, value_input_option="USER_ENTERED")
        return ws
    except Exception:
        return None

@st.cache_resource
def get_shared_store():
    return []

def load_all_results() -> pd.DataFrame:
    ws = get_gspread_worksheet()
    if ws is not None:
        try:
            records = ws.get_all_records()
            if not records:
                return pd.DataFrame(columns=COLUMNS)
            df = pd.DataFrame(records)
            if "비밀번호" in df.columns:
                df["비밀번호"] = df["비밀번호"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
            return df
        except Exception:
            pass

    store = get_shared_store()
    if not store:
        return pd.DataFrame(columns=COLUMNS)
    return pd.DataFrame(store, columns=COLUMNS)

def save_result(name: str, password: str, scores: dict, mbti_type: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pw_str = str(password).zfill(4)

    ws = get_gspread_worksheet()
    if ws is not None:
        try:
            row_values = [
                now,
                name,
                f"'{pw_str}",
                scores["EI"],
                scores["SN"],
                scores["TF"],
                scores["JP"],
                mbti_type
            ]
            ws.append_row(row_values, value_input_option="USER_ENTERED")
            return "gsheet"
        except Exception:
            pass

    store = get_shared_store()
    store.append({
        "검사일시": now,
        "참여자 이름": name,
        "비밀번호": pw_str,
        "E/I": scores["EI"],
        "S/N": scores["SN"],
        "T/F": scores["TF"],
        "J/P": scores["JP"],
        "최종 MBTI": mbti_type
    })
    return "excel_memory"

def convert_df_to_excel(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="물속에서_드러나는_나")
    return output.getvalue()

# 6. 결과 리포트 렌더링 함수
def render_mbti_report(user_name: str, mbti_type: str, score_dict: dict = None, exam_date: str = None):
    desc = MBTI_DESC.get(mbti_type, MBTI_DESC["ISTJ"])
    tags_html = "".join([f"<span class='tag-chip'>{t}</span>" for t in desc["tags"]])

    st.markdown(
        f"<div class='report-hero'>"
        f"<span class='badge-pill'>🏊 {user_name} 님의 물속 캐릭터</span>"
        f"<div class='report-mbti'>{mbti_type}</div>"
        f"<div class='report-alias'>“{desc['alias']}”</div>"
        f"<div>{tags_html}</div>"
        f"</div>",
        unsafe_allow_html=True
    )

    if score_dict:
        c1, c2 = st.columns(2)
        c1.metric("에너지 방향 (E/I)", score_dict.get("EI", ""))
        c2.metric("인식 방식 (S/N)", score_dict.get("SN", ""))
        c3, c4 = st.columns(2)
        c3.metric("판단 기준 (T/F)", score_dict.get("TF", ""))
        c4.metric("생활 양식 (J/P)", score_dict.get("JP", ""))
        st.caption("※ 3 : 2 비율로 나온 영역은 양쪽 스타일을 상황에 맞게 유연하게 활용하는 모습입니다.")
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    st.markdown(
        f"<div class='info-section'>"
        f"<div class='info-section-title'>🏊 물속에서 드러나는 나의 수영 스타일</div>"
        f"<p class='info-section-text'>{desc['summary']}</p>"
        f"</div>"
        f"<div class='info-section' style='border-left-color: #10b981;'>"
        f"<div class='info-section-title'>💡 더 즐거워지는 수영 원포인트 팁</div>"
        f"<p class='info-section-text'>{desc['tip']}</p>"
        f"</div>"
        f"<div class='info-section' style='border-left-color: #ec4899;'>"
        f"<div class='info-section-title'>🤝 환상의 레인 짝꿍 유형</div>"
        f"<p class='info-section-text'>{desc['match']}</p>"
        f"</div>",
        unsafe_allow_html=True
    )

    with st.expander("📋 강습반·동호회 단톡방 공유용 한 줄 요약 복사"):
        share_summary = (
            f"[물속에서 드러나는 나 - 수영 MBTI 결과]\n"
            f"• 이름: {user_name}\n"
            f"• 유형: {mbti_type} ({desc['alias']})\n"
            f"• 환상의 레인 짝꿍: {desc['match']}\n"
            f"👉 나도 테스트 해보기: {APP_URL}"
        )
        st.code(share_summary, language=None)

    st.markdown(
        "<div class='notice-box'>"
        "🌊 <b>안내:</b> 공식 MBTI가 아닌 재미와 친목을 위해 만든 간이 성격유형 활동입니다. 같은 유형끼리 레인 짝꿍을 맺거나 서로의 수영 스타일을 이야기해 보세요!"
        "</div>",
        unsafe_allow_html=True
    )
    if exam_date:
        st.caption(f"📅 참여 일시: {exam_date}")

# 7. 세션 상태 초기화
if "step" not in st.session_state:
    st.session_state.step = 1
    st.session_state.current_q = 0
    st.session_state.user_info = {}
    st.session_state.answers = {}
    st.session_state.result_mbti = None
    st.session_state.result_scores = None
    st.session_state.is_saved = False
if "admin_auth" not in st.session_state:
    st.session_state.admin_auth = False

# 상단 타이틀
st.markdown("""
<div class='title-container'>
    <div class='badge-pill'>🏊 수영인 전용 간이 성격유형 테스트</div>
    <div class='main-title'>✨ 물속에서 드러나는 나</div>
    <div class='sub-title'>강습반부터 자유수영까지, 레인 위 나의 진짜 스타일</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📝 테스트 하기", "🔍 내 결과 확인", "📊 대시보드"])

# ==============================================================================
# TAB 1: 테스트 하기
# ==============================================================================
with tab1:
    if st.session_state.step == 1:
        with st.container(border=True):
            st.markdown(
                "<div class='guide-box'>"
                "💡 <b>안내:</b> 수영 실력과는 상관없습니다. 평소 <b>수영장에서의 내 모습</b>에 가까운 답을 고르세요."
                "</div>",
                unsafe_allow_html=True
            )

            name = st.text_input("참여자 이름", placeholder="이름 또는 닉네임을 입력하세요")
            password = st.text_input(
                "결과 확인용 비밀번호 (숫자 4자리)",
                type="password",
                max_chars=4,
                placeholder="예: 1234",
                help="나중에 [내 결과 확인] 탭에서 다시 볼 때 사용합니다."
            )

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            if st.button("다음 화면 (테스트 시작) ➡️", type="primary", use_container_width=True):
                pw_clean = password.strip()
                if not name.strip():
                    st.warning("참여자 이름을 입력해 주세요.")
                elif not (pw_clean.isdigit() and len(pw_clean) == 4):
                    st.warning("결과 확인용 비밀번호는 숫자 4자리(예: 1234)로 입력해 주세요.")
                else:
                    st.session_state.user_info = {
                        "name": name.strip(),
                        "password": pw_clean
                    }
                    st.session_state.step = 2
                    st.session_state.current_q = 0
                    st.session_state.answers = {}
                    st.session_state.is_saved = False
                    st.rerun()

    elif st.session_state.step == 2:
        total_q = len(QUESTIONS)
        curr_idx = st.session_state.current_q
        curr_item = QUESTIONS[curr_idx]

        with st.container(border=True):
            st.progress((curr_idx + 1) / total_q)

            st.markdown(
                f"<div style='display: flex; justify-content: space-between; align-items: center; margin-top: 8px;'>"
                f"<span class='question-badge'>Q{curr_idx + 1}</span>"
                f"<span style='color: #64748b; font-weight: 700; font-size: 0.9rem;'>{curr_idx + 1} / {total_q}</span>"
                f"</div>",
                unsafe_allow_html=True
            )

            st.markdown(f"<div class='question-title'>{curr_item['q']}</div>", unsafe_allow_html=True)

            saved_answer = st.session_state.answers.get(curr_idx, None)
            default_index = 0 if saved_answer == curr_item["a"] else (1 if saved_answer == curr_item["b"] else None)

            selected_opt = st.radio(
                "선택지",
                [curr_item["a"], curr_item["b"]],
                index=default_index,
                key=f"q_radio_{curr_idx}",
                label_visibility="collapsed"
            )

            if selected_opt:
                st.session_state.answers[curr_idx] = selected_opt

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            col_prev, col_next = st.columns(2)
            with col_prev:
                if st.button("⬅️ 이전 화면", type="secondary", use_container_width=True):
                    if curr_idx > 0:
                        st.session_state.current_q -= 1
                    else:
                        st.session_state.step = 1
                    st.rerun()

            with col_next:
                if curr_idx < total_q - 1:
                    if st.button("다음 화면 ➡️", type="primary", use_container_width=True):
                        if curr_idx not in st.session_state.answers:
                            st.warning("두 가지 보기 중 하나를 먼저 선택해 주세요.")
                        else:
                            st.session_state.current_q += 1
                            st.rerun()
                else:
                    if st.button("🎉 결과 보기", type="primary", use_container_width=True):
                        if len(st.session_state.answers) < total_q:
                            st.error("응답하지 않은 문항이 있습니다. [이전 화면] 버튼으로 확인해 주세요.")
                        elif not st.session_state.is_saved:
                            st.session_state.is_saved = True
                            scores = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
                            for idx, item in enumerate(QUESTIONS):
                                ans = st.session_state.answers[idx]
                                if ans == item["a"]:
                                    scores[item["type_a"]] += 1
                                else:
                                    scores[item["type_b"]] += 1

                            final_mbti = (
                                f"{'E' if scores['E'] >= scores['I'] else 'I'}"
                                f"{'S' if scores['S'] >= scores['N'] else 'N'}"
                                f"{'T' if scores['T'] >= scores['F'] else 'F'}"
                                f"{'J' if scores['J'] >= scores['P'] else 'P'}"
                            )
                            score_summary = {
                                "EI": f"E {scores['E']} : {scores['I']} I",
                                "SN": f"S {scores['S']} : {scores['N']} N",
                                "TF": f"T {scores['T']} : {scores['F']} F",
                                "JP": f"J {scores['J']} : {scores['P']} P"
                            }

                            with st.spinner("결과를 저장하는 중..."):
                                save_result(
                                    st.session_state.user_info["name"],
                                    st.session_state.user_info["password"],
                                    score_summary,
                                    final_mbti
                                )

                            st.session_state.result_mbti = final_mbti
                            st.session_state.result_scores = score_summary
                            st.session_state.step = 3
                            st.rerun()

    elif st.session_state.step == 3:
        user_name = st.session_state.user_info["name"]
        mbti_result = st.session_state.result_mbti
        score_dict = st.session_state.result_scores

        with st.container(border=True):
            st.balloons()
            render_mbti_report(user_name, mbti_result, score_dict)

            with st.expander("🔍 내가 고른 20개 응답 내역 다시보기"):
                for idx, item in enumerate(QUESTIONS):
                    chosen = st.session_state.answers.get(idx, "-")
                    st.markdown(f"**Q{idx + 1}. {item['q']}** → {chosen}")

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            if st.button("🔄 첫 화면으로 돌아가기", type="secondary", use_container_width=True):
                st.session_state.step = 1
                st.session_state.is_saved = False
                st.rerun()

# ==============================================================================
# TAB 2: 내 결과 확인
# ==============================================================================
with tab2:
    with st.container(border=True):
        st.markdown("#### 🔍 내 테스트 결과 다시보기")
        st.caption("테스트 시작 시 입력했던 이름과 비밀번호(숫자 4자리)를 입력하세요.")

        s_name = st.text_input("참여자 이름", placeholder="예: 홍길동", key="search_name")
        s_pw = st.text_input("비밀번호 (숫자 4자리)", type="password", max_chars=4, placeholder="숫자 4자리", key="search_pw")

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        if st.button("🔎 내 결과 조회하기", type="primary", use_container_width=True):
            if not s_name.strip() or not s_pw.strip():
                st.warning("이름과 비밀번호를 모두 입력해 주세요.")
            else:
                df_records = load_all_results()
                if not df_records.empty:
                    pw_input = s_pw.strip().zfill(4)
                    matched = df_records[
                        (df_records["참여자 이름"].astype(str).str.strip() == s_name.strip()) &
                        (df_records["비밀번호"].astype(str).str.strip() == pw_input)
                    ]
                    if not matched.empty:
                        rec = matched.iloc[-1]
                        st.markdown("<hr style='margin: 20px 0; border-color: #e2e8f0;'>", unsafe_allow_html=True)
                        saved_scores = {
                            "EI": rec.get("E/I", ""),
                            "SN": rec.get("S/N", ""),
                            "TF": rec.get("T/F", ""),
                            "JP": rec.get("J/P", "")
                        }
                        render_mbti_report(
                            rec["참여자 이름"],
                            rec["최종 MBTI"],
                            saved_scores,
                            rec["검사일시"]
                        )
                    else:
                        st.error("일치하는 결과가 없습니다. 이름과 비밀번호를 다시 확인해 주세요.")
                else:
                    st.info("아직 저장된 테스트 결과가 없습니다.")

# ==============================================================================
# TAB 3: 관리자 대시보드
# ==============================================================================
with tab3:
    ADMIN_PW = st.secrets.get("admin_password", "1234") if hasattr(st, "secrets") else "1234"

    if not st.session_state.admin_auth:
        with st.container(border=True):
            st.markdown("#### 🔐 관리자 대시보드 로그인")
            st.caption("전체 참여 현황과 엑셀 파일 다운로드를 위해 관리자 비밀번호를 입력하세요.")
            admin_input = st.text_input("관리자 비밀번호", type="password", placeholder="비밀번호 입력")
            if st.button("🔓 대시보드 열기", type="primary", use_container_width=True):
                if admin_input == str(ADMIN_PW):
                    st.session_state.admin_auth = True
                    st.rerun()
                else:
                    st.error("관리자 비밀번호가 일치하지 않습니다.")
    else:
        df_all = load_all_results()
        is_gsheet = get_gspread_worksheet() is not None

        with st.container(border=True):
            c_head1, c_head2 = st.columns([3, 1], vertical_alignment="center")
            with c_head1:
                st.markdown("#### 📊 수영반·동호회 참여 현황 대시보드")
                status_text = "🟢 Google Sheets + 엑셀(.xlsx) 실시간 연동 중" if is_gsheet else "🔵 엑셀(.xlsx) 저장·관리 모드"
                st.caption(status_text)
            with c_head2:
                if st.button("🔄 새로고침", type="secondary", use_container_width=True):
                    st.rerun()

            m1, m2 = st.columns(2)
            m1.metric("총 참여 인원", f"{len(df_all)}명")
            top_mbti = df_all["최종 MBTI"].mode()[0] if not df_all.empty else "-"
            m2.metric("가장 많은 유형", top_mbti)

        if not df_all.empty:
            with st.container(border=True):
                st.markdown("#### 📈 MBTI 유형별 분포")
                mbti_counts = df_all["최종 MBTI"].value_counts().reset_index()
                mbti_counts.columns = ["MBTI 유형", "인원수"]
                st.bar_chart(mbti_counts.set_index("MBTI 유형"), color="#0284c7")

                st.markdown("**4대 선호 지표 비율**")
                valid_mbti = df_all["최종 MBTI"].dropna().astype(str)
                total_n = len(valid_mbti)
                if total_n > 0:
                    e_pct = round((valid_mbti.str[0] == "E").sum() / total_n * 100)
                    s_pct = round((valid_mbti.str[1] == "S").sum() / total_n * 100)
                    t_pct = round((valid_mbti.str[2] == "T").sum() / total_n * 100)
                    j_pct = round((valid_mbti.str[3] == "J").sum() / total_n * 100)

                    d1, d2 = st.columns(2)
                    d1.metric("외향(E) vs 내향(I)", f"E {e_pct}%", f"I {100-e_pct}%", delta_color="off")
                    d2.metric("감각(S) vs 직관(N)", f"S {s_pct}%", f"N {100-s_pct}%", delta_color="off")
                    d3, d4 = st.columns(2)
                    d3.metric("사고(T) vs 감정(F)", f"T {t_pct}%", f"F {100-t_pct}%", delta_color="off")
                    d4.metric("판단(J) vs 인식(P)", f"J {j_pct}%", f"P {100-j_pct}%", delta_color="off")

            with st.container(border=True):
                st.markdown("#### 📥 참여자 명단 및 엑셀(.xlsx) 저장")
                search_kw = st.text_input("이름 또는 MBTI 검색", placeholder="예: 홍길동 또는 ENFP")

                display_df = df_all.copy()
                if search_kw.strip():
                    mask = (
                        display_df["참여자 이름"].astype(str).str.contains(search_kw.strip(), na=False) |
                        display_df["최종 MBTI"].astype(str).str.contains(search_kw.strip().upper(), na=False)
                    )
                    display_df = display_df[mask]

                masked_df = display_df.copy()
                if "비밀번호" in masked_df.columns:
                    masked_df["비밀번호"] = "****"

                st.dataframe(masked_df, use_container_width=True, hide_index=True)

                excel_bytes = convert_df_to_excel(display_df)
                st.download_button(
                    label="📊 전체 결과 엑셀 시트(.xlsx) 생성 및 다운로드",
                    data=excel_bytes,
                    file_name=f"물속에서_드러나는_나_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    use_container_width=True
                )
        else:
            with st.container(border=True):
                st.info("아직 참여 데이터가 없습니다. 첫 번째 참여자가 테스트를 완료하면 차트와 엑셀(.xlsx) 다운로드 버튼이 활성화됩니다.")

        with st.container(border=True):
            st.markdown("#### 📱 모바일 참여 링크 및 QR 코드")
            share_url = st.text_input("배포된 테스트 URL", value=APP_URL)
            qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=180x180&data={share_url.strip()}"
            st.image(qr_url, caption="스마트폰 카메라로 스캔하여 바로 참여", width=180)

        if st.button("🔒 관리자 로그아웃", type="secondary", use_container_width=True):
            st.session_state.admin_auth = False
            st.rerun()
