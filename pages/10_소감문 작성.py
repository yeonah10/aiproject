
import streamlit as st
import streamlit.components.v1 as components
from google import genai
import time
import json
import html

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="AI 소감문 작성 도우미",
    page_icon="📝",
    layout="wide"
)

MODEL_NAME = "gemini-2.5-flash"

# ==========================================
# 2. 디자인
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F7F8FC;
}

.main-title {
    text-align: center;
    color: #34446B;
    font-size: 36px;
    font-weight: 800;
    margin-top: 15px;
}

.sub-title {
    text-align: center;
    color: #78839A;
    font-size: 16px;
    margin-bottom: 30px;
}

.section-title {
    color: #34446B;
    font-size: 21px;
    font-weight: 700;
    margin-top: 15px;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 45px;
}

div[data-testid="stExpander"] {
    background-color: white;
    border-radius: 12px;
    border: 1px solid #E2E7F0;
}

div[data-testid="stTextArea"] textarea {
    border-radius: 10px;
    background-color: white;
}

</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-title">📝 AI 소감문 작성 도우미</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '교육 내용을 바탕으로 나만의 소감문을 작성해 보세요.'
    '</div>',
    unsafe_allow_html=True
)

# ==========================================
# 3. 단어 데이터 30개
# ==========================================

word_categories = {
    "1. 깨달음과 배움 (인식 변화)": {
        "성찰": "자신의 행동이나 마음을 깊이 되돌아봄",
        "통찰": "예리한 관찰력으로 사물의 본질을 꿰뚫어 봄",
        "깨우침": "몰랐던 이치나 진리를 알게 됨",
        "시야": "사물을 보고 생각하는 범위나 한계",
        "관점": "사물이나 현상을 관찰할 때 생각하는 태도나 방향",
        "의미": "어떤 일이나 행위가 지니는 가치나 중요성",
        "가치": "사물이 지니고 있는 쓸모나 중요도",
        "성장": "몸이나 마음이 자라서 성숙해짐"
    },

    "2. 감동과 긍정적 감정": {
        "감명": "마음에 깊이 새겨져 잊히지 않는 감동",
        "울림": "마음속에 깊이 전해지는 감동이나 여운",
        "여운": "일이 끝난 뒤에도 마음에 남아 있는 느낌",
        "경외감": "공경하면서 두려워하는 마음",
        "뿌듯함": "보람이나 만족감으로 마음이 가득 찬 느낌",
        "설렘": "무언가에 대한 기대로 마음이 두근거림",
        "고마움": "남의 은혜나 호의에 대하여 감사하는 마음",
        "위안": "괴로움을 달래고 마음을 편하게 해줌"
    },

    "3. 성찰과 반성 (아쉬움)": {
        "반성": "자신의 언행에 잘못이나 부족함이 없는지 돌이켜 봄",
        "자각": "자기의 처지나 능력, 가치 등을 스스로 깨달음",
        "회고": "지나간 일을 돌이켜 생각함",
        "아쉬움": "부족하거나 미흡하여 섭섭한 마음",
        "미흡함": "충분하지 못하거나 만족스럽지 못함",
        "성숙": "경험이나 습관을 쌓아 익숙해지고 깊어짐",
        "돌아봄": "지나온 과정이나 태도를 다시 살펴봄"
    },

    "4. 다짐과 미래 지향 (실천 의지)": {
        "다짐": "어떤 일을 꼭 하겠다고 마음을 굳게 먹음",
        "원동력": "어떤 일을 추진해 나가는 근원적인 힘",
        "밑거름": "어떤 일을 이루는 데 바탕이 되는 희생이나 노력",
        "이정표": "앞으로 나아갈 방향이나 목표를 제시하는 기준",
        "실천": "생각한 바를 실제로 행함",
        "도약": "더 높은 단계로 발전함",
        "발판": "어떤 일을 해 나가는 데 바탕이나 계기가 되는 것"
    }
}

# ==========================================
# 4. API 키
# ==========================================

def get_api_key():
    try:
        key = st.secrets.get("gemini_api", "")

        if not key and "api_keys" in st.secrets:
            key = st.secrets["api_keys"].get("gemini_api", "")

        return key

    except Exception:
        return ""


# ==========================================
# 5. Gemini API 연결 및 재시도
# ==========================================

def generate_review(prompt):

    api_key = get_api_key()

    if not api_key:
        st.error(
            "Gemini API 키를 찾을 수 없습니다. "
            "Streamlit Secrets를 확인해 주세요."
        )
        return None

    client = None

    try:
        client = genai.Client(api_key=api_key)

        for attempt in range(3):

            try:
                with st.spinner(
                    f"🤖 Gemini가 소감문을 작성하고 있습니다. "
                    f"({attempt + 1}/3)"
                ):

                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=prompt
                    )

                if response.text:
                    return response.text.strip()

                st.error("AI가 빈 응답을 반환했습니다.")
                return None

            except Exception as e:

                error_message = str(e)
                is_temporary = any(
                    word in error_message.upper()
                    for word in [
                        "503",
                        "UNAVAILABLE",
                        "429",
                        "RESOURCE_EXHAUSTED",
                        "500",
                        "INTERNAL"
                    ]
                )

                if is_temporary:

                    if attempt < 2:
                        wait_time = 3 * (attempt + 1)

                        st.warning(
                            f"서버 응답이 지연되고 있습니다. "
                            f"{wait_time}초 후 다시 시도합니다."
                        )

                        time.sleep(wait_time)

                    else:
                        st.error(
                            "Gemini 서버가 계속 혼잡합니다. "
                            "잠시 후 다시 시도해 주세요."
                        )

                        st.caption(error_message)
                        return None

                else:
                    st.error("소감문 생성 중 오류가 발생했습니다.")
                    st.code(error_message)
                    return None

    except Exception as e:
        st.error("Gemini 연결에 실패했습니다.")
        st.code(str(e))
        return None

    finally:
        if client is not None:
            client.close()

    return None


# ==========================================
# 6. 글자 수 계산
# ==========================================

def count_characters(text):
    return len(text)


def count_without_spaces(text):
    return len("".join(text.split()))


# ==========================================
# 7. 세션 상태 초기화
# ==========================================

if "result_text" not in st.session_state:
    st.session_state.result_text = ""

if "last_prompt" not in st.session_state:
    st.session_state.last_prompt = ""

if "generated" not in st.session_state:
    st.session_state.generated = False

if "result_editor" not in st.session_state:
    st.session_state.result_editor = ""


# ==========================================
# 8. 교육명
# ==========================================

st.markdown(
    '<div class="section-title">📚 1. 교육 정보 입력</div>',
    unsafe_allow_html=True
)

education_name = st.text_input(
    "교육명",
    placeholder="예: 다문화 이해 교육, 학교폭력 예방 교육"
)


# ==========================================
# 9. 글자 수 설정
# ==========================================

st.markdown(
    '<div class="section-title">📏 2. 글자 수 설정</div>',
    unsafe_allow_html=True
)

length_mode = st.radio(
    "글자 수 설정 방법",
    ["기본 글자 수 선택", "직접 입력"],
    horizontal=True
)

if length_mode == "기본 글자 수 선택":

    target_length = st.selectbox(
        "원하는 글자 수",
        [200, 300, 500, 700, 1000],
        index=2,
        format_func=lambda x: f"{x}자"
    )

else:

    target_length = st.number_input(
        "원하는 글자 수",
        min_value=50,
        max_value=5000,
        value=500,
        step=50
    )

# ==========================================
# 10. 단어 선택
# ==========================================

st.markdown(
    '<div class="section-title">💡 3. 소감문에 넣을 단어 선택</div>',
    unsafe_allow_html=True
)

st.info(
    "총 30개 단어 중 최소 5개, 최대 20개를 선택해 주세요."
)

selected_words = []

for category, words in word_categories.items():

    with st.expander(category, expanded=True):

        for word, meaning in words.items():

            checked = st.checkbox(
                f"**{word}** — {meaning}",
                key=f"word_{word}"
            )

            if checked:
                selected_words.append(word)

word_count = len(selected_words)

col1, col2 = st.columns(2)

with col1:
    st.metric("선택한 단어", f"{word_count}개")

with col2:
    st.metric("선택 가능 범위", "5~20개")

if word_count < 5:
    st.warning(f"{5 - word_count}개 더 선택해 주세요.")

elif word_count > 20:
    st.error("최대 20개까지 선택할 수 있습니다.")

else:
    st.success("단어 선택이 완료되었습니다!")


# ==========================================
# 11. 개인 소감
# ==========================================

st.markdown(
    '<div class="section-title">✏️ 4. 나의 간단한 소감</div>',
    unsafe_allow_html=True
)

personal_opinion = st.text_area(
    "교육을 듣고 느낀 점이나 기억에 남는 내용을 입력하세요.",
    placeholder=(
        "예: 평소에 깊이 생각하지 않았던 내용에 대해 "
        "다시 생각해 볼 수 있었다. 앞으로 배운 내용을 "
        "실생활에서도 실천하고 싶다."
    ),
    height=150
)

st.caption(
    "개인 소감을 입력하지 않아도 소감문을 생성할 수 있습니다."
)


# ==========================================
# 12. 문체 선택
# ==========================================

st.markdown(
    '<div class="section-title">🖋️ 5. 소감문 문체 선택</div>',
    unsafe_allow_html=True
)

tone_options = {
    "고등학생다운 자연스러운 문체":
        "고등학생이 직접 작성한 것처럼 쉽고 자연스럽게 작성한다.",

    "격식 있고 진지한 문체":
        "학교 제출에 적합하도록 정돈되고 진지하게 작성한다.",

    "전문적이고 풍부한 문체":
        "다양한 어휘와 깊이 있는 성찰을 활용해 논리적으로 작성한다.",

    "자연스러움 + 격식":
        "고등학생다운 자연스러움을 유지하면서 학교 제출에 적합하게 작성한다."
}

selected_tone = st.selectbox(
    "원하는 문체를 선택하세요.",
    list(tone_options.keys())
)


# ==========================================
# 13. 프롬프트 생성
# ==========================================

def make_prompt():

    words_text = ", ".join(selected_words)

    opinion = personal_opinion.strip()

    if not opinion:
        opinion = "사용자가 별도의 개인 소감을 입력하지 않았습니다."

    prompt = f"""
너는 학생들의 교육 소감문 작성을 도와주는 전문가이다.

아래 조건에 맞춰 교육 소감문을 작성해라.

[교육명]
{education_name}

[목표 글자 수]
공백 포함 약 {target_length}자

목표 글자 수에 최대한 가깝게 작성한다.

[반드시 포함해야 하는 단어]
{words_text}

선택된 모든 단어를 소감문 안에 자연스럽게 포함한다.
단어를 단순하게 나열하지 말고 문맥에 맞게 활용한다.

[사용자가 직접 입력한 소감]
{opinion}

사용자가 작성한 내용이 있다면 핵심 내용을 유지한다.
입력하지 않은 경험이나 사실을 임의로 만들어내지 않는다.

[문체]
{selected_tone}

문체 설명:
{tone_options[selected_tone]}

[작성 기준]
1. 교육을 통해 배운 점을 구체적으로 작성한다.
2. 교육을 듣기 전과 후의 생각 변화를 표현한다.
3. 교육에서 느낀 점과 깨달은 점을 작성한다.
4. 앞으로의 다짐이나 실천 의지를 포함한다.
5. 학생이 직접 작성한 것처럼 자연스럽게 작성한다.
6. 어려운 표현을 지나치게 많이 사용하지 않는다.
7. 비슷한 문장을 반복하지 않는다.
8. 교육 내용을 임의로 만들어내지 않는다.
9. 선택한 단어를 모두 포함한다.
10. 소감문 본문만 출력한다. 별도의 설명은 작성하지 않는다.

위 조건에 맞춰 소감문을 작성해라.
"""

    return prompt


# ==========================================
# 14. 생성 버튼
# ==========================================

st.markdown(
    '<div class="section-title">🤖 6. 소감문 생성</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    generate_clicked = st.button(
        "✨ 소감문 생성하기",
        type="primary",
        use_container_width=True
    )

with col2:
    regenerate_clicked = st.button(
        "🔄 다시 생성하기",
        use_container_width=True,
        disabled=not bool(st.session_state.last_prompt)
    )


# 새 소감문 생성

if generate_clicked:

    if not education_name.strip():
        st.error("교육명을 입력해 주세요.")

    elif word_count < 5:
        st.error("단어를 최소 5개 선택해 주세요.")

    elif word_count > 20:
        st.error("단어는 최대 20개까지 선택할 수 있습니다.")

    else:

        prompt = make_prompt()

        result = generate_review(prompt)

        if result:

            st.session_state.last_prompt = prompt
            st.session_state.result_text = result
            st.session_state.result_editor = result
            st.session_state.generated = True

            st.success("소감문이 완성되었습니다!")


# 같은 조건으로 재생성

if regenerate_clicked:

    if st.session_state.last_prompt:

        result = generate_review(
            st.session_state.last_prompt
        )

        if result:

            st.session_state.result_text = result
            st.session_state.result_editor = result
            st.session_state.generated = True

            st.success("새로운 소감문이 생성되었습니다!")


# ==========================================
# 15. 소감문 수정 및 결과
# ==========================================

if st.session_state.generated:

    st.markdown("---")

    st.markdown(
        '<div class="section-title">📄 7. 완성된 소감문</div>',
        unsafe_allow_html=True
    )

    st.info(
        "아래 입력창에서 내용을 자유롭게 수정할 수 있습니다."
    )

    edited_text = st.text_area(
        "소감문 수정",
        key="result_editor",
        height=300
    )

    st.session_state.result_text = edited_text

    # 글자 수

    total_count = count_characters(edited_text)
    no_space_count = count_without_spaces(edited_text)

    st.markdown("### 📊 글자 수 확인")

    count_col1, count_col2, count_col3 = st.columns(3)

    with count_col1:
        st.metric(
            "공백 포함",
            f"{total_count}자"
        )

    with count_col2:
        st.metric(
            "공백 제외",
            f"{no_space_count}자"
        )

    with count_col3:
        st.metric(
            "목표 글자 수",
            f"{target_length}자"
        )

    progress = min(
        total_count / max(int(target_length), 1),
        1.0
    )

    st.progress(progress)

    if total_count == target_length:
        st.success("목표 글자 수에 도달했습니다.")

    # ======================================
    # 16. 복사하기
    # ======================================

    st.markdown("### 📋 소감문 복사")

    if edited_text.strip():

        safe_text = json.dumps(
            edited_text,
            ensure_ascii=False
        )

        copy_html = """
        <html>
        <body style="margin:0; padding:0;">

        <button id="copyBtn"
        style="
        width:100%;
        height:45px;
        background:#34446B;
        color:white;
        border:none;
        border-radius:10px;
        font-size:16px;
        font-weight:bold;
        cursor:pointer;">
        📋 소감문 복사하기
        </button>

        <script>
        const text = __TEXT__;

        document.getElementById("copyBtn").onclick = async function() {

            try {

                await navigator.clipboard.writeText(text);

                alert("소감문이 복사되었습니다!");

            } catch (error) {

                const area = document.createElement("textarea");

                area.value = text;

                document.body.appendChild(area);

                area.select();

                const success = document.execCommand("copy");

                document.body.removeChild(area);

                if (success) {
                    alert("소감문이 복사되었습니다!");
                } else {
                    alert("복사에 실패했습니다.");
                }
            }
        };
        </script>

        </body>
        </html>
        """

        copy_html = copy_html.replace(
            "__TEXT__",
            safe_text
        )

        components.html(
            copy_html,
            height=55
        )

    # ======================================
    # 17. TXT 다운로드
    # ======================================

    st.download_button(
        label="📥 소감문 TXT 다운로드",
        data=edited_text,
        file_name="교육_소감문.txt",
        mime="text/plain",
        use_container_width=True
    )


# ==========================================
# 18. 하단 안내
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="
    text-align:center;
    color:#8993A5;
    padding:15px;">

    📝 AI 소감문 작성 도우미<br>
    교육을 통해 배운 점을 돌아보고 나만의 생각을 기록해 보세요.

    </div>
    """,
    unsafe_allow_html=True
)
