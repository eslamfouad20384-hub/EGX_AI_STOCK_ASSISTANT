
import os
import io
import json
import socket
import ipaddress
import hashlib
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

import streamlit as st
import requests
import trafilatura
import speech_recognition as sr

from bs4 import BeautifulSoup


# =====================================================
# 1. CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="EGX AI PRO Assistant",
    page_icon="🤖",
    layout="wide"
)

MODEL_NAME = "openrouter/free"

MAX_HISTORY = 14
MAX_RESULTS = 8
MAX_PAGES = 4
MAX_PAGE_CHARS = 5000

HEADERS = {
    "User-Agent": "Mozilla/5.0 Chrome/120.0 Safari/537.36"
}


# =====================================================
# 2. DESIGN
# =====================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#07111f,#10243a,#101827);
    color: #f1f5f9;
}
.block-container {
    max-width: 1150px;
    padding-top: 1.2rem;
}
.hero {
    background: linear-gradient(120deg,#102a43,#163b5c);
    border: 1px solid #31516e;
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 18px;
}
.hero h1 {color:white;margin:0}
.hero p {color:#c5d6e8}
div[data-testid="stChatMessage"] {
    background:#10243a;
    border:1px solid #29435f;
    border-radius:15px;
}
</style>

<div class="hero">
<h1>🤖 EGX AI PRO ASSISTANT</h1>
<p>محادثة ذكية • بحث الإنترنت • صوت عربي</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 3. SESSION STATE
# =====================================================

defaults = {
    "messages": [],
    "pending_question": "",
    "processed_audio_hash": "",
    "search_enabled": True,
    "deep_search": True,
    "show_sources": True,
    "voice_enabled": True
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# 4. API KEY
# =====================================================

def get_api_key():

    try:
        key = st.secrets.get("OPENROUTER_API_KEY", "")

        if key:
            return str(key).strip()

    except Exception:
        pass

    return os.getenv(
        "OPENROUTER_API_KEY", ""
    ).strip()


# =====================================================
# 5. AUDIO TO TEXT
# =====================================================

def transcribe_audio(audio_file):

    try:

        recognizer = sr.Recognizer()

        audio_bytes = audio_file.getvalue()

        with sr.AudioFile(
            io.BytesIO(audio_bytes)
        ) as source:

            audio_data = recognizer.record(source)

        text = recognizer.recognize_google(
            audio_data,
            language="ar-EG"
        )

        return text.strip(), None

    except sr.UnknownValueError:

        return None, (
            "مش قادر أفهم الكلام بوضوح. "
            "جرّب تتكلم تاني."
        )

    except sr.RequestError as exc:

        return None, (
            "خدمة تحويل الصوت لنص غير متاحة حاليًا: "
            + str(exc)[:150]
        )

    except Exception as exc:

        return None, (
            "خطأ أثناء معالجة التسجيل: "
            + str(exc)[:180]
        )


# =====================================================
# 6. SAFE URL CHECK
# =====================================================

def is_public_url(url):

    try:

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname:
            return False

        host = parsed.hostname.lower().rstrip(".")

        if host == "localhost" or host.endswith(
            (".localhost", ".local", ".internal")
        ):
            return False

        addresses = socket.getaddrinfo(
            host,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        for item in addresses:

            ip = ipaddress.ip_address(
                item[4][0].split("%")[0]
            )

            if not ip.is_global:
                return False

        return True

    except Exception:
        return False


# =====================================================
# 7. DUCKDUCKGO SEARCH
# =====================================================

def search_duckduckgo(query):

    results = []

    try:

        response = requests.get(
            "https://html.duckduckgo.com/html/",
            params={"q": query},
            headers=HEADERS,
            timeout=(5, 10)
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        for item in soup.select(".result"):

            anchor = item.select_one("a.result__a")

            if not anchor:
                continue

            title = anchor.get_text(
                " ",
                strip=True
            )

            url = anchor.get(
                "href", ""
            ).strip()

            snippet_node = item.select_one(
                ".result__snippet"
            )

            snippet = (
                snippet_node.get_text(
                    " ",
                    strip=True
                )
                if snippet_node else ""
            )

            if (
                title
                and url.startswith(("http://", "https://"))
                and is_public_url(url)
            ):

                results.append({
                    "title": title,
                    "url": url,
                    "snippet": snippet
                })

            if len(results) >= 7:
                break

    except Exception:
        pass

    return results


# =====================================================
# 8. BING NEWS SEARCH
# =====================================================

def search_bing(query):

    results = []

    try:

        response = requests.get(
            "https://www.bing.com/news/search",
            params={
                "q": query,
                "format": "rss"
            },
            headers=HEADERS,
            timeout=(5, 10)
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "xml"
        )

        for item in soup.find_all("item"):

            title = (
                item.title.get_text(
                    " ",
                    strip=True
                )
                if item.title else ""
            )

            url = (
                item.link.get_text(
                    strip=True
                )
                if item.link else ""
            )

            description = (
                item.description.get_text()
                if item.description else ""
            )

            snippet = BeautifulSoup(
                description,
                "html.parser"
            ).get_text(" ", strip=True)

            if (
                title
                and url.startswith(("http://", "https://"))
                and is_public_url(url)
            ):

                results.append({
                    "title": title,
                    "url": url,
                    "snippet": snippet
                })

            if len(results) >= 5:
                break

    except Exception:
        pass

    return results


# =====================================================
# 9. SEARCH MANAGER
# =====================================================

def search_internet(query):

    combined = []

    with ThreadPoolExecutor(
        max_workers=2
    ) as executor:

        futures = [
            executor.submit(
                search_duckduckgo,
                query
            ),
            executor.submit(
                search_bing,
                query
            )
        ]

        for future in as_completed(futures):

            try:
                combined.extend(
                    future.result()
                )
            except Exception:
                pass

    unique = []
    seen = set()

    for item in combined:

        if item["url"] in seen:
            continue

        seen.add(item["url"])
        unique.append(item)

        if len(unique) >= MAX_RESULTS:
            break

    return unique


# =====================================================
# 10. READ WEB PAGE
# =====================================================

def read_page(source):

    url = source["url"]

    if not is_public_url(url):
        return None

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=(5, 12),
            allow_redirects=True
        )

        response.raise_for_status()

        if not is_public_url(response.url):
            return None

        content_type = response.headers.get(
            "content-type", ""
        ).lower()

        if "text/html" not in content_type:
            return None

        content = trafilatura.extract(
            response.text,
            include_comments=False,
            include_tables=True,
            favor_recall=True
        )

        if not content:

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            for tag in soup([
                "script",
                "style",
                "header",
                "footer",
                "nav",
                "noscript"
            ]):
                tag.decompose()

            content = soup.get_text(
                " ",
                strip=True
            )

        content = (content or "").strip()

        if len(content) < 150:
            return None

        return {
            "title": source["title"],
            "url": url,
            "content": content[:MAX_PAGE_CHARS]
        }

    except Exception:
        return None


# =====================================================
# 11. RESEARCH ENGINE
# =====================================================

def research(query, deep=True):

    sources = search_internet(query)

    selected = sources[
        :MAX_PAGES if deep else 2
    ]

    pages = []

    if selected:

        with ThreadPoolExecutor(
            max_workers=min(4, len(selected))
        ) as executor:

            futures = [
                executor.submit(
                    read_page,
                    source
                )
                for source in selected
            ]

            for future in as_completed(futures):

                try:

                    page = future.result()

                    if page:
                        pages.append(page)

                except Exception:
                    pass

    return sources, pages


# =====================================================
# 12. AI SYSTEM PROMPT
# =====================================================

SYSTEM_PROMPT = """
أنت مساعد ذكاء اصطناعي محترف وشامل.

تحدث باللغة العربية المصرية الواضحة.

قواعد الإجابة:

1. افهم السؤال وسياق المحادثة السابقة.
2. أجب بشكل مباشر ومنظم.
3. استخدم البحث للمعلومات الحديثة.
4. لا تخترع أرقامًا أو أخبارًا أو مصادر.
5. ضع إحالات [1] و[2] بجوار المعلومات من المصادر.
6. وضح تعارض المصادر أو نقص المعلومات.
7. ميّز بين الحقيقة والتحليل والتوقع.
8. لا تدّعِ أنك بحثت إذا لم تتوفر نتائج.

في البورصة المصرية:
- وضح تاريخ البيانات ومصدرها.
- لا تخلط بين آخر إغلاق والسعر اللحظي.
- لا تضمن الأرباح.
- لا تخترع بيانات مالية أو فنية.
"""


# =====================================================
# 13. OPENROUTER ENGINE
# =====================================================

def ask_ai(question, pages, history):

    api_key = get_api_key()

    if not api_key:
        return None, (
            "مفتاح OpenRouter غير موجود في Secrets."
        )

    context = ""

    for index, page in enumerate(pages, 1):

        context += (
            f"\nالمصدر [{index}]\n"
            f"العنوان: {page['title']}\n"
            f"الرابط: {page['url']}\n"
            f"المحتوى:\n{page['content']}\n"
        )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    for item in history[-MAX_HISTORY:]:

        role = item.get("role")

        if role in ("user", "assistant"):

            messages.append({
                "role": role,
                "content": str(
                    item.get("content", "")
                )[:3000]
            })

    messages.append({
        "role": "user",
        "content": (
            f"سؤال المستخدم:\n{question}\n\n"
            f"نتائج البحث:\n"
            f"{context if context else 'لا توجد صفحات مستخرجة.'}"
        )
    })

    try:

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",

            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/",
                "X-Title": "EGX AI PRO Assistant"
            },

            json={
                "model": MODEL_NAME,
                "messages": messages,
                "temperature": 0.25,
                "max_tokens": 1800
            },

            timeout=(10, 55)
        )

        if response.status_code == 401:
            return None, "مفتاح OpenRouter غير صحيح."

        if response.status_code == 402:
            return None, (
                "مزود النموذج رفض الطلب بسبب الرصيد "
                "أو سياسة الاستخدام."
            )

        if response.status_code == 429:
            return None, (
                "وصلت للحد المؤقت للطلبات. جرّب بعد شوية."
            )

        response.raise_for_status()

        data = response.json()

        answer = data[
            "choices"
        ][0]["message"]["content"]

        if not answer:
            return None, "النموذج رجّع إجابة فارغة."

        return answer.strip(), None

    except requests.Timeout:
        return None, "الاتصال بالنموذج استغرق وقتًا طويلًا."

    except Exception as exc:
        return None, (
            "خطأ في الاتصال: " + str(exc)[:200]
        )


# =====================================================
# 14. FALLBACK ANSWER
# =====================================================

def fallback_answer(sources):

    if not sources:
        return (
            "ملقتش نتائج بحث متاحة حاليًا. "
            "جرّب تاني."
        )

    answer = (
        "تعذر الحصول على إجابة من النموذج. "
        "دي نتائج البحث المتاحة:\n\n"
    )

    for index, item in enumerate(sources[:7], 1):

        answer += (
            f"**[{index}] {item['title']}**\n\n"
            f"{item['snippet']}\n\n"
            f"{item['url']}\n\n"
        )

    return answer


# =====================================================
# 15. SPEECH OUTPUT BUTTON - FIXED
# =====================================================

def render_speech_button(answer, button_id):

    safe_answer = json.dumps(
        answer,
        ensure_ascii=False
    )

    speech_html = f"""
    <div style="
        background:#10243a;
        border:1px solid #31516e;
        border-radius:12px;
        padding:12px;
        font-family:Arial;
        text-align:center;
    ">

        <button id="speak" style="
            background:#087f5b;
            color:white;
            border:0;
            padding:13px;
            border-radius:10px;
            font-size:16px;
            width:100%;
            cursor:pointer;
        ">
            🔊 اسمع الإجابة
        </button>

        <button id="stop" style="
            background:#9b2226;
            color:white;
            border:0;
            padding:9px 18px;
            border-radius:9px;
            margin-top:8px;
            cursor:pointer;
        ">
            ⏹ إيقاف الصوت
        </button>

        <p id="status" style="
            color:#c5d6e8;
            font-size:13px;
            margin:10px 0 0;
        ">
            جاهز لتشغيل الإجابة
        </p>

    </div>

    <script>
    (() => {{

        const answer = {safe_answer};

        const speakButton =
            document.getElementById("speak");

        const stopButton =
            document.getElementById("stop");

        const status =
            document.getElementById("status");

        let currentUtterance = null;

        function speakAnswer() {{

            try {{

                if (
                    !window.speechSynthesis ||
                    !window.SpeechSynthesisUtterance
                ) {{
                    status.innerText =
                        "المتصفح لا يدعم تشغيل الصوت";
                    return;
                }}

                const synth = window.speechSynthesis;

                synth.cancel();

                currentUtterance =
                    new window.SpeechSynthesisUtterance(
                        answer
                    );

                currentUtterance.lang = "ar-EG";
                currentUtterance.rate = 0.9;
                currentUtterance.pitch = 1;

                currentUtterance.onstart = () => {{
                    status.innerText =
                        "🔊 جاري قراءة الإجابة...";
                }};

                currentUtterance.onend = () => {{
                    status.innerText =
                        "انتهت قراءة الإجابة";
                }};

                currentUtterance.onerror = (event) => {{
                    status.innerText =
                        "فشل تشغيل الصوت: " + event.error;
                }};

                synth.speak(currentUtterance);

                status.innerText =
                    "جاري تجهيز الصوت...";

            }} catch(error) {{

                status.innerText =
                    "خطأ في تشغيل الصوت: " + error.message;

            }}
        }}

        speakButton.addEventListener(
            "click",
            speakAnswer
        );

        stopButton.addEventListener("click", () => {{

            try {{
                window.speechSynthesis.cancel();
                status.innerText = "تم إيقاف الصوت";
            }} catch(error) {{
                status.innerText = "تعذر إيقاف الصوت";
            }}

        }});

    }})();
    </script>
    """

    st.components.v1.html(
        speech_html,
        height=155,
        scrolling=False
    )


# =====================================================
# 16. SIDEBAR
# =====================================================

with st.sidebar:

    st.title("⚙️ إعدادات المساعد")

    st.session_state.search_enabled = st.toggle(
        "البحث التلقائي",
        value=True
    )

    st.session_state.deep_search = st.toggle(
        "قراءة صفحات متعددة",
        value=True
    )

    st.session_state.show_sources = st.toggle(
        "عرض المصادر",
        value=True
    )

    st.session_state.voice_enabled = st.toggle(
        "إظهار زر الصوت",
        value=True
    )

    st.divider()

    if get_api_key():
        st.success("مفتاح OpenRouter موجود")
    else:
        st.error("مفتاح OpenRouter غير موجود")

    st.caption("النموذج: openrouter/free")

    st.divider()

    if st.button(
        "🗑️ محادثة جديدة",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.pending_question = ""
        st.session_state.processed_audio_hash = ""

        st.rerun()


# =====================================================
# 17. VOICE INPUT
# =====================================================

st.subheader("🎙️ اسألني بصوتك")

st.caption(
    "ابدأ التسجيل، اتكلم، وبعد ما تخلص أوقف التسجيل. "
    "السؤال هيتبعت تلقائيًا."
)

audio_value = st.audio_input(
    "اضغط للتسجيل الصوتي",
    sample_rate=16000,
    key="voice_recorder"
)

if audio_value is not None:

    audio_bytes = audio_value.getvalue()

    audio_hash = hashlib.sha256(
        audio_bytes
    ).hexdigest()

    if audio_hash != st.session_state.processed_audio_hash:

        with st.spinner(
            "🎧 جاري تحويل صوتك إلى نص عربي..."
        ):

            recognized_text, voice_error = transcribe_audio(
                audio_value
            )

        st.session_state.processed_audio_hash = audio_hash

        if recognized_text:

            st.success("تم التعرف على كلامك:")
            st.write(recognized_text)

            st.session_state.pending_question = recognized_text

            st.rerun()

        else:
            st.error(voice_error)


st.divider()


# =====================================================
# 18. DISPLAY HISTORY
# =====================================================

st.subheader("💬 المحادثة")

for index, message in enumerate(
    st.session_state.messages
):

    role = message.get("role", "assistant")

    with st.chat_message(role):

        st.markdown(
            message.get("content", "")
        )

        if role == "assistant":

            if st.session_state.voice_enabled:

                render_speech_button(
                    message.get("content", ""),
                    f"history_{index}"
                )

            sources = message.get("sources", [])

            if sources:

                with st.expander("🔗 مصادر الإجابة"):

                    for source_index, source in enumerate(
                        sources, 1
                    ):

                        st.markdown(
                            f"**[{source_index}] {source['title']}**\n\n"
                            f"{source['url']}"
                        )


# =====================================================
# 19. RECEIVE USER QUESTION
# =====================================================

typed_question = st.chat_input(
    "اكتب سؤالك هنا..."
)

pending_question = st.session_state.pending_question

question = typed_question or pending_question

if question:

    question = str(question).strip()

    st.session_state.pending_question = ""

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            status = st.status(
                "جاري تنفيذ السؤال...",
                expanded=True
            )

            sources = []
            pages = []

            try:

                if st.session_state.search_enabled:

                    status.write(
                        "🔎 البحث على الإنترنت..."
                    )

                    sources, pages = research(
                        question,
                        deep=st.session_state.deep_search
                    )

                    status.write(
                        f"تم العثور على {len(sources)} نتيجة."
                    )

                    status.write(
                        f"تم استخراج {len(pages)} صفحة."
                    )

                status.write(
                    "🧠 جاري إعداد الإجابة..."
                )

                answer, error = ask_ai(
                    question,
                    pages,
                    st.session_state.messages[:-1]
                )

                if error:

                    if sources:

                        answer = fallback_answer(sources)

                        answer += (
                            "\n\nملاحظة: " + error
                        )

                    else:

                        answer = (
                            "تعذر الحصول على إجابة حاليًا.\n\n"
                            + error
                        )

                status.update(
                    label="اكتمل الطلب",
                    state="complete",
                    expanded=False
                )

                st.markdown(answer)

                if st.session_state.voice_enabled:

                    render_speech_button(
                        answer,
                        "new_answer"
                    )

                if (
                    st.session_state.show_sources
                    and sources
                ):

                    with st.expander("🔗 مصادر البحث"):

                        for index, source in enumerate(
                            sources, 1
                        ):

                            st.markdown(
                                f"**[{index}] {source['title']}**\n\n"
                                f"{source['url']}\n\n"
                                f"{source['snippet']}"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": (
                        sources
                        if st.session_state.show_sources
                        else []
                    )
                })

            except Exception as exc:

                error_message = (
                    "حصل خطأ أثناء تنفيذ الطلب: "
                    + str(exc)[:250]
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "sources": []
                })

        st.rerun()


# =====================================================
# 20. FOOTER
# =====================================================

st.divider()

st.caption(
    "EGX AI PRO Assistant | "
    "AI Chat | Web Search | Arabic Voice"
)
