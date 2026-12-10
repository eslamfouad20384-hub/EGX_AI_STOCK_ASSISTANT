import os
import re
import json
import time
import socket
import ipaddress
import requests
import streamlit as st
import trafilatura

from urllib.parse import urlparse, urljoin
from concurrent.futures import ThreadPoolExecutor, as_completed
from ddgs import DDGS

# =========================================================
# SMART WEB AI MAX V3
# General + Financial + Multi-Source Research Assistant
# =========================================================

st.set_page_config(
    page_title="SMART WEB AI MAX",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

APP_NAME = "SMART WEB AI MAX"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"

# -------------------- DESIGN --------------------

st.markdown("""
<style>
.main {direction: rtl;}
h1, h2, h3, p, div, label {text-align: right;}
.stChatMessage {direction: rtl;}
.source-card {
    padding: 12px;
    border: 1px solid rgba(128,128,128,.3);
    border-radius: 10px;
    margin: 8px 0;
}
.small-note {font-size: 12px; opacity: .75;}
</style>
""", unsafe_allow_html=True)

# -------------------- API KEY --------------------

def get_api_key():
    try:
        key = st.secrets.get("OPENROUTER_API_KEY", "")
        if key:
            return str(key).strip()
    except Exception:
        pass

    return os.getenv("OPENROUTER_API_KEY", "").strip()


API_KEY = get_api_key()

# -------------------- SESSION STATE --------------------

defaults = {
    "messages": [],
    "last_sources": [],
    "last_search_info": {},
    "busy": False,
    "model_cache": [],
    "model_cache_time": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# -------------------- QUERY CLASSIFICATION --------------------

def classify_query(question, forced_mode="تلقائي"):
    q = question.lower()

    if forced_mode == "بحث عام":
        return "general"

    if forced_mode == "بحث مالي":
        return "financial"

    crypto_words = [
        "bitcoin", "btc", "ethereum", "eth", "crypto",
        "عملة رقمية", "عملات رقمية", "بيتكوين", "ايثيريوم",
        "كريبتو", "binance", "solana", "ريبل", "xrp"
    ]

    gold_words = [
        "ذهب", "سعر الذهب", "الفضة", "معادن", "gold",
        "silver", "xau", "xag"
    ]

    financial_words = [
        "سهم", "أسهم", "البورصة", "البورصه", "القيمة العادلة",
        "تحليل مالي", "تحليل فني", "البورصة المصرية",
        "egx", "stock", "stocks", "share", "market cap",
        "سعر سهم", "توزيعات", "أرباح", "مكرر الربحية",
        "القوائم المالية", "الشركات", "ناسداك", "s&p",
        "داو جونز", "داكس", "تداول", "استثمار"
    ]

    economy_words = [
        "الدولار", "الجنيه", "التضخم", "الفائدة",
        "البنك المركزي", "اقتصاد", "اقتصادي",
        "exchange rate", "inflation", "interest rate",
        "federal reserve", "الاحتياطي الفيدرالي"
    ]

    news_words = [
        "آخر الأخبار", "اخبار اليوم", "أخبار اليوم",
        "اليوم", "الآن", "حاليا", "حديث", "آخر تطورات",
        "latest", "today", "breaking", "news"
    ]

    health_words = [
        "صحة", "مرض", "علاج", "دواء", "أعراض",
        "health", "medical", "medicine", "symptoms"
    ]

    science_words = [
        "علوم", "علمي", "بحث علمي", "تكنولوجيا",
        "science", "technology", "research", "space"
    ]

    if any(x in q for x in crypto_words):
        return "crypto"

    if any(x in q for x in gold_words):
        return "gold"

    if any(x in q for x in financial_words):
        return "financial"

    if any(x in q for x in economy_words):
        return "economy"

    if any(x in q for x in news_words):
        return "news"

    if any(x in q for x in health_words):
        return "health"

    if any(x in q for x in science_words):
        return "science"

    return "general"


DOMAIN_GUIDANCE = {
    "financial": "بحث مالي: ركز على بيانات الشركات والأسعار والإفصاحات الرسمية والبورصات ومصادر البيانات المالية.",
    "crypto": "بحث عملات رقمية: ركز على المنصات المعروفة ومواقع بيانات السوق والمشروعات والإعلانات الرسمية.",
    "gold": "بحث الذهب والمعادن: ميّز بين السعر العالمي والسعر المحلي وسعر الجرام والعيار وتاريخ التسعير.",
    "economy": "بحث اقتصادي: ركز على البنوك المركزية والجهات الإحصائية والمؤسسات الرسمية.",
    "news": "بحث أخبار: ركز على تاريخ النشر والتحديث، وقارن الخبر بين أكثر من مصدر مستقل.",
    "health": "بحث صحي: اعتمد على الجهات الطبية الموثوقة، ولا تقدم تشخيصاً مؤكداً أو بديلاً عن الطبيب.",
    "science": "بحث علمي: فضّل الأوراق العلمية والجامعات والمؤسسات البحثية.",
    "general": "بحث عام: ابحث عن مصادر متنوعة وذات صلة مباشرة بالسؤال."
}

# -------------------- SEARCH QUERY GENERATOR --------------------

def build_search_queries(question, category, depth):
    queries = [question]

    if category == "financial":
        queries += [
            question + " latest financial results official",
            question + " stock price latest market data",
            question + " company investor relations disclosures",
            question + " historical performance analysis"
        ]

    elif category == "crypto":
        queries += [
            question + " latest price market data",
            question + " official project announcement",
            question + " market analysis risks"
        ]

    elif category == "gold":
        queries += [
            question + " latest global gold price",
            question + " local gold price Egypt",
            question + " gold market analysis"
        ]

    elif category == "economy":
        queries += [
            question + " official data latest",
            question + " central bank announcement",
            question + " economic indicators latest"
        ]

    elif category == "news":
        queries += [
            question + " latest developments",
            question + " official statement",
            question + " independent news coverage"
        ]

    elif category == "health":
        queries += [
            question + " official medical guidance",
            question + " clinical evidence review"
        ]

    elif category == "science":
        queries += [
            question + " scientific research",
            question + " university research official"
        ]

    else:
        queries += [
            question + " detailed explanation",
            question + " official sources",
            question + " recent developments"
        ]

    if depth == "عميق":
        queries += [
            question + " independent analysis",
            question + " historical background",
            question + " risks limitations and opposing views"
        ]

    if depth == "سريع":
        return queries[:2]

    if depth == "متوازن":
        return queries[:5]

    return queries[:8]


# -------------------- SEARCH ENGINE --------------------

def run_single_search(query, max_results=6):
    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(
                    query,
                    max_results=max_results
                )
            )

        cleaned = []

        for item in results:
            url = item.get("href") or item.get("url") or ""
            title = item.get("title") or ""
            body = item.get("body") or item.get("snippet") or ""

            if not url or not title:
                continue

            cleaned.append({
                "title": title.strip(),
                "url": url.strip(),
                "snippet": body.strip(),
                "query": query
            })

        return cleaned

    except Exception as e:
        return [{
            "error": str(e),
            "query": query
        }]


def search_web(question, category, depth):
    queries = build_search_queries(question, category, depth)

    all_results = []
    errors = []

    workers = min(8, max(2, len(queries)))

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(run_single_search, q, 6): q
            for q in queries
        }

        for future in as_completed(futures):
            try:
                result = future.result()

                for item in result:
                    if "error" in item:
                        errors.append(item["error"])
                    else:
                        all_results.append(item)

            except Exception as e:
                errors.append(str(e))

    unique = {}
    for item in all_results:
        url = item["url"].split("#")[0].rstrip("/")
        if url and url not in unique:
            unique[url] = item

    return list(unique.values()), errors


# -------------------- URL SAFETY --------------------

def is_public_url(url):
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        host = parsed.hostname

        if not host:
            return False

        if host.lower() in ("localhost",):
            return False

        try:
            ip_list = socket.getaddrinfo(host, None)
        except Exception:
            return False

        for info in ip_list:
            ip = ipaddress.ip_address(info[4][0])

            if (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip.is_reserved
                or ip.is_multicast
                or ip.is_unspecified
            ):
                return False

        return True

    except Exception:
        return False


# -------------------- PAGE EXTRACTION --------------------

def fetch_page(url, max_redirects=4):
    current_url = url

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; SMARTWEB-AI/3.0; "
            "+https://streamlit.io)"
        ),
        "Accept": "text/html,application/xhtml+xml"
    }

    try:
        for _ in range(max_redirects + 1):
            if not is_public_url(current_url):
                return None, "تم رفض الرابط لأسباب أمنية"

            response = requests.get(
                current_url,
                headers=headers,
                timeout=(5, 12),
                allow_redirects=False,
                stream=True
            )

            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("Location")

                response.close()

                if not location:
                    return None, "إعادة توجيه غير مكتملة"

                current_url = urljoin(current_url, location)
                continue

            if response.status_code != 200:
                response.close()
                return None, f"HTTP {response.status_code}"

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" not in content_type and "application/xhtml" not in content_type:
                response.close()
                return None, "المحتوى ليس صفحة HTML"

            chunks = []
            total = 0
            limit = 2_000_000

            for chunk in response.iter_content(16384):
                if not chunk:
                    continue

                total += len(chunk)

                if total > limit:
                    break

                chunks.append(chunk)

            response.close()

            html = b"".join(chunks).decode(
                response.encoding or "utf-8",
                errors="replace"
            )

            text_content = trafilatura.extract(
                html,
                include_comments=False,
                include_tables=True,
                favor_precision=True
            )

            if text_content:
                return {
                    "url": current_url,
                    "text": text_content[:14000]
                }, "تم استخراج محتوى الصفحة"

            return None, "تعذر استخراج نص الصفحة"

        return None, "تجاوز عدد التحويلات المسموح"

    except requests.exceptions.Timeout:
        return None, "انتهت مهلة الاتصال"

    except Exception as e:
        return None, str(e)


def source_quality(url):
    domain = urlparse(url).netloc.lower()

    official_markers = [
        ".gov", ".edu", "centralbank", "egx.com.eg",
        "mubasher", "investing.com", "reuters.com",
        "bloomberg.com", "worldbank.org", "imf.org",
        "who.int", "sec.gov"
    ]

    if any(x in domain for x in official_markers):
        return "مصدر مؤسسي أو متخصص"

    if any(x in domain for x in [
        "facebook.com", "tiktok.com", "instagram.com",
        "pinterest.com"
    ]):
        return "منصة اجتماعية"

    return "مصدر عام - يحتاج للمقارنة"


def collect_sources(search_results, max_pages=8):
    collected = []
    candidates = search_results[:max_pages]

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {
            executor.submit(fetch_page, item["url"]): item
            for item in candidates
        }

        for future in as_completed(futures):
            original = futures[future]

            try:
                page, status = future.result()
            except Exception as e:
                page, status = None, str(e)

            record = {
                "title": original["title"],
                "url": original["url"],
                "snippet": original["snippet"],
                "quality": source_quality(original["url"]),
                "status": status,
                "content": ""
            }

            if page:
                record["url"] = page["url"]
                record["content"] = page["text"]

            collected.append(record)

    return collected


# -------------------- OPENROUTER MODELS --------------------

def get_free_models(force=False):
    now = time.time()

    if (
        st.session_state.model_cache
        and not force
        and now - st.session_state.model_cache_time < 3600
    ):
        return st.session_state.model_cache

    if not API_KEY:
        return []

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "HTTP-Referer": "https://streamlit.io",
        "X-Title": APP_NAME
    }

    try:
        response = requests.get(
            OPENROUTER_MODELS_URL,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()
        data = response.json().get("data", [])

        free_models = []

        for model in data:
            pricing = model.get("pricing") or {}

            try:
                prompt_price = float(pricing.get("prompt", 1))
                completion_price = float(pricing.get("completion", 1))
            except Exception:
                continue

            if prompt_price == 0 and completion_price == 0:
                model_id = model.get("id")

                if model_id:
                    free_models.append({
                        "id": model_id,
                        "name": model.get("name", model_id),
                        "context": model.get("context_length", 0)
                    })

        free_models.sort(
            key=lambda x: x["context"],
            reverse=True
        )

        st.session_state.model_cache = free_models[:30]
        st.session_state.model_cache_time = now

        return st.session_state.model_cache

    except Exception:
        return []


def call_openrouter(messages, selected_model="تلقائي"):
    if not API_KEY:
        return None, "مفتاح OPENROUTER_API_KEY غير موجود في Secrets."

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://streamlit.io",
        "X-Title": APP_NAME
    }

    if selected_model == "تلقائي":
        models = ["openrouter/free"]

        free_models = get_free_models()

        models += [
            m["id"] for m in free_models[:5]
        ]

    else:
        models = [selected_model]

    errors = []

    for model in models:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.25,
            "max_tokens": 3500
        }

        try:
            response = requests.post(
                OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=90
            )

            if response.status_code != 200:
                errors.append(
                    f"{model}: HTTP {response.status_code} - "
                    f"{response.text[:300]}"
                )
                continue

            data = response.json()

            answer = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )

            if answer:
                return answer, None

            errors.append(f"{model}: لم يرجع النموذج إجابة.")

        except Exception as e:
            errors.append(f"{model}: {str(e)}")

    return None, "\n".join(errors[-5:])


# -------------------- AI PROMPT --------------------

SYSTEM_PROMPT = """
أنت SMART WEB AI MAX، مساعد بحث وتحليل ذكي باللغة العربية.

قواعد أساسية:
1. أجب باللغة التي يستخدمها المستخدم، والأصل العربية المصرية الواضحة.
2. اعتمد على المصادر المرفقة في سياق البحث.
3. لا تخترع معلومة أو سعراً أو تاريخاً أو رقماً.
4. إذا لم تجد معلومة موثوقة، قل بوضوح إن البيانات غير متاحة.
5. فرّق بين المعلومة المؤكدة والتقدير والرأي والتحليل.
6. اذكر تاريخ البيانات إذا كان متاحاً.
7. قارن المصادر إذا كانت المعلومات متعارضة، واشرح التعارض.
8. لا تدّعِ أنك قرأت صفحة كاملة إذا كان المتاح مجرد مقتطف بحث.
9. لا تنسب معلومة إلى مصدر لم يذكرها.
10. لا تقدم نتائج بحث الويب باعتبارها بيانات رسمية مضمونة.

في الأسهم والاستثمار:
- فرّق بين السعر اللحظي وآخر إغلاق وسعر تاريخي.
- لا تخترع RSI أو MACD أو EMA أو ADX أو أحجام تداول.
- لا تحسب قيمة عادلة دون قوائم مالية ومدخلات واضحة.
- وضّح إن كانت البيانات متأخرة أو غير مكتملة.
- اذكر المخاطر والسيناريوهات السلبية والإيجابية.
- لا تضمن العائد ولا تصف أي سهم بأنه مضمون.
- لا تعتبر خبر الشركة وحده دليلاً كافياً على قرار شراء.

في العملات الرقمية:
- وضح اختلاف الأسعار بين المنصات.
- لا تخلط بين السعر الفوري والعقود الآجلة.
- وضح مخاطر التقلب والسيولة والمنصة.

في الذهب:
- ميّز بين السعر العالمي والمحلي.
- وضح العيار والعملة ووحدة القياس.
- لا تخلط بين سعر الأونصة وسعر الجرام.

في الصحة:
- قدم معلومات تثقيفية عامة.
- لا تشخص المستخدم ولا تصف علاجاً شخصياً.
- وضح متى يلزم الرجوع لطبيب أو جهة طبية.

شكل الإجابة:
- ابدأ بخلاصة مباشرة.
- بعد ذلك التفاصيل والتحليل.
- ثم نقاط القوة والضعف أو المخاطر عند الحاجة.
- اختم بالمصادر المستخدمة وحدود المعلومات.
"""


def build_context(sources, category, search_errors):
    parts = [
        "تصنيف السؤال: " + category,
        DOMAIN_GUIDANCE.get(category, ""),
        "المصادر المتاحة:"
    ]

    for i, src in enumerate(sources, 1):
        parts.append(f"""
المصدر رقم {i}
العنوان: {src['title']}
الرابط: {src['url']}
تقييم نوع المصدر: {src['quality']}
حالة القراءة: {src['status']}
مقتطف البحث: {src['snippet']}
محتوى الصفحة المستخرج:
{src['content'][:9000] if src['content'] else 'لم يتم استخراج محتوى الصفحة؛ المتاح مقتطف البحث فقط.'}
""")

    if search_errors:
        parts.append(
            "أخطاء بعض عمليات البحث:\n" +
            "\n".join(search_errors[:5])
        )

    return "\n".join(parts)


def build_messages(question, context):
    history = st.session_state.messages[-12:]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "system",
            "content": "تعليمات المجال:\n" + context
        }
    ]

    # لا نضيف آخر رسالة من المستخدم هنا؛ لأنها ستضاف في النهاية.
    for item in history:
        messages.append({
            "role": item["role"],
            "content": item["content"]
        })

    messages.append({
        "role": "user",
        "content": question
    })

    return messages


# -------------------- RESEARCH WORKFLOW --------------------

def research_and_answer(
    question,
    mode,
    depth,
    selected_model,
    use_web=True
):
    category = classify_query(question, mode)

    search_results = []
    sources = []
    errors = []

    if use_web:
        with st.status("🔎 جاري البحث في الويب...", expanded=True) as status:
            st.write("تحديد مجال السؤال...")
            st.write(f"مجال البحث: {category}")

            st.write("تنفيذ عمليات البحث المتوازية...")
            search_results, errors = search_web(
                question,
                category,
                depth
            )

            st.write(
                f"تم العثور على {len(search_results)} نتيجة بحث."
            )

            st.write("قراءة الصفحات المتاحة...")
            sources = collect_sources(
                search_results,
                max_pages=10 if depth == "عميق" else 7
            )

            status.update(
                label="اكتمل جمع نتائج البحث",
                state="complete",
                expanded=False
            )

    context = build_context(
        sources,
        category,
        errors
    )

    if not use_web:
        context = (
            "لم يتم إجراء بحث ويب في هذه الرسالة. "
            "اعتمد على المعرفة العامة فقط، ووضح حدود المعلومات."
        )

    messages = build_messages(question, context)

    with st.spinner("🧠 جاري تحليل المعلومات وصياغة الإجابة..."):
        answer, error = call_openrouter(
            messages,
            selected_model
        )

    if error:
        return (
            "تعذر الحصول على إجابة من نموذج الذكاء الاصطناعي.\n\n"
            + error,
            sources,
            category
        )

    return answer, sources, category


# -------------------- SIDEBAR --------------------

with st.sidebar:
    st.title("🌐 SMART WEB AI MAX")
    st.caption("محرك بحث وتحليل متعدد المجالات")

    st.divider()

    search_mode = st.selectbox(
        "نوع البحث",
        ["تلقائي", "بحث عام", "بحث مالي"]
    )

    search_depth = st.selectbox(
        "عمق البحث",
        ["سريع", "متوازن", "عميق"],
        index=1
    )

    model_options = ["تلقائي"]

    free_models = get_free_models()

    if free_models:
        model_options += [
            m["id"] for m in free_models
        ]

    selected_model = st.selectbox(
        "نموذج الذكاء الاصطناعي",
        model_options
    )

    use_web = st.toggle(
        "تفعيل البحث على الإنترنت",
        value=True
    )

    st.divider()

    if API_KEY:
        st.success("مفتاح OpenRouter متصل")
    else:
        st.error("مفتاح OpenRouter غير موجود")

    if st.button("🔄 تحديث قائمة الموديلات"):
        get_free_models(force=True)
        st.rerun()

    if st.button("🗑️ مسح المحادثة"):
        st.session_state.messages = []
        st.session_state.last_sources = []
        st.session_state.last_search_info = {}
        st.rerun()

    st.divider()

    st.markdown("""
    **المجالات المدعومة**
    - البحث العام
    - الأسهم والبورصات
    - العملات الرقمية
    - الذهب والمعادن
    - الاقتصاد والعملات
    - الأخبار
    - العلوم والتكنولوجيا
    - المعلومات الصحية العامة
    """)


# -------------------- MAIN UI --------------------

st.title("🌐 SMART WEB AI MAX")
st.caption(
    "اسأل عن أي موضوع، والمحرك يحدد طريقة البحث المناسبة ويجمع المصادر."
)

# -------------------- AUDIO INPUT --------------------

audio_text = ""

try:
    from streamlit_mic_recorder import speech_to_text

    st.markdown("### 🎙️ اسألني بصوتك")

    audio_text = speech_to_text(
        language="ar-EG",
        start_prompt="🎤 ابدأ التسجيل",
        stop_prompt="⏹️ إيقاف التسجيل",
        just_once=True,
        key="smart_web_audio"
    )

except Exception:
    st.info(
        "ميزة تحويل الصوت لنص غير متاحة حالياً. "
        "تأكد من تثبيت streamlit-mic-recorder."
    )

if audio_text:
    st.session_state["audio_question"] = audio_text

if st.session_state.get("audio_question"):
    st.info(
        "النص المستخرج من الصوت: "
        + st.session_state["audio_question"]
    )

    if st.button("إرسال السؤال الصوتي"):
        question = st.session_state["audio_question"].strip()
        st.session_state["audio_question"] = ""

        if question:
            st.session_state.pending_question = question
            st.rerun()

# -------------------- CHAT HISTORY --------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# -------------------- USER INPUT --------------------

typed_question = st.chat_input(
    "اكتب سؤالك هنا..."
)

pending_question = st.session_state.pop(
    "pending_question",
    None
)

question = pending_question or typed_question

if question:
    question = question.strip()

    if question:
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        answer, sources, category = research_and_answer(
            question=question,
            mode=search_mode,
            depth=search_depth,
            selected_model=selected_model,
            use_web=use_web
        )

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        st.session_state.last_sources = sources
        st.session_state.last_search_info = {
            "category": category,
            "question": question,
            "count": len(sources)
        }

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.rerun()


# -------------------- SOURCES PANEL --------------------

if st.session_state.last_sources:
    st.divider()
    st.subheader("📚 مصادر آخر عملية بحث")

    info = st.session_state.last_search_info

    st.caption(
        f"المجال: {info.get('category', 'غير محدد')} | "
        f"عدد المصادر: {info.get('count', 0)}"
    )

    for i, source in enumerate(
        st.session_state.last_sources,
        1
    ):
        with st.expander(
            f"{i}. {source['title']}"
        ):
            st.write("نوع المصدر:", source["quality"])
            st.write("حالة القراءة:", source["status"])

            if source["snippet"]:
                st.write("مقتطف البحث:")
                st.write(source["snippet"])

            if source["content"]:
                st.write("محتوى مستخرج:")
                st.write(source["content"][:2500])

            st.markdown(
                f"[فتح المصدر]({source['url']})"
            )


# -------------------- FOOTER --------------------

st.divider()

st.caption(
    "SMART WEB AI MAX | محرك بحث مساعد. "
    "قد تختلف النتائج حسب توافر محركات البحث والمواقع ونماذج الذكاء الاصطناعي."
            )
