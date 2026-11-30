
import streamlit as st
import requests
import pandas as pd
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="K-WEATHER | 기상청 날씨 대시보드",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

KST = ZoneInfo("Asia/Seoul")
now = datetime.now(KST)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif;
}

.stApp {
    background-color: #F4F7FB;
}

header[data-testid="stHeader"] {
    background-color: transparent;
}

.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #172C46;
    letter-spacing: -1px;
}

.sub-title {
    color: #74849A;
    font-size: 14px;
}

.weather-card {
    background: linear-gradient(135deg, #172C46, #294E75);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 20px;
}

.weather-temp {
    font-size: 64px;
    font-weight: 800;
    letter-spacing: -3px;
}

.weather-label {
    font-size: 15px;
    color: #D5E4F3;
}

.info-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E5EAF1;
    min-height: 115px;
}

.info-label {
    color: #8290A3;
    font-size: 13px;
}

.info-value {
    font-size: 27px;
    font-weight: 800;
    color: #172C46;
    margin-top: 8px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #172C46;
    margin-top: 20px;
    margin-bottom: 12px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E5EAF1;
    padding: 16px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 700;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. API 키 설정
# ==========================================

try:
    KMA_KEY = unquote(str(st.secrets["kma_api"]).strip())
except Exception:
    st.error(
        "기상청 API 키를 찾을 수 없습니다. "
        "Streamlit Settings → Secrets에서 "
        "kma_api 설정을 확인해주세요."
    )
    st.stop()

# 에어코리아 API는 선택 사항
try:
    AIR_KEY = unquote(
        str(st.secrets["airkorea_api"]).strip()
    )
except Exception:
    AIR_KEY = None

KMA_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)


# ==========================================
# 3. 지역 데이터
# ==========================================

REGIONS = {
    "서울특별시": [
        "종로구", "중구", "용산구", "성동구",
        "광진구", "동대문구", "중랑구", "성북구",
        "강북구", "도봉구", "노원구", "은평구",
        "서대문구", "마포구", "양천구", "강서구",
        "구로구", "금천구", "영등포구", "동작구",
        "관악구", "서초구", "강남구", "송파구",
        "강동구"
    ],

    "부산광역시": [
        "중구", "서구", "동구", "영도구",
        "부산진구", "동래구", "남구", "북구",
        "해운대구", "사하구", "금정구", "강서구",
        "연제구", "수영구", "사상구", "기장군"
    ],

    "대구광역시": [
        "중구", "동구", "서구", "남구",
        "북구", "수성구", "달서구",
        "달성군", "군위군"
    ],

    "인천광역시": [
        "중구", "동구", "미추홀구", "연수구",
        "남동구", "부평구", "계양구", "서구",
        "강화군", "옹진군"
    ],

    "광주광역시": [
        "동구", "서구", "남구", "북구", "광산구"
    ],

    "대전광역시": [
        "동구", "중구", "서구", "유성구", "대덕구"
    ],

    "울산광역시": [
        "중구", "남구", "동구", "북구", "울주군"
    ],

    "세종특별자치시": [
        "세종시"
    ],

    "경기도": [
        "수원시", "성남시", "의정부시", "안양시",
        "부천시", "광명시", "평택시", "동두천시",
        "안산시", "고양시", "과천시", "구리시",
        "남양주시", "오산시", "시흥시", "군포시",
        "의왕시", "하남시", "용인시", "파주시",
        "이천시", "안성시", "김포시", "화성시",
        "광주시", "양주시", "포천시", "여주시",
        "연천군", "가평군", "양평군"
    ],

    "강원특별자치도": [
        "춘천시", "원주시", "강릉시", "동해시",
        "태백시", "속초시", "삼척시", "홍천군",
        "횡성군", "영월군", "평창군", "정선군",
        "철원군", "화천군", "양구군", "인제군",
        "고성군", "양양군"
    ],

    "충청북도": [
        "청주시", "충주시", "제천시", "보은군",
        "옥천군", "영동군", "증평군", "진천군",
        "괴산군", "음성군", "단양군"
    ],

    "충청남도": [
        "천안시", "공주시", "보령시", "아산시",
        "서산시", "논산시", "계룡시", "당진시",
        "금산군", "부여군", "서천군", "청양군",
        "홍성군", "예산군", "태안군"
    ],

    "전북특별자치도": [
        "전주시", "군산시", "익산시", "정읍시",
        "남원시", "김제시", "완주군", "진안군",
        "무주군", "장수군", "임실군", "순창군",
        "고창군", "부안군"
    ],

    "전라남도": [
        "목포시", "여수시", "순천시", "나주시",
        "광양시", "담양군", "곡성군", "구례군",
        "고흥군", "보성군", "화순군", "장흥군",
        "강진군", "해남군", "영암군", "무안군",
        "함평군", "영광군", "장성군", "완도군",
        "진도군", "신안군"
    ],

    "경상북도": [
        "포항시", "경주시", "김천시", "안동시",
        "구미시", "영주시", "영천시", "상주시",
        "문경시", "경산시", "의성군", "청송군",
        "영양군", "영덕군", "청도군", "고령군",
        "성주군", "칠곡군", "예천군", "봉화군",
        "울진군", "울릉군"
    ],

    "경상남도": [
        "창원시", "진주시", "통영시", "사천시",
        "김해시", "밀양시", "거제시", "양산시",
        "의령군", "함안군", "창녕군", "고성군",
        "남해군", "하동군", "산청군", "함양군",
        "거창군", "합천군"
    ],

    "제주특별자치도": [
        "제주시", "서귀포시"
    ]
}


# 에어코리아에서 사용하는 시도 명칭
AIR_REGION = {
    "서울특별시": "서울",
    "부산광역시": "부산",
    "대구광역시": "대구",
    "인천광역시": "인천",
    "광주광역시": "광주",
    "대전광역시": "대전",
    "울산광역시": "울산",
    "세종특별자치시": "세종",
    "경기도": "경기",
    "강원특별자치도": "강원",
    "충청북도": "충북",
    "충청남도": "충남",
    "전북특별자치도": "전북",
    "전라남도": "전남",
    "경상북도": "경북",
    "경상남도": "경남",
    "제주특별자치도": "제주"
}


# ==========================================
# 4. 지역 좌표 찾기
# ==========================================

@st.cache_data(ttl=86400)
def get_coordinates(province, district):

    geolocator = Nominatim(
        user_agent="kweather_streamlit_app"
    )

    address = f"{district}, {province}, South Korea"

    location = geolocator.geocode(
        address,
        country_codes="kr",
        timeout=15
    )

    if location is None:
        raise ValueError(
            "선택한 지역의 좌표를 찾을 수 없습니다."
        )

    return location.latitude, location.longitude


# 위도, 경도를 기상청 격자 좌표로 변환
def convert_to_grid(lat, lon):

    RE = 6371.00877
    GRID = 5.0
    SLAT1 = 30.0
    SLAT2 = 60.0
    OLON = 126.0
    OLAT = 38.0
    XO = 43
    YO = 136

    DEGRAD = math.pi / 180.0

    re = RE / GRID

    slat1 = SLAT1 * DEGRAD
    slat2 = SLAT2 * DEGRAD
    olon = OLON * DEGRAD
    olat = OLAT * DEGRAD

    sn = math.tan(math.pi * 0.25 + slat2 * 0.5) / \
         math.tan(math.pi * 0.25 + slat1 * 0.5)

    sn = math.log(math.cos(slat1) / math.cos(slat2)) / \
         math.log(sn)

    sf = math.tan(math.pi * 0.25 + slat1 * 0.5)
    sf = sf ** sn * math.cos(slat1) / sn

    ro = math.tan(math.pi * 0.25 + olat * 0.5)
    ro = re * sf / (ro ** sn)

    ra = math.tan(math.pi * 0.25 + lat * DEGRAD * 0.5)
    ra = re * sf / (ra ** sn)

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2.0 * math.pi

    if theta < -math.pi:
        theta += 2.0 * math.pi

    theta *= sn

    nx = int(
        ra * math.sin(theta) + XO + 0.5
    )

    ny = int(
        ro - ra * math.cos(theta) + YO + 0.5
    )

    return nx, ny


# ==========================================
# 5. 기상청 API 요청 함수
# ==========================================

def request_kma(endpoint, params):

    params.update({
        "serviceKey": KMA_KEY,
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON"
    })

    response = requests.get(
        f"{KMA_URL}/{endpoint}",
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    header = data.get(
        "response", {}
    ).get("header", {})

    if header.get("resultCode") != "00":
        raise ValueError(
            header.get("resultMsg", "기상청 API 오류")
        )

    items = (
        data.get("response", {})
        .get("body", {})
        .get("items", {})
        .get("item", [])
    )

    return items


# ==========================================
# 6. 가장 최근 단기예보 발표시간 찾기
# ==========================================

def get_latest_forecast():

    check_time = now - timedelta(minutes=10)

    for i in range(5):

        target = check_time - timedelta(hours=3 * i)

        base_time = (
            target.hour // 3
        ) * 3

        base_date = target.strftime("%Y%m%d")
        base_hour = f"{base_time:02d}00"

        yield base_date, base_hour


# ==========================================
# 7. 단기예보 가져오기
# ==========================================

@st.cache_data(ttl=600)
def get_forecast(nx, ny):

    last_error = None

    for base_date, base_time in get_latest_forecast():

        try:

            items = request_kma(
                "getVilageFcst",
                {
                    "base_date": base_date,
                    "base_time": base_time,
                    "nx": nx,
                    "ny": ny
                }
            )

            if items:
                return items

        except Exception as e:
            last_error = e

    raise ValueError(
        f"단기예보를 불러오지 못했습니다: {last_error}"
    )


# ==========================================
# 8. 현재 실황 가져오기
# ==========================================

@st.cache_data(ttl=300)
def get_current_weather(nx, ny):

    check_time = now - timedelta(minutes=10)

    base_date = check_time.strftime("%Y%m%d")
    base_time = check_time.strftime("%H") + "00"

    items = request_kma(
        "getUltraSrtNcst",
        {
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    return {
        item["category"]: item["obsrValue"]
        for item in items
    }


# ==========================================
# 9. 날씨 상태 변환
# ==========================================

def get_weather_text(sky, pty):

    pty = str(pty)
    sky = str(sky)

    if pty == "1":
        return "비 🌧️"

    elif pty == "2":
        return "비/눈 🌨️"

    elif pty == "3":
        return "눈 ❄️"

    elif pty == "4":
        return "소나기 🌦️"

    elif pty == "5":
        return "빗방울 🌦️"

    elif pty == "6":
        return "빗방울/눈날림 🌨️"

    elif pty == "7":
        return "눈날림 ❄️"

    if sky == "1":
        return "맑음 ☀️"

    elif sky == "3":
        return "구름 많음 ⛅"

    elif sky == "4":
        return "흐림 ☁️"

    return "정보 없음"


# ==========================================
# 10. 예보 데이터 정리
# ==========================================

def organize_forecast(items):

    records = {}

    for item in items:

        date = item["fcstDate"]
        time = item["fcstTime"]
        category = item["category"]
        value = item["fcstValue"]

        key = (date, time)

        if key not in records:
            records[key] = {}

        records[key][category] = value

    return records


def get_daily_temp(records, date):

    temps = []
    minimum = None
    maximum = None

    for (d, t), values in records.items():

        if d != date:
            continue

        if "TMP" in values:
            try:
                temps.append(float(values["TMP"]))
            except:
                pass

        if "TMN" in values:
            try:
                minimum = float(values["TMN"])
            except:
                pass

        if "TMX" in values:
            try:
                maximum = float(values["TMX"])
            except:
                pass

    if minimum is None and temps:
        minimum = min(temps)

    if maximum is None and temps:
        maximum = max(temps)

    return minimum, maximum


def get_period_weather(records, date, target_hour):

    candidates = []

    for (d, t), values in records.items():

        if d != date:
            continue

        hour = int(t[:2])

        candidates.append(
            (abs(hour - target_hour), hour, values)
        )

    if not candidates:
        return None

    candidates.sort(
        key=lambda x: (x[0], x[1])
    )

    return candidates[0][2]


# ==========================================
# 11. 미세먼지 API
# ==========================================

@st.cache_data(ttl=1800)
def get_air_quality(region):

    if not AIR_KEY:
        return None

    url = (
        "https://apis.data.go.kr/B552584/"
        "ArpltnInforInqireSvc/"
        "getCtprvnRltmMesureDnsty"
    )

    params = {
        "serviceKey": AIR_KEY,
        "returnType": "json",
        "numOfRows": 100,
        "pageNo": 1,
        "sidoName": region,
        "ver": "1.3"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    items = (
        data.get("response", {})
        .get("body", {})
        .get("items", [])
    )

    if not items:
        return None

    # 해당 시도의 측정소 자료를 종합해 평균 계산
    pm10 = []
    pm25 = []

    for item in items:

        try:
            if item.get("pm10Value") not in (None, "-", ""):
                pm10.append(float(item["pm10Value"]))

            if item.get("pm25Value") not in (None, "-", ""):
                pm25.append(float(item["pm25Value"]))

        except:
            continue

    return {
        "pm10": round(sum(pm10) / len(pm10), 1) if pm10 else None,
        "pm25": round(sum(pm25) / len(pm25), 1) if pm25 else None
    }


def dust_grade(value):

    if value is None:
        return "자료 없음"

    if value <= 30:
        return "좋음"

    elif value <= 80:
        return "보통"

    elif value <= 150:
        return "나쁨"

    return "매우 나쁨"


# ==========================================
# 12. 사이드바 지역 선택
# ==========================================

with st.sidebar:

    st.markdown("## 🌤️ K-WEATHER")

    st.caption("기상청 실시간 날씨 대시보드")

    st.divider()

    st.markdown("### 📍 지역 선택")

    province = st.selectbox(
        "시·도",
        list(REGIONS.keys())
    )

    district = st.selectbox(
        "시·군·구",
        REGIONS[province]
    )

    st.divider()

    st.caption(
        f"조회 지역: {province} {district}"
    )

    if st.button(
        "🔄 날씨 새로고침",
        use_container_width=True
    ):
        st.cache_data.clear()
        st.rerun()

    st.divider()

    st.caption("DATA SOURCE")
    st.caption("기상청 단기예보 조회서비스")
    st.caption("기상청 초단기실황 조회서비스")
    st.caption("한국환경공단 에어코리아 (선택)")


# ==========================================
# 13. 상단 제목
# ==========================================

st.markdown(
    '<div class="main-title">K-WEATHER DASHBOARD</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">대한민국 기상 정보 통합 모니터링 시스템</div>',
    unsafe_allow_html=True
)

st.write("")

st.caption(
    f"📅 {now.strftime('%Y년 %m월 %d일')} "
    f"   🕒 조회 기준 {now.strftime('%H:%M')} (KST)"
)


# ==========================================
# 14. 날씨 데이터 불러오기
# ==========================================

try:

    with st.spinner(
        f"{province} {district}의 날씨 정보를 불러오는 중..."
    ):

        lat, lon = get_coordinates(
            province,
            district
        )

        nx, ny = convert_to_grid(
            lat,
            lon
        )

        forecast_items = get_forecast(
            nx,
            ny
        )

        records = organize_forecast(
            forecast_items
        )

        try:
            current = get_current_weather(
                nx,
                ny
            )
        except Exception:
            current = {}

        try:
            air = get_air_quality(
                AIR_REGION[province]
            )
        except Exception:
            air = None

except Exception as e:

    st.error(
        "날씨 정보를 불러오지 못했습니다."
    )

    st.warning(
        "API 인증키, 인터넷 연결, 지역 좌표 또는 "
        "기상청 API 이용 상태를 확인해주세요."
    )

    with st.expander("오류 상세 내용"):
        st.code(str(e))

    st.stop()


# ==========================================
# 15. 오늘 날씨 정보
# ==========================================

today = now.strftime("%Y%m%d")

today_min, today_max = get_daily_temp(
    records,
    today
)

current_temp = current.get("T1H")

if current_temp is None:

    current_values = []

    for (d, t), values in records.items():

        if d == today and "TMP" in values:
            try:
                current_values.append(
                    (
                        abs(int(t[:2]) - now.hour),
                        float(values["TMP"])
                    )
                )
            except:
                pass

    if current_values:
        current_temp = min(
            current_values,
            key=lambda x: x[0]
        )[1]

current_weather = None

for (d, t), values in records.items():

    if d == today:
        if "SKY" in values or "PTY" in values:
            if current_weather is None:
                current_weather = values

            if abs(int(t[:2]) - now.hour) < abs(
                int(next(
                    t2[:2] for (d2, t2), v2 in records.items()
                    if d2 == today and v2 == current_weather
                )) - now.hour
            ):
                current_weather = values

if current_weather is None:
    current_weather = {}

sky = current_weather.get("SKY", "1")
pty = current_weather.get("PTY", "0")

weather_text = get_weather_text(
    sky,
    pty
)

# 현재 실황에서 날씨 상태 추정값이 없으면 예보값 사용
rain_probability = current_weather.get("POP", "-")
humidity = current.get("REH", current_weather.get("REH", "-"))
wind = current.get("WSD", current_weather.get("WSD", "-"))
rain_amount = current.get("RN1", current_weather.get("PCP", "-"))


# ==========================================
# 16. 메인 날씨 화면
# ==========================================

st.markdown(
    f"""
    <div class="weather-card">
        <div class="weather-label">
            CURRENT WEATHER · {province} {district}
        </div>
        <div style="margin-top:20px;">
            <span class="weather-temp">
                {current_temp if current_temp is not None else "--"}°C
            </span>
        </div>
        <div style="font-size:22px;font-weight:600;">
            {weather_text}
        </div>
        <div class="weather-label" style="margin-top:15px;">
            최저 {today_min if today_min is not None else "--"}°C
            &nbsp;&nbsp; | &nbsp;&nbsp;
            최고 {today_max if today_max is not None else "--"}°C
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 17. 주요 기상 정보
# ==========================================

st.markdown(
    '<div class="section-title">오늘의 상세 기상 정보</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "강수확률",
        f"{rain_probability}%" if rain_probability != "-" else "-"
    )

with col2:
    st.metric(
        "습도",
        f"{humidity}%" if humidity != "-" else "-"
    )

with col3:
    st.metric(
        "풍속",
        f"{wind} m/s" if wind != "-" else "-"
    )

with col4:
    st.metric(
        "강수량",
        f"{rain_amount} mm" if rain_amount != "-" else "-"
    )


# ==========================================
# 18. 탭 메뉴
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "🌤️ 오늘 날씨",
    "📅 3일 예보",
    "🌫️ 대기질 정보"
])


# ==========================================
# TAB 1. 오늘 날씨
# ==========================================

with tab1:

    st.markdown(
        '<div class="section-title">오늘의 기상 현황</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"**조회 지역:** {province} {district}"
    )

    st.write(
        f"**현재 기온:** {current_temp if current_temp is not None else '자료 없음'}°C"
    )

    st.write(
        f"**날씨 상태:** {weather_text}"
    )

    st.write(
        f"**오늘 최저기온:** {today_min if today_min is not None else '자료 없음'}°C"
    )

    st.write(
        f"**오늘 최고기온:** {today_max if today_max is not None else '자료 없음'}°C"
    )

    st.info(
        "현재 기온은 초단기실황을 우선 사용하며, "
        "실황 자료를 가져오지 못한 경우 단기예보 기온으로 대체합니다."
    )

    st.caption(
        "기상청 발표 자료의 갱신 시점에 따라 실제 관측 시각과 차이가 있을 수 있습니다."
    )


# ==========================================
# TAB 2. 3일 예보
# ==========================================

with tab2:

    st.markdown(
        '<div class="section-title">3일간 시간대별 날씨 예보</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "아침 08시 · 정오 12시 · 저녁 18시 기준"
    )

    forecast_rows = []

    periods = [
        ("아침", 8),
        ("정오", 12),
        ("저녁", 18)
    ]

    for day_offset in range(3):

        target_date = (
            now.date() + timedelta(days=day_offset)
        )

        date_key = target_date.strftime("%Y%m%d")

        date_text = target_date.strftime(
            "%m월 %d일"
        )

        if day_offset == 0:
            date_text += " (오늘)"

        elif day_offset == 1:
            date_text += " (내일)"

        else:
            date_text += " (모레)"

        day_min, day_max = get_daily_temp(
            records,
            date_key
        )

        for period_name, hour in periods:

            values = get_period_weather(
                records,
                date_key,
                hour
            )

            if values is None:

                forecast_rows.append({
                    "날짜": date_text,
                    "시간대": period_name,
                    "기온": "자료 없음",
                    "날씨": "-",
                    "강수확률": "-",
                    "강수량": "-",
                    "습도": "-",
                    "풍속": "-"
                })

                continue

            temp = values.get("TMP", "-")

            weather = get_weather_text(
                values.get("SKY", "1"),
                values.get("PTY", "0")
            )

            pop = values.get("POP", "-")
            pcp = values.get("PCP", "-")
            reh = values.get("REH", "-")
            wsd = values.get("WSD", "-")

            forecast_rows.append({
                "날짜": date_text,
                "시간대": period_name,
                "기온": f"{temp}°C",
                "날씨": weather,
                "강수확률": f"{pop}%",
                "강수량": pcp,
                "습도": f"{reh}%",
                "풍속": f"{wsd} m/s"
            })

    df = pd.DataFrame(
        forecast_rows
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=380
    )

    st.caption(
        "※ 시간대는 해당 시각과 가장 가까운 기상청 예보 자료를 사용합니다. "
        "자료가 제공되지 않는 항목은 '-'로 표시합니다."
    )

    st.markdown(
        '<div class="section-title">날짜별 최저·최고기온</div>',
        unsafe_allow_html=True
    )

    daily_rows = []

    for i in range(3):

        target_date = (
            now.date() + timedelta(days=i)
        )

        date_key = target_date.strftime("%Y%m%d")

        minimum, maximum = get_daily_temp(
            records,
            date_key
        )

        daily_rows.append({
            "날짜": target_date.strftime("%m월 %d일"),
            "최저기온": (
                f"{minimum}°C"
                if minimum is not None else "-"
            ),
            "최고기온": (
                f"{maximum}°C"
                if maximum is not None else "-"
            )
        })

    st.dataframe(
        pd.DataFrame(daily_rows),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 3. 대기질 정보
# ==========================================

with tab3:

    st.markdown(
        '<div class="section-title">미세먼지 및 초미세먼지</div>',
        unsafe_allow_html=True
    )

    if AIR_KEY is None:

        st.warning(
            "에어코리아 API 키가 설정되지 않았습니다."
        )

        st.markdown("""
        미세먼지 정보를 이용하려면 한국환경공단의
        에어코리아 대기오염정보 API를 별도로 신청해야 합니다.

        신청 후 Streamlit Secrets에 `airkorea_api`를
        추가하면 자동으로 연결됩니다.
        """)

    elif air is None:

        st.warning(
            "현재 대기질 자료를 불러올 수 없습니다. "
            "잠시 후 다시 시도해주세요."
        )

    else:

        a, b = st.columns(2)

        with a:

            pm10 = air["pm10"]

            st.metric(
                "미세먼지 PM10",
                f"{pm10} μg/m³" if pm10 is not None else "-"
            )

            st.info(
                f"등급: {dust_grade(pm10)}"
            )

        with b:

            pm25 = air["pm25"]

            st.metric(
                "초미세먼지 PM2.5",
                f"{pm25} μg/m³" if pm25 is not None else "-"
            )

            st.info(
                f"등급: {dust_grade(pm25)}"
            )

        st.caption(
            f"자료 기준: {AIR_REGION[province]} 시도 측정소 자료 평균"
        )

        st.caption(
            "※ 대기질 값은 해당 시도의 측정소 평균이며, "
            "선택한 시·군·구의 정확한 개별 측정소 값과 다를 수 있습니다."
        )


# ==========================================
# 19. 하단 출처
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#8290A3;font-size:12px;">
        K-WEATHER DASHBOARD<br>
        DATA SOURCE : KOREA METEOROLOGICAL ADMINISTRATION<br>
        Powered by Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
