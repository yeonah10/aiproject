import streamlit as st
import requests
import pandas as pd
import math
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

# =========================================================
# 기본 설정
# =========================================================

st.set_page_config(
    page_title="K-WEATHER | 기상 대시보드",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")

KMA_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)

AIR_URL = (
    "https://apis.data.go.kr/"
    "B552584/ArpltnInforInqireSvc"
)

# =========================================================
# 지역 데이터
# =========================================================

REGIONS = {
    "서울특별시": [
        "종로구", "중구", "용산구", "성동구", "광진구",
        "동대문구", "중랑구", "성북구", "강북구", "도봉구",
        "노원구", "은평구", "서대문구", "마포구", "양천구",
        "강서구", "구로구", "금천구", "영등포구", "동작구",
        "관악구", "서초구", "강남구", "송파구", "강동구"
    ],
    "부산광역시": [
        "중구", "서구", "동구", "영도구", "부산진구",
        "동래구", "남구", "북구", "해운대구", "사하구",
        "금정구", "강서구", "연제구", "수영구", "사상구",
        "기장군"
    ],
    "대구광역시": [
        "중구", "동구", "서구", "남구", "북구",
        "수성구", "달서구", "달성군", "군위군"
    ],
    "인천광역시": [
        "중구", "동구", "미추홀구", "연수구", "남동구",
        "부평구", "계양구", "서구", "강화군", "옹진군"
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
        "수원시", "성남시", "의정부시", "안양시", "부천시",
        "광명시", "평택시", "동두천시", "안산시", "고양시",
        "과천시", "구리시", "남양주시", "오산시", "시흥시",
        "군포시", "의왕시", "하남시", "용인시", "파주시",
        "이천시", "안성시", "김포시", "화성시", "광주시",
        "양주시", "포천시", "여주시", "연천군", "가평군",
        "양평군"
    ],
    "강원특별자치도": [
        "춘천시", "원주시", "강릉시", "동해시", "태백시",
        "속초시", "삼척시", "홍천군", "횡성군", "영월군",
        "평창군", "정선군", "철원군", "화천군", "양구군",
        "인제군", "고성군", "양양군"
    ],
    "충청북도": [
        "청주시", "충주시", "제천시", "보은군", "옥천군",
        "영동군", "증평군", "진천군", "괴산군", "음성군",
        "단양군"
    ],
    "충청남도": [
        "천안시", "공주시", "보령시", "아산시", "서산시",
        "논산시", "계룡시", "당진시", "금산군", "부여군",
        "서천군", "청양군", "홍성군", "예산군", "태안군"
    ],
    "전북특별자치도": [
        "전주시", "군산시", "익산시", "정읍시", "남원시",
        "김제시", "완주군", "진안군", "무주군", "장수군",
        "임실군", "순창군", "고창군", "부안군"
    ],
    "전라남도": [
        "목포시", "여수시", "순천시", "나주시", "광양시",
        "담양군", "곡성군", "구례군", "고흥군", "보성군",
        "화순군", "장흥군", "강진군", "해남군", "영암군",
        "무안군", "함평군", "영광군", "장성군", "완도군",
        "진도군", "신안군"
    ],
    "경상북도": [
        "포항시", "경주시", "김천시", "안동시", "구미시",
        "영주시", "영천시", "상주시", "문경시", "경산시",
        "의성군", "청송군", "영양군", "영덕군", "청도군",
        "고령군", "성주군", "칠곡군", "예천군", "봉화군",
        "울진군", "울릉군"
    ],
    "경상남도": [
        "창원시", "진주시", "통영시", "사천시", "김해시",
        "밀양시", "거제시", "양산시", "의령군", "함안군",
        "창녕군", "고성군", "남해군", "하동군", "산청군",
        "함양군", "거창군", "합천군"
    ],
    "제주특별자치도": [
        "제주시", "서귀포시"
    ]
}

# =========================================================
# 화면 디자인
# =========================================================

st.markdown("""
<style>
    .main {
        background-color: #f4f7fb;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .weather-header {
        background: linear-gradient(120deg, #102a43, #1f5b86);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .weather-header h1 {
        color: white;
        font-size: 32px;
        margin-bottom: 5px;
    }

    .weather-header p {
        color: #d9eaf7;
        margin-bottom: 0;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e4eaf1;
        padding: 18px;
        border-radius: 14px;
    }

    div[data-testid="stMetricLabel"] {
        color: #526579;
    }

    div[data-testid="stMetricValue"] {
        color: #153b5b;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #153b5b;
        margin-top: 15px;
        margin-bottom: 12px;
    }

    .info-box {
        background: white;
        border: 1px solid #e4eaf1;
        padding: 18px;
        border-radius: 14px;
        margin-bottom: 10px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# API 인증키
# =========================================================

try:
    KMA_KEY = unquote(st.secrets["kma_api"])
except Exception:
    st.error(
        "기상청 API 인증키를 찾을 수 없습니다. "
        "Streamlit Secrets에 kma_api를 등록해 주세요."
    )
    st.stop()

try:
    AIR_KEY = unquote(st.secrets.get("airkorea_api", ""))
except Exception:
    AIR_KEY = ""

# =========================================================
# 기상청 API 요청 함수
# =========================================================

def request_kma(endpoint, params):
    url = f"{KMA_URL}/{endpoint}"

    request_params = {
        "serviceKey": KMA_KEY,
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON"
    }

    request_params.update(params)

    response = requests.get(
        url,
        params=request_params,
        timeout=20
    )

    response.raise_for_status()

    try:
        data = response.json()
    except Exception:
        raise ValueError("기상청 API 응답을 JSON으로 읽을 수 없습니다.")

    response_data = data.get("response", {})
    header = response_data.get("header", {})

    result_code = str(header.get("resultCode", ""))

    if result_code != "00":
        result_message = header.get(
            "resultMsg",
            "알 수 없는 API 오류"
        )
        raise ValueError(
            f"기상청 API 오류 ({result_code}): {result_message}"
        )

    items = (
        response_data
        .get("body", {})
        .get("items", {})
        .get("item", [])
    )

    if isinstance(items, dict):
        items = [items]

    return items or []

# =========================================================
# 위도·경도 → 기상청 격자 좌표 변환
# =========================================================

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

    sn = (
        math.log(math.cos(slat1) / math.cos(slat2))
        / math.log(
            math.tan(math.pi / 4 + slat2 / 2)
            / math.tan(math.pi / 4 + slat1 / 2)
        )
    )

    sf = (
        math.tan(math.pi / 4 + slat1 / 2) ** sn
        * math.cos(slat1)
        / sn
    )

    ro = (
        re * sf
        / math.tan(math.pi / 4 + olat / 2) ** sn
    )

    ra = (
        re * sf
        / math.tan(math.pi / 4 + lat * DEGRAD / 2) ** sn
    )

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2.0 * math.pi

    if theta < -math.pi:
        theta += 2.0 * math.pi

    theta *= sn

    x = ra * math.sin(theta) + XO
    y = ro - ra * math.cos(theta) + YO

    return int(x + 0.5), int(y + 0.5)

# =========================================================
# 지역 좌표 검색
# =========================================================

@st.cache_data(ttl=86400)
def get_region_coordinates(sido, sigungu):
    from geopy.geocoders import Nominatim

    geolocator = Nominatim(
        user_agent="k_weather_dashboard"
    )

    queries = [
        f"{sigungu}, {sido}, South Korea",
        f"{sido} {sigungu}, 대한민국"
    ]

    for query in queries:
        try:
            location = geolocator.geocode(
                query,
                timeout=15
            )

            if location:
                return (
                    float(location.latitude),
                    float(location.longitude)
                )
        except Exception:
            continue

    raise ValueError(
        "선택한 지역의 좌표를 찾지 못했습니다. "
        "잠시 후 다시 시도해 주세요."
    )

# =========================================================
# 최신 단기예보 발표 시각 계산
# =========================================================

def get_latest_forecast():
    now = datetime.now(KST) - timedelta(minutes=10)

    forecast_hours = [
        23, 20, 17, 14, 11, 8, 5, 2
    ]

    candidates = []

    for day_offset in range(2):
        target_date = now.date() - timedelta(
            days=day_offset
        )

        for hour in forecast_hours:
            candidate = datetime(
                target_date.year,
                target_date.month,
                target_date.day,
                hour,
                tzinfo=KST
            )

            if candidate <= now:
                candidates.append(candidate)

    candidates.sort(reverse=True)

    for candidate in candidates:
        yield (
            candidate.strftime("%Y%m%d"),
            candidate.strftime("%H00")
        )

# =========================================================
# 단기예보 불러오기
# =========================================================

@st.cache_data(ttl=600)
def get_forecast(nx, ny):
    errors = []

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
            errors.append(
                f"{base_date} {base_time}: {str(e)}"
            )

    raise ValueError(
        "최근 발표된 예보를 불러오지 못했습니다.\n"
        + "\n".join(errors[-3:])
    )

# =========================================================
# 초단기실황 발표 시각 계산
# =========================================================

def get_latest_observation_times():
    now = datetime.now(KST) - timedelta(minutes=40)

    for hour_offset in range(6):
        target = now - timedelta(hours=hour_offset)

        yield (
            target.strftime("%Y%m%d"),
            target.strftime("%H00")
        )

# =========================================================
# 현재 관측 정보
# =========================================================

@st.cache_data(ttl=300)
def get_current_weather(nx, ny):
    errors = []

    for base_date, base_time in get_latest_observation_times():
        try:
            items = request_kma(
                "getUltraSrtNcst",
                {
                    "base_date": base_date,
                    "base_time": base_time,
                    "nx": nx,
                    "ny": ny
                }
            )

            if items:
                result = {}

                for item in items:
                    result[item["category"]] = item["obsrValue"]

                return result

        except Exception as e:
            errors.append(str(e))

    return {}

# =========================================================
# 날씨 코드 변환
# =========================================================

def get_sky_text(value):
    sky = str(value)

    if sky == "1":
        return "맑음"
    elif sky == "3":
        return "구름 많음"
    elif sky == "4":
        return "흐림"

    return "정보 없음"


def get_pty_text(value):
    pty = str(value)

    if pty == "0":
        return "없음"
    elif pty == "1":
        return "비"
    elif pty == "2":
        return "비/눈"
    elif pty == "3":
        return "눈"
    elif pty == "4":
        return "소나기"
    elif pty == "5":
        return "빗방울"
    elif pty == "6":
        return "빗방울/눈날림"
    elif pty == "7":
        return "눈날림"

    return "정보 없음"


def get_weather_text(record):
    pty = str(record.get("PTY", "0"))

    if pty != "0":
        return get_pty_text(pty)

    return get_sky_text(record.get("SKY", ""))


def get_weather_icon(weather):
    if "눈" in weather:
        return "❄️"
    elif "비" in weather or "소나기" in weather:
        return "🌧️"
    elif weather == "맑음":
        return "☀️"
    elif weather == "구름 많음":
        return "⛅"
    elif weather == "흐림":
        return "☁️"

    return "🌤️"

# =========================================================
# 예보 데이터 정리
# =========================================================

def make_forecast_records(items):
    records = {}

    for item in items:
        key = (
            item["fcstDate"],
            item["fcstTime"]
        )

        if key not in records:
            records[key] = {}

        records[key][item["category"]] = item["fcstValue"]

    return records


def safe_float(value):
    try:
        return float(value)
    except Exception:
        return None


def get_nearest_record(records, target_date, target_hour):
    candidates = []

    for (date, time), values in records.items():
        if date != target_date:
            continue

        try:
            hour = int(time[:2])
            distance = abs(hour - target_hour)

            candidates.append(
                (distance, values, time)
            )
        except Exception:
            continue

    if not candidates:
        return {}

    candidates.sort(key=lambda x: x[0])

    return candidates[0][1]


def get_daily_min_max(records, target_date):
    min_values = []
    max_values = []
    temperatures = []

    for (date, time), values in records.items():
        if date != target_date:
            continue

        if "TMN" in values:
            value = safe_float(values["TMN"])
            if value is not None:
                min_values.append(value)

        if "TMX" in values:
            value = safe_float(values["TMX"])
            if value is not None:
                max_values.append(value)

        if "TMP" in values:
            value = safe_float(values["TMP"])
            if value is not None:
                temperatures.append(value)

    minimum = (
        min(min_values)
        if min_values
        else min(temperatures) if temperatures else None
    )

    maximum = (
        max(max_values)
        if max_values
        else max(temperatures) if temperatures else None
    )

    return minimum, maximum

# =========================================================
# 미세먼지 정보
# =========================================================

@st.cache_data(ttl=1800)
def get_air_quality(sido):
    if not AIR_KEY:
        return None

    params = {
        "serviceKey": AIR_KEY,
        "returnType": "json",
        "numOfRows": 100,
        "pageNo": 1,
        "sidoName": sido,
        "ver": "1.0"
    }

    try:
        response = requests.get(
            AIR_URL + "/getCtprvnRltmMesureDnsty",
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

        df = pd.DataFrame(items)

        for column in ["pm10Value", "pm25Value"]:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

        return df

    except Exception:
        return None


def dust_grade(value, kind="pm10"):
    if value is None or pd.isna(value):
        return "정보 없음"

    value = float(value)

    if kind == "pm10":
        if value <= 30:
            return "좋음"
        elif value <= 80:
            return "보통"
        elif value <= 150:
            return "나쁨"
        return "매우 나쁨"

    else:
        if value <= 15:
            return "좋음"
        elif value <= 35:
            return "보통"
        elif value <= 75:
            return "나쁨"
        return "매우 나쁨"

# =========================================================
# 상단 제목
# =========================================================

st.markdown("""
<div class="weather-header">
    <h1>🌤️ K-WEATHER</h1>
    <p>기상청 데이터를 활용한 실시간 날씨 및 기상 정보 대시보드</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# 지역 선택
# =========================================================

st.markdown(
    '<div class="section-title">📍 지역 선택</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    sido = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

with col2:
    sigungu = st.selectbox(
        "시·군·구 선택",
        REGIONS[sido]
    )

with col3:
    st.write("")
    st.write("")
    refresh = st.button(
        "🔄 날씨 새로고침",
        use_container_width=True
    )

if refresh:
    st.cache_data.clear()
    st.rerun()

# =========================================================
# 날씨 데이터 가져오기
# =========================================================

with st.spinner("기상청 날씨 데이터를 불러오는 중입니다..."):
    try:
        latitude, longitude = get_region_coordinates(
            sido,
            sigungu
        )

        nx, ny = convert_to_grid(
            latitude,
            longitude
        )

        forecast_items = get_forecast(nx, ny)

        current_items = get_current_weather(
            nx,
            ny
        )

        records = make_forecast_records(
            forecast_items
        )

    except Exception as e:
        st.error(
            "날씨 정보를 불러오지 못했습니다."
        )

        st.warning(
            "API 인증키, 인터넷 연결, 지역 좌표 또는 "
            "기상청 API 이용 상태를 확인해 주세요."
        )

        st.code(str(e))
        st.stop()

# =========================================================
# 현재 날씨 데이터 정리
# =========================================================

now = datetime.now(KST)
today = now.strftime("%Y%m%d")

current_forecast = get_nearest_record(
    records,
    today,
    now.hour
)

temperature = current_items.get(
    "T1H",
    current_forecast.get("TMP", "정보 없음")
)

humidity = current_items.get(
    "REH",
    current_forecast.get("REH", "정보 없음")
)

wind_speed = current_items.get(
    "WSD",
    current_forecast.get("WSD", "정보 없음")
)

rain_amount = current_items.get(
    "RN1",
    current_forecast.get("PCP", "정보 없음")
)

pop = current_forecast.get(
    "POP",
    "정보 없음"
)

weather_text = get_weather_text(
    current_forecast
)

if current_items.get("PTY") is not None:
    current_pty = current_items.get("PTY", "0")

    if str(current_pty) != "0":
        weather_text = get_pty_text(current_pty)

# =========================================================
# 탭 구성
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "🌤️ 오늘 날씨",
    "📅 3일 예보",
    "🌫️ 대기질"
])

# =========================================================
# TAB 1. 오늘 날씨
# =========================================================

with tab1:
    st.markdown(
        f"### {sido} {sigungu} 현재 날씨"
    )

    st.caption(
        f"기준 시각: {now.strftime('%Y년 %m월 %d일 %H:%M')}"
    )

    st.markdown(
        f"## {get_weather_icon(weather_text)} {weather_text}"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "현재 기온",
            f"{temperature} °C"
            if temperature != "정보 없음"
            else "정보 없음"
        )

    with c2:
        st.metric(
            "강수확률",
            f"{pop}%"
            if pop != "정보 없음"
            else "정보 없음"
        )

    with c3:
        st.metric(
            "습도",
            f"{humidity}%"
            if humidity != "정보 없음"
            else "정보 없음"
        )

    with c4:
        st.metric(
            "풍속",
            f"{wind_speed} m/s"
            if wind_speed != "정보 없음"
            else "정보 없음"
        )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">🌡️ 오늘의 기온</div>',
        unsafe_allow_html=True
    )

    min_temp, max_temp = get_daily_min_max(
        records,
        today
    )

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "오늘 최저기온",
            f"{min_temp} °C"
            if min_temp is not None
            else "정보 없음"
        )

    with c2:
        st.metric(
            "오늘 최고기온",
            f"{max_temp} °C"
            if max_temp is not None
            else "정보 없음"
        )

    st.markdown(
        '<div class="section-title">🌧️ 강수 정보</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "강수량",
            str(rain_amount)
        )

    with c2:
        st.metric(
            "강수확률",
            f"{pop}%"
            if pop != "정보 없음"
            else "정보 없음"
        )

    st.caption(
        "※ 강수량은 초단기실황 관측값 또는 예보값입니다. "
        "예보값은 API 제공 형식에 따라 범위로 표시될 수 있습니다."
    )

# =========================================================
# TAB 2. 3일 예보
# =========================================================

with tab2:
    st.markdown("### 📅 3일간 날씨 예보")

    st.caption(
        "오전·낮·저녁 시간대의 예보를 표시합니다. "
        "각 시간대는 해당 시각과 가장 가까운 기상청 예보값입니다."
    )

    forecast_rows = []

    periods = [
        ("오전", 6),
        ("낮", 12),
        ("저녁", 18)
    ]

    for day_offset in range(3):
        target_date = (
            now.date() + timedelta(days=day_offset)
        ).strftime("%Y%m%d")

        date_label = datetime.strptime(
            target_date,
            "%Y%m%d"
        ).strftime("%m월 %d일")

        minimum, maximum = get_daily_min_max(
            records,
            target_date
        )

        for period_name, target_hour in periods:
            record = get_nearest_record(
                records,
                target_date,
                target_hour
            )

            if not record:
                forecast_rows.append({
                    "날짜": date_label,
                    "시간대": period_name,
                    "날씨": "예보 없음",
                    "기온": "-",
                    "강수확률": "-",
                    "습도": "-",
                    "풍속": "-"
                })
                continue

            weather = get_weather_text(record)

            temp = record.get("TMP", "-")
            rain_prob = record.get("POP", "-")
            humidity_value = record.get("REH", "-")
            wind_value = record.get("WSD", "-")

            forecast_rows.append({
                "날짜": date_label,
                "시간대": period_name,
                "날씨": (
                    f"{get_weather_icon(weather)} {weather}"
                ),
                "기온": (
                    f"{temp}℃"
                    if temp != "-"
                    else "-"
                ),
                "강수확률": (
                    f"{rain_prob}%"
                    if rain_prob != "-"
                    else "-"
                ),
                "습도": (
                    f"{humidity_value}%"
                    if humidity_value != "-"
                    else "-"
                ),
                "풍속": (
                    f"{wind_value}m/s"
                    if wind_value != "-"
                    else "-"
                )
            })

    forecast_df = pd.DataFrame(
        forecast_rows
    )

    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.markdown("### 🌡️ 날짜별 최저·최고기온")

    daily_rows = []

    for day_offset in range(3):
        target_date = (
            now.date() + timedelta(days=day_offset)
        ).strftime("%Y%m%d")

        minimum, maximum = get_daily_min_max(
            records,
            target_date
        )

        date_label = datetime.strptime(
            target_date,
            "%Y%m%d"
        ).strftime("%m월 %d일")

        daily_rows.append({
            "날짜": date_label,
            "최저기온": (
                f"{minimum}℃"
                if minimum is not None
                else "정보 없음"
            ),
            "최고기온": (
                f"{maximum}℃"
                if maximum is not None
                else "정보 없음"
            )
        })

    st.dataframe(
        pd.DataFrame(daily_rows),
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# TAB 3. 대기질
# =========================================================

with tab3:
    st.markdown("### 🌫️ 미세먼지 및 초미세먼지")

    if not AIR_KEY:
        st.warning(
            "대기질 정보를 표시하려면 Streamlit Secrets에 "
            "airkorea_api 인증키를 추가해야 합니다."
        )

        st.code(
            'airkorea_api = "에어코리아_인증키"'
        )

    else:
        with st.spinner("대기질 정보를 불러오는 중입니다..."):
            air_df = get_air_quality(sido)

        if air_df is None or air_df.empty:
            st.warning(
                "현재 대기질 정보를 불러오지 못했습니다."
            )

        else:
            st.caption(
                f"{sido} 지역 측정소의 실시간 측정 자료입니다. "
                "선택한 구의 개별 측정값이 아니라 시·도 내 측정소 자료입니다."
            )

            pm10_values = pd.to_numeric(
                air_df.get("pm10Value"),
                errors="coerce"
            ).dropna()

            pm25_values = pd.to_numeric(
                air_df.get("pm25Value"),
                errors="coerce"
            ).dropna()

            pm10_avg = (
                round(pm10_values.mean(), 1)
                if not pm10_values.empty
                else None
            )

            pm25_avg = (
                round(pm25_values.mean(), 1)
                if not pm25_values.empty
                else None
            )

            c1, c2 = st.columns(2)

            with c1:
                st.metric(
                    "미세먼지 PM10 평균",
                    f"{pm10_avg}㎍/㎥"
                    if pm10_avg is not None
                    else "정보 없음"
                )

                st.write(
                    "등급:",
                    dust_grade(pm10_avg, "pm10")
                )

            with c2:
                st.metric(
                    "초미세먼지 PM2.5 평균",
                    f"{pm25_avg}㎍/㎥"
                    if pm25_avg is not None
                    else "정보 없음"
                )

                st.write(
                    "등급:",
                    dust_grade(pm25_avg, "pm25")
                )

            st.markdown("---")
            st.markdown("### 📍 측정소별 대기질")

            display_columns = [
                "stationName",
                "pm10Value",
                "pm25Value",
                "dataTime"
            ]

            available_columns = [
                col for col in display_columns
                if col in air_df.columns
            ]

            station_df = air_df[
                available_columns
            ].copy()

            station_df = station_df.rename(
                columns={
                    "stationName": "측정소",
                    "pm10Value": "미세먼지(㎍/㎥)",
                    "pm25Value": "초미세먼지(㎍/㎥)",
                    "dataTime": "측정시간"
                }
            )

            st.dataframe(
                station_df,
                use_container_width=True,
                hide_index=True
            )

# =========================================================
# 하단 안내
# =========================================================

st.markdown("---")

st.caption(
    "데이터 출처: 기상청 단기예보·초단기실황, 에어코리아 대기오염정보"
)

st.caption(
    "※ 기상청 API 발표 및 갱신 시각에 따라 데이터가 지연되거나 "
    "일부 항목이 표시되지 않을 수 있습니다."
)ㄴ
