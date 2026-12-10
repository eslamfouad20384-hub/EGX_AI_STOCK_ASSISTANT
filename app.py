
import streamlit as st
import pandas as pd
import numpy as np
import re

st.set_page_config(
    page_title="EGX AI STOCK ASSISTANT",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
html, body, [class*="css"] {
    direction: rtl;
    text-align: right;
}
[data-testid="stAppViewContainer"] {
    direction: rtl;
}
</style>
""", unsafe_allow_html=True)

st.title("📈 EGX AI STOCK ASSISTANT")
st.caption("مساعد متخصص لتحليل أسهم البورصة المصرية")

st.warning(
    "النسخة الحالية تعتمد على البيانات التي ترفعها. "
    "لا يوجد سعر لحظي مباشر مفعل، ولن يتم تخمين الأسعار."
)

# =========================
# أدوات البيانات
# =========================

ALIASES = {
    "date": ["date", "datetime", "التاريخ"],
    "open": ["open", "افتتاح", "الافتتاح"],
    "high": ["high", "اعلى", "الأعلى"],
    "low": ["low", "ادنى", "الأدنى"],
    "close": ["close", "اغلاق", "الإغلاق", "الاغلاق"],
    "volume": ["volume", "vol", "الحجم"]
}


def normalize_data(data):
    rename = {}

    for col in data.columns:
        name = str(col).strip().lower()

        for standard, aliases in ALIASES.items():
            if name in [x.lower() for x in aliases]:
                rename[col] = standard

    df = data.rename(columns=rename).copy()

    required = list(ALIASES.keys())

    missing = [x for x in required if x not in df.columns]

    if missing:
        raise ValueError(
            "الأعمدة الناقصة: " + ", ".join(missing)
        )

    df = df[required]

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    for col in required[1:]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df = df.dropna()
    df = df.sort_values("date")
    df = df.drop_duplicates("date")
    df = df.reset_index(drop=True)

    if df.empty:
        raise ValueError("لا توجد بيانات صالحة.")

    invalid = (
        (df["high"] < df[["open", "close", "low"]].max(axis=1))
        |
        (df["low"] > df[["open", "close", "high"]].min(axis=1))
    )

    if invalid.any():
        raise ValueError("توجد شموع OHLC غير سليمة.")

    if (df["volume"] < 0).any():
        raise ValueError("الحجم يحتوي على قيم سالبة.")

    return df


# =========================
# المؤشرات الفنية
# =========================

def calculate_rsi(series, period=14):

    delta = series.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1 / period,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / period,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    return 100 - (100 / (1 + rs))


def technical_analysis(df):

    x = df.copy()

    x["EMA20"] = x["close"].ewm(
        span=20, adjust=False
    ).mean()

    x["EMA50"] = x["close"].ewm(
        span=50, adjust=False
    ).mean()

    x["EMA200"] = x["close"].ewm(
        span=200, adjust=False
    ).mean()

    x["RSI14"] = calculate_rsi(x["close"])

    ema12 = x["close"].ewm(
        span=12, adjust=False
    ).mean()

    ema26 = x["close"].ewm(
        span=26, adjust=False
    ).mean()

    x["MACD"] = ema12 - ema26

    x["MACD_SIGNAL"] = x["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    previous_close = x["close"].shift()

    tr = pd.concat([
        x["high"] - x["low"],
        (x["high"] - previous_close).abs(),
        (x["low"] - previous_close).abs()
    ], axis=1).max(axis=1)

    x["ATR14"] = tr.rolling(14).mean()

    x["VOLUME_AVG20"] = x["volume"].rolling(20).mean()

    x["VOLUME_RATIO"] = (
        x["volume"] / x["VOLUME_AVG20"].replace(0, np.nan)
    )

    last = x.iloc[-1]

    if last["close"] > last["EMA20"] > last["EMA50"]:
        trend = "صاعد"

    elif last["close"] < last["EMA20"] < last["EMA50"]:
        trend = "هابط"

    else:
        trend = "عرضي / مختلط"

    return x, {
        "close": float(last["close"]),
        "date": last["date"].strftime("%Y-%m-%d"),
        "trend": trend,
        "rsi": last["RSI14"],
        "macd": last["MACD"],
        "atr": last["ATR14"],
        "volume_ratio": last["VOLUME_RATIO"],
        "ema200_available": len(x) >= 200
    }


# =========================
# القيمة العادلة
# =========================

def calculate_fair_value(
    eps,
    pe_bear,
    pe_base,
    pe_bull
):

    return {
        "متشائم": eps * pe_bear,
        "أساسي": eps * pe_base,
        "متفائل": eps * pe_bull
    }


def calculate_forecast(price, growth):

    results = {}

    current = float(price)

    for year, rate in enumerate(growth, 1):

        current *= 1 + rate / 100

        results[f"السنة {year}"] = current

    return results


# =========================
# واجهة التطبيق
# =========================

st.sidebar.header("إعدادات السهم")

ticker = st.sidebar.text_input(
    "كود السهم",
    value="COMI"
).upper().strip()

uploaded = st.sidebar.file_uploader(
    "تحميل ملف الشموع CSV",
    type=["csv"]
)

tab1, tab2, tab3, tab4 = st.tabs([
    "التحليل الفني",
    "القيمة العادلة",
    "توقعات النمو",
    "المساعد الذكي"
])

summary = None

if uploaded:

    try:

        raw = pd.read_csv(uploaded)

        candles = normalize_data(raw)

        indicators, summary = technical_analysis(candles)

        st.session_state["candles"] = candles
        st.session_state["indicators"] = indicators
        st.session_state["summary"] = summary

    except Exception as error:

        st.error(f"خطأ في البيانات: {error}")


with tab1:

    st.subheader("التحليل الفني")

    if "summary" in st.session_state:

        s = st.session_state["summary"]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("آخر إغلاق", f'{s["close"]:.3f}')

        c2.metric("تاريخ الشمعة", s["date"])

        c3.metric("الاتجاه", s["trend"])

        c4.metric(
            "RSI",
            "غير متاح" if pd.isna(s["rsi"])
            else f'{s["rsi"]:.2f}'
        )

        st.write("MACD:", s["macd"])
        st.write("ATR:", s["atr"])

        st.write(
            "EMA200:",
            "متاح" if s["ema200_available"]
            else "بيانات غير كافية"
        )

        st.subheader("آخر 30 شمعة")

        st.dataframe(
            st.session_state["indicators"].tail(30),
            use_container_width=True
        )

        csv = st.session_state["indicators"].to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "تحميل نتائج التحليل",
            csv,
            file_name=f"{ticker}_analysis.csv"
        )

    else:

        st.info("ارفع ملف الشموع لبدء التحليل.")


with tab2:

    st.subheader("حساب القيمة العادلة")

    eps = st.number_input(
        "ربحية السهم EPS",
        min_value=0.0,
        value=10.0
    )

    pe_bear = st.number_input(
        "مضاعف الربحية المتشائم",
        value=6.0
    )

    pe_base = st.number_input(
        "مضاعف الربحية الأساسي",
        value=10.0
    )

    pe_bull = st.number_input(
        "مضاعف الربحية المتفائل",
        value=14.0
    )

    if st.button("احسب القيمة العادلة"):

        values = calculate_fair_value(
            eps,
            pe_bear,
            pe_base,
            pe_bull
        )

        st.json(values)

        st.caption(
            "التقييم مبسط ويعتمد على EPS ومضاعفات الربحية المدخلة."
        )


with tab3:

    st.subheader("سيناريوهات نمو السعر")

    price = st.number_input(
        "السعر المرجعي",
        min_value=0.0,
        value=0.0
    )

    g1 = st.number_input("نمو السنة الأولى %", value=10.0)
    g2 = st.number_input("نمو السنة الثانية %", value=10.0)
    g3 = st.number_input("نمو السنة الثالثة %", value=10.0)

    if price > 0 and st.button("احسب التوقعات"):

        result = calculate_forecast(
            price,
            [g1, g2, g3]
        )

        st.json(result)

    elif price <= 0:

        st.info("أدخل سعرًا مرجعيًا أولًا.")


with tab4:

    st.subheader("اسأل مساعد البورصة")

    question = st.text_input(
        "اكتب سؤالك عن السهم"
    )

    if st.button("تحليل السؤال"):

        if not question.strip():

            st.warning("اكتب السؤال أولًا.")

        else:

            upper = question.upper()

            match = re.search(
                r"\b[A-Z]{3,6}\b",
                upper
            )

            st.write(
                "السهم:",
                match.group(0) if match else ticker
            )

            if any(word in question for word in [
                "فني", "RSI", "مؤشر", "شموع"
            ]):

                if "summary" in st.session_state:

                    s = st.session_state["summary"]

                    st.write(
                        f'آخر إغلاق {s["close"]:.3f} '
                        f'بتاريخ {s["date"]}. '
                        f'الاتجاه {s["trend"]}.'
                    )

                else:

                    st.info("ارفع بيانات الشموع أولًا.")

            elif any(word in question for word in [
                "قيمة عادلة", "تقييم", "سعر عادل"
            ]):

                st.info(
                    "انتقل إلى تبويب القيمة العادلة وأدخل بيانات EPS."
                )

            else:

                st.info(
                    "المساعد في النسخة الحالية يربط السؤال "
                    "بالمحركات الحسابية المتاحة. "
                    "الاتصال بمصادر الأخبار والبيانات المالية "
                    "والأسعار المباشرة لم يتم تفعيله بعد."
                )


st.divider()

st.caption(
    "EGX AI STOCK ASSISTANT — نسخة تأسيسية. "
    "المخرجات تحليلية وليست توصية استثمارية."
)
