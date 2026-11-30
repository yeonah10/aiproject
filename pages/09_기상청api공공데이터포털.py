
import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote
import math

# =========================================================
# 기본 설정
# =========================================================

st.set_page_config(
    page_title="K-WEATHER | 기상 대시보드",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")
NOW = datetime.now(KST)

KMA_URL = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0"
KMA_NOW_URL = "https://apis.data.go.kr/1360000/UltraSrtNcstInfoService"
AIR_URL = "https://apis.data.go.kr/B552584/ArpltnInforInqireSvc"

# =========================================================
# 디자인
# =========================================================

st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fb;
    }
    .main-title {
        font-size: 35px;
        font-weight: 800;
        color: #17365d;
        margin-bottom: 0;
    }
    .sub-title {
        color: #64748b;
        font-size: 14px;
        margin-bottom: 25px;
    }
    .weather-card {
        background: white;
        padding: 22px;
        border-radius: 15px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 3px 10px rgba(0,0,0,0.03);
        min-height: 125px;
    }
    .weather-label {
        color: #64748b;
        font-size: 14px;
    }
    .weather-value {
        color: #17365d;
        font-size: 27px;
        font-weight: 800;
        margin-top: 8px;
    }
    .section-title {
        color: #17365d;
        font-size: 21px;
        font-weight: 700;
        margin-top: 15px;
    }
    div[data-testid="stMetric"] {
        background: white;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 지역 목록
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
    "세종특별자치시": ["세종시"],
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
    "제주특별자치도": ["제주시", "서귀포시"]
}


# =========================================================
# KMA 격자 좌표 변환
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

    sn = math.log(
        math.cos(slat1) / math.cos(slat2)
    ) / math.log(
        math.tan(math.pi / 4 + slat2 / 2) /
        math.tan(math.pi / 4 + slat1 / 2)
    )

    sf = math.tan(math.pi / 4 + slat1 / 2) ** sn
    sf = sf * math.cos(slat1) / sn
    ro = re * sf / (
        math.tan(math.pi / 4 + olat / 2) ** sn
    )

    ra = re * sf / (
        math.tan(math.pi / 4 + lat * DEGRAD / 2) ** sn
    )

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2.0 * math.pi
    if theta < -math.pi:
        theta += 2.0 * math.pi

    theta *= sn

    x = ra * math.sin(theta) + XO
    y = ro - ra * math.cos(theta) + YO

    return int(round(x)), int(round(y))


# =========================================================
# 지역 좌표 검색
# =========================================================

@st.cache_data(ttl=86400)
def get_location_coordinates(address):
    from geopy.geocoders import Nominatim

    geolocator = Nominatim(
        user_agent="k_weather_dashboard"
    )

    location = geolocator.geocode(
        address,
        timeout=15,
        country_codes="kr"
    )

    if location is None:
        raise ValueError(
            "선택한 지역의 좌표를 찾을 수 없습니다."
        )

    return location.latitude, location.longitude


# =========================================================
# API 인증키
# =========================================================

def get_api_key(secret_name):
    try:
        key = st.secrets.get(secret_name, "")
        if key:
            return unquote(str(key).strip())
    except Exception:
        pass

    return ""


KMA_KEY = get_api_key("kma_api")
AIR_KEY = get_api_key("airkorea_api")


# =========================================================
# 기상청 API 요청
# =========================================================

def request_kma(endpoint, params, base_url=KMA_URL):
    if not KMA_KEY:
        raise ValueError(
            "Streamlit Secrets에 kma_api 인증키가 없습니다."
        )

    url = f"{base_url}/{endpoint}"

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
    except ValueError:
        raise ValueError(
            "기상청 API 응답을 JSON으로 읽을 수 없습니다. "
            "인증키와 API 주소를 확인해주세요."
        )

    header = (
        data.get("response", {})
        .get("header", {})
    )

    result_code = str(header.get("resultCode", "00"))

    if result_code not in ("00", "0"):
        message = header.get(
            "resultMsg",
            "기상청 API 오류"
        )
        raise ValueError(
            f"기상청 API 오류: {result_code} / {message}"
        )

    body = (
        data.get("response", {})
        .get("body", {})
    )

    items = body.get("items", {}).get("item", [])

    if isinstance(items, dict):
        items = [items]

    return items or []


# =========================================================
# 가장 최근 발표된 단기예보 발표 시각
# =========================================================

def get_latest_forecast():
    check_time = datetime.now(KST) - timedelta(minutes=10)

    forecast_hours = [23, 20, 17, 14, 11, 8, 5, 2]

    candidates = []

    for day_offset in range(2):
        target_date = check_time.date() - timedelta(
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

            if candidate <= check_time:
                candidates.append(candidate)

    candidates.sort(reverse=True)

    for candidate in candidates:
        yield (
            candidate.strftime("%Y%m%d"),
            candidate.strftime("%H00")
        )


# =========================================================
# 단기예보 가져오기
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
        "최근 발표된 예보를 찾지 못했습니다.\n"
        + "\n".join(errors[-3:])
    )


# =========================================================
# 초단기 실황 가져오기
# =========================================================

def get_latest_observation_times():
    check_time = datetime.now(KST) - timedelta(minutes=10)

    candidates = []

    for day_offset in range(2):
        target_date = check_time.date() - timedelta(
            days=day_offset
        )

        for hour in range(23, -1, -1):
            for minute in [30, 0]:
                candidate = datetime(
                    target_date.year,
                    target_date.month,
                    target_date.day,
                    hour,
                    minute,
                    tzinfo=KST
                )

                if candidate <= check_time:
                    candidates.append(candidate)

    candidates.sort(reverse=True)

    for candidate in candidates:
        yield (
            candidate.strftime("%Y%m%d"),
            candidate.strftime("%H%M")
        )


@st.cache_data(ttl=300)
def get_current_observation(nx, ny):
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
                },
                base_url=KMA_NOW_URL
            )

            if items:
                return {
                    item["category"]: item["obsrValue"]
                    for item in items
                }

        except Exception as e:
            errors.append(str(e))

    return {}


# =========================================================
# 날씨 상태 변환
# =========================================================

def get_weather_text(sky, pty):
    sky = str(sky)
    pty = str(pty)

    if pty == "1":
        return "비 🌧️"
    if pty == "2":
        return "비/눈 🌨️"
    if pty == "3":
        return "눈 ❄️"
    if pty == "4":
        return "소나기 🌦️"
    if pty == "5":
        return "빗방울 🌦️"
    if pty == "6":
        return "빗방울/눈날림 🌨️"
    if pty == "7":
        return "눈날림 ❄️"

    if sky == "1":
        return "맑음 ☀️"
    if sky == "3":
        return "구름 많음 ⛅"
    if sky == "4":
        return "흐림 ☁️"

    return "정보 없음"


# =========================================================
# 예보 데이터 정리
# =========================================================

def organize_forecast(items):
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


def safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def get_nearest_record(records, target_date, target_hour):
    candidates = []

    for (date_text, time_text), values in records.items():
        if date_text != target_date:
            continue

        hour = int(time_text[:2])
        distance = abs(hour - target_hour)

        candidates.append((distance, values, time_text))

    if not candidates:
        return {}

    candidates.sort(key=lambda x: x[0])

    return candidates[0][1]


# =========================================================
# 대기질 API
# =========================================================

@st.cache_data(ttl=1800)
def get_air_quality(city_name):
    if not AIR_KEY:
        return None

    params = {
        "serviceKey": AIR_KEY,
        "returnType": "json",
        "numOfRows": 100,
        "pageNo": 1,
        "sidoName": city_name,
        "ver": "1.3"
    }

    try:
        response = requests.get(
            f"{AIR_URL}/getCtprvnRltmMesureDnsty",
            params=params,
            timeout=15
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

        valid_pm10 = [
            safe_float(item.get("pm10Value"))
            for item in items
            if item.get("pm10Value") not in (None, "-", "")
        ]

        valid_pm25 = [
            safe_float(item.get("pm25Value"))
            for item in items
            if item.get("pm25Value") not in (None, "-", "")
        ]

        return {
            "pm10": round(
                sum(valid_pm10) / len(valid_pm10), 1
            ) if valid_pm10 else None,
            "pm25": round(
                sum(valid_pm25) / len(valid_pm25), 1
            ) if valid_pm25 else None
        }

    except Exception:
        return None


def dust_level(value, is_pm25=False):
    if value is None:
        return "정보 없음"

    if is_pm25:
        if value <= 15:
            return "좋음"
        if value <= 35:
            return "보통"
        if value <= 75:
            return "나쁨"
        return "매우 나쁨"

    if value <= 30:
        return "좋음"
    if value <= 80:
        return "보통"
    if value <= 150:
        return "나쁨"

    return "매우 나쁨"


# =========================================================
# 화면 상단
# =========================================================

st.markdown(
    '<div class="main-title">🌤️ K-WEATHER</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '기상청 데이터를 활용한 실시간 날씨 및 기상 정보 대시보드'
    '</div>',
    unsafe_allow_html=True
)

st.caption(
    f"기준 시각: {NOW.strftime('%Y년 %m월 %d일 %H:%M')}"
)

st.divider()


# =========================================================
# 지역 선택
# =========================================================

st.markdown("### 📍 지역 선택")

col1, col2 = st.columns(2)

with col1:
    selected_region = st.selectbox(
        "시·도",
        list(REGIONS.keys())
    )

with col2:
    selected_district = st.selectbox(
        "시·군·구",
        REGIONS[selected_region]
    )

address = f"대한민국 {selected_region} {selected_district}"

st.caption(f"선택한 지역: {address}")

load_button = st.button(
    "날씨 정보 불러오기",
    type="primary",
    use_container_width=True
)

if "weather_loaded" not in st.session_state:
    st.session_state.weather_loaded = False

if load_button:
    st.session_state.weather_loaded = True

if st.session_state.weather_loaded:

    with st.spinner("지역과 날씨 정보를 불러오는 중입니다..."):

        try:
            # 좌표 검색
            latitude, longitude = get_location_coordinates(
                address
            )

            nx, ny = convert_to_grid(
                latitude,
                longitude
            )

            # 예보 정보
            forecast_items = get_forecast(nx, ny)
            forecast_records = organize_forecast(
                forecast_items
            )

            # 현재 실황
            current_data = get_current_observation(
                nx, ny
            )

            # 대기질
            air_data = get_air_quality(
                selected_region
            )

            st.success(
                f"{selected_region} {selected_district} "
                "날씨 정보를 불러왔습니다."
            )

            # =================================================
            # 현재 날씨 데이터
            # =================================================

            today_text = NOW.strftime("%Y%m%d")

            current_temp = current_data.get("T1H")

            if current_temp is None:
                today_records = [
                    (time, values)
                    for (date, time), values
                    in forecast_records.items()
                    if date == today_text
                ]

                if today_records:
                    nearest = min(
                        today_records,
                        key=lambda x: abs(
                            int(x[0][:2]) - NOW.hour
                        )
                    )
                    current_temp = nearest[1].get("TMP")

            if current_temp is None:
                current_temp = "정보 없음"

            # 현재 날씨 상태는 가장 가까운 예보에서 확인
            today_candidates = []

            for (date_text, time_text), values in forecast_records.items():
                if date_text == today_text:
                    distance = abs(
                        int(time_text[:2]) - NOW.hour
                    )
                    today_candidates.append(
                        (distance, values)
                    )

            current_forecast = {}

            if today_candidates:
                today_candidates.sort(
                    key=lambda x: x[0]
                )
                current_forecast = today_candidates[0][1]

            sky = current_forecast.get("SKY", "1")
            pty = current_data.get(
                "PTY",
                current_forecast.get("PTY", "0")
            )

            weather_text = get_weather_text(
                sky, pty
            )

            humidity = current_data.get(
                "REH",
                current_forecast.get("REH", "정보 없음")
            )

            wind = current_data.get(
                "WSD",
                current_forecast.get("WSD", "정보 없음")
            )

            pop = current_forecast.get(
                "POP", "정보 없음"
            )

            rain = current_forecast.get(
                "PCP", "정보 없음"
            )

            # =================================================
            # 탭 구성
            # =================================================

            tab1, tab2, tab3 = st.tabs([
                "☀️ 오늘 날씨",
                "📅 3일 예보",
                "🌫️ 대기질"
            ])

            # =================================================
            # 탭 1: 오늘 날씨
            # =================================================

            with tab1:

                st.markdown(
                    '<div class="section-title">'
                    '현재 날씨 정보'
                    '</div>',
                    unsafe_allow_html=True
                )

                st.subheader(address)

                c1, c2, c3 = st.columns(3)

                with c1:
                    st.metric(
                        "현재 기온",
                        f"{current_temp} ℃"
                        if current_temp != "정보 없음"
                        else "정보 없음"
                    )

                with c2:
                    st.metric(
                        "날씨 상태",
                        weather_text
                    )

                with c3:
                    st.metric(
                        "강수 확률",
                        f"{pop}%"
                        if pop != "정보 없음"
                        else "정보 없음"
                    )

                st.divider()

                st.markdown("#### 🌡️ 기상 상세 정보")

                d1, d2, d3, d4 = st.columns(4)

                with d1:
                    st.metric(
                        "습도",
                        f"{humidity}%"
                        if humidity != "정보 없음"
                        else "정보 없음"
                    )

                with d2:
                    st.metric(
                        "풍속",
                        f"{wind} m/s"
                        if wind != "정보 없음"
                        else "정보 없음"
                    )

                with d3:
                    st.metric(
                        "강수량",
                        str(rain)
                    )

                with d4:
                    st.metric(
                        "지역",
                        selected_district
                    )

                st.info(
                    "현재 기온과 관측값은 초단기 실황을 우선 사용하며, "
                    "강수확률 등은 단기예보 자료를 사용합니다."
                )

                st.markdown("#### 📊 오늘 시간대별 예보")

                hours = [8, 12, 18]
                labels = ["오전", "낮", "저녁"]

                rows = []

                for hour, label in zip(hours, labels):
                    values = get_nearest_record(
                        forecast_records,
                        today_text,
                        hour
                    )

                    rows.append({
                        "시간대": label,
                        "기온(℃)": values.get("TMP", "-"),
                        "날씨": get_weather_text(
                            values.get("SKY", "1"),
                            values.get("PTY", "0")
                        ),
                        "강수확률(%)": values.get("POP", "-"),
                        "습도(%)": values.get("REH", "-"),
                        "풍속(m/s)": values.get("WSD", "-")
                    })

                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True
                )

            # =================================================
            # 탭 2: 3일 예보
            # =================================================

            with tab2:

                st.markdown(
                    '<div class="section-title">'
                    '3일간 날씨 예보'
                    '</div>',
                    unsafe_allow_html=True
                )

                forecast_days = []

                for day_offset in range(3):
                    date_value = (
                        NOW.date() + timedelta(days=day_offset)
                    )

                    date_text = date_value.strftime("%Y%m%d")

                    morning = get_nearest_record(
                        forecast_records,
                        date_text,
                        8
                    )

                    noon = get_nearest_record(
                        forecast_records,
                        date_text,
                        12
                    )

                    evening = get_nearest_record(
                        forecast_records,
                        date_text,
                        18
                    )

                    # 일별 최저·최고 기온
                    day_values = [
                        values
                        for (date, time), values
                        in forecast_records.items()
                        if date == date_text
                    ]

                    min_values = [
                        safe_float(v["TMN"])
                        for v in day_values
                        if v.get("TMN") not in (None, "-")
                    ]

                    max_values = [
                        safe_float(v["TMX"])
                        for v in day_values
                        if v.get("TMX") not in (None, "-")
                    ]

                    temps = [
                        safe_float(v["TMP"])
                        for v in day_values
                        if v.get("TMP") not in (None, "-")
                    ]

                    min_temp = (
                        min(min_values)
                        if min_values else (
                            min(temps) if temps else "-"
                        )
                    )

                    max_temp = (
                        max(max_values)
                        if max_values else (
                            max(temps) if temps else "-"
                        )
                    )

                    forecast_days.append({
                        "날짜": date_value.strftime("%m월 %d일"),
                        "최저기온": min_temp,
                        "최고기온": max_temp,
                        "오전 날씨": get_weather_text(
                            morning.get("SKY", "1"),
                            morning.get("PTY", "0")
                        ),
                        "오전 기온": morning.get("TMP", "-"),
                        "낮 날씨": get_weather_text(
                            noon.get("SKY", "1"),
                            noon.get("PTY", "0")
                        ),
                        "낮 기온": noon.get("TMP", "-"),
                        "저녁 날씨": get_weather_text(
                            evening.get("SKY", "1"),
                            evening.get("PTY", "0")
                        ),
                        "저녁 기온": evening.get("TMP", "-")
                    })

                st.dataframe(
                    pd.DataFrame(forecast_days),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "기상청 단기예보에서 제공하는 시간별 자료 중 "
                    "오전 8시, 낮 12시, 저녁 18시에 가까운 값을 표시합니다. "
                    "최저·최고 기온은 예보에 해당 값이 없으면 "
                    "제공된 시간별 기온의 최저·최고값으로 표시합니다."
                )

                st.markdown("#### 📈 시간별 기온 변화")

                chart_rows = []

                for (date_text, time_text), values in forecast_records.items():
                    if date_text < today_text:
                        continue

                    if date_text > (
                        NOW.date() + timedelta(days=2)
                    ).strftime("%Y%m%d"):
                        continue

                    temp = values.get("TMP")

                    if temp not in (None, "-"):
                        chart_rows.append({
                            "날짜": (
                                f"{date_text[4:6]}/{date_text[6:8]} "
                                f"{time_text[:2]}시"
                            ),
                            "기온": safe_float(temp)
                        })

                if chart_rows:
                    chart_df = pd.DataFrame(chart_rows)
                    st.line_chart(
                        chart_df.set_index("날짜")["기온"]
                    )
                else:
                    st.warning(
                        "기온 그래프를 표시할 예보 자료가 없습니다."
                    )

            # =================================================
            # 탭 3: 대기질
            # =================================================

            with tab3:

                st.markdown(
                    '<div class="section-title">'
                    '대기질 정보'
                    '</div>',
                    unsafe_allow_html=True
                )

                if not AIR_KEY:
                    st.warning(
                        "미세먼지 정보를 사용하려면 "
                        "Streamlit Secrets에 airkorea_api 인증키를 추가해주세요."
                    )

                    st.code(
                        'airkorea_api = "에어코리아_인증키"'
                    )

                elif air_data is None:
                    st.warning(
                        "현재 대기질 정보를 불러오지 못했습니다. "
                        "에어코리아 API 인증키와 이용 상태를 확인해주세요."
                    )

                else:
                    pm10 = air_data["pm10"]
                    pm25 = air_data["pm25"]

                    a1, a2 = st.columns(2)

                    with a1:
                        st.metric(
                            "미세먼지 PM10",
                            f"{pm10} ㎍/㎥"
                            if pm10 is not None else "정보 없음"
                        )

                        st.markdown(
                            f"**상태: {dust_level(pm10)}**"
                        )

                    with a2:
                        st.metric(
                            "초미세먼지 PM2.5",
                            f"{pm25} ㎍/㎥"
                            if pm25 is not None else "정보 없음"
                        )

                        st.markdown(
                            f"**상태: {dust_level(pm25, True)}**"
                        )

                    st.divider()

                    st.markdown("#### 미세먼지 등급 기준")

                    dust_table = pd.DataFrame([
                        {
                            "구분": "PM10",
                            "좋음": "0~30",
                            "보통": "31~80",
                            "나쁨": "81~150",
                            "매우 나쁨": "151 이상"
                        },
                        {
                            "구분": "PM2.5",
                            "좋음": "0~15",
                            "보통": "16~35",
                            "나쁨": "36~75",
                            "매우 나쁨": "76 이상"
                        }
                    ])

                    st.dataframe(
                        dust_table,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(
                        "대기질은 선택한 시·도 측정소 자료의 평균값입니다. "
                        "선택한 시·군·구의 개별 측정값과 다를 수 있습니다."
                    )

        except Exception as e:
            st.error("날씨 정보를 불러오지 못했습니다.")

            st.markdown("#### 오류 내용")
            st.code(str(e))

            st.info(
                "기상청 API 인증키, API 활용 신청 상태, "
                "인터넷 연결 또는 선택 지역의 좌표를 확인해주세요."
            )

else:
    st.info(
        "시·도와 시·군·구를 선택한 다음 "
        "‘날씨 정보 불러오기’를 눌러주세요."
    )


# =========================================================
# 하단 정보
# =========================================================

st.divider()

st.caption(
    "K-WEATHER | 데이터 출처: 기상청 단기예보·초단기실황, 에어코리아"
)

st.caption(
    "※ 기상청 및 대기질 API 제공 상황에 따라 정보 갱신이 지연될 수 있습니다."
)
