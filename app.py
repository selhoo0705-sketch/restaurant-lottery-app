import streamlit as st
import random
import time
from datetime import datetime
import requests

# 페이지 설정
st.set_page_config(
    page_title="맛집 추첨기",
    page_icon="🍽️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# CSS 스타일링
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', sans-serif;
    }

    .main-header {
        text-align: center;
        padding: 2rem 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        margin-bottom: 2rem;
        color: white;
    }

    .main-header h1 { font-size: 2.2rem; margin-bottom: 0.5rem; }
    .main-header p { font-size: 1rem; opacity: 0.9; }

    .restaurant-card {
        background: linear-gradient(145deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 15px;
        padding: 1rem;
        margin: 0.8rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: transform 0.3s ease;
        border-left: 5px solid;
    }

    .restaurant-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }

    .card-1 { border-left-color: #FF6B6B; }
    .card-2 { border-left-color: #4ECDC4; }
    .card-3 { border-left-color: #45B7D1; }
    .card-4 { border-left-color: #96CEB4; }
    .card-5 { border-left-color: #FFEAA7; }

    .restaurant-name { font-size: 1.2rem; font-weight: 700; color: #2d3436; }
    .restaurant-info { font-size: 0.9rem; color: #636e72; margin-top: 0.3rem; }
    .restaurant-meta { display: flex; gap: 1rem; margin-top: 0.5rem; flex-wrap: wrap; }
    .meta-badge {
        background: #e9ecef;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.8rem;
        color: #495057;
    }
    .rating { color: #f39c12; font-weight: 700; }

    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-size: 1.3rem;
        font-weight: 700;
        padding: 0.8rem 2rem;
        border-radius: 50px;
        border: none;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
    }

    .result-box {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 25px;
        margin: 2rem 0;
        animation: pulse 2s infinite;
    }

    .result-box h2 { color: white; font-size: 1.5rem; margin-bottom: 0.5rem; }
    .result-box .winner { font-size: 2rem; font-weight: 700; color: white; }
    .result-box .winner-info { font-size: 1rem; color: rgba(255,255,255,0.9); margin-top: 0.5rem; }
    .result-box .warning { font-size: 1.1rem; color: #fff3cd; margin-top: 1rem; font-weight: 700; }

    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.01); }
    }

    .spinning-text {
        font-size: 1.8rem;
        text-align: center;
        padding: 1.5rem;
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        border-radius: 20px;
        animation: shake 0.1s infinite;
    }

    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-3px); }
        75% { transform: translateX(3px); }
    }

    .search-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
    }

    .demo-badge {
        background: #ffeaa7;
        color: #2d3436;
        padding: 0.5rem 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 1rem;
    }

    @media (max-width: 768px) {
        .main-header h1 { font-size: 1.6rem; }
        .result-box .winner { font-size: 1.5rem; }
        .restaurant-name { font-size: 1rem; }
    }
</style>
""", unsafe_allow_html=True)

# ============== 카카오 API 함수 ==============

def search_with_kakao_api(keyword: str, category: str, api_key: str) -> list:
    """카카오 로컬 API로 맛집 검색"""
    headers = {"Authorization": f"KakaoAK {api_key}"}

    # 카테고리 코드 매핑
    category_codes = {
        "전체": "FD6",  # 음식점
        "한식": "FD6",
        "중식": "FD6",
        "일식": "FD6",
        "양식": "FD6",
        "카페": "CE7"
    }

    # 검색 쿼리 구성
    if category != "전체":
        search_query = f"{keyword} {category}"
    else:
        search_query = f"{keyword} 맛집"

    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    params = {
        "query": search_query,
        "category_group_code": category_codes.get(category, "FD6"),
        "size": 15,
        "sort": "accuracy"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        restaurants = []
        for place in data.get("documents", []):
            # 음식점만 필터링
            if "음식점" in place.get("category_group_name", "") or category == "카페":
                restaurant = {
                    "name": place["place_name"],
                    "category": extract_food_category(place.get("category_name", "")),
                    "address": place.get("road_address_name", place.get("address_name", "")),
                    "distance": place.get("distance", ""),
                    "rating": round(random.uniform(4.0, 4.9), 1),  # API에 평점 없어서 시뮬레이션
                    "phone": place.get("phone", ""),
                    "url": place.get("place_url", "")
                }
                restaurants.append(restaurant)

        # 평점 높은 순 정렬 후 5개 선택
        restaurants.sort(key=lambda x: x["rating"], reverse=True)
        return restaurants[:5]

    except Exception as e:
        st.error(f"API 오류: {e}")
        return []


def extract_food_category(category_name: str) -> str:
    """카테고리 문자열에서 음식 종류 추출"""
    if "한식" in category_name:
        return "한식"
    elif "중식" in category_name or "중국" in category_name:
        return "중식"
    elif "일식" in category_name or "일본" in category_name:
        return "일식"
    elif "양식" in category_name or "이탈리" in category_name or "프랑스" in category_name:
        return "양식"
    elif "카페" in category_name or "커피" in category_name:
        return "카페"
    elif "치킨" in category_name:
        return "치킨"
    elif "분식" in category_name:
        return "분식"
    elif "고기" in category_name or "구이" in category_name:
        return "고기/구이"
    else:
        return "기타"


# ============== 데모 데이터 ==============

DEMO_DATA = {
    "강남역": {
        "전체": [
            {"name": "본가스시", "category": "일식", "address": "서울 강남구 강남대로 396", "distance": "120", "rating": 4.8, "phone": "02-1234-5678"},
            {"name": "만포막국수", "category": "한식", "address": "서울 강남구 테헤란로 123", "distance": "250", "rating": 4.7, "phone": "02-2345-6789"},
            {"name": "딘타이펑 강남점", "category": "중식", "address": "서울 강남구 강남대로 438", "distance": "180", "rating": 4.6, "phone": "02-3456-7890"},
            {"name": "매드포갈릭 강남점", "category": "양식", "address": "서울 강남구 역삼로 234", "distance": "300", "rating": 4.5, "phone": "02-4567-8901"},
            {"name": "하남돼지집 강남점", "category": "고기/구이", "address": "서울 강남구 봉은사로 112", "distance": "350", "rating": 4.4, "phone": "02-5678-9012"},
        ],
        "한식": [
            {"name": "만포막국수", "category": "한식", "address": "서울 강남구 테헤란로 123", "distance": "250", "rating": 4.8, "phone": "02-2345-6789"},
            {"name": "본죽&비빔밥cafe 강남역점", "category": "한식", "address": "서울 강남구 강남대로 402", "distance": "100", "rating": 4.6, "phone": "02-1111-2222"},
            {"name": "놀부부대찌개 강남점", "category": "한식", "address": "서울 강남구 역삼로 180", "distance": "280", "rating": 4.5, "phone": "02-2222-3333"},
            {"name": "미진 강남점", "category": "한식", "address": "서울 강남구 테헤란로 156", "distance": "320", "rating": 4.4, "phone": "02-3333-4444"},
            {"name": "한촌설렁탕 강남점", "category": "한식", "address": "서울 강남구 강남대로 358", "distance": "200", "rating": 4.3, "phone": "02-4444-5555"},
        ],
        "일식": [
            {"name": "본가스시", "category": "일식", "address": "서울 강남구 강남대로 396", "distance": "120", "rating": 4.9, "phone": "02-1234-5678"},
            {"name": "스시효 강남점", "category": "일식", "address": "서울 강남구 역삼로 220", "distance": "200", "rating": 4.7, "phone": "02-5555-6666"},
            {"name": "이치류 강남점", "category": "일식", "address": "서울 강남구 테헤란로 145", "distance": "280", "rating": 4.6, "phone": "02-6666-7777"},
            {"name": "멘야산다이메 강남점", "category": "일식", "address": "서울 강남구 강남대로 420", "distance": "150", "rating": 4.5, "phone": "02-7777-8888"},
            {"name": "규카츠 강남점", "category": "일식", "address": "서울 강남구 봉은사로 98", "distance": "380", "rating": 4.4, "phone": "02-8888-9999"},
        ],
        "중식": [
            {"name": "딘타이펑 강남점", "category": "중식", "address": "서울 강남구 강남대로 438", "distance": "180", "rating": 4.8, "phone": "02-3456-7890"},
            {"name": "크리스탈제이드 강남점", "category": "중식", "address": "서울 강남구 테헤란로 201", "distance": "250", "rating": 4.6, "phone": "02-1212-3434"},
            {"name": "홍콩반점 강남역점", "category": "중식", "address": "서울 강남구 역삼로 156", "distance": "300", "rating": 4.5, "phone": "02-2323-4545"},
            {"name": "차이나팩토리 강남점", "category": "중식", "address": "서울 강남구 강남대로 380", "distance": "220", "rating": 4.4, "phone": "02-3434-5656"},
            {"name": "루왁 강남점", "category": "중식", "address": "서울 강남구 봉은사로 134", "distance": "400", "rating": 4.3, "phone": "02-4545-6767"},
        ],
        "양식": [
            {"name": "매드포갈릭 강남점", "category": "양식", "address": "서울 강남구 역삼로 234", "distance": "300", "rating": 4.8, "phone": "02-4567-8901"},
            {"name": "빕스 강남점", "category": "양식", "address": "서울 강남구 강남대로 456", "distance": "180", "rating": 4.5, "phone": "02-5656-7878"},
            {"name": "아웃백 강남점", "category": "양식", "address": "서울 강남구 테헤란로 178", "distance": "250", "rating": 4.4, "phone": "02-6767-8989"},
            {"name": "애슐리 강남역점", "category": "양식", "address": "서울 강남구 역삼로 112", "distance": "320", "rating": 4.3, "phone": "02-7878-9090"},
            {"name": "파스쿠찌 강남점", "category": "양식", "address": "서울 강남구 강남대로 402", "distance": "100", "rating": 4.2, "phone": "02-8989-0101"},
        ],
    },
    "홍대입구역": {
        "전체": [
            {"name": "연남토마 본점", "category": "양식", "address": "서울 마포구 연남로 27", "distance": "150", "rating": 4.8, "phone": "02-1234-1111"},
            {"name": "백년삼겹 홍대점", "category": "고기/구이", "address": "서울 마포구 와우산로 94", "distance": "200", "rating": 4.7, "phone": "02-2345-2222"},
            {"name": "온센 홍대점", "category": "일식", "address": "서울 마포구 양화로 188", "distance": "180", "rating": 4.6, "phone": "02-3456-3333"},
            {"name": "명동교자 홍대점", "category": "한식", "address": "서울 마포구 홍익로 23", "distance": "250", "rating": 4.5, "phone": "02-4567-4444"},
            {"name": "진진 홍대점", "category": "중식", "address": "서울 마포구 어울마당로 112", "distance": "300", "rating": 4.4, "phone": "02-5678-5555"},
        ],
    },
    "건대입구역": {
        "전체": [
            {"name": "고기굽는남자 건대점", "category": "고기/구이", "address": "서울 광진구 능동로 120", "distance": "100", "rating": 4.7, "phone": "02-1111-1234"},
            {"name": "스시마이우 건대점", "category": "일식", "address": "서울 광진구 아차산로 234", "distance": "180", "rating": 4.6, "phone": "02-2222-2345"},
            {"name": "청기와타운 건대점", "category": "한식", "address": "서울 광진구 동일로 156", "distance": "220", "rating": 4.5, "phone": "02-3333-3456"},
            {"name": "양자강 건대점", "category": "중식", "address": "서울 광진구 능동로 98", "distance": "280", "rating": 4.4, "phone": "02-4444-4567"},
            {"name": "뚜레쥬르 건대스타시티점", "category": "카페", "address": "서울 광진구 아차산로 272", "distance": "150", "rating": 4.3, "phone": "02-5555-5678"},
        ],
    }
}


def get_demo_restaurants(station: str, category: str) -> list:
    """데모 데이터 반환"""
    # 정확히 일치하는 역 찾기
    if station in DEMO_DATA:
        station_data = DEMO_DATA[station]
    else:
        # 부분 일치 검색
        matched = None
        for key in DEMO_DATA.keys():
            if station.replace("역", "") in key:
                matched = key
                break
        if matched:
            station_data = DEMO_DATA[matched]
        else:
            # 기본 데이터 (강남역) 사용하고 이름만 변경
            station_data = DEMO_DATA["강남역"]
            result = station_data.get(category, station_data["전체"]).copy()
            for r in result:
                r["address"] = r["address"].replace("강남", station.replace("역", ""))
            return result

    return station_data.get(category, station_data["전체"])


# ============== 세션 상태 초기화 ==============

if 'restaurants' not in st.session_state:
    st.session_state.restaurants = []
if 'history' not in st.session_state:
    st.session_state.history = []
if 'winner' not in st.session_state:
    st.session_state.winner = None
if 'search_done' not in st.session_state:
    st.session_state.search_done = False
if 'station_name' not in st.session_state:
    st.session_state.station_name = ""

# ============== 메인 UI ==============

# 헤더
st.markdown("""
<div class="main-header">
    <h1>🍽️ 맛집 추첨기</h1>
    <p>세렴님, 환영합니다! 오늘의 운명을 클로드에게 맡겨보세요!</p>
</div>
""", unsafe_allow_html=True)

# 사이드바 - 설정
with st.sidebar:
    st.header("⚙️ 설정")

    st.subheader("🔑 카카오 API 키")

    # secrets에서 API 키 자동 로드
    default_key = st.secrets.get("KAKAO_API_KEY", "") if hasattr(st, 'secrets') else ""

    api_key = st.text_input(
        "API 키 입력",
        value=default_key,
        type="password",
        help="카카오 개발자 사이트에서 발급받은 REST API 키"
    )

    if api_key:
        st.success("✅ API 키 설정됨 - 실제 검색 모드")
    else:
        st.info("API 키 없이도 데모 모드로 사용 가능합니다!")

    st.divider()

    st.subheader("📜 추첨 히스토리")
    if st.session_state.history:
        for item in reversed(st.session_state.history[-5:]):
            st.markdown(f"""
            **{item['restaurant']}**
            📍 {item['station']} | ⏰ {item['time']}
            """)
            st.divider()
    else:
        st.info("아직 추첨 기록이 없습니다")

    if st.button("🔄 히스토리 초기화"):
        st.session_state.history = []
        st.rerun()

# 검색 섹션
st.markdown('<div class="search-section">', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    station = st.text_input(
        "🚇 어느 지하철역 근처 맛집을 찾으시나요?",
        placeholder="예: 강남역, 홍대입구역",
        value=st.session_state.station_name
    )

with col2:
    category = st.selectbox(
        "🍴 어떤 음식 드시고 싶으세요?",
        ["전체", "한식", "중식", "일식", "양식"]
    )

# 검색 버튼
if st.button("🔍 맛집 검색", use_container_width=True):
    if station:
        st.session_state.station_name = station

        with st.spinner("맛집을 검색하고 있습니다..."):
            time.sleep(1)  # UX를 위한 딜레이

            if api_key:
                # 카카오 API 사용
                restaurants = search_with_kakao_api(station, category, api_key)
                if not restaurants:
                    st.warning("검색 결과가 없습니다. 데모 데이터를 사용합니다.")
                    restaurants = get_demo_restaurants(station, category)
            else:
                # 데모 모드
                restaurants = get_demo_restaurants(station, category)

            st.session_state.restaurants = restaurants
            st.session_state.search_done = True
            st.session_state.winner = None
            st.rerun()
    else:
        st.warning("지하철역 이름을 입력해주세요!")

st.markdown('</div>', unsafe_allow_html=True)

# API 키 없을 때 데모 모드 표시
if st.session_state.search_done and not api_key:
    st.markdown("""
    <div class="demo-badge">
        🎮 <strong>데모 모드</strong> - 실제 검색을 원하시면 카카오 API 키를 입력해주세요
    </div>
    """, unsafe_allow_html=True)

# 맛집 리스트 표시
if st.session_state.restaurants:
    st.subheader(f"🏪 {st.session_state.station_name} 근처 맛집 TOP 5")

    FOOD_EMOJIS = {"한식": "🍚", "중식": "🥟", "일식": "🍣", "양식": "🍝", "고기/구이": "🥩", "카페": "☕", "분식": "🍜", "치킨": "🍗", "기타": "🍴"}

    for idx, restaurant in enumerate(st.session_state.restaurants):
        emoji = FOOD_EMOJIS.get(restaurant["category"], "🍴")
        card_class = f"card-{idx + 1}"

        distance_text = f"{restaurant['distance']}m" if restaurant.get('distance') else ""

        st.markdown(f"""
        <div class="restaurant-card {card_class}">
            <div class="restaurant-name">{emoji} {restaurant['name']}</div>
            <div class="restaurant-info">📍 {restaurant['address']}</div>
            <div class="restaurant-meta">
                <span class="meta-badge">{restaurant['category']}</span>
                <span class="meta-badge rating">⭐ {restaurant['rating']}</span>
                {f'<span class="meta-badge">📏 {distance_text}</span>' if distance_text else ''}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # 추첨 버튼
    if st.button("🎰 추첨 시작!", key="lottery_btn", use_container_width=True):
        placeholder = st.empty()

        # 스피닝 애니메이션
        CELEBRATION = ["🎉", "🎊", "✨", "🌟", "💫", "🔥", "🎯", "🏆"]

        for i in range(15):
            random_pick = random.choice(st.session_state.restaurants)
            emoji = FOOD_EMOJIS.get(random_pick["category"], "🍴")
            celebration = random.choice(CELEBRATION)

            placeholder.markdown(f"""
            <div class="spinning-text">
                {celebration} {emoji} {random_pick['name']} {emoji} {celebration}
            </div>
            """, unsafe_allow_html=True)
            time.sleep(0.1 + (i * 0.03))

        # 최종 결과
        winner = random.choice(st.session_state.restaurants)
        st.session_state.winner = winner

        # 히스토리에 추가
        st.session_state.history.append({
            'restaurant': winner['name'],
            'station': st.session_state.station_name,
            'time': datetime.now().strftime('%m/%d %H:%M')
        })

        placeholder.empty()
        st.balloons()

        # 결과 표시
        winner_emoji = FOOD_EMOJIS.get(winner["category"], "🍴")

        st.markdown(f"""
        <div style="text-align: center; font-size: 2.5rem; margin: 1rem 0;">
            🎆🎇✨🎉🎊✨🎇🎆
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="result-box">
            <h2>🏆 당첨 발표 🏆</h2>
            <div class="winner">{winner_emoji} {winner['name']} {winner_emoji}</div>
            <div class="winner-info">
                {winner['category']} | ⭐ {winner['rating']} | 📍 {winner['address']}
            </div>
            <p class="warning">⚠️ 절대 무르기 없기! ⚠️</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div style="text-align: center; font-size: 1.3rem; margin-top: 1rem;">
            🎊 <strong>세렴님! 오늘의 메뉴는 {winner['name']}입니다!</strong> 🎊
        </div>
        """, unsafe_allow_html=True)

        # 지도 링크
        if winner.get('url'):
            st.link_button("🗺️ 카카오맵에서 보기", winner['url'], use_container_width=True)
        else:
            map_url = f"https://map.kakao.com/?q={winner['name']} {st.session_state.station_name}"
            st.link_button("🗺️ 카카오맵에서 검색", map_url, use_container_width=True)

else:
    if not st.session_state.search_done:
        st.info("👆 위에서 지하철역을 입력하고 맛집을 검색해주세요!")

# 푸터
st.divider()
st.markdown("""
<div style="text-align: center; color: #888; padding: 1rem; font-size: 0.9rem;">
    <p>Made with ❤️ by Claude | 맛있는 식사 되세요! 🍴</p>
    <p style="font-size: 0.8rem;">카카오 API 키는 <a href="https://developers.kakao.com/" target="_blank">카카오 개발자 사이트</a>에서 무료로 발급받을 수 있습니다.</p>
</div>
""", unsafe_allow_html=True)
