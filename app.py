import streamlit as st

if not hasattr(st, "fragment"):
    raise RuntimeError("يتطلب MASTER OPPORTUNITY ENGINE إصدار Streamlit 1.37 أو أحدث لدعم التشغيل المنفصل دون إعادة فحص الأسهم. حدّث streamlit في requirements.txt.")
import pandas as pd
import numpy as np
import yfinance as yf
import ta
import time
import re
import os
import requests
from io import StringIO, BytesIO
from concurrent.futures import ThreadPoolExecutor, as_completed

# =========================================================
# ⚙️ إعداد الصفحة
# =========================================================

st.set_page_config(
    page_title="EGX AI PRO MAX v10.3.4 - Smart Position Manager",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 EGX AI PRO MAX v10.3.4 | Trading & Investment + Smart Position Manager")
st.caption(
    "📊 199 EGX stocks • Technical Engine • Sectoral Financial Engine • Portfolio Manager"
)


# =========================================================
# 🧭 واجهة المحركات الرئيسية
# =========================================================
st.markdown("""
<style>
div[data-testid="stTabs"] button[role="tab"] {
    border-radius: 10px 10px 0 0;
    padding: 10px 16px;
    font-weight: 700;
    border: 1px solid rgba(128,128,128,.22);
}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    border-bottom: 3px solid #1685d1;
    background: rgba(22,133,209,.10);
}
div[data-testid="stTabs"] button[role="tab"]:nth-child(1)[aria-selected="true"] { border-bottom-color: #1685d1; background: rgba(22,133,209,.12); }
div[data-testid="stTabs"] button[role="tab"]:nth-child(2)[aria-selected="true"] { border-bottom-color: #15966b; background: rgba(21,150,107,.12); }
div[data-testid="stTabs"] button[role="tab"]:nth-child(3)[aria-selected="true"] { border-bottom-color: #8054b8; background: rgba(128,84,184,.12); }
div[data-testid="stTabs"] button[role="tab"]:nth-child(4)[aria-selected="true"] { border-bottom-color: #d18a25; background: rgba(209,138,37,.12); }
div[data-testid="stTabs"] button[role="tab"]:nth-child(5)[aria-selected="true"] { border-bottom-color: #b84d5b; background: rgba(184,77,91,.12); }
div[data-testid="stTabs"] button[role="tab"]:nth-child(6)[aria-selected="true"] { border-bottom-color: #31818a; background: rgba(49,129,138,.12); }
div[data-testid="stTabs"] button[role="tab"]:hover {
    background: rgba(22,133,209,.08);
}
</style>
""", unsafe_allow_html=True)
technical_tab, market_tab_main, portfolio_tab, smart_pm_tab, financial_tab, manual_main_tab = st.tabs([
    "📈 المحرك الفني",
    "🧠 ذكاء حالة السوق",
    "💼 مدير المحفظة",
    "🎯 مدير المراكز الذكي",
    "🏦 التحليل المالي",
    "🩹 إضافة الشموع اليدوية"
])

# =========================================================
# 📌 قائمة الأسهم
# =========================================================

EGX100 = [
   
    "ACAP.CA",
    "ACTF.CA",
    "AIDC.CA",
    "AIHC.CA",
    "ALRA.CA",
    "AMII.CA",
    "BONY.CA",
    "BQDC.CA",
    "CPME.CA",
    "CRST.CA",
    "DCCC.CA",
    "DGTZ.CA",
    "ECAP.CA",
    "EGBE.CA",
    "FAITA.CA",
    "FCMD.CA",
    "GGRN.CA",
    "GOUR.CA",
    "GPIM.CA",
    "GPPL.CA",
    "GTEX.CA",
    "HALN.CA",
    "ICLE.CA",
    "IEEC.CA",
    "KORA.CA",
    "KRDI.CA",
    "MCRO.CA",
    "MEGM.CA",
    "MLIC.CA",
    "NAPR.CA",
    "NARE.CA",
    "NDRL.CA",
    "PHGC.CA",
    "POCO.CA",
    "QNBE.CA",
    "SAIB.CA",
    "SEIGA.CA",
    "SPHT.CA",
    "TANM.CA",
    "TAQA.CA",
    "TRTO.CA",
    "TWSA.CA",
    "TYCN.CA",
    "UBEE.CA",
    "VALU.CA",
    "VLMR.CA",
    "COMI.CA",
    "MFPC.CA",
    "PHDC.CA",
    "ORAS.CA",
    "HDBK.CA",
    "EFIH.CA",
    "AMES.CA",
    "INEG.CA",
    "BTFH.CA",
    "BIOC.CA",
    "CLHO.CA",
    "MBSC.CA",
    "MTIE.CA",
    "EGTS.CA",
    "EGSA.CA",
    "MHOT.CA",
    "IFAP.CA",
    "PRDC.CA",
    "MIPH.CA",
    "MPCI.CA",
    "MOIN.CA",
    "ISMQ.CA",
    "AXPH.CA",
    "PHTV.CA",
    "CPCI.CA",
    "NINH.CA",
    "SPIN.CA",
    "ENGC.CA",
    "CNFN.CA",
    "SVCE.CA",
    "KABO.CA",
    "OFH.CA",
    "GSSC.CA",
    "WCDF.CA",
    "MFSC.CA",
    "ACGC.CA",
    "UEFM.CA",
    "KZPC.CA",
    "ADCI.CA",
    "INFI.CA",
    "ASCM.CA",
    "ZEOT.CA",
    "SMFR.CA",
    "ETRS.CA",
    "CIRA.CA",
    "EDFM.CA",
    "MILS.CA",
    "GBCO.CA",
    "SCTS.CA",
    "HRHO.CA",
    "TMGH.CA",
    "FWRY.CA",
    "SWDY.CA",
    "ETEL.CA",
    "AMOC.CA",
    "HELI.CA",
    "EAST.CA",
    "EFID.CA",
    "JUFO.CA",
    "ABUK.CA",
    "EMFD.CA",
    "CCAP.CA",
    "CICH.CA",
    "OCDI.CA",
    "ORHD.CA",
    "MASR.CA",
    "ADIB.CA",
    "SAUD.CA",
    "CIEB.CA",
    "FAIT.CA",
    "AFDI.CA",
    "CANA.CA",
    "EXPA.CA",
    "ARCC.CA",
    "AJWA.CA",
    "MICH.CA",
    "SUGR.CA",
    "POUL.CA",
    "DOMT.CA",
    "ISMA.CA",
    "UEGC.CA",
    "FERC.CA",
    "MAAL.CA",
    "GGCC.CA",
    "EFIC.CA",
    "RTVC.CA",
    "RUBX.CA",
    "PRMH.CA",
    "UNIP.CA",
    "EASB.CA",
    "APSW.CA",
    "MOED.CA",
    "KWIN.CA",
    "RMDA.CA",
    "OIH.CA",
    "SDTI.CA",
    "GTWL.CA",
    "CFGH.CA",
    "NAHO.CA",
    "ACAMD.CA",
    "CEFM.CA",
    "ASPI.CA",
    "SCFM.CA",
    "CERA.CA",
    "DEIN.CA",
    "MBEG.CA",
    "SIPC.CA",
    "NHPS.CA",
    "ROTO.CA",
    "RAKT.CA",
    "EEII.CA",
    "CCRS.CA",
    "AREH.CA",
    "EPCO.CA",
    "GRCA.CA",
    "GIHD.CA",
    "ELWA.CA",
    "MMAT.CA",
    "NEDA.CA",
    "EPPK.CA",
    "GMCI.CA",
    "ADPC.CA",
    "OBRI.CA",
    "RREI.CA",
    "RKAZ.CA",
    "SEIG.CA",
    "SNFC.CA",
    "WKOL.CA",
    "LUTS.CA",
    "AIFI.CA",
    "AMIA.CA",
    "DTPP.CA",
    "EALR.CA",
    "EBSC.CA",
    "EGREF.CA",
    "EHDR.CA",
    "ELNA.CA",
    "EOSB.CA",
    "FIRE.CA",
    "FNAR.CA",
    "ICID.CA",
    "IDRE.CA",
    "LCSW.CA",
    "MOSC.CA",
    "OLFI.CA",
    "SKPC.CA",
    "AMER.CA",
    "TALM.CA",
    "ALUM.CA",
    "ORWE.CA",
    "SPMD.CA",
    "ZMID.CA",
    "MENA.CA",
    "DAPH.CA",
    "RAYA.CA",
    "EGAL.CA",
    "MPRC.CA",
    "AFMC.CA",
    "NCCW.CA",
    "SCEM.CA",
    "ARAB.CA",
    "GDWA.CA",
    "ELEC.CA",
    "IRON.CA",
    "ATQA.CA",
    "EGCH.CA",
    "ALCN.CA",
    "MPCO.CA",
    "ELSH.CA",
    "MEPA.CA",
    "ODIN.CA",
    "EGAS.CA",
    "RACC.CA",
    "PRCL.CA",
    "BINV.CA",
    "MCQE.CA",
    "MOIL.CA",
    "NIPH.CA",
    "ISPH.CA",
    "DSCW.CA",
    "AALR.CA",
    "UNIT.CA",
    "PHAR.CA",
    "CAED.CA",
    "CSAG.CA",
    "ICFC.CA",
    "ELKA.CA",
    "ATLC.CA",
    "COSG.CA",
    "AMPI.CA",
    "COPR.CA",
    "OCPH.CA",
]
EGX100 = list(dict.fromkeys(EGX100))
TOTAL_STOCKS = len(EGX100)

# =========================================================
# 🎛️ إعداداتl الفحص
# =========================================================

st.sidebar.header("⚙️ إعدادات الفحص")

period_daily = st.sidebar.selectbox(
    "📅 فترة البيانات اليومية",
    ["3mo", "6mo", "1y", "2y", "3y", "5y", "max"],
    index=6
)

period_weekly = st.sidebar.selectbox(
    "📅 فترة البيانات الأسبوعية",
    ["3y", "5y", "10y", "max"],
    index=3
)

period_monthly = st.sidebar.selectbox(
    "📅 فترة البيانات الشهرية",
    ["10y", "15y", "20y", "max"],
    index=3
)

max_workers = st.sidebar.slider(
    "⚡ عدد الاتصالات المتوازية",
    min_value=2,
    max_value=16,
    value=8,
    step=1
)

top_n = st.sidebar.slider(
    "🏆 عدد أفضل الأسهم",
    min_value=5,
    max_value=100,
    value=20,
    step=5
)

# =========================================================
# 💰 إدارة رأس المال
# =========================================================

st.sidebar.markdown("---")
st.sidebar.header("💰 إدارة المخاطر")

capital = st.sidebar.number_input(
    "رأس المال بالجنيه",
    min_value=1000.0,
    max_value=100000000.0,
    value=100000.0,
    step=5000.0
)

risk_percent = st.sidebar.slider(
    "مخاطرة الصفقة %",
    min_value=0.5,
    max_value=10.0,
    value=2.0,
    step=0.5
)

run_backtest = st.sidebar.checkbox(
    "🧪 تشغيل Backtest تاريخي حقيقي",
    value=False,
    help="متوقف افتراضيًا لتسريع الفحص. فعّله فقط عند الحاجة لنتائج الاختبار التاريخي."
)
backtest_bars = st.sidebar.slider(
    "عدد شموع الـ Backtest لكل سهم",
    min_value=100,
    max_value=1000,
    value=300,
    step=50
)

# تكاليف التنفيذ والقيود الواقعية
st.sidebar.markdown("---")
st.sidebar.header("🧾 واقعية التنفيذ")
commission_pct = st.sidebar.number_input(
    "عمولة التنفيذ لكل جانب %", min_value=0.0, max_value=2.0, value=0.15, step=0.01
)
slippage_pct = st.sidebar.number_input(
    "Slippage لكل جانب %", min_value=0.0, max_value=2.0, value=0.10, step=0.01
)
max_position_pct = st.sidebar.slider(
    "أقصى حجم مركز من رأس المال %", min_value=5, max_value=100, value=20, step=5
)
monte_carlo_runs = st.sidebar.slider(
    "عدد محاكاة Monte Carlo", min_value=100, max_value=2000, value=500, step=100
)

# =========================================================
# 🏦 إعدادات التحليل المالي والاستثمار
# =========================================================
st.sidebar.markdown("---")
st.sidebar.header("🏦 التحليل المالي والاستثمار")
run_financial_scan = st.sidebar.checkbox(
    "تشغيل التحليل المالي لكل الأسهم الـ199",
    value=False,
    help="يجلب البيانات المالية فقط من Yahoo Finance ثم StockAnalysis ثم Mubasher لاستكمال النواقص. لا يغيّر مصادر أو بيانات التحليل الفني."
)
financial_workers = st.sidebar.slider(
    "اتصالات التحليل المالي المتوازية",
    min_value=1, max_value=8, value=4, step=1
)
cost_of_equity_pct = st.sidebar.number_input(
    "تكلفة حقوق الملكية / معدل الخصم %",
    min_value=8.0, max_value=35.0, value=18.0, step=0.5
)
base_growth_pct = st.sidebar.number_input(
    "نمو التدفقات الأساسي المتوقع %",
    min_value=-10.0, max_value=30.0, value=5.0, step=1.0
)
terminal_growth_pct = st.sidebar.number_input(
    "النمو طويل الأجل Terminal Growth %",
    min_value=0.0, max_value=10.0, value=3.0, step=0.5
)
target_pe_multiple = st.sidebar.number_input(
    "معامل تعديل مضاعفات P/E القطاعية", min_value=4.0, max_value=25.0, value=10.0, step=0.5,
    help="10 = استخدام مضاعف كل قطاع كما هو محدد في محرك التقييم؛ الزيادة/النقصان تعدل جميع مضاعفات القطاعات نسبيًا."
)
if terminal_growth_pct >= cost_of_equity_pct:
    st.sidebar.warning("معدل النمو طويل الأجل لازم يكون أقل من معدل الخصم.")

# =========================================================
# 📊 معلومات
# =========================================================

st.sidebar.markdown("---")

st.sidebar.metric(
    "📊 عدد الأسهم للفحص",
    TOTAL_STOCKS
)

st.sidebar.markdown("---")

st.sidebar.info(
    """
    📌 النظام يقوم بفحص:

    • Daily / Weekly / Monthly
    • EMA20 / EMA50 / EMA200
    • RSI / MACD / ADX / ATR
    • OBV / MFI / Stochastic RSI / VWAP
    • Volume Ratio
    • Support / Resistance
    • Swing High / Swing Low
    • Fibonacci
    • Fibonacci Extensions
    • Professional Pullback
    • Professional Breakout
    • Trend Alignment
    • Entry Quality
    • Target Quality
    • Risk / Reward
    • Risk Management
    • 4 Targets
    • Backtest واقعي بتكاليف التنفيذ وSlippage
    • Strict Structural Targets فقط في Backtest
    • Partial Take Profit + Trailing Stop
    • Historical TP Probability / Expectancy
    • Walk-Forward / Out-of-Sample
    • Monte Carlo / Sharpe / Sortino / Calmar
    """
)

# =========================================================
# 🧠 ثوابت النظام
# =========================================================

MIN_DAILY_ROWS = 60
# Weekly/monthly bars may be derived from daily-only history. These minimums
# are intentionally lower; EMA200 completeness remains independently gated.
MIN_WEEKLY_ROWS = 30
MIN_MONTHLY_ROWS = 8

DOWNLOAD_RETRIES = 3
DOWNLOAD_RETRY_DELAY = 2

EMA200_REQUIRED_ROWS = 200

# Backtest / Structure / Liquidity
BACKTEST_WARMUP = 220
PIVOT_RADIUS = 3
LIQUIDITY_LOOKBACK = 20
RS_LOOKBACK = 20
DEFAULT_COMMISSION_PCT = 0.15
DEFAULT_SLIPPAGE_PCT = 0.10
DEFAULT_MAX_POSITION_PCT = 20.0

# =========================================================
# 📥 DATA ENGINE
# =========================================================

@st.cache_data(
    ttl=3600,
    show_spinner=False
)
def load_data(symbols, period, interval):

    if not symbols:
        return pd.DataFrame()

    symbols = tuple(symbols)

    last_error = None

    for attempt in range(DOWNLOAD_RETRIES):

        try:

            data = yf.download(
                tickers=list(symbols),
                period=period,
                interval=interval,
                group_by="ticker",
                threads=True,
                auto_adjust=True,
                progress=False,
                timeout=30
            )

            if data is not None and not data.empty:
                # استكمال الرموز التي لم تظهر في نتيجة التحميل الجماعي فقط؛ لا نعيد تحميل القائمة كلها.
                # إعادة المحاولة الفردية لا تقتصر على الرمز الغائب من الأعمدة؛
                # تشمل أيضًا الرمز الظاهر شكليًا لكن بيانات OHLCV الخاصة به غير قابلة للاستخراج.
                retry_symbols = []
                for candidate in symbols:
                    try:
                        candidate_frame = extract_symbol_data(data, candidate)
                        if candidate_frame.empty or not all(c in candidate_frame.columns for c in ("Open", "High", "Low", "Close", "Volume")):
                            retry_symbols.append(candidate)
                        elif candidate_frame[["Open", "High", "Low", "Close"]].dropna().empty:
                            retry_symbols.append(candidate)
                        elif candidate_frame["Volume"].isna().all():
                            retry_symbols.append(candidate)
                    except Exception:
                        retry_symbols.append(candidate)
                for retry_symbol in retry_symbols:
                    try:
                        single = yf.download(
                            tickers=retry_symbol, period=period, interval=interval,
                            group_by="ticker", threads=False, auto_adjust=True,
                            progress=False, timeout=30
                        )
                        if single is None or single.empty:
                            continue
                        if isinstance(single.columns, pd.MultiIndex):
                            if retry_symbol in single.columns.get_level_values(1) and retry_symbol not in single.columns.get_level_values(0):
                                single = single.swaplevel(0, 1, axis=1)
                            if retry_symbol not in single.columns.get_level_values(0):
                                # بعض إصدارات yfinance تعيد MultiIndex أحادي الرمز بمستويين غير متوقعين.
                                flat_cols = [str(a) if str(a) in ("Open", "High", "Low", "Close", "Adj Close", "Volume") else str(b) for a, b in single.columns.to_list()]
                                single.columns = pd.MultiIndex.from_tuples([(retry_symbol, c) for c in flat_cols])
                        else:
                            single.columns = pd.MultiIndex.from_product([[retry_symbol], single.columns])
                        # استبدال أعمدة الرمز المعاد تحميله فقط مع الحفاظ على بقية الكون.
                        if isinstance(data.columns, pd.MultiIndex):
                            keep_cols = [c for c in data.columns if retry_symbol not in c]
                            data = data.loc[:, keep_cols]
                        data = pd.concat([data, single], axis=1).sort_index(axis=1)
                    except Exception:
                        # يظل الرمز ظاهرًا في تقرير التدقيق؛ لا نخترع بيانات بديلة.
                        continue
                return data

            last_error = "Yahoo returned empty data"

        except Exception as e:

            last_error = str(e)

        if attempt < DOWNLOAD_RETRIES - 1:

            time.sleep(
                DOWNLOAD_RETRY_DELAY *
                (attempt + 1)
            )

    return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def load_raw_close_data(symbols):
    """تحميل Close غير المعدل لاستخدامه في التقييم المالي فقط، دون تغيير محرك التحليل الفني."""
    if not symbols:
        return pd.DataFrame()
    try:
        data = yf.download(
            tickers=list(symbols), period="5d", interval="1d", group_by="ticker",
            threads=True, auto_adjust=False, progress=False, timeout=30
        )
        return data if data is not None and not data.empty else pd.DataFrame()
    except Exception:
        return pd.DataFrame()


# =========================================================
# 🔍 استخراج بيانات السهم
# =========================================================

def extract_symbol_data(data, symbol):

    try:

        if data is None or data.empty:
            return pd.DataFrame()

        if isinstance(data.columns, pd.MultiIndex):

            level0 = data.columns.get_level_values(0)
            level1 = data.columns.get_level_values(1)

            if symbol in level0:

                df = data[symbol].copy()

            elif symbol in level1:

                df = data.xs(
                    symbol,
                    axis=1,
                    level=1
                ).copy()

            else:

                return pd.DataFrame()

        else:

            df = data.copy()

        df.columns = [
            str(c).strip()
            for c in df.columns
        ]

        # OHLC is the minimum requirement for price analysis. Volume is optional:
        # when absent, retain the price candles and mark liquidity as unavailable.
        price_required = ["Open", "High", "Low", "Close"]
        if not all(c in df.columns for c in price_required):
            return pd.DataFrame()

        if "Volume" not in df.columns:
            df["Volume"] = np.nan

        required = price_required + ["Volume"]
        df = df[required].copy()

        for col in required:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        volume_nonfinite = df["Volume"].notna() & (~np.isfinite(df["Volume"]))
        df = df.replace(
            [np.inf, -np.inf],
            np.nan
        )

        df = df.dropna(
            subset=[
                "Open",
                "High",
                "Low",
                "Close"
            ]
        )

        # احتفظ بأثر نقص الحجم قبل أي معالجة رقمية؛ لا تخلط NaN مع الصفر الحقيقي.
        df["_volume_nonfinite"] = volume_nonfinite
        df["_volume_missing"] = df["Volume"].isna() & (~df["_volume_nonfinite"])
        df["_volume_column_absent"] = "Volume" not in data.columns if not isinstance(data.columns, pd.MultiIndex) else False
        df["_volume_negative"] = df["Volume"].notna() & (df["Volume"] < 0)
        df["_volume_zero"] = df["Volume"].notna() & (df["Volume"] == 0)

        # Tolerate tiny OHLC discrepancies caused by rounding/adjustments;
        # reject only materially inconsistent candles.
        px_ref = df[["Open", "High", "Low", "Close"]].abs().max(axis=1).clip(lower=1e-9)
        ohlc_tol = px_ref * 0.001
        valid_ohlc = (
            (df["High"] + ohlc_tol >= df["Low"]) &
            (df["Close"] > 0) & (df["Open"] > 0) &
            (df["High"] > 0) & (df["Low"] > 0) &
            (df["High"] + ohlc_tol >= df[["Open", "Close"]].max(axis=1)) &
            (df["Low"] - ohlc_tol <= df[["Open", "Close"]].min(axis=1))
        )
        df = df[valid_ohlc]
        # Invalid/negative volume is unavailable, not a fabricated zero.
        df.loc[df["_volume_negative"], "Volume"] = np.nan

        df = df.sort_index()

        df = df[
            ~df.index.duplicated(
                keep="last"
            )
        ]

        return df

    except Exception:

        return pd.DataFrame()


# =========================================================
# 🩹 MANUAL DAILY CANDLE PATCH
# =========================================================
MANUAL_CANDLES_DIR = "data"
MANUAL_CANDLES_FILE = os.path.join(MANUAL_CANDLES_DIR, "manual_candles.csv")
MANUAL_CANDLE_COLUMNS = ["Symbol", "Date", "Open", "High", "Low", "Close", "Volume"]


def _manual_empty_frame():
    return pd.DataFrame(columns=MANUAL_CANDLE_COLUMNS)


def _manual_normalize_candles(frame):
    """Normalize Arabic/English CSV or Excel candle files into canonical OHLCV rows."""
    if frame is None or not isinstance(frame, pd.DataFrame) or frame.empty:
        return _manual_empty_frame()
    df = frame.copy()
    aliases = {
        "symbol": "Symbol", "ticker": "Symbol", "stock": "Symbol", "السهم": "Symbol", "الكود": "Symbol", "رمز السهم": "Symbol",
        "date": "Date", "datetime": "Date", "التاريخ": "Date", "تاريخ": "Date",
        "open": "Open", "الفتح": "Open", "سعر الفتح": "Open",
        "high": "High", "الأعلى": "High", "اعلى": "High", "أعلى": "High", "أعلى سعر": "High",
        "low": "Low", "الأدنى": "Low", "ادنى": "Low", "أدنى": "Low", "أقل سعر": "Low",
        "close": "Close", "الإغلاق": "Close", "الاغلاق": "Close", "سعر الإغلاق": "Close",
        "volume": "Volume", "الحجم": "Volume", "كمية التداول": "Volume", "حجم التداول": "Volume"
    }
    rename = {}
    for col in df.columns:
        key = str(col).strip().lower()
        rename[col] = aliases.get(key, str(col).strip())
    df = df.rename(columns=rename)
    # Support common alternative names after whitespace normalization.
    df.columns = [str(c).strip() for c in df.columns]
    required = ["Symbol", "Date", "Open", "High", "Low", "Close"]
    if not all(c in df.columns for c in required):
        raise ValueError("الأعمدة المطلوبة: Symbol, Date, Open, High, Low, Close, Volume (الحجم اختياري).")
    if "Volume" not in df.columns:
        df["Volume"] = np.nan
    df = df[MANUAL_CANDLE_COLUMNS].copy()
    df["Symbol"] = df["Symbol"].fillna("").astype(str).str.upper().str.strip()
    df["Symbol"] = df["Symbol"].apply(lambda x: x if not x or x.endswith(".CA") else x + ".CA")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=False)
    df["Date"] = df["Date"].dt.normalize()
    for c in ["Open", "High", "Low", "Close", "Volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["Symbol", "Date", "Open", "High", "Low", "Close"])
    df = df[(df["Symbol"] != "") & (df["Open"] > 0) & (df["Close"] > 0) & (df["High"] >= df["Low"])]
    # Preserve missing/negative volume so downstream validation can distinguish unknown, zero and invalid values.
    df = df.drop_duplicates(subset=["Symbol", "Date"], keep="last").sort_values(["Symbol", "Date"])
    return df.reset_index(drop=True)


def _manual_load_candles():
    try:
        if os.path.exists(MANUAL_CANDLES_FILE):
            return _manual_normalize_candles(pd.read_csv(MANUAL_CANDLES_FILE))
    except Exception as exc:
        st.warning(f"تعذر قراءة ملف الشموع اليدوية: {exc}")
    return _manual_empty_frame()


def _manual_save_candles(frame):
    os.makedirs(MANUAL_CANDLES_DIR, exist_ok=True)
    clean = _manual_normalize_candles(frame)
    clean.to_csv(MANUAL_CANDLES_FILE, index=False, encoding="utf-8-sig")
    return clean


def merge_manual_candles_into_daily(daily_data, patch_frame):
    """Overlay manually supplied daily candles onto the technical engine's Yahoo frame."""
    patch = _manual_normalize_candles(patch_frame)
    if patch.empty:
        return daily_data
    frames = {}
    # Preserve every ticker already present in the original Yahoo multi-index frame.
    if isinstance(daily_data, pd.DataFrame) and not daily_data.empty and isinstance(daily_data.columns, pd.MultiIndex):
        ticker_candidates = list(pd.unique(daily_data.columns.get_level_values(0))) + list(pd.unique(daily_data.columns.get_level_values(1)))
        for ticker in dict.fromkeys(str(x) for x in ticker_candidates):
            if not ticker.upper().endswith(".CA"):
                continue
            part = extract_symbol_data(daily_data, ticker)
            if isinstance(part, pd.DataFrame) and not part.empty:
                frames[ticker] = part
    elif isinstance(daily_data, pd.DataFrame) and not daily_data.empty:
        # Single-ticker frame fallback. If a symbol is supplied in the manual
        # patch, merge it with this frame rather than silently dropping it.
        single = daily_data.copy()
        single.columns = [str(c).strip() for c in single.columns]
        if all(c in single.columns for c in ["Open", "High", "Low", "Close"]):
            if "Volume" not in single.columns:
                single["Volume"] = np.nan
            single_frame = single[["Open", "High", "Low", "Close", "Volume"]].copy()
            single_symbols = patch["Symbol"].dropna().unique().tolist()
            if len(single_symbols) == 1:
                frames[single_symbols[0]] = single_frame
            else:
                frames["__SINGLE__"] = single_frame
    for symbol, rows in patch.groupby("Symbol"):
        base = frames.get(symbol, pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"]))
        base = base.copy()
        if not base.empty:
            base.index = pd.to_datetime(base.index, errors="coerce")
        manual = rows.set_index("Date")[["Open", "High", "Low", "Close", "Volume"]].copy()
        manual.index = pd.to_datetime(manual.index)
        combined = manual.copy() if base.empty else pd.concat([base, manual], axis=0)
        combined = combined[~combined.index.duplicated(keep="last")].sort_index()
        frames[symbol] = combined
    frames.pop("__SINGLE__", None)
    if not frames:
        return daily_data
    normalized = {}
    for ticker, frame in frames.items():
        if not isinstance(frame, pd.DataFrame) or frame.empty:
            continue
        cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in frame.columns]
        if len(cols) == 5:
            normalized[ticker] = frame[cols].copy()
    if not normalized:
        return daily_data
    return pd.concat(normalized, axis=1, names=["Ticker", "Field"]).sort_index()


def derive_weekly_monthly_from_daily(daily_frame):
    """Build EGX weekly/monthly OHLCV bars from merged daily candles.

    EGX sessions normally run Sunday-Thursday. A weekly candle labelled Friday
    is complete once Thursday's session has passed; it must not be discarded
    merely because the calendar date is still inside the Friday-ending period.
    The current monthly candle remains excluded until the month's final EGX
    trading weekday has passed.
    """
    if daily_frame is None or not isinstance(daily_frame, pd.DataFrame) or daily_frame.empty:
        return pd.DataFrame(), pd.DataFrame()
    required = ["Open", "High", "Low", "Close"]
    if not all(c in daily_frame.columns for c in required):
        return pd.DataFrame(), pd.DataFrame()

    frame = daily_frame.copy()
    idx = pd.to_datetime(frame.index, errors="coerce")
    # Resampling timezone-aware and naive dates together is unsafe; candles are
    # session dates, so normalize them to timezone-naive calendar dates.
    try:
        if getattr(idx, "tz", None) is not None:
            idx = idx.tz_localize(None)
    except Exception:
        pass
    frame.index = idx
    frame = frame.loc[~frame.index.isna()].sort_index()
    if "Volume" not in frame.columns:
        frame["Volume"] = np.nan
    for col in required + ["Volume"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    frame = frame.dropna(subset=required)
    frame = frame[~frame.index.duplicated(keep="last")]
    if frame.empty:
        return pd.DataFrame(), pd.DataFrame()

    agg = {
        "Open": "first", "High": "max", "Low": "min", "Close": "last",
        "Volume": lambda x: x.sum(min_count=1)
    }
    weekly = frame.resample("W-FRI", label="right", closed="right").agg(agg).dropna(subset=required)
    monthly = frame.resample("ME", label="right", closed="right").agg(agg).dropna(subset=required)

    today = pd.Timestamp.now().normalize()
    last_daily_date = pd.Timestamp(frame.index[-1]).normalize()

    # Do not discard a completed EGX week on Friday/Saturday. Only suppress
    # the current week's partial bar while the market week is still underway.
    current_week_start = today - pd.Timedelta(days=(today.weekday() - 5) % 7)
    current_week_end = current_week_start + pd.Timedelta(days=6)
    current_week_label = current_week_end
    if (not weekly.empty and last_daily_date >= current_week_start
            and last_daily_date <= current_week_end and last_daily_date.weekday() < 3):
        if weekly.index[-1].normalize() == current_week_label.normalize():
            weekly = weekly.iloc[:-1]

    # EGX is closed Friday/Saturday. The month's final expected session is the
    # last Sunday-Thursday weekday on or before calendar month-end.
    month_end = today + pd.offsets.MonthEnd(0)
    while month_end.weekday() >= 4:  # Friday=4, Saturday=5
        month_end -= pd.Timedelta(days=1)
    if (not monthly.empty and last_daily_date.to_period("M") == today.to_period("M")
            and last_daily_date < month_end and monthly.index[-1].to_period("M") == today.to_period("M")):
        monthly = monthly.iloc[:-1]

    return weekly, monthly


with manual_main_tab:
    # Dedicated UI: manual entry and CSV/XLSX upload.
    manual_tab, manual_help_tab = st.tabs(["🩹 إضافة الشموع اليومية يدويًا / رفع ملف", "📘 تنسيق الملف وطريقة الاستخدام"])
    with manual_tab:
        st.subheader("استكمال الشموع اليومية الناقصة")
        st.caption("الشموع المحفوظة تُدمج مع بيانات المحرك الفني قبل التحليل، وتُستخدم تلقائيًا في آخر سعر لمدير المحفظة. الشمعة اليدوية لها الأولوية عند تكرار نفس السهم والتاريخ.")
        saved_manual = _manual_load_candles()
        manual_col1, manual_col2 = st.columns([1, 2])
        with manual_col1:
            manual_symbol = st.selectbox("السهم", EGX100, key="manual_candle_symbol")
            st.metric("عدد الشموع اليدوية المحفوظة", len(saved_manual))
        with manual_col2:
            st.markdown("**إدخال يدوي (تقدر تضيف شمعة أو شمعتين أو 3 أو أكثر)**")
            manual_template = pd.DataFrame([
                {"Date": "", "Open": None, "High": None, "Low": None, "Close": None, "Volume": None},
                {"Date": "", "Open": None, "High": None, "Low": None, "Close": None, "Volume": None},
                {"Date": "", "Open": None, "High": None, "Low": None, "Close": None, "Volume": None},
            ])
            manual_editor = st.data_editor(manual_template, num_rows="dynamic", use_container_width=True, key="manual_candle_editor", column_config={
                "Date": st.column_config.TextColumn("التاريخ YYYY-MM-DD", help="مثال: 2026-11-24"),
                "Open": st.column_config.NumberColumn("Open", min_value=0.0, format="%.4f"),
                "High": st.column_config.NumberColumn("High", min_value=0.0, format="%.4f"),
                "Low": st.column_config.NumberColumn("Low", min_value=0.0, format="%.4f"),
                "Close": st.column_config.NumberColumn("Close", min_value=0.0, format="%.4f"),
                "Volume": st.column_config.NumberColumn("Volume", min_value=0, format="%.0f"),
            })
            if st.button("💾 حفظ الشموع اليدوية", key="save_manual_candles", use_container_width=True):
                try:
                    entered = manual_editor.copy()
                    entered.insert(0, "Symbol", manual_symbol)
                    entered = entered[entered["Date"].astype(str).str.strip() != ""]
                    if entered.empty:
                        st.warning("أدخل بيانات شمعة واحدة على الأقل.")
                    else:
                        new_rows = _manual_normalize_candles(entered)
                        combined = pd.concat([saved_manual, new_rows], ignore_index=True)
                        saved_manual = _manual_save_candles(combined)
                        st.success(f"تم حفظ {len(new_rows)} شمعة. شغّل فحص الأسهم لتطبيقها على التحليل.")
                except Exception as exc:
                    st.error(f"تعذر حفظ الشموع: {exc}")
        st.markdown("---")
        st.markdown("**رفع ملف CSV أو Excel**")
        template_csv = _manual_empty_frame().to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ تنزيل قالب CSV الجاهز", template_csv, "manual_candles_template.csv", "text/csv", key="manual_candle_template_download")
        uploaded_candles = st.file_uploader("ارفع ملف الشموع", type=["csv", "xlsx", "xls"], key="manual_candle_upload")
        if uploaded_candles is not None:
            if st.button("📥 استيراد ودمج الملف", key="import_manual_candles", use_container_width=True):
                try:
                    if uploaded_candles.name.lower().endswith(".csv"):
                        try:
                            imported = pd.read_csv(uploaded_candles, encoding="utf-8-sig")
                        except UnicodeDecodeError:
                            uploaded_candles.seek(0)
                            imported = pd.read_csv(uploaded_candles, encoding="latin-1")
                    else:
                        imported = pd.read_excel(BytesIO(uploaded_candles.getvalue()))
                    imported = _manual_normalize_candles(imported)
                    if imported.empty:
                        st.warning("الملف لم يحتوِ على شموع صالحة.")
                    else:
                        saved_manual = _manual_save_candles(pd.concat([saved_manual, imported], ignore_index=True))
                        st.success(f"تم استيراد ودمج {len(imported)} شمعة. شغّل فحص الأسهم لتطبيقها.")
                except Exception as exc:
                    st.error(f"فشل استيراد الملف: {exc}")
        if not saved_manual.empty:
            st.markdown("**الشموع اليدوية المحفوظة حاليًا**")
            st.dataframe(saved_manual.sort_values(["Symbol", "Date"], ascending=[True, False]), use_container_width=True, hide_index=True)
            st.download_button("⬇️ تصدير نسخة احتياطية من الشموع اليدوية", saved_manual.to_csv(index=False).encode("utf-8-sig"), "manual_candles_backup.csv", "text/csv", key="manual_candle_backup_download")
            if st.button("🗑️ مسح كل الشموع اليدوية", key="clear_manual_candles"):
                _manual_save_candles(_manual_empty_frame())
                st.success("تم مسح ملف الشموع اليدوية.")

    with manual_help_tab:
        st.markdown("""
        **الأعمدة المطلوبة في CSV / Excel:** `Symbol`, `Date`, `Open`, `High`, `Low`, `Close`، و`Volume` اختياري.

        - مثال الرمز: `COMI.CA` أو `COMI` (سيُضاف `.CA` تلقائيًا).
        - التاريخ بصيغة `YYYY-MM-DD`.
        - كل صف يمثل شمعة يومية واحدة.
        - يمكن رفع عدة أسهم وعدة تواريخ في ملف واحد.
        - عند تكرار السهم والتاريخ، آخر قيمة مستوردة أو مدخلة هي المعتمدة.
        - بعد الحفظ أو الرفع اضغط **بدء فحص الأسهم** لتحديث التحليل الفني ومدير المحفظة.
        """)


# رسائل إرشادية في تبويبات المحركات قبل أول فحص.
with smart_pm_tab:
    st.info("مدير المراكز الذكي يعرض توصيات المراكز بعد تسجيل العمليات وتشغيل فحص الأسهم.")
with financial_tab:
    if not run_financial_scan:
        st.info("التحليل المالي متوقف افتراضيًا. فعّله من إعدادات الفحص الجانبية ثم شغّل فحص الأسهم.")
    else:
        st.info("تم تفعيل التحليل المالي. شغّل فحص الأسهم لتحديث القوائم والتقييمات.")

# =========================================================
# 🧪 DATA QUALITY
# =========================================================

def calculate_data_quality(df):

    if df is None or df.empty:

        return {
            "quality": 0.0,
            "missing": 100.0,
            "rows": 0
        }

    # Price quality is measured independently from volume coverage. Missing volume
    # must not make otherwise valid OHLC history look like a broken price series.
    required = ["Open", "High", "Low", "Close"]
    total_cells = len(df) * len(required)
    missing_cells = int(df[required].isna().sum().sum())

    missing_pct = (
        missing_cells /
        total_cells *
        100
        if total_cells > 0
        else 100
    )

    quality = max(
        0.0,
        100.0 - missing_pct
    )

    if len(df) < 50:

        quality *= len(df) / 50

    volume_missing = int(df["_volume_missing"].fillna(False).sum()) if "_volume_missing" in df.columns else int(df["Volume"].isna().sum())
    volume_nonfinite = int(df["_volume_nonfinite"].fillna(False).sum()) if "_volume_nonfinite" in df.columns else 0
    volume_zero = int(df["_volume_zero"].fillna(False).sum()) if "_volume_zero" in df.columns else int((pd.to_numeric(df["Volume"], errors="coerce") == 0).sum())
    volume_negative = int(df["_volume_negative"].fillna(False).sum()) if "_volume_negative" in df.columns else int((pd.to_numeric(df["Volume"], errors="coerce") < 0).sum())
    volume_values = pd.to_numeric(df["Volume"], errors="coerce")
    volume_valid = volume_values.gt(0) & np.isfinite(volume_values)
    volume_coverage = float(volume_valid.mean() * 100.0) if len(df) else 0.0
    return {
        "quality": round(quality, 2),
        "missing": round(missing_pct, 2),
        "rows": len(df),
        "volume_missing_rows": volume_missing,
        "volume_nonfinite_rows": volume_nonfinite,
        "volume_zero_rows": volume_zero,
        "volume_negative_rows": volume_negative,
        "volume_coverage_pct": round(volume_coverage, 2)
    }


# =========================================================
# 📊 ATR
# =========================================================

def atr(df, period=14):

    high = df["High"]
    low = df["Low"]
    close = df["Close"]

    tr = pd.concat(
        [
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ],
        axis=1
    ).max(axis=1)

    return tr.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()


# =========================================================
# 📊 ADX
# =========================================================

def adx(df, period=14):

    high = df["High"]
    low = df["Low"]
    close = df["Close"]

    plus_dm_raw = high.diff()
    minus_dm_raw = -low.diff()

    plus_dm = np.where(
        (plus_dm_raw > minus_dm_raw) &
        (plus_dm_raw > 0),
        plus_dm_raw,
        0.0
    )

    minus_dm = np.where(
        (minus_dm_raw > plus_dm_raw) &
        (minus_dm_raw > 0),
        minus_dm_raw,
        0.0
    )

    tr = pd.concat(
        [
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ],
        axis=1
    ).max(axis=1)

    atr_val = tr.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    plus_di = (
        100 *
        pd.Series(
            plus_dm,
            index=df.index
        ).ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()
        /
        (atr_val + 1e-9)
    )

    minus_di = (
        100 *
        pd.Series(
            minus_dm,
            index=df.index
        ).ewm(
            alpha=1 / period,
            adjust=False,
            min_periods=period
        ).mean()
        /
        (atr_val + 1e-9)
    )

    dx = (
        abs(
            plus_di -
            minus_di
        )
        /
        (
            plus_di +
            minus_di +
            1e-9
        )
    ) * 100

    return dx.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()


# =========================================================
# 📐 خطي Regression بسيط
# =========================================================

def linear_slope(series, window=10):

    if len(series) < window:
        return np.nan

    values = series.iloc[-window:].values.astype(float)

    if not np.all(np.isfinite(values)):
        return np.nan

    x = np.arange(window)

    try:

        slope = np.polyfit(
            x,
            values,
            1
        )[0]

        return float(slope)

    except Exception:

        return np.nan


# =========================================================
# 📈 TECHNICAL ENGINE
# =========================================================

def add_indicators(df):

    df = df.copy()

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return pd.DataFrame() if df is None else df

    # Short derived monthly histories (e.g. 12 months from one year of
    # daily candles) still provide a usable, explicitly non-EMA200 trend view.
    # Standard periods remain untouched whenever >= 30 bars are available.
    if len(df) < 30:
        if len(df) < 6 or not {"Open", "High", "Low", "Close"}.issubset(df.columns):
            return df
        close = pd.to_numeric(df["Close"], errors="coerce")
        span_fast = min(20, max(5, len(df) // 2))
        span_slow = min(50, max(span_fast + 2, len(df) - 1))
        df["ema20"] = close.ewm(span=span_fast, adjust=False, min_periods=span_fast).mean()
        df["ema50"] = close.ewm(span=span_slow, adjust=False, min_periods=span_slow).mean()
        rsi_window = min(14, max(5, len(df) // 2))
        df["rsi"] = ta.momentum.RSIIndicator(close=close, window=rsi_window).rsi()
        macd_fast = min(12, max(3, len(df) // 4))
        macd_slow = min(26, max(macd_fast + 2, len(df) // 2))
        macd_signal_window = min(9, max(3, len(df) // 4))
        macd_obj = ta.trend.MACD(close=close, window_slow=macd_slow, window_fast=macd_fast, window_sign=macd_signal_window)
        df["macd"] = macd_obj.macd()
        df["macd_signal"] = macd_obj.macd_signal()
        df["macd_hist"] = macd_obj.macd_diff()
        df["ema20_slope"] = df["ema20"].pct_change(3)
        df["ema200"] = np.nan
        df["ema200_complete"] = False
        return df

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    raw_volume = pd.to_numeric(df["Volume"], errors="coerce")
    vol = raw_volume.where(np.isfinite(raw_volume) & (raw_volume >= 0), np.nan)

    # =====================================================
    # EMA20
    # =====================================================

    df["ema20"] = close.ewm(
        span=20,
        adjust=False
    ).mean()

    # =====================================================
    # EMA50
    # =====================================================

    df["ema50"] = close.ewm(
        span=50,
        adjust=False
    ).mean()

    # =====================================================
    # EMA200
    #
    # مهم:
    # لا نعتبر EMA200 مكتملًا إلا بعد 200 شمعة
    # =====================================================

    if len(df) >= EMA200_REQUIRED_ROWS:

        df["ema200"] = close.ewm(
            span=200,
            adjust=False,
            min_periods=200
        ).mean()

        df["ema200_complete"] = True

    else:

        df["ema200"] = np.nan
        df["ema200_complete"] = False

    # =====================================================
    # RSI
    # =====================================================

    df["rsi"] = ta.momentum.RSIIndicator(
        close=close,
        window=14
    ).rsi()

    # =====================================================
    # MACD
    # =====================================================

    macd_obj = ta.trend.MACD(
        close=close,
        window_slow=26,
        window_fast=12,
        window_sign=9
    )

    df["macd"] = macd_obj.macd()

    df["macd_signal"] = (
        macd_obj.macd_signal()
    )

    df["macd_hist"] = (
        macd_obj.macd_diff()
    )

    # =====================================================
    # Volume MA
    # =====================================================

    df["vol_ma"] = vol.rolling(
        20,
        min_periods=10
    ).mean()

    # =====================================================
    # Volume Ratio
    # =====================================================

    df["volume_ratio"] = (
        vol / (df["vol_ma"] + 1e-9)
    ).where(vol > 0)

    # =====================================================
    # OBV
    # =====================================================

    try:

        df["obv"] = (
            ta.volume
            .OnBalanceVolumeIndicator(
                close=close,
                volume=vol
            )
            .on_balance_volume()
        )

        df["obv_ma"] = (
            df["obv"]
            .rolling(
                20,
                min_periods=10
            )
            .mean()
        )

        df["obv_slope"] = (
            df["obv"] -
            df["obv"].shift(5)
        )

    except Exception:

        df["obv"] = np.nan
        df["obv_ma"] = np.nan
        df["obv_slope"] = np.nan

    # =====================================================
    # MFI
    # =====================================================

    try:

        df["mfi"] = (
            ta.volume
            .MFIIndicator(
                high=high,
                low=low,
                close=close,
                volume=vol,
                window=14
            )
            .money_flow_index()
        )

    except Exception:

        df["mfi"] = np.nan

    # =====================================================
    # Stochastic RSI
    # =====================================================

    try:

        stoch = ta.momentum.StochRSIIndicator(
            close=close,
            window=14,
            smooth1=3,
            smooth2=3
        )

        df["stoch_rsi"] = (
            stoch.stochrsi()
        )

        df["stoch_rsi_k"] = (
            stoch.stochrsi_k()
        )

        df["stoch_rsi_d"] = (
            stoch.stochrsi_d()
        )

        df["stoch_rsi_k_slope"] = (
            df["stoch_rsi_k"] -
            df["stoch_rsi_k"].shift(1)
        )

    except Exception:

        df["stoch_rsi"] = np.nan
        df["stoch_rsi_k"] = np.nan
        df["stoch_rsi_d"] = np.nan
        df["stoch_rsi_k_slope"] = np.nan

    # =====================================================
    # VWAP
    # =====================================================

    try:

        typical_price = (
            high +
            low +
            close
        ) / 3

        # Daily OHLCV cannot produce true intraday/session VWAP. Keep two
        # clearly-labelled daily proxies and let the adaptive engine reconcile them.
        pv = (typical_price * vol).replace([np.inf, -np.inf], np.nan)
        valid_vol = vol.where(vol > 0, np.nan)
        cum_pv = pv.fillna(0).cumsum()
        cum_vol = valid_vol.fillna(0).cumsum()
        df["vwap_cumulative"] = cum_pv / cum_vol.replace(0, np.nan)

        roll_pv = (typical_price * valid_vol).rolling(20, min_periods=5).sum()
        roll_vol = valid_vol.rolling(20, min_periods=5).sum()
        df["vwap_rolling20"] = roll_pv / roll_vol.replace(0, np.nan)

        # Adaptive weighting: recent VWAP gets more weight when its 3-session
        # movement is stronger than the cumulative VWAP movement. Weight is
        # bounded to avoid one proxy dominating the decision.
        cum_mom = df["vwap_cumulative"].pct_change(3).replace([np.inf, -np.inf], np.nan).fillna(0).abs()
        roll_mom = df["vwap_rolling20"].pct_change(3).replace([np.inf, -np.inf], np.nan).fillna(0).abs()
        momentum_delta = ((roll_mom - cum_mom) * 20.0).clip(-0.15, 0.20)
        df["vwap_rolling_weight"] = (0.60 + momentum_delta).clip(0.45, 0.80)
        df["vwap_cumulative_weight"] = 1.0 - df["vwap_rolling_weight"]

        cum = df["vwap_cumulative"]
        roll = df["vwap_rolling20"]
        df["vwap"] = (
            cum * df["vwap_cumulative_weight"] +
            roll * df["vwap_rolling_weight"]
        )
        df["vwap_blended"] = df["vwap"]

        cum_price_side = close >= cum
        roll_price_side = close >= roll
        cum_slope_up = cum.diff(3) > 0
        roll_slope_up = roll.diff(3) > 0
        cum_score = 50.0 + 25.0 * (cum_price_side.astype(float) * 2.0 - 1.0) + 25.0 * (cum_slope_up.astype(float) * 2.0 - 1.0)
        roll_score = 50.0 + 25.0 * (roll_price_side.astype(float) * 2.0 - 1.0) + 25.0 * (roll_slope_up.astype(float) * 2.0 - 1.0)
        raw_score = cum_score * df["vwap_cumulative_weight"] + roll_score * df["vwap_rolling_weight"]
        df["vwap_conflict"] = (cum_price_side != roll_price_side) | (cum_slope_up != roll_slope_up)
        # Conflict reduces conviction toward neutral; it never fabricates a buy/sell.
        df["vwap_signal_score"] = (50.0 + (raw_score - 50.0) * np.where(df["vwap_conflict"], 0.65, 1.0)).clip(0, 100)
        df["vwap_state"] = np.select(
            [df["vwap_conflict"], df["vwap_signal_score"] >= 65, df["vwap_signal_score"] <= 35],
            ["تعارض — انتظار", "إيجابي", "سلبي"],
            default="محايد"
        )
        df["vwap_method"] = "Adaptive Cumulative + Rolling 20-session (daily OHLCV proxy; not intraday VWAP)"

        df["vwap_distance"] = (close - df["vwap"]) / (close.abs() + 1e-9)

    except Exception:

        for _col in ("vwap", "vwap_blended", "vwap_cumulative", "vwap_rolling20", "vwap_distance", "vwap_signal_score", "vwap_rolling_weight", "vwap_cumulative_weight"):
            df[_col] = np.nan
        df["vwap_conflict"] = False
        df["vwap_state"] = "غير متاح"
        df["vwap_method"] = "غير متاح"

    # =====================================================
    # ATR
    # =====================================================

    df["atr"] = atr(
        df,
        14
    )

    df["atr_pct"] = (
        df["atr"] /
        (close + 1e-9)
    )

    # =====================================================
    # ADX
    # =====================================================

    df["adx"] = adx(
        df,
        14
    )

    # =====================================================
    # Support / Resistance
    # =====================================================

    df["support"] = (
        low
        .rolling(
            20,
            min_periods=10
        )
        .min()
    )

    df["resistance"] = (
        high
        .rolling(
            20,
            min_periods=10
        )
        .max()
    )

    # =====================================================
    # Previous Support / Resistance
    # =====================================================

    df["previous_support"] = (
        low
        .rolling(
            20,
            min_periods=10
        )
        .min()
        .shift(1)
    )

    df["previous_resistance"] = (
        high
        .rolling(
            20,
            min_periods=10
        )
        .max()
        .shift(1)
    )

    # =====================================================
    # Swing High / Swing Low
    #
    # نستخدم مستويات تاريخية حقيقية داخل النوافذ
    # =====================================================

    df["swing_high_20"] = (
        high
        .rolling(
            20,
            min_periods=10
        )
        .max()
        .shift(1)
    )

    df["swing_low_20"] = (
        low
        .rolling(
            20,
            min_periods=10
        )
        .min()
        .shift(1)
    )

    df["swing_high_60"] = (
        high
        .rolling(
            60,
            min_periods=20
        )
        .max()
        .shift(1)
    )

    df["swing_low_60"] = (
        low
        .rolling(
            60,
            min_periods=20
        )
        .min()
        .shift(1)
    )

    # =====================================================
    # Fibonacci
    # =====================================================

    swing_high = (
        high
        .rolling(
            60,
            min_periods=20
        )
        .max()
    )

    swing_low = (
        low
        .rolling(
            60,
            min_periods=20
        )
        .min()
    )

    fib_range = (
        swing_high -
        swing_low
    )

    df["fib_236"] = (
        swing_high -
        fib_range * 0.236
    )

    df["fib_382"] = (
        swing_high -
        fib_range * 0.382
    )

    df["fib_500"] = (
        swing_high -
        fib_range * 0.500
    )

    df["fib_618"] = (
        swing_high -
        fib_range * 0.618
    )

    df["fib_786"] = (
        swing_high -
        fib_range * 0.786
    )

    # =====================================================
    # Fibonacci Extensions
    # =====================================================

    df["fib_ext_1272"] = (
        swing_low +
        fib_range * 1.272
    )

    df["fib_ext_1618"] = (
        swing_low +
        fib_range * 1.618
    )

    df["fib_ext_2000"] = (
        swing_low +
        fib_range * 2.000
    )

    # =====================================================
    # Trend Slope
    # =====================================================

    df["ema20_slope"] = (
        df["ema20"] -
        df["ema20"].shift(5)
    ) / (
        df["Close"] + 1e-9
    )

    df["ema50_slope"] = (
        df["ema50"] -
        df["ema50"].shift(5)
    ) / (
        df["Close"] + 1e-9
    )

    # =====================================================
    # Candle Body
    # =====================================================

    candle_range = (
        high -
        low
    ).replace(
        0,
        np.nan
    )

    df["body_pct"] = (
        abs(
            close -
            df["Open"]
        ) /
        candle_range
    )

    df["bullish_candle"] = (
        close >
        df["Open"]
    )

    # =====================================================
    # ATR مناسب للاختراق
    # =====================================================

    df["atr_expansion"] = (
        df["atr"] /
        (
            df["atr"]
            .rolling(
                20,
                min_periods=10
            )
            .mean()
            +
            1e-9
        )
    )

    # =====================================================
    # Breakout متقدم
    # =====================================================

    previous_resistance = (
        high
        .rolling(
            20,
            min_periods=10
        )
        .max()
        .shift(1)
    )

    close_above_resistance = (
        close >
        previous_resistance
    )

    breakout_volume = (
        df["volume_ratio"] >= 1.30
    )

    breakout_volume_strong = (
        df["volume_ratio"] >= 1.50
    )

    atr_is_healthy = (
        df["atr_pct"] >= 0.015
    )

    atr_not_extreme = (
        df["atr_pct"] <= 0.12
    )

    candle_quality = (
        df["body_pct"] >= 0.45
    )

    bullish_candle = (
        df["bullish_candle"]
    )

    trend_breakout = (
        (
            close > df["ema20"]
        ) &
        (
            df["ema20"] > df["ema50"]
        )
    )

    close_location = ((close - low) / (high - low).replace(0, np.nan)).clip(0, 1)
    upper_wick_ratio = (high - np.maximum(close, df["Open"])) / (high - low).replace(0, np.nan)
    df["breakout_false_risk"] = (
        (close_above_resistance) &
        ((close_location < 0.55) | (upper_wick_ratio > 0.45) | (df["volume_ratio"] < 1.10))
    )
    df["breakout_confirmed"] = (
        close_above_resistance & breakout_volume_strong & atr_is_healthy &
        atr_not_extreme & candle_quality & bullish_candle & trend_breakout &
        (close_location >= 0.65) & (~df["breakout_false_risk"])
    )
    # التوافق: breakout أصبح مرادفًا للاختراق المؤكد وليس مجرد تجاوز المقاومة.
    df["breakout"] = df["breakout_confirmed"]

    # =====================================================
    # Pullback متقدم
    # =====================================================

    distance_ema20 = (
        abs(
            close -
            df["ema20"]
        ) /
        (close + 1e-9)
    )

    distance_ema50 = (
        abs(
            close -
            df["ema50"]
        ) /
        (close + 1e-9)
    )

    near_ema20 = (
        distance_ema20 <= 0.025
    )

    near_ema50 = (
        distance_ema50 <= 0.035
    )

    trend_bullish = (
        (close > df["ema50"]) &
        (df["ema20"] > df["ema50"]) &
        (df["ema20_slope"] > 0)
    )

    support_near = (
        (
            abs(
                close -
                df["previous_support"]
            ) /
            (close + 1e-9)
        ) <= 0.04
    )

    fib_support_near = (
        (
            (
                abs(close - df["fib_382"]) /
                (close + 1e-9)
            ) <= 0.025
        )
        |
        (
            (
                abs(close - df["fib_500"]) /
                (close + 1e-9)
            ) <= 0.025
        )
        |
        (
            (
                abs(close - df["fib_618"]) /
                (close + 1e-9)
            ) <= 0.025
        )
    )

    # انخفاض ضغط البيع:
    # حجم البيع الحالي ليس أعلى بشكل حاد
    # والسهم لا يغلق بالقرب من قاع الشمعة
    close_location = (
        close -
        low
    ) / (
        candle_range +
        1e-9
    )

    selling_pressure_reduced = (
        (
            df["volume_ratio"] <= 1.30
        ) &
        (
            close_location >= 0.45
        )
    )

    bullish_confirmation = (
        (
            bullish_candle &
            (
                body := df["body_pct"]
            ).ge(0.35)
        )
        |
        (
            close >
            df["ema20"]
        )
    )

    pullback_score = (
        trend_bullish.astype(int) * 2 +
        (
            near_ema20 |
            near_ema50
        ).astype(int) * 2 +
        support_near.astype(int) +
        fib_support_near.astype(int) +
        selling_pressure_reduced.astype(int) +
        bullish_confirmation.astype(int)
    )

    df["pullback_quality_score"] = (
        pullback_score
    )

    df["pullback"] = (
        (
            pullback_score >= 6
        ) &
        trend_bullish
    )

    # =====================================================
    # Confirmed Swing Engine - no look-ahead at decision time
    # Pivot is only considered confirmed after PIVOT_RADIUS candles
    # =====================================================
    w = PIVOT_RADIUS * 2 + 1
    ph_candidate = high.eq(high.rolling(w, center=True, min_periods=w).max())
    pl_candidate = low.eq(low.rolling(w, center=True, min_periods=w).min())

    df["confirmed_swing_high_raw"] = high.where(ph_candidate).shift(PIVOT_RADIUS)
    df["confirmed_swing_low_raw"] = low.where(pl_candidate).shift(PIVOT_RADIUS)
    df["confirmed_swing_high"] = df["confirmed_swing_high_raw"].ffill()
    df["confirmed_swing_low"] = df["confirmed_swing_low_raw"].ffill()

    # Last confirmed pivot timestamps, also shifted by confirmation delay.
    idx_num = pd.Series(np.arange(len(df), dtype=float), index=df.index)
    df["confirmed_high_idx"] = idx_num.where(ph_candidate).shift(PIVOT_RADIUS).ffill()
    df["confirmed_low_idx"] = idx_num.where(pl_candidate).shift(PIVOT_RADIUS).ffill()

    # =====================================================
    # Confirmed Fibonacci - based on the latest confirmed impulse
    # =====================================================
    bull_leg = (
        df["confirmed_low_idx"].notna() &
        df["confirmed_high_idx"].notna() &
        (df["confirmed_low_idx"] < df["confirmed_high_idx"])
    )
    fib_hi = df["confirmed_swing_high"]
    fib_lo = df["confirmed_swing_low"]
    fib_range_confirmed = (fib_hi - fib_lo).where(bull_leg)

    for ratio, col in [(0.236, "fib_236"), (0.382, "fib_382"), (0.500, "fib_500"), (0.618, "fib_618"), (0.786, "fib_786")]:
        df[col] = (fib_hi - fib_range_confirmed * ratio).where(fib_range_confirmed > 0)

    # Bullish extensions are measured from confirmed low -> confirmed high.
    df["fib_ext_1272"] = (fib_hi + fib_range_confirmed * 0.272).where(fib_range_confirmed > 0)
    df["fib_ext_1618"] = (fib_hi + fib_range_confirmed * 0.618).where(fib_range_confirmed > 0)
    df["fib_ext_2000"] = (fib_hi + fib_range_confirmed * 1.000).where(fib_range_confirmed > 0)

    # =====================================================
    # Liquidity Engine: EGP turnover, not raw share volume
    # =====================================================
    df["turnover"] = close * vol
    df["turnover_ma20"] = df["turnover"].rolling(LIQUIDITY_LOOKBACK, min_periods=10).median()
    df["liquidity_ratio"] = df["turnover"] / (df["turnover_ma20"] + 1e-9)

    # Relative strength is computed later against the EGX cross-sectional proxy.
    df["return_20d"] = close.pct_change(RS_LOOKBACK)

    return df


# =========================================================
# 🧠 MARKET REGIME
# =========================================================

def market_regime(last):

    score = 0

    checks = [
        (
            np.isfinite(last.get("ema200", np.nan)) and
            last["Close"] > last["ema200"]
        ),
        last["ema20"] > last["ema50"],
        (
            np.isfinite(last.get("ema200", np.nan)) and
            last["ema50"] > last["ema200"]
        ),
        last["macd"] > last["macd_signal"],
        last["rsi"] > 50,
        last["adx"] > 20
    ]

    score = sum(checks)

    if score >= 6:
        return "🚀 قوي جداً"

    elif score >= 4:
        return "🟢 صعود"

    elif score >= 3:
        return "🟡 محايد"

    else:
        return "🔴 هبوط"


# =========================================================
# 📊 TIMEFRAME SCORE
# =========================================================

def timeframe_score(df):

    if df is None or df.empty:
        return 0

    last = df.iloc[-1]

    score = 0

    if (
        np.isfinite(last.get("ema200", np.nan)) and
        last["Close"] > last["ema200"]
    ):
        score += 25

    if last["ema20"] > last["ema50"]:
        score += 20

    if (
        np.isfinite(last.get("ema200", np.nan)) and
        last["ema50"] > last["ema200"]
    ):
        score += 20

    if last["macd"] > last["macd_signal"]:
        score += 15

    if last["rsi"] > 50:
        score += 10

    if last["ema20_slope"] > 0:
        score += 10

    # لا نعطي Score EMA200 كامل إذا غير مكتمل
    if not bool(last.get("ema200_complete", False)):
        score = min(
            score,
            55
        )

    return score


def calculate_rsi_divergence(df, lookback=60):
    """اكتشاف Divergence محافظ باستخدام آخر قاعين/قمتين محليتين مؤكدتين."""
    out = {"type": "لا يوجد", "bullish": False, "bearish": False, "strength": 0.0}
    if df is None or len(df) < 20 or not {"Close", "rsi"}.issubset(df.columns):
        return out
    x = df.tail(max(lookback, 20)).copy()
    close = pd.to_numeric(x["Close"], errors="coerce")
    rsi = pd.to_numeric(x["rsi"], errors="coerce")
    lows = [i for i in range(2, len(x)-2) if close.iloc[i] <= close.iloc[i-1] and close.iloc[i] <= close.iloc[i-2] and close.iloc[i] < close.iloc[i+1] and close.iloc[i] < close.iloc[i+2]]
    highs = [i for i in range(2, len(x)-2) if close.iloc[i] >= close.iloc[i-1] and close.iloc[i] >= close.iloc[i-2] and close.iloc[i] > close.iloc[i+1] and close.iloc[i] > close.iloc[i+2]]
    if len(lows) >= 2:
        a,b=lows[-2:]; p1,p2=close.iloc[a],close.iloc[b]; r1,r2=rsi.iloc[a],rsi.iloc[b]
        if np.isfinite([p1,p2,r1,r2]).all() and p2 < p1 and r2 > r1 + 2:
            out.update({"type":"دايفرجنس إيجابي", "bullish":True, "strength":float(min(100, abs((r2-r1)*3)))})
    if len(highs) >= 2:
        a,b=highs[-2:]; p1,p2=close.iloc[a],close.iloc[b]; r1,r2=rsi.iloc[a],rsi.iloc[b]
        if np.isfinite([p1,p2,r1,r2]).all() and p2 > p1 and r2 < r1 - 2:
            out.update({"type":"دايفرجنس سلبي", "bearish":True, "strength":float(min(100, abs((r1-r2)*3)))})
    return out

def calculate_liquidity_quality(last):
    """درجة جودة السيولة؛ لا تُصدر درجة تنفيذ إذا كانت شمعة الحجم الأخيرة غير صالحة."""
    raw_volume = _smf_safe_float(last.get("Volume", np.nan))
    invalid_flags = any(bool(last.get(k, False)) for k in ["_volume_missing", "_volume_nonfinite", "_volume_negative"])
    if not np.isfinite(raw_volume) or raw_volume <= 0 or invalid_flags:
        return np.nan, "بيانات السيولة غير متاحة / حجم آخر شمعة غير صالح"
    vr = _smf_safe_float(last.get("volume_ratio", np.nan))
    mfi = _smf_safe_float(last.get("mfi", np.nan))
    obv_slope = _smf_safe_float(last.get("obv_slope", np.nan))
    parts=[]
    if np.isfinite(vr): parts.append((float(np.clip((vr-0.5)/1.5*100,0,100)), 40))
    if np.isfinite(mfi): parts.append((float(np.clip((mfi-20)/60*100,0,100)), 30))
    if np.isfinite(obv_slope): parts.append((75.0 if obv_slope>0 else 25.0, 30))
    score=sum(v*w for v,w in parts)/sum(w for _,w in parts) if parts else np.nan
    state="تدفق داخل" if np.isfinite(score) and score>=65 else ("تدفق خارج" if np.isfinite(score) and score<=35 else "متوازن / غير حاسم")
    return score,state

# =========================================================
# 📊 TREND ALIGNMENT
# =========================================================

def trend_alignment_score(
    df_d,
    df_w,
    df_m,
    daily_score=None,
    weekly_score=None,
    monthly_score=None
):

    daily_score = timeframe_score(df_d) if daily_score is None else daily_score
    weekly_score = timeframe_score(df_w) if weekly_score is None else weekly_score
    monthly_score = timeframe_score(df_m) if monthly_score is None else monthly_score

    alignment = (
        daily_score * 0.40 +
        weekly_score * 0.35 +
        monthly_score * 0.25
    )

    return min(
        100,
        max(
            0,
            alignment
        )
    )


# =========================================================
# 🎯 حساب Pullback Entry
# =========================================================

def calculate_pullback_entry(df_d):
    last = df_d.iloc[-1]
    close = float(last["Close"])
    atr_val = float(last.get("atr", close * 0.03))
    if not np.isfinite(atr_val) or atr_val <= 0:
        atr_val = close * 0.03

    levels = []
    candidates = [
        ("Confirmed Support", last.get("previous_support", np.nan)),
        ("Confirmed Swing Low", last.get("confirmed_swing_low", np.nan)),
        ("EMA20", last.get("ema20", np.nan)),
        ("EMA50", last.get("ema50", np.nan)),
        ("Fib 38.2%", last.get("fib_382", np.nan)),
        ("Fib 50%", last.get("fib_500", np.nan)),
        ("Fib 61.8%", last.get("fib_618", np.nan)),
    ]
    for name, level in candidates:
        try:
            level = float(level)
            if np.isfinite(level) and level > 0 and level <= close:
                levels.append((name, level))
        except Exception:
            pass

    if not levels:
        return close, "لا توجد منطقة Pullback مؤكدة أسفل السعر"

    max_distance = max(atr_val * 1.5, close * 0.06)
    nearby = [x for x in levels if close - x[1] <= max_distance]
    if not nearby:
        return close, "لا يوجد Pullback قريب بما يكفي؛ انتظار تأكيد سعري"

    # Prefer the strongest structural level when several levels are close.
    priority = {"Confirmed Support": 1, "Confirmed Swing Low": 2, "Fib 61.8%": 3, "Fib 50%": 4, "Fib 38.2%": 5, "EMA50": 6, "EMA20": 7}
    name, price = min(nearby, key=lambda x: (priority.get(x[0], 99), abs(close-x[1])))
    return float(price), f"منطقة {name} مؤكدة + مسافة Pullback ضمن {max_distance/close*100:.1f}%"



# =========================================================
# 🎯 Entry Engine
# =========================================================

def determine_entry(
    df_d,
    alignment
):

    last = df_d.iloc[-1]

    market_price = float(
        last["Close"]
    )

    previous_resistance = float(
        last.get(
            "previous_resistance",
            np.nan
        )
    )

    ema20 = float(
        last["ema20"]
    )

    ema50 = float(
        last["ema50"]
    )

    breakout = bool(
        last.get(
            "breakout",
            False
        )
    )

    pullback = bool(
        last.get(
            "pullback",
            False
        )
    )

    volume_ratio = float(
        last["volume_ratio"]
    )

    atr_pct = float(
        last["atr_pct"]
    )

    body_pct = float(
        last.get(
            "body_pct",
            0
        )
    )

    # =====================================================
    # 1️⃣ Breakout
    # =====================================================

    if (
        breakout and
        np.isfinite(previous_resistance) and
        market_price > previous_resistance and
        volume_ratio >= 1.5 and
        0.015 <= atr_pct <= 0.12 and
        body_pct >= 0.45 and
        alignment >= 60
    ):

        return {
            "type": "دخول اختراق",
            "price": market_price,
            "reason": (
                "اختراق مقاومة سابقة + حجم قوي + "
                "شمعة اختراق جيدة + ATR مناسب + "
                "Trend Alignment قوي"
            )
        }

    # =====================================================
    # 2️⃣ Professional Pullback
    # =====================================================

    bounce_confirmed = support_bounce_confirmation(df_d)
    if (
        (pullback or bounce_confirmed) and
        ema20 > ema50 and
        alignment >= 55
    ):

        pullback_price, pullback_reason = (
            calculate_pullback_entry(
                df_d
            )
        )

        return {
            "type": "دخول ارتداد دعم مؤكد" if bounce_confirmed else "دخول عند Pullback",
            "price": market_price if bounce_confirmed else pullback_price,
            "reason": (
                "لمس دعم سابق ضمن نطاق ATR + إغلاق أعلى الدعم وفوق الافتتاح + حجم غير ضعيف | "
                if bounce_confirmed else
                "اتجاه صاعد + منطقة دعم/EMA/Fibonacci + انخفاض ضغط البيع + تأكيد سعري | "
            ) + pullback_reason
        }

    # =====================================================
    # 3️⃣ Immediate
    # =====================================================

    if (
        market_price > ema20 and
        market_price > ema50 and
        last["rsi"] >= 50 and
        last["macd"] > last["macd_signal"] and
        float(last.get("vwap_signal_score", 50)) >= 60 and
        not bool(last.get("vwap_conflict", False)) and
        volume_ratio >= 1.0 and
        alignment >= 50
    ):

        return {
            "type": "دخول فوري",
            "price": market_price,
            "reason": (
                "السعر فوق EMA20/50 وVWAP + "
                "RSI إيجابي + MACD إيجابي + "
                "حجم مقبول + Trend Alignment"
            )
        }

    # =====================================================
    # 4️⃣ Confirmation
    # =====================================================

    return {
        "type": "انتظار تأكيد",
        "price": market_price,
        "reason": (
            "لا توجد حاليًا شروط كافية "
            "لدخول اختراق أو Pullback أو دخول فوري"
        )
    }


# =========================================================
# 🎯 TARGET ENGINE HELPERS
# =========================================================

def add_target_level(
    levels,
    price,
    reason,
    category
):

    try:

        price = float(price)

        if (
            np.isfinite(price) and
            price > 0
        ):

            levels.append({
                "price": price,
                "reason": reason,
                "category": category
            })

    except Exception:
        pass


def deduplicate_levels(
    levels,
    tolerance
):

    if not levels:
        return []

    levels = sorted(
        levels,
        key=lambda x: x["price"]
    )

    result = []

    for level in levels:

        if not result:

            result.append(level)

        else:

            previous = result[-1]

            relative_gap = (
                abs(
                    level["price"] -
                    previous["price"]
                )
                /
                max(
                    previous["price"],
                    1e-9
                )
            )

            if relative_gap >= tolerance:

                result.append(level)

            else:

                # نحتفظ بالأعلى أولوية
                priority = {
                    "Resistance": 1,
                    "Swing High": 2,
                    "Weekly": 3,
                    "Monthly": 4,
                    "Fibonacci": 5,
                    "ATR": 6
                }

                old_priority = priority.get(
                    previous["category"],
                    99
                )

                new_priority = priority.get(
                    level["category"],
                    99
                )

                if new_priority < old_priority:

                    result[-1] = level

    return result


# =========================================================
# 🛡️ PROFESSIONAL RISK & TARGET ENGINE
# =========================================================

def calculate_risk_engine(df_d, entry, capital, risk_percent, df_w=None, df_m=None, max_position_pct=DEFAULT_MAX_POSITION_PCT, commission_pct=DEFAULT_COMMISSION_PCT, slippage_pct=DEFAULT_SLIPPAGE_PCT):
    last = df_d.iloc[-1]
    support = float(last.get("previous_support", np.nan))
    atr_val = float(last.get("atr", np.nan))
    if not np.isfinite(atr_val) or atr_val <= 0:
        atr_val = entry * 0.03

    bullish = bool(last.get("ema20", entry) > last.get("ema50", entry))
    # الوقف الهيكلي يُبنى أسفل أقرب دعم صالح؛ ATR احتياطي فقط عند غياب الدعم.
    structural_stops = []
    for level in [support, last.get("confirmed_swing_low", np.nan)]:
        try:
            level = float(level)
            if np.isfinite(level) and 0 < level < entry:
                structural_stops.append(level - atr_val * 0.20)
        except Exception:
            pass
    if structural_stops:
        structural_stop = max(structural_stops)
        minimum_buffer = max(atr_val * 0.50, entry * 0.005)
        stop = min(structural_stop, entry - minimum_buffer)
    else:
        stop = entry - atr_val * (1.5 if bullish else 1.2)
    if not np.isfinite(stop) or stop <= 0 or stop >= entry:
        stop = entry * 0.95

    # مخاطرة السهم تشمل تكلفة الدخول والخروج التقديرية (عمولة + انزلاق لكل جانب).
    risk_per_share = entry - stop
    if risk_per_share <= 0 or not np.isfinite(risk_per_share):
        risk_per_share = entry * 0.03
        stop = entry - risk_per_share
    friction_rate = max(0.0, float(commission_pct)) / 100.0 * 2.0 + max(0.0, float(slippage_pct)) / 100.0 * 2.0
    execution_cost_per_share = entry * friction_rate
    effective_risk_per_share = risk_per_share + execution_cost_per_share
    risk_pct_actual = effective_risk_per_share / entry
    safe_capital = max(0.0, float(capital))
    safe_risk_pct = float(np.clip(float(risk_percent), 0.0, 10.0))
    allowed_loss = safe_capital * safe_risk_pct / 100.0
    position_size_by_risk = allowed_loss / effective_risk_per_share if effective_risk_per_share > 0 else 0.0
    try:
        safe_max_position_pct = float(np.clip(float(max_position_pct), 1.0, 100.0))
    except Exception:
        safe_max_position_pct = DEFAULT_MAX_POSITION_PCT
    max_position_value = safe_capital * (safe_max_position_pct / 100.0)
    position_size_by_cap = max_position_value / entry if entry > 0 else 0.0
    # الأسهم المصرية عادةً تُنفذ بوحدات صحيحة؛ لا نُظهر كسور أسهم قابلة للتنفيذ.
    position_size = float(max(0, np.floor(min(position_size_by_risk, position_size_by_cap))))
    position_value = position_size * entry

    # =====================================================
    # Target Engine: STRUCTURAL ONLY. No ATR-generated/fake targets.
    # =====================================================
    levels = []
    def add(price, reason, category):
        try:
            price = float(price)
            if np.isfinite(price) and price > entry:
                levels.append({"price": price, "reason": reason, "category": category})
        except Exception:
            pass

    add(last.get("previous_resistance", np.nan), "المقاومة اليومية السابقة", "Resistance")
    add(last.get("resistance", np.nan), "المقاومة اليومية الحالية", "Resistance")
    add(last.get("confirmed_swing_high", np.nan), "آخر Swing High مؤكد", "Swing High")

    for col, reason, cat in [
        ("fib_ext_1272", "Fibonacci Extension 127.2% مبني على Swing مؤكد", "Fibonacci"),
        ("fib_ext_1618", "Fibonacci Extension 161.8% مبني على Swing مؤكد", "Fibonacci"),
        ("fib_ext_2000", "Fibonacci Extension 200% مبني على Swing مؤكد", "Fibonacci"),
    ]:
        add(last.get(col, np.nan), reason, cat)

    if df_w is not None and not df_w.empty:
        try:
            w_high = df_w["High"].rolling(20, min_periods=10).max().shift(1).iloc[-1]
            add(w_high, "مقاومة Weekly سابقة", "Weekly")
        except Exception:
            pass
    if df_m is not None and not df_m.empty:
        try:
            m_high = df_m["High"].rolling(12, min_periods=6).max().shift(1).iloc[-1]
            add(m_high, "مقاومة Monthly سابقة", "Monthly")
        except Exception:
            pass

    priority = {"Resistance":1, "Swing High":2, "Weekly":3, "Monthly":4, "Fibonacci":5}
    levels.sort(key=lambda x: x["price"])
    dedup=[]
    for x in levels:
        if not dedup or abs(x["price"]-dedup[-1]["price"])/max(dedup[-1]["price"],1e-9) >= 0.008:
            dedup.append(x)
        elif priority.get(x["category"],99) < priority.get(dedup[-1]["category"],99):
            dedup[-1]=x

    min_gap = max(atr_val * 0.40, entry * 0.012)
    selected=[]
    for x in dedup:
        if not selected or x["price"] >= selected[-1]["price"] + min_gap:
            selected.append(x)
        if len(selected) >= 4:
            break

    # Do NOT fabricate missing targets.
    while len(selected) < 4:
        selected.append({"price": np.nan, "reason": "لا يوجد مستوى سعري هيكلي موثوق كافٍ", "category": "غير متاح"})

    prices=[x["price"] for x in selected]
    profits=[((p-entry)/entry*100) if np.isfinite(p) else np.nan for p in prices]
    rr=[((p-entry)/risk_per_share) if np.isfinite(p) else np.nan for p in prices]
    points={"Resistance":1.0,"Swing High":0.95,"Weekly":0.9,"Monthly":0.9,"Fibonacci":0.8,"غير متاح":0.0}
    target_quality=float(np.mean([points.get(x["category"],0.0) for x in selected])*100)

    structural_count=sum(np.isfinite(prices))
    return {
        "entry": float(entry), "stop": float(stop),
        "tp1": float(prices[0]) if np.isfinite(prices[0]) else np.nan,
        "tp2": float(prices[1]) if np.isfinite(prices[1]) else np.nan,
        "tp3": float(prices[2]) if np.isfinite(prices[2]) else np.nan,
        "tp4": float(prices[3]) if np.isfinite(prices[3]) else np.nan,
        "tp1_profit_pct": float(profits[0]) if np.isfinite(profits[0]) else np.nan,
        "tp2_profit_pct": float(profits[1]) if np.isfinite(profits[1]) else np.nan,
        "tp3_profit_pct": float(profits[2]) if np.isfinite(profits[2]) else np.nan,
        "tp4_profit_pct": float(profits[3]) if np.isfinite(profits[3]) else np.nan,
        "tp1_reason": selected[0]["reason"], "tp2_reason": selected[1]["reason"], "tp3_reason": selected[2]["reason"], "tp4_reason": selected[3]["reason"],
        "tp1_category": selected[0]["category"], "tp2_category": selected[1]["category"], "tp3_category": selected[2]["category"], "tp4_category": selected[3]["category"],
        "rr1": float(rr[0]) if np.isfinite(rr[0]) else np.nan, "rr2": float(rr[1]) if np.isfinite(rr[1]) else np.nan, "rr3": float(rr[2]) if np.isfinite(rr[2]) else np.nan, "rr4": float(rr[3]) if np.isfinite(rr[3]) else np.nan,
        "target_quality": target_quality, "risk_pct": float(risk_pct_actual*100),
        "position_size": float(position_size), "position_value": float(position_value),
        "allowed_loss": float(allowed_loss), "effective_risk_per_share": float(effective_risk_per_share),
        "max_position_pct_applied": float(safe_max_position_pct),
        "structural_target_count": structural_count
    }



# =========================================================
# 🧠 CONFIDENCE ENGINE
# =========================================================

def ai_confidence(
    last_d,
    last_w,
    last_m,
    alignment,
    data_quality
):

    score = 0
    total = 13

    if (
        np.isfinite(last_d.get("ema200", np.nan)) and
        last_d["Close"] > last_d["ema200"]
    ):
        score += 1

    if (
        np.isfinite(last_w.get("ema200", np.nan)) and
        last_w["Close"] > last_w["ema200"]
    ):
        score += 1

    if (
        np.isfinite(last_m.get("ema200", np.nan)) and
        last_m["Close"] > last_m["ema200"]
    ):
        score += 1

    if last_d["macd"] > last_d["macd_signal"]:
        score += 1

    if 45 < last_d["rsi"] < 70:
        score += 1

    if last_d["volume_ratio"] > 1:
        score += 1

    if last_d["adx"] > 20:
        score += 1

    if 40 < last_d["mfi"] < 80:
        score += 1

    if (
        np.isfinite(last_d["obv"]) and
        np.isfinite(last_d["obv_ma"]) and
        last_d["obv"] > last_d["obv_ma"]
    ):
        score += 1

    if (
        np.isfinite(last_d["stoch_rsi_k"]) and
        np.isfinite(last_d["stoch_rsi_d"]) and
        last_d["stoch_rsi_k"] >
        last_d["stoch_rsi_d"]
    ):
        score += 1

    if (
        np.isfinite(last_d.get("vwap", np.nan)) and
        float(last_d.get("vwap_signal_score", 50)) >= 60 and
        not bool(last_d.get("vwap_conflict", False))
    ):
        score += 1

    if alignment >= 60:
        score += 1

    if data_quality >= 90:
        score += 1

    return score / total


# =========================================================
# 🧠 CONFIDENCE TARGET MODEL
# =========================================================

def estimate_probabilities(
    base_conf,
    rr1,
    rr2,
    rr3,
    rr4,
    alignment,
    adx_val
):

    trend_factor = (
        alignment /
        100
    )

    momentum_factor = min(
        1.0,
        max(
            0.5,
            adx_val / 35
        )
    )

    base = (
        base_conf * 0.60 +
        trend_factor * 0.25 +
        momentum_factor * 0.15
    )

    tp1 = base

    if rr1 >= 2:
        tp1 += 0.05

    elif rr1 < 1.2:
        tp1 -= 0.10

    tp1 = min(
        0.90,
        max(
            0.20,
            tp1
        )
    )

    tp2 = tp1 * 0.82

    if rr2 >= 2:
        tp2 += 0.03

    elif rr2 < 1.5:
        tp2 -= 0.05

    tp2 = min(
        0.82,
        max(
            0.15,
            tp2
        )
    )

    tp3 = tp2 * 0.78

    if rr3 >= 2.5:
        tp3 += 0.03

    elif rr3 < 2:
        tp3 -= 0.05

    tp3 = min(
        0.75,
        max(
            0.10,
            tp3
        )
    )

    tp4 = tp3 * 0.72

    if rr4 >= 3:
        tp4 += 0.03

    elif rr4 < 2.5:
        tp4 -= 0.05

    tp4 = min(
        0.68,
        max(
            0.08,
            tp4
        )
    )

    return (
        tp1,
        tp2,
        tp3,
        tp4
    )



# =========================================================
# 🟢 نسبة الشراء الفنية — للعرض فقط
# لا تدخل في التقييم أو ترتيب الأسهم أو Entry/Risk/Targets.
# =========================================================
def calculate_buy_percentage(last_d, last_w, last_m, alignment, relative_strength):
    """
    مؤشر عرضي من 0-100 لقياس ميل الإشارات الفنية ناحية الشراء.
    لا يغيّر أي منطق تداول قائم في V9.
    """
    buy = 0.0
    total = 0.0

    def add(condition, weight):
        nonlocal buy, total
        total += float(weight)
        if bool(condition):
            buy += float(weight)

    # الاتجاه — Daily / Weekly / Monthly
    add(last_d["ema20"] > last_d["ema50"], 10)
    add(last_d["Close"] > last_d["ema50"], 5)
    add(last_w["ema20"] > last_w["ema50"], 5)
    add(last_m["ema20"] > last_m["ema50"], 5)

    # الزخم
    rsi = float(last_d.get("rsi", np.nan))
    if np.isfinite(rsi):
        if 50 <= rsi <= 65:
            buy += 7
        elif 45 <= rsi < 50 or 65 < rsi <= 70:
            buy += 5
        elif rsi >= 70:
            buy += 3
        total += 7

    add(
        float(last_d.get("macd", np.nan)) > float(last_d.get("macd_signal", np.nan)),
        8
    )

    add(
        float(last_d.get("stoch_rsi_k", np.nan)) >
        float(last_d.get("stoch_rsi_d", np.nan)),
        5
    )

    # السيولة / تدفق الأموال
    add(float(last_d.get("volume_ratio", np.nan)) >= 1.0, 5)
    add(
        50 <= float(last_d.get("mfi", np.nan)) <= 75,
        5
    )
    add(
        float(last_d.get("obv", np.nan)) > float(last_d.get("obv_ma", np.nan)),
        5
    )

    # السعر والاتجاه
    add(
        float(last_d.get("vwap_signal_score", 50)) >= 60 and
        not bool(last_d.get("vwap_conflict", False)),
        5
    )
    add(
        float(last_d.get("ema20_slope", np.nan)) > 0,
        5
    )

    # قوة الاتجاه العام
    add(float(alignment) >= 60, 10)

    # قوة السهم مقابل السوق
    try:
        rs = float(relative_strength)
    except Exception:
        rs = 0.0
    add(rs >= 0, 10)

    if total <= 0:
        return 50.0

    return round(float(np.clip(buy / total * 100.0, 0.0, 100.0)), 1)


def style_buy_percentage(value):
    """تنسيق بصري للخلية فقط: أخضر/أصفر/أحمر."""
    try:
        x = float(value)
    except Exception:
        return ""
    if x >= 60:
        return "background-color: rgba(0, 180, 0, 0.18); color: #0a7a0a; font-weight: 700;"
    if x < 40:
        return "background-color: rgba(220, 0, 0, 0.15); color: #b00000; font-weight: 700;"
    return "background-color: rgba(220, 170, 0, 0.16); color: #8a6a00; font-weight: 700;"

def display_with_buy_percentage(df):
    """عرض الجدول مع تلوين عمود نسبة الشراء فقط."""
    if "نسبة الشراء %" not in df.columns:
        return df
    return df.style.map(style_buy_percentage, subset=["نسبة الشراء %"])


# =========================================================
# 🏦 FINANCIAL INTELLIGENCE ENGINE
# =========================================================

def _empty_financial_snapshot():
    return {
        "income": pd.DataFrame(), "balance": pd.DataFrame(), "cashflow": pd.DataFrame(),
        "info": {}, "dividends": pd.Series(dtype=float), "source": "",
        "source_details": [], "field_sources": {}, "unit_notes": [], "error": "",
        "currency": "", "statement_currencies": {}, "field_confidence": {}, "field_urls": {}
    }


def _official_financial_aliases():
    """Canonical statement rows recognised in issuer-published reports (English/Arabic)."""
    return {
        'income': {
            'Total Revenue': ['revenue', 'total revenue', 'sales', 'net sales', 'الإيرادات', 'إجمالي الإيرادات', 'المبيعات', 'صافي المبيعات'],
            'Gross Profit': ['gross profit', 'مجمل الربح', 'إجمالي الربح'],
            'Operating Income': ['operating income', 'operating profit', 'الربح التشغيلي', 'ربح التشغيل'],
            'Net Income': ['net income', 'net profit', 'profit for the period', 'صافي الربح', 'ربح الفترة', 'صافي ربح الفترة'],
            'Diluted EPS': ['diluted eps', 'basic eps', 'earnings per share', 'ربحية السهم', 'نصيب السهم من الأرباح'],
            'EBITDA': ['ebitda'],
        },
        'balance': {
            'Total Assets': ['total assets', 'إجمالي الأصول', 'مجموع الأصول'],
            'Stockholders Equity': ['total equity', 'total shareholders equity', 'stockholders equity', 'حقوق الملكية', 'حقوق المساهمين', 'إجمالي حقوق الملكية'],
            'Total Debt': ['total debt', 'إجمالي الديون', 'القروض والتسهيلات'],
            'Cash And Cash Equivalents': ['cash and cash equivalents', 'cash & cash equivalents', 'النقدية وما في حكمها', 'النقد وما يعادله'],
            'Current Assets': ['current assets', 'الأصول المتداولة'],
            'Current Liabilities': ['current liabilities', 'الالتزامات المتداولة', 'الخصوم المتداولة'],
        },
        'cashflow': {
            'Operating Cash Flow': ['operating cash flow', 'net cash from operating activities', 'صافي التدفقات النقدية من الأنشطة التشغيلية', 'التدفقات النقدية من الأنشطة التشغيلية'],
            'Capital Expenditure': ['capital expenditure', 'capital expenditures', 'purchases of property plant and equipment', 'شراء الأصول الثابتة', 'مدفوعات لشراء الأصول الثابتة'],
            'Free Cash Flow': ['free cash flow'],
        }
    }


def _normalise_statement_label(value):
    value = re.sub(r'\s+', ' ', str(value or '')).strip().lower()
    value = value.replace('\u0640', '')
    return value.strip(' :؛-')


@st.cache_data(ttl=604800, show_spinner=False)
def _discover_issuer_website(symbol):
    """Use a company directory only to discover the issuer's own website; it is not a data source."""
    ticker = str(symbol).replace('.CA', '').upper().strip()
    try:
        response = requests.get('https://www.arabfinance.com/en/companylist',
                                headers={'User-Agent': 'Mozilla/5.0'}, timeout=12)
        response.raise_for_status()
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        for row in soup.find_all('tr'):
            row_text = row.get_text(' ', strip=True).upper()
            if not re.search(rf'(?<![A-Z0-9]){re.escape(ticker)}(?![A-Z0-9])', row_text):
                continue
            for a in row.find_all('a', href=True):
                href = a['href'].strip()
                if re.match(r'^https?://', href) and 'arabfinance.com' not in href.lower():
                    return href.rstrip('/')
                if re.match(r'^(?:www\.)?[A-Z0-9.-]+\.[A-Z]{2,}(?:/.*)?$', href, re.I):
                    return 'https://' + href.rstrip('/')
            for cell in row.find_all(['td', 'th']):
                for a in cell.find_all('a', href=True):
                    href = a['href'].strip()
                    if 'website' in cell.get_text(' ', strip=True).lower() or 'http' in href:
                        if re.match(r'^https?://', href):
                            return href.rstrip('/')
                cell_text = cell.get_text(' ', strip=True)
                if re.search(r'website|www\.', cell_text, re.I):
                    domain_match = re.search(r'(?:https?://)?(?:www\.)?[a-z0-9.-]+\.[a-z]{2,}(?:/[^ ]*)?', cell_text, re.I)
                    if domain_match:
                        candidate = domain_match.group(0)
                        return candidate if candidate.startswith('http') else 'https://' + candidate
    except Exception:
        pass
    return ''


def _official_pdf_tables(pdf_bytes):
    """Extract tabular rows from an issuer PDF; optional dependency fails closed."""
    try:
        import pdfplumber
        tables, text_parts = [], []
        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages[:35]:
                page_text = page.extract_text() or ''
                text_parts.append(page_text)
                for table in (page.extract_tables() or []):
                    if table and len(table) >= 2:
                        tables.append(table)
        return tables, '\n'.join(text_parts)
    except Exception:
        return [], ''


def _official_table_to_frame(tables, statement_kind, document_text, source_url):
    aliases = _official_financial_aliases().get(statement_kind, {})
    found = {}
    currency = ''
    currency_match = re.search(r'\b(EGP|LE|USD|EUR|GBP|SAR|AED)\b|جنيه\s+مصري|دولار\s+أمريكي', document_text, re.I)
    if currency_match:
        token = currency_match.group(0).upper()
        currency = 'EGP' if token in ('LE', 'جنيه مصري'.upper()) else ('USD' if token == 'دولار أمريكي'.upper() else token)
    unit_multiplier = 1.0
    if re.search(r'(in thousands|\(000\)|بالألف|بالآلاف|القيم بالألف)', document_text, re.I):
        unit_multiplier = 1_000.0
    elif re.search(r'(in millions|\(mn\)|بالمليون|بالملايين)', document_text, re.I):
        unit_multiplier = 1_000_000.0
    for table in tables:
        if not table or len(table) < 2:
            continue
        header = [str(x or '').strip() for x in table[0]]
        date_cols = {}
        for j, h in enumerate(header[1:], start=1):
            dt = pd.to_datetime(h, errors='coerce', dayfirst=True)
            if pd.notna(dt) and 2000 <= dt.year <= pd.Timestamp.now().year:
                date_cols[j] = pd.Timestamp(dt).normalize()
            else:
                m = re.search(r'(20\d{2})', h)
                if m and int(m.group(1)) < pd.Timestamp.now().year:
                    date_cols[j] = pd.Timestamp(int(m.group(1)), 12, 31)
        if not date_cols:
            continue
        for row in table[1:]:
            if not row:
                continue
            label = _normalise_statement_label(row[0])
            if not label:
                continue
            canonical = None
            for key, variants in aliases.items():
                if any(label == _normalise_statement_label(v) or _normalise_statement_label(v) in label for v in variants):
                    canonical = key
                    break
            if not canonical:
                continue
            vals = {}
            for j, dt in date_cols.items():
                if j >= len(row):
                    continue
                raw = str(row[j] or '').strip().replace(',', '').replace('−', '-')
                neg = raw.startswith('(') and raw.endswith(')')
                raw = raw.strip('() ')
                raw = re.sub(r'[^0-9.-]', '', raw)
                try:
                    value = float(raw)
                    if neg: value = -abs(value)
                    if canonical != 'Diluted EPS': value *= unit_multiplier
                    vals[dt] = value
                except Exception:
                    continue
            if vals:
                found.setdefault(canonical, {}).update(vals)
    frame = pd.DataFrame({k: pd.Series(v) for k, v in found.items()}).T
    if not frame.empty:
        frame = frame.reindex(sorted(frame.columns), axis=1)
    return frame, currency, unit_multiplier


@st.cache_data(ttl=21600, show_spinner=False)
def _official_issuer_snapshot(symbol):
    """Try issuer-hosted IR pages/reports first. Only issuer-domain documents are accepted."""
    result = _empty_financial_snapshot()
    ticker = str(symbol).replace('.CA', '').upper().strip()
    base = _discover_issuer_website(symbol)
    if not base:
        result['error'] = 'لم يتم العثور على الموقع الرسمي للشركة في دليل الشركات؛ تم الانتقال للمصادر البديلة.'
        return result
    from urllib.parse import urljoin, urlparse
    from bs4 import BeautifulSoup
    host = urlparse(base).netloc.lower().replace('www.', '')
    queue = [base]
    visited, pdf_candidates, html_table_candidates = set(), [], []
    headers = {'User-Agent': 'Mozilla/5.0 (compatible; EGXFinancialResearch/1.0)'}
    try:
        for _ in range(5):
            if not queue: break
            url = queue.pop(0)
            if url in visited: continue
            visited.add(url)
            try:
                response = requests.get(url, headers=headers, timeout=12)
                if not response.ok: continue
                ctype = response.headers.get('Content-Type', '').lower()
                if 'pdf' in ctype or url.lower().endswith('.pdf'):
                    pdf_candidates.append(url); continue
                soup = BeautifulSoup(response.text, 'html.parser')
                try:
                    _html_tables = pd.read_html(StringIO(response.text))
                    for _table in _html_tables[:8]:
                        if not _table.empty and _table.shape[1] >= 2:
                            _rows = [list(map(str, _table.columns))] + _table.fillna('').astype(str).values.tolist()
                            html_table_candidates.append((response.url, _rows, soup.get_text(' ', strip=True)))
                except Exception:
                    pass
                for a in soup.find_all('a', href=True):
                    href = urljoin(response.url, a['href'])
                    parsed = urlparse(href)
                    if parsed.netloc.lower().replace('www.', '') != host:
                        continue
                    label = (a.get_text(' ', strip=True) + ' ' + href).lower()
                    if re.search(r'\.pdf(?:$|\?)', href, re.I) and re.search(r'(financial|statement|annual|quarter|report|investor|ir|قوائم|مالية|سنوي|ربع)', label, re.I):
                        pdf_candidates.append(href)
                    elif len(visited) + len(queue) < 10 and re.search(r'(financial|statement|annual|quarter|report|investor|ir|قوائم|مالية|سنوي|ربع)', label, re.I):
                        queue.append(href)
            except Exception:
                continue
        for html_url, html_tables, html_text in html_table_candidates[:8]:
            try:
                _currency = re.search(r'\b(EGP|LE|USD|EUR|GBP|SAR|AED)\b', html_text, re.I)
                _detected = _currency.group(1).upper() if _currency else ''
                for kind in ('income', 'balance', 'cashflow'):
                    frame, frame_currency, multiplier = _official_table_to_frame(html_tables, kind, html_text, html_url)
                    if not frame.empty and result[kind].empty:
                        result[kind] = frame
                        result['field_sources'][kind] = 'الموقع الرسمي للشركة'
                        result['field_confidence'][kind] = 98
                        result['field_urls'][kind] = html_url
                        result['statement_currencies'][kind] = frame_currency or _detected
                        result['unit_notes'].append(f'{kind}: وحدة التقرير ×{multiplier:g} من صفحة الشركة الرسمية')
            except Exception:
                continue
        for pdf_url in list(dict.fromkeys(pdf_candidates))[:4]:
            try:
                pdf = requests.get(pdf_url, headers=headers, timeout=18)
                if not pdf.ok or len(pdf.content) < 5000: continue
                tables, doc_text = _official_pdf_tables(pdf.content)
                if not tables: continue
                currency_match = re.search(r'\b(EGP|LE|USD|EUR|GBP|SAR|AED)\b', doc_text, re.I)
                detected_currency = currency_match.group(1).upper() if currency_match else ''
                for kind in ('income', 'balance', 'cashflow'):
                    frame, frame_currency, multiplier = _official_table_to_frame(tables, kind, doc_text, pdf_url)
                    if not frame.empty and result[kind].empty:
                        result[kind] = frame
                        result['field_sources'][kind] = 'الموقع الرسمي للشركة'
                        result['field_confidence'][kind] = 98
                        result['field_urls'][kind] = pdf_url
                        result['statement_currencies'][kind] = frame_currency or detected_currency
                        result['unit_notes'].append(f'{kind}: وحدة التقرير ×{multiplier:g} من ملف الشركة الرسمي')
                if any(not result[k].empty for k in ('income','balance','cashflow')):
                    result['source_details'].append('الموقع الرسمي للشركة')
                    result['source'] = 'الموقع الرسمي للشركة'
                    result['currency'] = next((v for v in result['statement_currencies'].values() if v), '')
                    result['info']['official_report_url'] = pdf_url
                    break
            except Exception:
                continue
    except Exception as exc:
        result['error'] = f'تعذر قراءة موقع الشركة الرسمي: {str(exc)[:100]}'
    if not result['field_sources']:
        result['error'] = (result.get('error', '') + ' | ' if result.get('error') else '') + 'لم يتم العثور على جداول مالية قابلة للاستخراج من ملفات الموقع الرسمي.'
    return result


def _stockanalysis_number(value, amount_in_millions=True):
    """تحويل قيم StockAnalysis إلى وحدات فعلية؛ suffix يتقدم على افتراض أن الجدول بالملايين."""
    if value is None:
        return np.nan
    raw = str(value).strip().replace(',', '').replace('−', '-')
    if raw.lower() in ('', '-', '—', 'n/a', 'none', 'nan'):
        return np.nan
    raw = raw.replace('EGP', '').replace('LE', '').replace('جنيه', '').replace('$', '').strip()
    negative_parentheses = raw.startswith('(') and raw.endswith(')')
    if negative_parentheses:
        raw = raw[1:-1].strip()
    is_percent = raw.endswith('%')
    if is_percent:
        raw = raw[:-1].strip()
    multiplier = 1.0
    suffix = raw[-1:].upper()
    if suffix in ('B', 'M', 'K'):
        raw = raw[:-1].strip()
        multiplier = {'B': 1e9, 'M': 1e6, 'K': 1e3}[suffix]
    try:
        number = float(raw) * multiplier
        if negative_parentheses:
            number = -abs(number)
        if is_percent:
            return number
        return number * 1e6 if amount_in_millions and multiplier == 1.0 else number
    except Exception:
        return np.nan


def _stockanalysis_statement_page(ticker, page):
    url = f"https://stockanalysis.com/quote/egx/{ticker}/financials/{page}"
    headers = {"User-Agent": "Mozilla/5.0 (compatible; EGXFinancialResearch/1.0)"}
    response = None
    last_error = None
    for attempt in range(3):
        try:
            response = requests.get(url, headers=headers, timeout=18)
            if response.status_code == 429:
                raise requests.HTTPError("429 Too Many Requests", response=response)
            response.raise_for_status()
            break
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    if response is None or not response.ok:
        raise last_error or RuntimeError("StockAnalysis request failed")
    tables = pd.read_html(StringIO(response.text))
    rows = {}
    # Currency is page metadata; never assume that an EGX ticker's statements are EGP.
    currency_match = re.search(r"(?:Currency in|currency\s*[:=])\s*(EGP|USD|EUR|GBP|SAR|AED)", response.text, re.I)
    if currency_match:
        rows["__currency__"] = ("__currency__", {0: currency_match.group(1).upper()})
    period_cols = []
    for table in tables:
        if table.empty:
            continue
        # الجدول غالبًا يحتوي عمود بند ثم TTM وFY 2025...
        first_col = table.iloc[:, 0].astype(str).str.strip()
        headers_text = [str(c) for c in table.columns]
        for _, row in table.iterrows():
            label = str(row.iloc[0]).strip()
            if not label or label.lower() in ('nan', 'none'):
                continue
            vals = {}
            for j in range(1, len(row)):
                col = headers_text[j] if j < len(headers_text) else f"col{j}"
                m = re.search(r'(?:FY\s*)?(20\d{2})', col)
                if m:
                    year = int(m.group(1))
                    # Do not turn a current/future TTM label into a fictitious Dec-31 statement.
                    if year < pd.Timestamp.now().year:
                        vals[year] = row.iloc[j]
            if vals:
                rows[label.lower()] = (label, vals)
    return rows


def _stockanalysis_snapshot(symbol):
    ticker = symbol.replace('.CA', '').upper()
    result = _empty_financial_snapshot()
    result['source'] = 'StockAnalysis (S&P Global Market Intelligence)'
    result['source_details'].append('StockAnalysis')
    result['unit_notes'].append('StockAnalysis: القيم المالية غير الموسومة بمضاعف عوملت كملايين، وEPS لكل سهم. لا يعتمد التقييم قبل التحقق من عملة الصفحة ووحدة العرض.')
    try:
        # صفحة النظرة المالية الواحدة تجمع الإيرادات والأرباح والتدفقات النقدية؛
        # نكتفي بطلب واحد لكل سهم لتقليل زمن فحص قائمة EGX كاملة.
        overview_rows = _stockanalysis_statement_page(ticker, '')
        income_rows = overview_rows
        currency_meta = overview_rows.get("__currency__", (None, {}))[1]
        detected_currency = str(currency_meta.get(0, "")).upper().strip()
        if detected_currency:
            result["currency"] = detected_currency
        # لا نفترض أن صفحة Overview تحتوي الميزانية؛ نجلب كل قائمة من صفحتها المخصصة.
        try:
            balance_rows = _stockanalysis_statement_page(ticker, 'balance-sheet')
        except Exception:
            balance_rows = {}
        try:
            cash_rows = _stockanalysis_statement_page(ticker, 'cash-flow-statement')
        except Exception:
            cash_rows = overview_rows
        page_currencies = {str(rows.get("__currency__", (None, {}))[1].get(0, "")).upper().strip()
                           for rows in (overview_rows, balance_rows, cash_rows)
                           if rows and rows.get("__currency__", (None, {}))[1].get(0)}
        if len(page_currencies) > 1:
            raise ValueError("StockAnalysis pages report inconsistent currencies: " + ", ".join(sorted(page_currencies)))
        if page_currencies:
            detected_currency = next(iter(page_currencies))
            result["currency"] = detected_currency
        if not income_rows:
            try: income_rows = _stockanalysis_statement_page(ticker, '')
            except Exception: income_rows = {}

        def make_frame(rows, mapping, amount=True):
            out = {}
            for label, aliases in mapping.items():
                found = None
                for alias in aliases:
                    key = alias.lower()
                    if key in rows:
                        found = rows[key][1]
                        break
                    partial = next((k for k in rows if key in k), None)
                    if partial is not None:
                        found = rows[partial][1]
                        break
                if found:
                    for year, value in found.items():
                        v = _stockanalysis_number(value, amount_in_millions=(amount and label not in ('Diluted EPS','Basic EPS')))
                        out.setdefault(label, {})[pd.Timestamp(year, 12, 31)] = v
            return pd.DataFrame(out).T.sort_index(axis=1) if out else pd.DataFrame()

        result['income'] = make_frame(income_rows, {
            'Total Revenue':['Revenue','Total Revenue'], 'Gross Profit':['Gross Profit'],
            'Operating Income':['Operating Income'], 'Net Income':['Net Income'],
            'Diluted EPS':['EPS','Diluted EPS','Earnings Per Share'], 'EBITDA':['EBITDA']
        })
        result['balance'] = make_frame(balance_rows, {
            'Total Assets':['Total Assets'], 'Stockholders Equity':['Total Equity','Total Stockholders Equity','Stockholders Equity'],
            'Total Debt':['Total Debt'], 'Cash And Cash Equivalents':['Cash & Cash Equivalents','Cash and Cash Equivalents'],
            'Current Assets':['Current Assets'], 'Current Liabilities':['Current Liabilities']
        })
        result['cashflow'] = make_frame(cash_rows, {
            'Operating Cash Flow':['Operating Cash Flow'], 'Capital Expenditure':['Capital Expenditures','Capital Expenditure'],
            'Free Cash Flow':['Free Cash Flow']
        })
        if result['income'].empty and result['balance'].empty and result['cashflow'].empty:
            result['error'] = 'StockAnalysis لم يُرجع جداول قابلة للقراءة أو لم تتوفر فترات مالية تاريخية مكتملة.'
        else:
            result['field_sources'].update({k:'StockAnalysis' for k in ('income','balance','cashflow') if not result[k].empty})
            result['field_confidence'].update({k:60 for k in ('income','balance','cashflow') if not result[k].empty})
            result['field_urls'].update({k:f"https://stockanalysis.com/quote/egx/{ticker}/financials/" for k in ('income','balance','cashflow') if not result[k].empty})
            result['statement_currencies'].update({k: detected_currency for k in ('income','balance','cashflow') if not result[k].empty and detected_currency})
    except Exception as exc:
        result['error'] = f"StockAnalysis: {str(exc)[:130]}"
    return result


def _mubasher_snapshot(symbol):
    """استخراج بيانات السهم الأساسية من صفحة معلومات مباشر؛ القوائم التفصيلية تظل من القوائم المنشورة."""
    ticker = symbol.replace('.CA', '').upper()
    result = _empty_financial_snapshot()
    result['source'] = 'Mubasher / معلومات مباشر'
    result['source_details'].append('Mubasher')
    try:
        url = f"https://www.mubasher.info/markets/EGX/stocks/{ticker}"
        response = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=12)
        response.raise_for_status()
        from bs4 import BeautifulSoup
        text = BeautifulSoup(response.text, 'html.parser').get_text(' ', strip=True)
        patterns = {
            'sharesOutstanding': r'(?:عدد أسهم الشركة الحالي|عدد الأسهم القائمة)\s*([\d,]+)',
            'marketCap': r'القيمة السوقية\s*([\d,]+(?:\.\d+)?)',
            'bookValue': r'القيمة الدفترية\s*([\d,]+(?:\.\d+)?)',
            'trailingEps': r'ربحية السهم\s*([\d,]+(?:\.\d+)?)',
            'priceToBook': r'مضاعف القيمة الدفترية\s*([\d,]+(?:\.\d+)?)',
            'trailingPE': r'مضاعف الربحية\s*([\d,]+(?:\.\d+)?)',
        }
        for key, pattern in patterns.items():
            m = re.search(pattern, text)
            if m:
                result['info'][key] = float(m.group(1).replace(',', ''))
        if re.search(r"جنيه مصري|عملة التداول\s*جنيه|EGP", text, re.I):
            result['currency'] = "EGP"
        elif re.search(r"دولار أمريكي|عملة التداول\s*دولار|USD", text, re.I):
            result['currency'] = "USD"
        if result['info']:
            result['field_sources'].update({k:'Mubasher' for k in result['info']})
            result['field_confidence'].update({k:40 for k in result['info']})
            result['field_urls'].update({k:url for k in result['info']})
        else:
            result['error'] = 'صفحة Mubasher لم تعرض حقولًا مالية قابلة للاستخراج.'
    except Exception as exc:
        result['error'] = f"Mubasher: {str(exc)[:130]}"
    return result


@st.cache_data(ttl=86400, show_spinner=False)
def get_financial_snapshot(symbol):
    """Official issuer reports first, then Yahoo/StockAnalysis/Mubasher for missing fields only."""
    result = _empty_financial_snapshot()
    errors = []

    # Priority 1: issuer's own investor-relations / financial-report PDFs.
    try:
        official = _official_issuer_snapshot(symbol)
        for key in ('income','balance','cashflow'):
            if result[key].empty and not official[key].empty:
                result[key] = official[key]
                result['field_sources'][key] = 'الموقع الرسمي للشركة'
                result['field_confidence'][key] = 98
                result['field_urls'][key] = official.get('field_urls', {}).get(key, '')
                if official.get('statement_currencies', {}).get(key):
                    result['statement_currencies'][key] = official['statement_currencies'][key]
        result['info'].update({k:v for k,v in official.get('info', {}).items() if k not in result['info']})
        result['unit_notes'].extend(official.get('unit_notes', []))
        if official.get('error'): errors.append(official['error'])
        if official.get('source_details'): result['source_details'].extend(official['source_details'])
        if official.get('currency'): result['currency'] = official['currency']
    except Exception as exc:
        errors.append(f'الموقع الرسمي: {str(exc)[:90]}')

    # Priority 2: Yahoo Finance; only fill fields not already supplied by the issuer.
    try:
        ticker = yf.Ticker(symbol)
        for attr, key in (("financials", "income"), ("balance_sheet", "balance"), ("cashflow", "cashflow")):
            if not result[key].empty: continue
            try:
                value = getattr(ticker, attr)
                if isinstance(value, pd.DataFrame) and not value.empty:
                    result[key] = value.copy()
                    result['field_sources'][key] = 'Yahoo Finance'
                    result['field_confidence'][key] = 65
                    result['field_urls'][key] = f'https://finance.yahoo.com/quote/{symbol}/financials/'
            except Exception: pass
        try:
            raw_info = ticker.get_info()
            if isinstance(raw_info, dict):
                allowed = ("shortName", "longName", "sector", "industry", "currency", "sharesOutstanding",
                    "impliedSharesOutstanding", "floatShares", "marketCap", "trailingEps", "forwardEps",
                    "trailingPE", "forwardPE", "priceToBook", "priceToSalesTrailing12Months", "enterpriseToEbitda",
                    "dividendYield", "trailingAnnualDividendRate", "quoteType", "totalRevenue", "netIncomeToCommon",
                    "bookValue", "totalCash", "totalDebt", "ebitda", "returnOnEquity", "returnOnAssets")
                for k in allowed:
                    if raw_info.get(k) is not None and k not in result['info']:
                        result['info'][k] = raw_info[k]
                        result['field_sources'][k] = 'Yahoo Finance'
                        result['field_confidence'][k] = 65
                        result['field_urls'][k] = f'https://finance.yahoo.com/quote/{symbol}/'
                yahoo_currency = str(raw_info.get('currency') or '').upper().strip()
                if yahoo_currency and not result['currency']:
                    result['currency'] = yahoo_currency
                for _key in ('income','balance','cashflow'):
                    if result[_key].empty is False and result['field_sources'].get(_key) == 'Yahoo Finance':
                        result['statement_currencies'][_key] = yahoo_currency
        except Exception as exc:
            errors.append(f'Yahoo info: {str(exc)[:70]}')
        try:
            div = ticker.dividends
            if isinstance(div, pd.Series): result['dividends'] = div.copy()
        except Exception: pass
    except Exception as exc:
        errors.append(f'Yahoo: {str(exc)[:90]}')

    # Reject non-EGP/unknown Yahoo statement values when mixed with EGX prices.
    yahoo_currency = str(result.get('info', {}).get('currency', result.get('currency', ''))).upper().strip()
    for key in ('income','balance','cashflow'):
        if result['field_sources'].get(key) == 'Yahoo Finance' and yahoo_currency not in ('EGP','LE','EGYPTIAN POUND'):
            result[key] = pd.DataFrame()
            result['field_sources'].pop(key, None)
            result['field_confidence'].pop(key, None)
            result['field_urls'].pop(key, None)
            result['statement_currencies'].pop(key, None)
            result['unit_notes'].append('تم استبعاد بيانات Yahoo لعدم إثبات أن عملة القوائم EGP.')

    # Priority 3: StockAnalysis only for missing statement groups.
    if any(result[k].empty for k in ('income','balance','cashflow')) or not result['info'].get('sharesOutstanding'):
        sa = _stockanalysis_snapshot(symbol)
        for key in ('income','balance','cashflow'):
            if result[key].empty and not sa[key].empty:
                result[key] = sa[key]
                result['field_sources'][key] = 'StockAnalysis'
                result['field_confidence'][key] = 60
                result['field_urls'][key] = f"https://stockanalysis.com/quote/egx/{symbol.replace('.CA','').upper()}/financials/"
                if sa.get('statement_currencies', {}).get(key):
                    result['statement_currencies'][key] = sa['statement_currencies'][key]
        for key, value in sa['info'].items():
            if key not in result['info']:
                result['info'][key] = value
                result['field_sources'][key] = 'StockAnalysis'
                result['field_confidence'][key] = 60
        if sa.get('error'): errors.append(sa['error'])
        if sa.get('source_details'): result['source_details'].append('StockAnalysis')
        if not result.get('currency') and sa.get('currency'): result['currency'] = sa['currency']

    # Priority 4: Mubasher for supplementary per-share / share-count data only.
    mu = _mubasher_snapshot(symbol)
    for key, value in mu['info'].items():
        if key not in result['info']:
            result['info'][key] = value
            result['field_sources'][key] = 'Mubasher'
            result['field_confidence'][key] = 40
            result['field_urls'][key] = f"https://www.mubasher.info/markets/EGX/stocks/{symbol.replace('.CA','').upper()}"
    if mu.get('error'): errors.append(mu['error'])
    if mu['info']: result['source_details'].append('Mubasher')
    if not result.get('currency') and mu.get('currency'): result['currency'] = mu['currency']

    # Statement groups must be currency-consistent. Do not merge periods with conflicting currencies.
    statement_ccys = {str(v).upper() for v in result.get('statement_currencies', {}).values() if v}
    if len(statement_ccys) > 1:
        for key in ('income','balance','cashflow'):
            result[key] = pd.DataFrame()
            result['field_sources'].pop(key, None)
            result['field_confidence'].pop(key, None)
            result['field_urls'].pop(key, None)
        result['statement_currencies'] = {}
        result['unit_notes'].append('تم إيقاف القوائم: العملات مختلفة بين مصادر/قوائم الفترات.')
    elif statement_ccys:
        result['currency'] = next(iter(statement_ccys))
    used = list(dict.fromkeys(result['field_sources'].values()))
    result['source'] = ' + '.join(used) if used else 'لا يوجد مصدر مالي متاح'
    result['error'] = ' | '.join(errors[:4])
    return result


def _financial_series(statement, aliases):
    if not isinstance(statement, pd.DataFrame) or statement.empty:
        return pd.Series(dtype=float)
    lookup = {str(idx).strip().lower(): idx for idx in statement.index}
    selected = None
    for alias in aliases:
        key = lookup.get(str(alias).strip().lower())
        if key is not None:
            selected = key
            break
    if selected is None:
        return pd.Series(dtype=float)
    row = statement.loc[selected]
    if isinstance(row, pd.DataFrame):
        row = row.iloc[0]
    try:
        cols = sorted(statement.columns, key=lambda x: pd.Timestamp(x), reverse=True)
        row = row.reindex(cols)
    except Exception:
        pass
    return pd.to_numeric(row, errors="coerce").dropna()


def _financial_latest(statement, aliases):
    values = _financial_series(statement, aliases)
    return float(values.iloc[0]) if not values.empty and np.isfinite(values.iloc[0]) else np.nan


def _financial_growth(statement, aliases):
    values = _financial_series(statement, aliases)
    if len(values) < 2:
        return np.nan
    old = float(values.iloc[1])
    new = float(values.iloc[0])
    if not np.isfinite(old) or old == 0 or not np.isfinite(new):
        return np.nan
    return (new / abs(old) - 1.0) * 100.0


def _financial_period(statement):
    if not isinstance(statement, pd.DataFrame) or statement.empty or len(statement.columns) == 0:
        return "غير متاح"
    try:
        return pd.Timestamp(max(statement.columns, key=lambda x: pd.Timestamp(x))).strftime("%Y-%m-%d")
    except Exception:
        return str(statement.columns[0])[:10]


def _score_up(value, low, high):
    try:
        value = float(value)
        if not np.isfinite(value):
            return np.nan
        return float(np.clip((value - low) / (high - low) * 100.0, 0, 100))
    except Exception:
        return np.nan


def _score_down(value, good, bad):
    try:
        value = float(value)
        if not np.isfinite(value):
            return np.nan
        return float(np.clip((bad - value) / (bad - good) * 100.0, 0, 100))
    except Exception:
        return np.nan



# =========================================================
# 🧭 التصنيف القطاعي الثابت لقائمة EGX AI PRO MAX (199 سهم)
# التصنيف مخصص للتحليل المالي فقط ولا يغير مصادر/منطق التداول الفني.
# =========================================================
SECTOR_GROUPS = {
    'البنوك': """COMI HDBK EGBE SAIB ADIB SAUD CIEB FAIT CANA EXPA""",
    'الخدمات المالية غير المصرفية': """EFIH BTFH MOIN CNFN OFH HRHO FWRY CCAP CICH AFDI PRMH ICLE EASB KWIN NAHO ACAMD ASPI DEIN GRCA RKAZ SEIG AMIA EBSC EOSB RAYA ODIN BINV ATLC""",
    'العقارات والتطوير العمراني': """PHDC PRDC TMGH HELI EMFD OCDI ORHD MASR MAAL NHPS CCRS AREH GIHD MMAT GPPL OBRI RREI AIFI EGREF EHDR FIRE ICID IDRE AMER ZMID MENA DAPH ARAB ELSH UNIT ELKA""",
    'الرعاية الصحية والأدوية': """AMES BIOC CLHO MIPH MPCI AXPH CPCI NINH ADCI RMDA SIPC SPMD MEPA NIPH ISPH PHAR OCPH""",
    'الأغذية والمشروبات والزراعة': """GSSC WCDF ACGC UEFM INFI ZEOT EDFM MILS EAST EFID JUFO AJWA SUGR POUL DOMT ISMA CEFM SCFM EPCO NEDA SNFC LUTS ELNA MOSC OLFI AFMC MPCO COSG""",
    'الموارد الأساسية والكيماويات': """MFPC KZPC ABUK MICH FERC EFIC SKPC EGCH""",
    'مواد البناء': """MBSC ISMQ SVCE ASCM ARCC MEGM CERA LCSW ALUM EGAL SCEM IRON ATQA PRCL MCQE COPR""",
    'الصناعات الهندسية والكهربائية والمعدات': """INEG ENGC GBCO SWDY RUBX MBEG EEII GDWA ELEC""",
    'المنسوجات والملابس والسلع المعمرة': """SPIN KABO APSW GTWL CFGH ORWE DSCW""",
    'الورق والتعبئة والتغليف والطباعة': """UNIP RAKT EPPK ADPC DTPP""",
    'النقل والشحن': """ETRS ALCN TRTO CSAG""",
    'الطاقة والمرافق': """AMOC MOIL""",
    'الاتصالات والإعلام وتكنولوجيا المعلومات': """EGSA ETEL OIH MPRC RACC AMPI""",
    'السياحة والترفيه': """EGTS MHOT PHTV RTVC SPHT SDTI ROTO ELWA""",
    'الخدمات التعليمية': """CIRA SCTS MOED TALM CAED""",
    'المقاولات والتشييد والخدمات الهندسية': """ORAS UEGC GGCC WKOL EALR FNAR NCCW AALR""",
    'التجارة والموزعون': """MTIE IFAP MFSC SMFR GMCI ICFC""",
    'المرافق': """EGAS""",
}
SECTOR_BY_TICKER = {ticker: sector for sector, tickers in SECTOR_GROUPS.items() for ticker in tickers.split()}

# رموز تتطلب مراجعة نشاط الشركة قبل اعتماد قيمة عادلة قطاعية.
SECTOR_REVIEW_TICKERS = {"COPR", "ICID", "ELWA", "GMCI", "OIH", "AIFI"}
# EGX traded prices are EGP by default; override only for explicitly verified non-EGP securities.
SYMBOL_CURRENCIES = {"EGSA": "EGP"}

# مضاعفات تقييم قطاعية افتراضية ومحافظة كبداية، قابلة للضبط بعد بناء قاعدة شركات مقارنة.
# لا تُستخدم مضاعفات EV/EBITDA للقطاعات التي لا يناسبها هذا المقياس.
SECTOR_PROFILES = {
    "البنوك": {
        "target_pe": 8.0, "target_ev_ebitda": None, "models": ("Residual Income", "P/E"),
        "rules": (("roe","up",0,25,25),("roa","up",0,2.5,15),("net_income_growth","up",-20,30,15),("pe","down",5,20,15),("pb","down",0.5,2.5,20),("dividend_yield","up",0,10,10))
    },
    "الخدمات المالية غير المصرفية": {
        "target_pe": 9.0, "target_ev_ebitda": 7.0, "models": ("Residual Income", "P/E"),
        "rules": (("roe","up",0,25,20),("roa","up",0,8,10),("net_margin","up",-5,25,10),("net_income_growth","up",-30,50,15),("debt_equity","down",0,2,15),("ocf_ni","up",-0.5,2,10),("pe","down",5,25,10),("pb","down",0.5,3,10))
    },
    "العقارات والتطوير العمراني": {
        "target_pe": 10.0, "target_ev_ebitda": None, "models": ("Residual Income", "P/E"),
        "rules": (("roe","up",0,20,15),("revenue_growth","up",-10,30,15),("net_margin","up",-5,25,15),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("pe","down",5,25,15),("pb","down",0.5,3,15))
    },
    "الرعاية الصحية والأدوية": {
        "target_pe": 14.0, "target_ev_ebitda": 9.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("roe","up",0,25,15),("revenue_growth","up",-10,30,15),("net_margin","up",-5,25,15),("net_income_growth","up",-30,50,15),("debt_equity","down",0,2,10),("fcf_margin","up",-10,20,10),("ev_ebitda","down",4,18,10),("pe","down",5,30,10))
    },
    "الأغذية والمشروبات والزراعة": {
        "target_pe": 12.0, "target_ev_ebitda": 8.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("roe","up",0,25,15),("revenue_growth","up",-10,30,10),("net_margin","up",-5,20,15),("net_income_growth","up",-30,50,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("ocf_ni","up",-0.5,2,10),("pe","down",5,25,10),("ev_ebitda","down",4,15,5))
    },
    "الأسمدة والكيماويات والبتروكيماويات": {
        "target_pe": 9.0, "target_ev_ebitda": 6.5, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("roe","up",0,25,10),("revenue_growth","up",-20,40,10),("operating_margin","up",-5,30,15),("net_income_growth","up",-30,50,10),("debt_equity","down",0,2,15),("fcf_margin","up",-10,25,15),("ev_ebitda","down",3,15,15),("pe","down",4,25,10))
    },
    "مواد البناء والمعادن والتعدين": {
        "target_pe": 9.0, "target_ev_ebitda": 6.5, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-20,40,10),("operating_margin","up",-5,30,15),("roe","up",0,25,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("fcf_margin","up",-10,25,15),("ev_ebitda","down",3,15,15),("pe","down",4,25,10))
    },
    "الصناعات الهندسية والكهربائية والمعدات": {
        "target_pe": 10.0, "target_ev_ebitda": 7.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-10,35,15),("operating_margin","up",-5,25,15),("roe","up",0,25,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("ocf_ni","up",-0.5,2,15),("ev_ebitda","down",3,16,10),("pe","down",4,25,10))
    },
    "المنسوجات والملابس والسلع المعمرة": {
        "target_pe": 9.0, "target_ev_ebitda": 6.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-15,30,10),("gross_margin","up",5,40,15),("net_margin","up",-5,20,15),("roe","up",0,25,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("fcf_margin","up",-10,20,10),("pe","down",4,25,10),("ev_ebitda","down",3,15,5))
    },
    "الورق والتعبئة والتغليف والطباعة": {
        "target_pe": 9.0, "target_ev_ebitda": 6.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-15,30,10),("gross_margin","up",5,40,15),("net_margin","up",-5,20,15),("roe","up",0,25,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("fcf_margin","up",-10,20,10),("pe","down",4,25,10),("ev_ebitda","down",3,15,5))
    },
    "النقل والشحن والخدمات البترولية": {
        "target_pe": 9.0, "target_ev_ebitda": 6.5, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("roe","up",0,20,10),("operating_margin","up",-5,25,15),("revenue_growth","up",-15,30,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("fcf_margin","up",-10,25,15),("ev_ebitda","down",3,15,15),("pe","down",4,25,10))
    },
    "الطاقة والمرافق": {
        "target_pe": 8.0, "target_ev_ebitda": 5.5, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("roe","up",0,20,10),("operating_margin","up",-5,30,15),("fcf_margin","up",-10,30,20),("debt_equity","down",0,2,15),("revenue_growth","up",-20,30,10),("ev_ebitda","down",3,12,15),("pe","down",4,22,10),("current_ratio","up",0.5,2,5))
    },
    "الاتصالات والتكنولوجيا والإعلام": {
        "target_pe": 11.0, "target_ev_ebitda": 6.5, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("roe","up",0,25,15),("operating_margin","up",0,35,15),("revenue_growth","up",-10,30,10),("debt_equity","down",0,2,10),("fcf_margin","up",-10,30,20),("ev_ebitda","down",3,15,15),("pe","down",5,30,5),("dividend_yield","up",0,10,5))
    },
    "السياحة والفنادق والترفيه": {
        "target_pe": 10.0, "target_ev_ebitda": 7.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-20,40,15),("operating_margin","up",-10,30,15),("roe","up",0,20,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("fcf_margin","up",-15,25,15),("ev_ebitda","down",3,16,10),("pe","down",4,25,10))
    },
    "التعليم والخدمات التعليمية": {
        "target_pe": 12.0, "target_ev_ebitda": 8.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-10,35,15),("operating_margin","up",0,35,15),("roe","up",0,25,15),("debt_equity","down",0,2,10),("current_ratio","up",0.5,2,10),("fcf_margin","up",-10,25,15),("ev_ebitda","down",4,18,10),("pe","down",5,30,10))
    },
    "المقاولات والتشييد والخدمات الهندسية": {
        "target_pe": 8.0, "target_ev_ebitda": 6.0, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-20,40,15),("operating_margin","up",-5,25,15),("roe","up",0,20,10),("debt_equity","down",0,2,15),("current_ratio","up",0.5,2,10),("ocf_ni","up",-0.5,2,15),("ev_ebitda","down",3,15,10),("pe","down",4,22,10))
    },
    "التجزئة والتوزيع والتجارة": {
        "target_pe": 10.0, "target_ev_ebitda": 7.5, "models": ("DCF", "EV/EBITDA", "P/E"),
        "rules": (("revenue_growth","up",-10,35,15),("net_margin","up",-5,20,10),("roe","up",0,25,15),("debt_equity","down",0,2,10),("current_ratio","up",0.5,2,10),("ocf_ni","up",-0.5,2,15),("pe","down",4,25,15),("ev_ebitda","down",3,16,10))
    }
}

# ربط أسماء القطاعات الجديدة بملفات التقييم المحافظة الأقرب المتاحة.
SECTOR_PROFILES.setdefault("النقل والشحن", SECTOR_PROFILES.get("النقل والشحن والخدمات البترولية", {}))
SECTOR_PROFILES.setdefault("الموارد الأساسية والكيماويات", SECTOR_PROFILES.get("الأسمدة والكيماويات والبتروكيماويات", {}))
SECTOR_PROFILES.setdefault("مواد البناء", SECTOR_PROFILES.get("مواد البناء والمعادن والتعدين", {}))
SECTOR_PROFILES.setdefault("الاتصالات والإعلام وتكنولوجيا المعلومات", SECTOR_PROFILES.get("الاتصالات والتكنولوجيا والإعلام", {}))
SECTOR_PROFILES.setdefault("السياحة والترفيه", SECTOR_PROFILES.get("السياحة والفنادق والترفيه", {}))
SECTOR_PROFILES.setdefault("الخدمات التعليمية", SECTOR_PROFILES.get("التعليم والخدمات التعليمية", {}))
SECTOR_PROFILES.setdefault("التجارة والموزعون", SECTOR_PROFILES.get("التجزئة والتوزيع والتجارة", {}))
SECTOR_PROFILES.setdefault("المرافق", SECTOR_PROFILES.get("الطاقة والمرافق", {}))

def get_sector_classification(symbol):
    ticker = str(symbol).replace(".CA", "").upper()
    sector = SECTOR_BY_TICKER.get(ticker, "غير مصنف")
    review = ticker in SECTOR_REVIEW_TICKERS or sector == "غير مصنف"
    profile = SECTOR_PROFILES.get(sector, {})
    return {
        "ticker": ticker,
        "sector": sector,
        "status": "معلّق للمراجعة" if review else "معتمد مبدئيًا",
        "profile": profile,
        "review": review
    }

def calculate_financial_metrics(symbol, snapshot, latest_close=np.nan, price_date="", cost_equity_pct=18.0,
                                base_growth_pct=5.0, terminal_growth_pct=3.0, target_pe=10.0):
    """تحليل مالي محافظ؛ لا يستبدل البيانات المفقودة بأرقام تقديرية."""
    income = snapshot.get("income", pd.DataFrame())
    balance = snapshot.get("balance", pd.DataFrame())
    cashflow = snapshot.get("cashflow", pd.DataFrame())
    info = snapshot.get("info", {}) or {}
    sector_data = get_sector_classification(symbol)
    sector_name = sector_data["sector"]
    sector_profile = sector_data["profile"]
    ticker_code = str(symbol).replace('.CA', '').upper()
    price_currency = SYMBOL_CURRENCIES.get(ticker_code, "EGP")
    financial_currency = str(snapshot.get("currency") or "").upper().strip()
    statement_currency_map = {str(k): str(v).upper().strip() for k, v in snapshot.get("statement_currencies", {}).items() if v}
    nonempty_statement_keys = [k for k in ("income", "balance", "cashflow") if isinstance(snapshot.get(k), pd.DataFrame) and not snapshot.get(k).empty]
    statement_currency_values = set(statement_currency_map.values())
    all_statements_currency_verified = bool(nonempty_statement_keys) and all(statement_currency_map.get(k) == financial_currency for k in nonempty_statement_keys)
    currency_valid = bool(financial_currency and financial_currency == price_currency and all_statements_currency_verified and statement_currency_values == {financial_currency})
    currency_note = (f"عملة القوائم {financial_currency or 'غير مؤكدة'} مقابل عملة سعر التداول {price_currency}؛ تم إيقاف القيمة العادلة حتى تطابق العملتين." if not currency_valid else f"عملة القوائم وسعر التداول متطابقتان: {price_currency}.")

    revenue = _financial_latest(income, ["Total Revenue", "Operating Revenue", "Revenue", "TotalRevenue"])
    if not np.isfinite(revenue):
        try: revenue = float(info.get("totalRevenue", np.nan))
        except Exception: pass
    gross_profit = _financial_latest(income, ["Gross Profit", "GrossProfit"])
    operating_income = _financial_latest(income, ["Operating Income", "Operating Income Loss", "OperatingIncome"])
    net_income = _financial_latest(income, ["Net Income", "Net Income Common Stockholders", "Net Income Continuous Operations", "NetIncome", "Net Income From Continuing Operations"])
    if not np.isfinite(net_income):
        try: net_income = float(info.get("netIncomeToCommon", np.nan))
        except Exception: pass
    eps = _financial_latest(income, ["Diluted EPS", "Basic EPS", "DilutedEPS", "BasicEPS"])
    eps_values = _financial_series(income, ["Diluted EPS", "Basic EPS", "DilutedEPS", "BasicEPS"])
    eps_normalized = float(eps_values.head(3).median()) if len(eps_values) >= 2 else eps
    if not np.isfinite(eps):
        try: eps = float(info.get("trailingEps", np.nan))
        except Exception: eps = np.nan
    if not np.isfinite(eps_normalized): eps_normalized = eps

    total_assets = _financial_latest(balance, ["Total Assets"])
    equity = _financial_latest(balance, ["Stockholders Equity", "Total Stockholder Equity", "Total Equity Gross Minority Interest", "Common Stock Equity", "StockholdersEquity", "TotalEquityGrossMinorityInterest"])
    current_assets = _financial_latest(balance, ["Current Assets", "Total Current Assets"])
    current_liabilities = _financial_latest(balance, ["Current Liabilities", "Total Current Liabilities"])
    total_debt = _financial_latest(balance, ["Total Debt"])
    if not np.isfinite(total_debt):
        short_debt = _financial_latest(balance, ["Current Debt", "Short Long Term Debt", "Current Debt And Capital Lease Obligation"])
        long_debt = _financial_latest(balance, ["Long Term Debt", "Long Term Debt And Capital Lease Obligation"])
        # لا نعتبر الجزء المفقود من الدين صفرًا؛ نحتاج المكونين أو إجمالي الدين الصريح.
        if np.isfinite(short_debt) and np.isfinite(long_debt):
            total_debt = short_debt + long_debt
    cash = _financial_latest(balance, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments", "Cash And Short Term Investments"])

    operating_cashflow = _financial_latest(cashflow, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities", "Total Cash From Operating Activities", "OperatingCashFlow"])
    capex = _financial_latest(cashflow, ["Capital Expenditure", "Capital Expenditures", "CapitalExpenditure"])
    free_cashflow = np.nan
    if sector_name == "البنوك":
        # Bank operating cash flows are dominated by deposits/loans and are not industrial FCF.
        free_cashflow = np.nan
    elif np.isfinite(operating_cashflow) and np.isfinite(capex):
        free_cashflow = operating_cashflow + capex if capex < 0 else operating_cashflow - capex
    elif np.isfinite(_financial_latest(cashflow, ["Free Cash Flow"])):
        free_cashflow = _financial_latest(cashflow, ["Free Cash Flow"])

    price = float(latest_close) if pd.notna(latest_close) else np.nan
    shares = np.nan
    shares_source = "غير متاح"
    for _shares_key in ("sharesOutstanding", "impliedSharesOutstanding"):
        try:
            _candidate_shares = float(info.get(_shares_key, np.nan))
            if np.isfinite(_candidate_shares) and _candidate_shares > 0:
                shares = _candidate_shares
                shares_source = _shares_key
                break
        except Exception:
            continue
    # Derive total shares from market cap only when both market cap and financial statements
    # are explicitly sourced from Yahoo in the same verified EGP currency. Never use Mubasher
    # display market-cap figures whose scale may be abbreviated/ambiguous.
    if (not np.isfinite(shares) or shares <= 0) and currency_valid and snapshot.get("field_sources", {}).get("marketCap") == "Yahoo Finance" and np.isfinite(price) and price > 0:
        try:
            market_cap_for_shares = float(info.get("marketCap", np.nan))
            if np.isfinite(market_cap_for_shares) and market_cap_for_shares > 0:
                shares = market_cap_for_shares / price
                shares_source = "Yahoo marketCap / Technical Engine close"
        except Exception:
            pass
    # Mubasher يورد Book Value للسهم؛ نستنتج إجمالي حقوق الملكية فقط عند توافر عدد الأسهم من مصدر.
    if (not np.isfinite(equity) or equity <= 0) and np.isfinite(shares) and shares > 0:
        try:
            source_bvps = float(info.get("bookValue", np.nan))
            if np.isfinite(source_bvps) and source_bvps > 0:
                equity = source_bvps * shares
        except Exception:
            pass
    bvps = equity / shares if np.isfinite(equity) and np.isfinite(shares) and shares > 0 else np.nan
    roe = net_income / equity * 100.0 if np.isfinite(net_income) and np.isfinite(equity) and equity > 0 else np.nan
    roa = net_income / total_assets * 100.0 if np.isfinite(net_income) and np.isfinite(total_assets) and total_assets > 0 else np.nan
    gross_margin = gross_profit / revenue * 100.0 if np.isfinite(gross_profit) and np.isfinite(revenue) and revenue > 0 else np.nan
    operating_margin = operating_income / revenue * 100.0 if np.isfinite(operating_income) and np.isfinite(revenue) and revenue > 0 else np.nan
    net_margin = net_income / revenue * 100.0 if np.isfinite(net_income) and np.isfinite(revenue) and revenue > 0 else np.nan
    current_ratio = current_assets / current_liabilities if np.isfinite(current_assets) and np.isfinite(current_liabilities) and current_liabilities > 0 else np.nan
    debt_equity = total_debt / equity if np.isfinite(total_debt) and np.isfinite(equity) and equity > 0 else np.nan
    ocf_ni = operating_cashflow / net_income if np.isfinite(operating_cashflow) and np.isfinite(net_income) and net_income != 0 else np.nan
    fcf_margin = free_cashflow / revenue * 100.0 if np.isfinite(free_cashflow) and np.isfinite(revenue) and revenue > 0 else np.nan
    revenue_growth = _financial_growth(income, ["Total Revenue", "Operating Revenue", "Revenue"])
    net_income_growth = _financial_growth(income, ["Net Income", "Net Income Common Stockholders", "Net Income Continuous Operations"])
    pe = price / eps if np.isfinite(price) and np.isfinite(eps) and eps > 0 else np.nan
    pb = price / bvps if np.isfinite(price) and np.isfinite(bvps) and bvps > 0 else np.nan
    ps = price / (revenue / shares) if np.isfinite(price) and np.isfinite(revenue) and np.isfinite(shares) and shares > 0 and revenue > 0 else np.nan
    ebitda = _financial_latest(income, ["EBITDA", "Normalized EBITDA"])
    market_cap = price * shares if np.isfinite(price) and np.isfinite(shares) and shares > 0 else np.nan
    ev_ebitda = ((market_cap + total_debt - cash) / ebitda
                 if np.isfinite(market_cap) and np.isfinite(total_debt) and np.isfinite(cash)
                 and np.isfinite(ebitda) and ebitda > 0 else np.nan)
    if not currency_valid:
        pe = pb = ps = ev_ebitda = np.nan

    dividend_yield = np.nan
    try:
        raw_yield = float(info.get("dividendYield", np.nan))
        if np.isfinite(raw_yield): dividend_yield = raw_yield * 100.0 if abs(raw_yield) <= 1 else raw_yield
    except Exception: pass
    if currency_valid and not np.isfinite(dividend_yield) and np.isfinite(price) and price > 0:
        divs = snapshot.get("dividends", pd.Series(dtype=float))
        try:
            if isinstance(divs, pd.Series) and not divs.empty:
                cutoff = pd.Timestamp.now(tz=None) - pd.Timedelta(days=365)
                annual_div = pd.to_numeric(divs[divs.index >= cutoff], errors="coerce").sum()
                dividend_yield = float(annual_div / price * 100.0)
        except Exception: pass
    if not currency_valid:
        dividend_yield = np.nan

    # درجة مالية قطاعية: تختلف المؤشرات وأوزانها حسب طبيعة النشاط.
    score_metric_values = {
        "roe": roe, "roa": roa, "net_margin": net_margin,
        "revenue_growth": revenue_growth, "net_income_growth": net_income_growth,
        "current_ratio": current_ratio, "debt_equity": debt_equity,
        "ocf_ni": ocf_ni, "fcf_margin": fcf_margin, "pe": pe, "pb": pb,
        "operating_margin": operating_margin, "gross_margin": gross_margin,
        "ev_ebitda": ev_ebitda, "dividend_yield": dividend_yield
    }
    sector_rules = sector_profile.get("rules", ())
    valid_parts = []
    for metric_key, direction, low, high, weight in sector_rules:
        metric_value = score_metric_values.get(metric_key, np.nan)
        metric_score = _score_up(metric_value, low, high) if direction == "up" else _score_down(metric_value, low, high)
        if np.isfinite(metric_score):
            valid_parts.append((metric_score, weight))
    coverage = sum(weight for _, weight in valid_parts)
    financial_score = sum(value * weight for value, weight in valid_parts) / coverage if coverage >= 35 and not sector_data["review"] else np.nan

    # تقييم DCF مبسط للتدفق الحر، وResidual Income للمنشآت المالية وغيرها عند توافر المدخلات.
    ke = float(cost_equity_pct) / 100.0
    growth = float(base_growth_pct) / 100.0
    terminal_growth = float(terminal_growth_pct) / 100.0
    if terminal_growth >= ke:
        terminal_growth = max(0.0, ke - 0.01)
    dcf_value = np.nan
    if currency_valid and sector_name != "البنوك" and np.isfinite(free_cashflow) and free_cashflow > 0 and np.isfinite(shares) and shares > 0 and ke > terminal_growth:
        fcf_ps = free_cashflow / shares
        pv = 0.0
        for year in range(1, 6):
            forecast = fcf_ps * ((1.0 + growth) ** year)
            pv += forecast / ((1.0 + ke) ** year)
        terminal_fcf = fcf_ps * ((1.0 + growth) ** 5) * (1.0 + terminal_growth)
        terminal_value = terminal_fcf / (ke - terminal_growth)
        dcf_value = pv + terminal_value / ((1.0 + ke) ** 5)
        if not np.isfinite(dcf_value) or dcf_value <= 0: dcf_value = np.nan

    residual_value = np.nan
    if currency_valid and np.isfinite(bvps) and bvps > 0 and np.isfinite(roe) and ke > growth:
        roe_decimal = roe / 100.0
        residual_value = bvps + ((roe_decimal - ke) * bvps) / (ke - growth)
        if not np.isfinite(residual_value) or residual_value <= 0: residual_value = np.nan

    # نماذج التقييم تختلف حسب القطاع. مضاعفات القطاعات افتراضات معلنة وليست حقائق سوقية.
    try:
        global_pe_reference = float(target_pe)
        if not np.isfinite(global_pe_reference) or global_pe_reference <= 0:
            global_pe_reference = 10.0
    except Exception:
        global_pe_reference = 10.0
    pe_adjustment = global_pe_reference / 10.0
    sector_target_pe = float(sector_profile.get("target_pe", 10.0)) * pe_adjustment
    if currency_valid and np.isfinite(eps_normalized) and eps_normalized > 0:
        earnings_value = eps_normalized * sector_target_pe
    else:
        earnings_value = np.nan
    graham_value = np.sqrt(22.5 * eps_normalized * bvps) if currency_valid and np.isfinite(eps_normalized) and eps_normalized > 0 and np.isfinite(bvps) and bvps > 0 else np.nan

    sector_target_ev = sector_profile.get("target_ev_ebitda")
    ev_ebitda_value = np.nan
    if (currency_valid and sector_name != "البنوك" and sector_target_ev is not None and np.isfinite(ebitda) and ebitda > 0
            and np.isfinite(shares) and shares > 0
            and np.isfinite(total_debt) and np.isfinite(cash)):
        candidate_ev_value = (ebitda * float(sector_target_ev) - total_debt + cash) / shares
        if np.isfinite(candidate_ev_value) and candidate_ev_value > 0:
            ev_ebitda_value = float(candidate_ev_value)

    valuation_method = "غير متاح"
    valuation_reason = ""
    fair_value = np.nan
    allowed_models = sector_profile.get("models", ())
    model_values = {}
    if not sector_data["review"] and currency_valid:
        model_lookup = {
            "DCF": dcf_value,
            "EV/EBITDA": ev_ebitda_value,
            "Residual Income": residual_value,
            "P/E": earnings_value
        }
        model_values = {name: model_lookup.get(name, np.nan) for name in allowed_models}
    valid_models = {name: float(value) for name, value in model_values.items() if np.isfinite(value) and value > 0}
    if valid_models:
        # الوسيط بين النماذج المسموح بها للقطاع فقط، ولا يتم خلط قطاعات مختلفة.
        fair_value = float(np.median(list(valid_models.values())))
        valuation_method = "وسيط نماذج القطاع: " + " + ".join(valid_models.keys())

    if not currency_valid:
        valuation_reason = currency_note
    elif sector_data["review"]:
        valuation_reason = "تصنيف القطاع معلّق للمراجعة؛ تم إيقاف القيمة العادلة القطاعية لحين تأكيد النشاط."
    elif not np.isfinite(fair_value):
        missing = []
        for model_name in allowed_models:
            if model_name == "DCF" and not np.isfinite(dcf_value):
                missing.append("تدفقات نقدية حرة موجبة وعدد أسهم صالح لنموذج DCF")
            elif model_name == "EV/EBITDA" and not np.isfinite(ev_ebitda_value):
                missing.append("EBITDA موجب والديون/النقد وعدد الأسهم لنموذج EV/EBITDA")
            elif model_name == "Residual Income" and not np.isfinite(residual_value):
                missing.append("حقوق ملكية وربحية وROE صالح لنموذج Residual Income")
            elif model_name == "P/E" and not np.isfinite(earnings_value):
                missing.append("ربحية سهم طبيعية موجبة لنموذج P/E")
        valuation_reason = "المدخلات غير مكتملة للنماذج القطاعية: " + "؛ ".join(dict.fromkeys(missing)) if missing else "النماذج القطاعية المتاحة لا تنتج قيمة موجبة."

    upside = (fair_value / price - 1.0) * 100.0 if np.isfinite(fair_value) and np.isfinite(price) and price > 0 else np.nan
    valuation_confidence = min(100.0, coverage * 0.55 + min(len(valid_models), 3) * 15 + (10 if not sector_data["review"] and currency_valid else 0))
    if coverage < 25:
        status = "⚪ بيانات مالية غير كافية"
    elif coverage < 50:
        status = "🟡 تغطية مالية محدودة"
    else:
        status = "✅ تحليل مالي متاح"

    period = max((_financial_period(x) for x in (income, balance, cashflow) if isinstance(x, pd.DataFrame) and not x.empty), default="غير متاح")
    return {
        "السهم": symbol.replace(".CA", ""), "الحالة المالية": status,
        "التقييم المالي": round(financial_score, 2) if np.isfinite(financial_score) else np.nan,
        "تغطية البيانات %": round(coverage, 1), "الإيرادات": revenue,
        "نمو الإيرادات %": revenue_growth, "مجمل الربح": gross_profit,
        "الربح التشغيلي": operating_income, "صافي الربح": net_income,
        "نمو صافي الربح %": net_income_growth, "EPS": eps, "EPS طبيعي 3 سنوات": eps_normalized,
        "ROE %": roe, "ROA %": roa, "هامش مجمل الربح %": gross_margin,
        "هامش التشغيل %": operating_margin, "هامش صافي الربح %": net_margin,
        "إجمالي الأصول": total_assets, "حقوق الملكية": equity, "إجمالي الديون": total_debt,
        "عدد الأسهم القائمة المستخدم": shares, "مصدر عدد الأسهم": shares_source, "النقد وما يعادله": cash,
        "الدين/حقوق الملكية": debt_equity, "Current Ratio": current_ratio,
        "التدفق النقدي التشغيلي": operating_cashflow, "CapEx": capex,
        "Free Cash Flow": free_cashflow, "FCF Margin %": fcf_margin,
        "السعر المعتمد": price, "عملة السعر": price_currency, "عملة القوائم": financial_currency or "غير مؤكدة",
        "تحقق العملة": "متطابق" if currency_valid else "غير متحقق",
        "P/E": pe, "P/B": pb, "P/S": ps, "EV/EBITDA": ev_ebitda,
        "Dividend Yield %": dividend_yield, "قيمة DCF": dcf_value, "قيمة Residual Income": residual_value,
        "قيمة Graham": graham_value, "قيمة مضاعف الأرباح": earnings_value,
        "قيمة EV/EBITDA": ev_ebitda_value,
        "مضاعف EV/EBITDA القطاعي": sector_target_ev if sector_target_ev is not None else np.nan,
        "مضاعف P/E القطاعي": sector_target_pe,
        "نماذج القطاع": " + ".join(allowed_models) if allowed_models else "غير متاح",
        "عدد النماذج المتاحة": len(valid_models), "القيمة العادلة": fair_value,
        "شراء -10%": fair_value * 0.90 if np.isfinite(fair_value) else np.nan,
        "شراء -20%": fair_value * 0.80 if np.isfinite(fair_value) else np.nan,
        "شراء -30%": fair_value * 0.70 if np.isfinite(fair_value) else np.nan,
        "Upside %": upside, "منهج التقييم": valuation_method,
        "سبب عدم توافر القيمة العادلة": valuation_reason,
        "حالة اعتماد التقييم": "قيمة عادلة محسوبة مبدئيًا" if np.isfinite(fair_value) and currency_valid and not sector_data["review"] else "موقوف – لا تعتمد القيمة العادلة",
        "ثقة التقييم %": round(valuation_confidence, 1),
        "القطاع": sector_name, "حالة التصنيف": sector_data["status"],
        "مصدر التصنيف": "تصنيف EGX AI PRO MAX اليدوي" if not sector_data["review"] else "معلّق للمراجعة",
        "قطاع Yahoo": info.get("sector", "غير متاح"), "الصناعة": info.get("industry", "غير متاح"),
        "تاريخ آخر قائمة": period, "تاريخ السعر": price_date or "غير متاح",
        "المصدر": snapshot.get("source", "غير متاح"),
        "مصادر الحقول": "؛ ".join(f"{k}: {v} ({snapshot.get('field_confidence', {}).get(k, 0)}%)" for k, v in snapshot.get("field_sources", {}).items()),
        "ثقة مصادر البيانات %": round(float(np.mean(list(snapshot.get("field_confidence", {}).values()))), 1) if snapshot.get("field_confidence") else 0.0,
        "روابط مصادر الحقول": "؛ ".join(f"{k}: {v}" for k, v in snapshot.get("field_urls", {}).items() if v),
        "رابط StockAnalysis": f"https://stockanalysis.com/quote/egx/{symbol.replace('.CA','').upper()}/financials/",
        "رابط Mubasher": f"https://www.mubasher.info/markets/EGX/stocks/{symbol.replace('.CA','').upper()}",
        "رابط EGX الرسمي": "https://beta.egx.com.eg/en/media-center?tab=disclosure",
        "ملاحظة المصدر": snapshot.get("error", ""),
        "ملاحظة الوحدات/العملة": "؛ ".join(snapshot.get("unit_notes", [])) or "العملة/الوحدة غير مؤكدة",
        "سبب تحقق العملة": currency_note,
        "ملاحظة ملاءمة النماذج": ("نموذج مصرفي: P/B وP/E وResidual Income؛ تم استبعاد FCF وDCF وEV/EBITDA." if sector_name == "البنوك" else "نماذج قطاعية غير مصرفية؛ لا تُستخدم إلا النماذج ذات المدخلات المكتملة.")
    }


def scan_financial_universe(symbols, daily_data, raw_price_data=None, workers=4, cost_equity_pct=18.0, base_growth_pct=5.0, terminal_growth_pct=3.0, target_pe=10.0):
    """Financial scan: price is read exclusively from the exact daily candle frame used by Technical Engine."""
    rows = []
    def worker(symbol):
        try:
            d = extract_symbol_data(daily_data, symbol)
            close = np.nan
            close_date = "غير متاح"
            price_source = "المحلل الفني – آخر شمعة يومية"
            if not d.empty and "Close" in d.columns:
                vals = pd.to_numeric(d["Close"], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
                if not vals.empty:
                    # Do not independently download, adjust, or substitute any price source.
                    close = float(vals.iloc[-1])
                    close_date = pd.Timestamp(vals.index[-1]).strftime("%Y-%m-%d")
            snap = get_financial_snapshot(symbol)
            row = calculate_financial_metrics(symbol, snap, close, close_date, cost_equity_pct, base_growth_pct, terminal_growth_pct, target_pe)
            row["مصدر السعر"] = price_source if np.isfinite(close) else "غير متاح من شموع المحلل الفني"
            if not np.isfinite(close):
                row["سبب عدم توافر القيمة العادلة"] = "لا توجد شمعة يومية صالحة في المحلل الفني؛ تم إيقاف حساب السعر ومضاعفات السوق والقيمة العادلة."
                row["القيمة العادلة"] = np.nan
                row["شراء -10%"] = row["شراء -20%"] = row["شراء -30%"] = np.nan
                row["Upside %"] = np.nan
                row["عدد النماذج المتاحة"] = 0
                row["منهج التقييم"] = "غير متاح"
                row["حالة اعتماد التقييم"] = "موقوف – لا يوجد سعر فني"
            return row
        except Exception as exc:
            return {"السهم": symbol.replace(".CA", ""), "الحالة المالية": "❌ تعذر التحليل", "ملاحظة المصدر": str(exc)[:160], "مصدر السعر": "المحلل الفني"}
    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as executor:
        futures = {executor.submit(worker, symbol): symbol for symbol in symbols}
        progress = st.progress(0)
        status = st.empty()
        for i, future in enumerate(as_completed(futures), start=1):
            try:
                rows.append(future.result())
            except Exception as exc:
                symbol = futures[future]
                rows.append({"السهم": symbol.replace(".CA", ""), "الحالة المالية": "❌ تعذر التحليل", "ملاحظة المصدر": str(exc)[:160]})
            progress.progress(i / max(len(symbols), 1))
            status.info(f"🏦 جاري التحليل المالي: {i} من {len(symbols)}")
        status.success("✅ انتهى فحص القوائم المالية المتاحة")
    out = pd.DataFrame(rows)
    if not out.empty and "التقييم المالي" in out.columns:
        if "القطاع" in out.columns and "حالة التصنيف" in out.columns:
            confirmed = out["حالة التصنيف"].eq("معتمد مبدئيًا")
            out["ترتيب داخل القطاع"] = np.nan
            out.loc[confirmed, "ترتيب داخل القطاع"] = out.loc[confirmed].groupby("القطاع")["التقييم المالي"].rank(method="min", ascending=False)
        out = out.sort_values("التقييم المالي", ascending=False, na_position="last").reset_index(drop=True)
        out.insert(0, "الترتيب المالي", np.arange(1, len(out) + 1))
    return out


# =========================================================
# 🧠 التحليل الرئيسي
# =========================================================

def detect_liquidity_wait_setup(df_d, alignment):
    """Return a candidate only when valid trading volume is the sole missing entry gate."""
    empty = {"type": "", "reason": "", "volume_ratio": np.nan, "required_volume_ratio": np.nan}
    if df_d is None or df_d.empty:
        return empty.copy()

    last = df_d.iloc[-1]
    try:
        close = float(last.get("Close", np.nan))
        opn = float(last.get("Open", np.nan))
        high = float(last.get("High", np.nan))
        low = float(last.get("Low", np.nan))
        ema20 = float(last.get("ema20", np.nan))
        ema50 = float(last.get("ema50", np.nan))
        rsi = float(last.get("rsi", np.nan))
        macd = float(last.get("macd", np.nan))
        macd_signal = float(last.get("macd_signal", np.nan))
        atr_pct = float(last.get("atr_pct", np.nan))
        body_pct = float(last.get("body_pct", np.nan))
        resistance = float(last.get("previous_resistance", np.nan))
        volume_ratio = float(last.get("volume_ratio", np.nan))
        raw_volume = float(last.get("Volume", np.nan))
        vwap_score = float(last.get("vwap_signal_score", np.nan))
        alignment = float(alignment)
    except Exception:
        return empty.copy()

    # Missing, zero, negative, or flagged volume is a data-quality problem,
    # not a low-volume setup. Never place it in this watchlist.
    invalid_volume = any(bool(last.get(k, False)) for k in
                         ["_volume_missing", "_volume_nonfinite", "_volume_negative"])
    if (invalid_volume or not np.isfinite(raw_volume) or raw_volume <= 0
            or not np.isfinite(volume_ratio) or volume_ratio < 0):
        return empty.copy()

    price_values = [close, opn, high, low, ema20, ema50, rsi, macd,
                    macd_signal, atr_pct, body_pct]
    if not all(np.isfinite(v) for v in price_values) or close <= 0 or high <= low:
        return empty.copy()

    candle_range = max(high - low, 1e-9)
    close_location = (close - low) / candle_range
    upper_wick_ratio = (high - max(close, opn)) / candle_range

    # 1) Breakout: mirror the original breakout confirmation, relaxing ONLY
    # the strong-volume gate from 1.50x to the false-breakout safety floor 1.10x.
    breakout_price_ok = (
        np.isfinite(resistance) and close > resistance
        and volume_ratio >= 1.10 and volume_ratio < 1.50
        and 0.015 <= atr_pct <= 0.12
        and body_pct >= 0.45 and close > opn
        and close > ema20 and ema20 > ema50
        and close_location >= 0.65 and upper_wick_ratio <= 0.45
        and alignment >= 60
    )
    if breakout_price_ok:
        return {
            "type": "اختراق مستوفٍ فنيًا — الحجم أقل من 1.50x",
            "reason": f"كل شروط الاختراق الأصلية متحققة عدا الحجم: {volume_ratio:.2f}x والمطلوب 1.50x.",
            "volume_ratio": volume_ratio, "required_volume_ratio": 1.50
        }

    # 2) Confirmed support bounce: the original confirmation requires a valid
    # volume ratio >= 0.80x. Recheck every price/structure condition without it.
    # Do not label a normal pullback: determine_entry() does not gate that setup
    # on volume, so volume would NOT be its sole blocker.
    pullback = bool(last.get("pullback", False))
    support_bounce_price_ok = False
    try:
        support = float(last.get("previous_support", np.nan))
        atr_value = float(last.get("atr", close * 0.03))
        touched = (np.isfinite(support) and support > 0 and np.isfinite(atr_value)
                   and atr_value > 0 and low <= support + atr_value * 0.35
                   and low >= support - atr_value * 0.75)
        reclaimed = close > support and close >= opn
        support_bounce_price_ok = bool(touched and reclaimed)
    except Exception:
        support_bounce_price_ok = False

    if (not pullback and support_bounce_price_ok and ema20 > ema50
            and alignment >= 55 and 0 <= volume_ratio < 0.80):
        return {
            "type": "ارتداد دعم مستوفٍ فنيًا — الحجم أقل من 0.80x",
            "reason": f"شروط لمس الدعم واسترداده والإغلاق الإيجابي متحققة عدا الحجم: {volume_ratio:.2f}x والمطلوب 0.80x.",
            "volume_ratio": volume_ratio, "required_volume_ratio": 0.80
        }

    # 3) Immediate entry: exact original price/momentum/VWAP/alignment gates;
    # relax ONLY volume >= 1.00x.
    immediate_price_ok = (
        close > ema20 and close > ema50
        and rsi >= 50 and macd > macd_signal
        and np.isfinite(vwap_score) and vwap_score >= 60
        and not bool(last.get("vwap_conflict", False))
        and alignment >= 50 and 0 <= volume_ratio < 1.00
    )
    if immediate_price_ok:
        return {
            "type": "دخول فوري مستوفٍ فنيًا — الحجم أقل من 1.00x",
            "reason": f"شروط السعر والزخم وVWAP والاتجاه الأصلية متحققة عدا الحجم: {volume_ratio:.2f}x والمطلوب 1.00x.",
            "volume_ratio": volume_ratio, "required_volume_ratio": 1.00
        }

    return empty.copy()


def analyze(
    df_d,
    df_w,
    df_m,
    capital,
    risk_percent,
    max_position_pct=DEFAULT_MAX_POSITION_PCT,
    commission_pct=DEFAULT_COMMISSION_PCT,
    slippage_pct=DEFAULT_SLIPPAGE_PCT
):

    df_d = add_indicators(
        df_d
    )

    df_w = add_indicators(
        df_w
    )

    df_m = add_indicators(
        df_m
    )

    # =====================================================
    # التأكد من البيانات
    # =====================================================

    if len(df_d) < MIN_DAILY_ROWS:
        raise ValueError(
            "بيانات يومية غير كافية"
        )

    if len(df_w) < MIN_WEEKLY_ROWS:
        raise ValueError(
            "بيانات أسبوعية غير كافية"
        )

    if len(df_m) < MIN_MONTHLY_ROWS:
        raise ValueError(
            "بيانات شهرية غير كافية"
        )

    # =====================================================
    # Data Quality
    # =====================================================

    quality_d = calculate_data_quality(
        df_d
    )

    quality_w = calculate_data_quality(
        df_w
    )

    quality_m = calculate_data_quality(
        df_m
    )

    data_quality = (
        quality_d["quality"] * 0.50 +
        quality_w["quality"] * 0.30 +
        quality_m["quality"] * 0.20
    )

    # =====================================================
    # تنظيف المؤشرات
    # =====================================================

    required_daily = [
        "ema20",
        "ema50",
        "rsi",
        "macd",
        "macd_signal",
        "macd_hist",
        # Volume/money-flow indicators are optional: missing volume must not
        # invalidate otherwise complete price-based technical analysis.
        "stoch_rsi",
        "stoch_rsi_k",
        "stoch_rsi_d",
        "stoch_rsi_k_slope",
        "support",
        "resistance",
        "previous_support",
        "previous_resistance",
        "atr",
        "adx",
        "ema20_slope",
        "ema50_slope",
        "body_pct"
    ]

    required_tf = [
        "ema20",
        "ema50",
        "macd",
        "macd_signal",
        "rsi",
        "ema20_slope"
    ]

    # EMA200 لا يدخل في required_tf
    # لأننا نريد معرفة هل هو مكتمل أم لا
    df_d = df_d.dropna(
        subset=required_daily
    )

    df_w = df_w.dropna(
        subset=required_tf
    )

    df_m = df_m.dropna(
        subset=required_tf
    )

    if df_d.empty or df_w.empty or df_m.empty:
        failed_frames = []
        if df_d.empty:
            failed_frames.append("اليومي: " + ", ".join(required_daily))
        if df_w.empty:
            failed_frames.append("الأسبوعي: " + ", ".join(required_tf))
        if df_m.empty:
            failed_frames.append("الشهري: " + ", ".join(required_tf))
        raise ValueError("المؤشرات السعرية غير مكتملة بعد التنظيف — " + " | ".join(failed_frames))

    # =====================================================
    # آخر قراءة
    # =====================================================

    last_d = df_d.iloc[-1]
    last_w = df_w.iloc[-1]
    last_m = df_m.iloc[-1]

    market_price = float(
        last_d["Close"]
    )

    if market_price <= 0:
        raise ValueError(
            "سعر غير صحيح"
        )

    # =====================================================
    # Liquidity + Relative Strength
    # =====================================================
    liquidity_ratio = float(last_d.get("liquidity_ratio", np.nan))
    if not np.isfinite(liquidity_ratio):
        liquidity_ratio = 0.0
    stock_return_20 = float(last_d.get("return_20d", np.nan))
    market_return_20 = float(last_d.get("market_return_20", np.nan))
    if not np.isfinite(stock_return_20):
        stock_return_20 = 0.0
    if not np.isfinite(market_return_20):
        market_return_20 = 0.0
    relative_strength = stock_return_20 - market_return_20
    liquidity_score = 5 if liquidity_ratio >= 2 else 4 if liquidity_ratio >= 1.5 else 3 if liquidity_ratio >= 1.0 else 1 if liquidity_ratio >= 0.7 else 0
    rs_score = 5 if relative_strength >= 0.10 else 4 if relative_strength >= 0.05 else 3 if relative_strength >= 0 else 1 if relative_strength >= -0.05 else 0

    # =====================================================
    # EMA200 Quality
    # =====================================================

    daily_ema200_complete = (
        len(df_d) >= EMA200_REQUIRED_ROWS
    )

    weekly_ema200_complete = (
        len(df_w) >= EMA200_REQUIRED_ROWS
    )

    monthly_ema200_complete = (
        len(df_m) >= EMA200_REQUIRED_ROWS
    )

    ema200_status = (
        "✅ مكتمل"
        if (
            daily_ema200_complete and
            weekly_ema200_complete and
            monthly_ema200_complete
        )
        else "⚠️ غير مكتمل"
    )

    # =====================================================
    # Trend Alignment
    # =====================================================

    daily_trend_score = timeframe_score(df_d)
    weekly_trend_score = timeframe_score(df_w)
    monthly_trend_score = timeframe_score(df_m)
    alignment = trend_alignment_score(
        df_d, df_w, df_m,
        daily_score=daily_trend_score,
        weekly_score=weekly_trend_score,
        monthly_score=monthly_trend_score
    )

    # نسبة الشراء للعرض فقط — لا تؤثر على Score أو Ranking أو Entry/Risk.
    buy_percentage = calculate_buy_percentage(
        last_d,
        last_w,
        last_m,
        alignment,
        relative_strength
    )

    # =====================================================
    # Market Regime
    # =====================================================

    regime = market_regime(
        last_d
    )

    # =====================================================
    # Entry Engine
    # =====================================================

    entry_info = determine_entry(
        df_d,
        alignment
    )
    pending_liquidity_setup = detect_liquidity_wait_setup(df_d, alignment)
    liquidity_quality, liquidity_state = calculate_liquidity_quality(last_d)
    rsi_divergence = calculate_rsi_divergence(df_d)
    # Cache per-symbol diagnostics once; repeated full-frame scans add needless CPU
    # across the complete EGX universe without changing any decision threshold.
    # Missing liquidity is UNKNOWN, never an implicit approval for a new executable entry.
    if entry_info.get("type") not in ("انتظار", "لا توجد إشارة"):
        if not np.isfinite(liquidity_quality):
            entry_info = {"type":"انتظار — بيانات السيولة غير كافية", "price":float(last_d["Close"]),
                          "reason":"إشارة السعر موجودة، لكن مؤشرات الحجم/السيولة غير متاحة أو غير صالحة؛ التحليل السعري مستمر والتنفيذ مؤجل لحين توافر تأكيد سيولة صالح"}
        elif liquidity_quality < 35:
            entry_info = {"type":"انتظار بسبب ضعف السيولة", "price":float(last_d["Close"]),
                          "reason":f"إشارة السعر موجودة لكن جودة السيولة ضعيفة ({liquidity_quality:.0f}/100)؛ انتظار تحسن التدفق"}

    entry = float(
        entry_info["price"]
    )

    entry_type = entry_info["type"]
    entry_reason = entry_info["reason"]

    # =====================================================
    # Risk / Target Engine
    # =====================================================

    risk = calculate_risk_engine(
        df_d,
        entry,
        capital,
        risk_percent,
        df_w,
        df_m,
        max_position_pct=max_position_pct,
        commission_pct=commission_pct,
        slippage_pct=slippage_pct
    )

    stop = risk["stop"]

    tp1 = risk["tp1"]
    tp2 = risk["tp2"]
    tp3 = risk["tp3"]
    tp4 = risk["tp4"]

    # =====================================================
    # Score جديد من 100
    #
    # 25 Trend
    # 15 Momentum
    # 15 Volume / Money Flow
    # 10 Trend Strength
    # 10 Price Structure
    # 10 Entry Quality
    # 10 Target Quality
    # 5 Risk
    #
    # TOTAL = 100
    # =====================================================

    score = 0.0

    # =====================================================
    # 1. Trend Quality = 25
    #
    # لا نكرر EMA20/50/200 بشكل زائد
    # =====================================================

    trend_component = (
        alignment * 0.25
    )

    score += trend_component

    # =====================================================
    # 2. Momentum = 15
    # =====================================================

    rsi = float(
        last_d["rsi"]
    )

    momentum_score = 0

    if 50 <= rsi <= 65:
        momentum_score += 7

    elif 45 <= rsi < 50:
        momentum_score += 5

    elif 65 < rsi <= 70:
        momentum_score += 5

    elif 35 <= rsi < 45:
        momentum_score += 2

    if (
        last_d["macd"] >
        last_d["macd_signal"]
    ):
        momentum_score += 5

    elif last_d["macd_hist"] > 0:
        momentum_score += 3

    stoch_k = float(
        last_d["stoch_rsi_k"]
    )

    stoch_d = float(
        last_d["stoch_rsi_d"]
    )

    if stoch_k > stoch_d:
        momentum_score += 3

    score += min(
        15,
        momentum_score
    )

    # =====================================================
    # 3. Volume / Money Flow = 10
    # =====================================================

    volume_ratio = float(
        last_d["volume_ratio"]
    )

    money_score = 0

    if volume_ratio >= 2:
        money_score += 5

    elif volume_ratio >= 1.5:
        money_score += 4

    elif volume_ratio >= 1.1:
        money_score += 3

    elif volume_ratio >= 0.8:
        money_score += 1

    mfi = float(
        last_d["mfi"]
    )

    if 50 <= mfi <= 75:
        money_score += 4

    elif 40 <= mfi < 50:
        money_score += 2

    elif 75 < mfi <= 85:
        money_score += 2

    obv = float(
        last_d["obv"]
    )

    obv_ma = float(
        last_d["obv_ma"]
    )

    obv_slope = float(
        last_d["obv_slope"]
    )

    if (
        obv > obv_ma and
        obv_slope > 0
    ):
        money_score += 6

    elif (
        obv > obv_ma or
        obv_slope > 0
    ):
        money_score += 4

    elif obv_slope > 0:
        money_score += 2

    score += min(
        10,
        money_score
    )

    # =====================================================
    # 4. Trend Strength = 5
    # =====================================================

    adx_val = float(
        last_d["adx"]
    )

    strength_score = 0

    if adx_val >= 30:
        strength_score = 5
    elif adx_val >= 25:
        strength_score = 4
    elif adx_val >= 20:
        strength_score = 3
    elif adx_val >= 15:
        strength_score = 1.5

    # V9: cap ADX contribution at the declared 5 points.
    score += min(5, strength_score)

    # =====================================================
    # 5. Price Structure = 10
    # =====================================================

    structure_score = 0

    if (
        last_d["ema20_slope"] > 0 and
        last_d["ema50_slope"] > 0
    ):
        structure_score += 4

    elif last_d["ema20_slope"] > 0:
        structure_score += 2

    if (
        last_d["Close"] >
        last_d["vwap"]
    ):
        structure_score += 3

    if (
        last_d["Close"] >
        last_d["ema50"]
    ):
        structure_score += 3

    score += min(
        10,
        structure_score
    )

    # =====================================================
    # 6. Entry Quality = 10
    # =====================================================

    entry_score = 0

    if entry_type == "دخول عند Pullback":
        entry_score = 10

    elif entry_type == "دخول اختراق":
        entry_score = 9

    elif entry_type == "دخول فوري":
        entry_score = 7

    else:
        entry_score = 2

    score += entry_score

    # =====================================================
    # 7. Target Quality = 10
    # =====================================================

    target_quality = float(
        risk["target_quality"]
    )

    target_component = (
        target_quality *
        0.10
    )

    score += target_component

    # =====================================================
    # 8. Risk Quality = 5
    # =====================================================

    rr1 = float(
        risk["rr1"]
    )

    risk_pct_actual = float(
        risk["risk_pct"]
    )

    risk_score = 0

    if np.isfinite(rr1) and rr1 >= 2:
        risk_score += 3

    elif rr1 >= 1.5:
        risk_score += 2

    elif rr1 >= 1.2:
        risk_score += 1

    if risk_pct_actual <= 5:
        risk_score += 2

    elif risk_pct_actual <= 8:
        risk_score += 1

    score += min(
        5,
        risk_score
    )

    # =====================================================
    # EMA200 incomplete penalty
    # =====================================================

    incomplete_count = sum([
        not daily_ema200_complete,
        not weekly_ema200_complete,
        not monthly_ema200_complete
    ])

    if incomplete_count >= 2:
        score -= 4

    elif incomplete_count == 1:
        score -= 2

    # =====================================================
    # لا نعطي 85+ إذا كان Entry مجرد انتظار
    # =====================================================

    if entry_type == "انتظار تأكيد":

        score = min(
            score,
            69
        )

    # =====================================================
    # Final Score
    # =====================================================

    score = min(
        100,
        max(
            0,
            score
        )
    )

    # =====================================================
    # Confidence
    # =====================================================

    base_conf = ai_confidence(
        last_d,
        last_w,
        last_m,
        alignment,
        data_quality
    )

    (
        tp1_prob,
        tp2_prob,
        tp3_prob,
        tp4_prob
    ) = estimate_probabilities(
        base_conf,
        0 if not np.isfinite(risk["rr1"]) else risk["rr1"],
        0 if not np.isfinite(risk["rr2"]) else risk["rr2"],
        0 if not np.isfinite(risk["rr3"]) else risk["rr3"],
        0 if not np.isfinite(risk["rr4"]) else risk["rr4"],
        alignment,
        adx_val
    )

    # =====================================================
    # Signal
    # =====================================================

    if (
        score >= 85 and
        np.isfinite(rr1) and rr1 >= 1.5 and
        alignment >= 65 and
        entry_type != "انتظار تأكيد"
    ):

        signal = "🔥 قوي جداً"

    elif (
        score >= 70 and
        np.isfinite(rr1) and rr1 >= 1.3 and
        entry_type != "انتظار تأكيد"
    ):

        signal = "🟢 قوي"

    elif score >= 55:

        signal = "🟡 متوسط"

    else:

        signal = "⚠️ متابعة"

    # =====================================================
    # المدة المتوقعة
    # =====================================================

    volatility = (
        float(last_d["atr"]) /
        entry
    )

    if volatility > 0.07:
        time_est = "1 - 3 أسابيع"

    elif volatility > 0.04:
        time_est = "3 - 8 أسابيع"

    elif volatility > 0.02:
        time_est = "1 - 3 شهور"

    else:
        time_est = "2 - 4 شهور"

    # =====================================================
    # النتيجة
    # =====================================================

    return {

        "التقييم": round(
            score,
            2
        ),

        "نسبة الشراء %": buy_percentage,

        "الإشارة": signal,

        "الاتجاه": regime,

        "نوع الدخول": entry_type,

        "سبب الدخول": entry_reason,

        "سعر الدخول": round(
            entry,
            2
        ),

        "وقف الخسارة": round(
            stop,
            2
        ),

        "الهدف الأول": round(
            tp1,
            2
        ),

        "الهدف الثاني": round(
            tp2,
            2
        ),

        "الهدف الثالث": round(
            tp3,
            2
        ),

        "الهدف الرابع": round(
            tp4,
            2
        ),

        "سبب الهدف الأول": risk[
            "tp1_reason"
        ],

        "سبب الهدف الثاني": risk[
            "tp2_reason"
        ],

        "سبب الهدف الثالث": risk[
            "tp3_reason"
        ],

        "سبب الهدف الرابع": risk[
            "tp4_reason"
        ],

        "نوع الهدف الأول": risk[
            "tp1_category"
        ],

        "نوع الهدف الثاني": risk[
            "tp2_category"
        ],

        "نوع الهدف الثالث": risk[
            "tp3_category"
        ],

        "نوع الهدف الرابع": risk[
            "tp4_category"
        ],

        "ربح الهدف الأول %": round(
            risk["tp1_profit_pct"],
            2
        ),

        "ربح الهدف الثاني %": round(
            risk["tp2_profit_pct"],
            2
        ),

        "ربح الهدف الثالث %": round(
            risk["tp3_profit_pct"],
            2
        ),

        "ربح الهدف الرابع %": round(
            risk["tp4_profit_pct"],
            2
        ),

        "R/R الهدف الأول": round(
            risk["rr1"],
            2
        ),

        "R/R الهدف الثاني": round(
            risk["rr2"],
            2
        ),

        "R/R الهدف الثالث": round(
            risk["rr3"],
            2
        ),

        "R/R الهدف الرابع": round(
            risk["rr4"],
            2
        ),

        "ثقة الهدف الأول %": round(
            tp1_prob * 100,
            1
        ),

        "ثقة الهدف الثاني %": round(
            tp2_prob * 100,
            1
        ),

        "ثقة الهدف الثالث %": round(
            tp3_prob * 100,
            1
        ),

        "ثقة الهدف الرابع %": round(
            tp4_prob * 100,
            1
        ),

        "جودة الأهداف": round(
            target_quality,
            1
        ),

        "EMA200": ema200_status,

        "التذبذب ATR %": round(
            volatility * 100,
            2
        ),

        "قوة الاتجاه ADX": round(
            adx_val,
            2
        ),

        "مؤشر RSI": round(
            rsi,
            2
        ),

        "المدة المتوقعة": time_est,
        "السيولة Ratio": round(liquidity_ratio, 2),
        "قوة السيولة": round(liquidity_score + rs_score, 2),
        "Relative Strength %": round(relative_strength * 100, 2),
        "Relative Strength مقابل القطاع %": round((stock_return_20 - float(last_d.get("sector_return_20", np.nan))) * 100, 2) if np.isfinite(last_d.get("sector_return_20", np.nan)) else np.nan,
        "تأكيد ارتداد الدعم": bool(support_bounce_confirmation(df_d)),
        "قوة الاتجاه اليومي /100": round(daily_trend_score, 1),
        "قوة الاتجاه الأسبوعي /100": round(weekly_trend_score, 1),
        "قوة الاتجاه الشهري /100": round(monthly_trend_score, 1),
        "VWAP": round(float(last_d.get("vwap", np.nan)), 4) if np.isfinite(last_d.get("vwap", np.nan)) else np.nan,
        "VWAP Cumulative": round(float(last_d.get("vwap_cumulative", np.nan)), 4) if np.isfinite(last_d.get("vwap_cumulative", np.nan)) else np.nan,
        "VWAP Rolling 20": round(float(last_d.get("vwap_rolling20", np.nan)), 4) if np.isfinite(last_d.get("vwap_rolling20", np.nan)) else np.nan,
        "VWAP Smart Score /100": round(float(last_d.get("vwap_signal_score", np.nan)), 1) if np.isfinite(last_d.get("vwap_signal_score", np.nan)) else np.nan,
        "VWAP Smart State": str(last_d.get("vwap_state", "غير متاح")),
        "VWAP Conflict": bool(last_d.get("vwap_conflict", False)),
        "VWAP Rolling Weight %": round(float(last_d.get("vwap_rolling_weight", np.nan))*100, 1) if np.isfinite(last_d.get("vwap_rolling_weight", np.nan)) else np.nan,
        "VWAP Cumulative Weight %": round(float(last_d.get("vwap_cumulative_weight", np.nan))*100, 1) if np.isfinite(last_d.get("vwap_cumulative_weight", np.nan)) else np.nan,
        "VWAP Method": str(last_d.get("vwap_method", "Adaptive Cumulative + Rolling 20-session (daily OHLCV proxy)")),
        "RSI Divergence": rsi_divergence["type"],
        "RSI Bullish Divergence": rsi_divergence["bullish"],
        "RSI Bearish Divergence": rsi_divergence["bearish"],
        "جودة السيولة /100": round(liquidity_quality, 1) if np.isfinite(liquidity_quality) else np.nan,
        "حالة السيولة": liquidity_state,
        "حالة الاختراق": ("اختراق مؤكد" if bool(last_d.get("breakout_confirmed", False)) else ("خطر اختراق كاذب" if bool(last_d.get("breakout_false_risk", False)) else "لا يوجد اختراق مؤكد")),
        "عدد الأهداف الهيكلية": int(risk.get("structural_target_count", 0)),
        "إعداد فني ينتظر السيولة": pending_liquidity_setup.get("type", ""),
        "سبب انتظار السيولة": pending_liquidity_setup.get("reason", ""),
        "نسبة الحجم الحالية x": round(float(pending_liquidity_setup.get("volume_ratio", np.nan)), 2) if np.isfinite(pending_liquidity_setup.get("volume_ratio", np.nan)) else np.nan,
        "نسبة الحجم المطلوبة x": round(float(pending_liquidity_setup.get("required_volume_ratio", np.nan)), 2) if np.isfinite(pending_liquidity_setup.get("required_volume_ratio", np.nan)) else np.nan,
        "درجة القوة الفنية بدون السيولة /100": round(min(100, score + max(0, 10 - min(10, money_score)) + (8 if pending_liquidity_setup.get("type", "").startswith("Pullback") else 7 if "اختراق" in pending_liquidity_setup.get("type", "") else 5 if pending_liquidity_setup.get("type", "") else 0) ), 1),

        # =================================================
        # معلومات داخلية
        # =================================================

        "_entry_type": entry_type,

        "_trend_alignment": round(
            alignment,
            2
        ),

        "_data_quality": round(
            data_quality,
            2
        ),

        "_ema200_daily": (
            "مكتمل"
            if daily_ema200_complete
            else "غير مكتمل"
        ),

        "_ema200_weekly": (
            "مكتمل"
            if weekly_ema200_complete
            else "غير مكتمل"
        ),

        "_ema200_monthly": (
            "مكتمل"
            if monthly_ema200_complete
            else "غير مكتمل"
        ),

        "_risk_pct": round(
            risk["risk_pct"],
            2
        ),

        "_rr1": round(
            risk["rr1"],
            2
        ),

        "_rr2": round(
            risk["rr2"],
            2
        ),

        "_rr3": round(
            risk["rr3"],
            2
        ),

        "_rr4": round(
            risk["rr4"],
            2
        ),

        "_target_quality": round(
            target_quality,
            2
        ),

        "_position_size": round(
            risk["position_size"],
            2
        ),

        "_position_value": round(
            risk["position_value"],
            2
        ),
        "_allowed_loss": round(risk.get("allowed_loss", np.nan), 2),
        "_effective_risk_per_share": round(risk.get("effective_risk_per_share", np.nan), 4),
        "_max_position_pct_applied": round(risk.get("max_position_pct_applied", np.nan), 2),

        "_obv": round(
            obv,
            2
        ),

        "_obv_ma": round(
            obv_ma,
            2
        ),

        "_stoch_rsi_k": round(
            stoch_k,
            4
        ),

        "_stoch_rsi_d": round(
            stoch_d,
            4
        ),

        "_vwap": round(float(last_d.get("vwap", np.nan)), 4),
        "_vwap_cumulative": round(float(last_d.get("vwap_cumulative", np.nan)), 4) if np.isfinite(last_d.get("vwap_cumulative", np.nan)) else np.nan,
        "_vwap_rolling20": round(float(last_d.get("vwap_rolling20", np.nan)), 4) if np.isfinite(last_d.get("vwap_rolling20", np.nan)) else np.nan,
        "_vwap_score": round(float(last_d.get("vwap_signal_score", np.nan)), 1) if np.isfinite(last_d.get("vwap_signal_score", np.nan)) else np.nan,
        "_vwap_state": str(last_d.get("vwap_state", "غير متاح")),
        "_vwap_conflict": bool(last_d.get("vwap_conflict", False)),

        "_pullback_quality": round(
            float(
                last_d.get(
                    "pullback_quality_score",
                    0
                )
            ),
            2
        ),

        "_volume_ratio": round(
            volume_ratio,
            2
        ),
        "_pending_liquidity_candidate": bool(
            pending_liquidity_setup.get("type")
            and entry_info.get("type") == "انتظار تأكيد"
            and np.isfinite(pending_liquidity_setup.get("volume_ratio", np.nan))
            and np.isfinite(pending_liquidity_setup.get("required_volume_ratio", np.nan))
            and pending_liquidity_setup["volume_ratio"] < pending_liquidity_setup["required_volume_ratio"]
            and min(100, score + max(0, 10 - min(10, money_score)) + 5) >= 70
            and alignment >= 55 and np.isfinite(rr1) and rr1 >= 1.30
            and target_quality >= 50 and not rsi_divergence.get("bearish", False)
            and daily_trend_score >= 45 and weekly_trend_score >= 45 and monthly_trend_score >= 45
        ),
        "_liquidity_ratio": round(liquidity_ratio, 2),
        "_relative_strength": round(relative_strength * 100, 2),
        "_structural_target_count": int(risk.get("structural_target_count", 0))
    }


# =========================================================
# 🧪 V9 REALISTIC HISTORICAL BACKTEST / VALIDATION ENGINE
# =========================================================
def _bt_signal(row):
    """Signal logic shared by the V9 backtest. Only signal-bar information."""
    try:
        close=float(row["Close"]); ema20=float(row["ema20"]); ema50=float(row["ema50"])
        rsi=float(row["rsi"]); macd=float(row["macd"]); macd_signal=float(row["macd_signal"])
        vol_ratio=float(row["volume_ratio"]); body_pct=float(row["body_pct"]); atr_pct=float(row["atr_pct"])
    except Exception:
        return False
    if not all(np.isfinite(x) for x in [close,ema20,ema50,rsi,macd,macd_signal,vol_ratio,body_pct,atr_pct]):
        return False
    breakout=bool(row.get("breakout",False))
    pullback=bool(row.get("pullback",False))
    try:
        vwap_score = float(row.get("vwap_signal_score", np.nan))
        alignment = float(row.get("trend_alignment", np.nan))
        vwap_conflict = bool(row.get("vwap_conflict", False))
    except Exception:
        return False
    if not np.isfinite(alignment):
        return False
    vwap_ok = bool(np.isfinite(vwap_score) and vwap_score >= 60 and not vwap_conflict)
    # نفس شروط determine_entry: VWAP شرط للدخول الفوري فقط، وليس للاختراق أو Pullback.
    immediate=(close>ema20>ema50 and rsi>=50 and macd>macd_signal and vol_ratio>=1.0
               and 0.015<=atr_pct<=0.12 and alignment>=50 and vwap_ok)
    try: prev_res=float(row.get("previous_resistance",np.nan))
    except Exception: prev_res=np.nan
    breakout_signal = bool(breakout and np.isfinite(prev_res) and close > prev_res
                           and vol_ratio >= 1.5 and 0.015 <= atr_pct <= 0.12
                           and body_pct >= 0.45 and alignment >= 60)
    # تأكيد ارتداد الدعم محسوب من بيانات الشمعة الحالية فقط، بنفس شروط المحرك.
    try:
        support=float(row.get("previous_support", np.nan)); low=float(row.get("Low", np.nan))
        open_price=float(row.get("Open", np.nan)); atr_value=float(row.get("atr", np.nan))
        bounce_confirmed=(np.isfinite([support,low,open_price,atr_value,vol_ratio]).all()
                          and support>0 and atr_value>0
                          and low <= support + atr_value*0.35 and low >= support - atr_value*0.75
                          and close > support and close >= open_price and vol_ratio >= 0.8)
    except Exception:
        bounce_confirmed=False
    pullback_signal = bool((pullback or bounce_confirmed) and ema20 > ema50 and alignment >= 55)
    return bool(breakout_signal or pullback_signal or immediate)


def _bt_structural_targets(row, entry):
    vals=[]
    for col,name in [
        ("previous_resistance","مقاومة يومية سابقة"),("resistance","مقاومة يومية"),
        ("confirmed_swing_high","آخر Swing High مؤكد"),("fib_ext_1272","Fib 127.2%"),
        ("fib_ext_1618","Fib 161.8%"),("fib_ext_2000","Fib 200%")]:
        try:
            x=float(row.get(col,np.nan))
            if np.isfinite(x) and x>entry*1.001: vals.append((x,name))
        except Exception: pass
    vals=sorted(vals,key=lambda z:z[0])
    out=[]
    for x,name in vals:
        if not out or abs(x-out[-1][0])/max(out[-1][0],1e-9)>=0.008:
            out.append((x,name))
        if len(out)>=4: break
    return out


def _simulate_bt_window(df, start_idx, end_idx, commission_pct=0.15, slippage_pct=0.10, risk_percent=2.0, max_position_pct=20.0):
    trades=[]; equity=1.0; peak=1.0; max_dd=0.0; next_allowed=start_idx
    signals=entries=skipped_no_target=skipped_bad_stop=0
    warmup=max(BACKTEST_WARMUP,220)
    for i in range(max(start_idx,warmup), min(end_idx,len(df)-2)):
        if i<next_allowed: continue
        row=df.iloc[i]; signals+=1
        try:
            needed=["Open","High","Low","Close","ema20","ema50","rsi","macd","macd_signal","atr","volume_ratio","body_pct","atr_pct"]
            if not all(np.isfinite(float(row.get(c,np.nan))) for c in needed): continue
            atr_val=float(row["atr"]); close=float(row["Close"])
            if atr_val<=0 or close<=0 or not _bt_signal(row): continue
            raw_entry=float(df.iloc[i+1]["Open"])
            if not np.isfinite(raw_entry) or raw_entry<=0: continue
            # Buy-side execution cost: worse fill.
            entry=raw_entry*(1+slippage_pct/100.0+commission_pct/100.0)
            try: swing=float(row.get("confirmed_swing_low",np.nan))
            except Exception: swing=np.nan
            if np.isfinite(swing) and 0<swing<entry:
                stop=max(swing-atr_val*0.20, entry-atr_val*1.50)
            else: stop=entry-atr_val*1.50
            if not np.isfinite(stop) or stop<=0 or stop>=entry:
                skipped_bad_stop+=1; continue
            targets=_bt_structural_targets(row,entry)
            # V9 STRICT: no ATR target fallback. No structural target = no trade.
            if not targets:
                skipped_no_target+=1; continue
            tprices=[x[0] for x in targets]
            # Partial exits: 25% at each available target. Remainder exits on trailing stop / final close.
            remaining=1.0; realized=0.0; tp_hits=0; exit_i=None
            trail=stop
            for j in range(i+1,min(end_idx,len(df))):
                bar=df.iloc[j]
                try: low=float(bar["Low"]); high=float(bar["High"]); close_j=float(bar["Close"])
                except Exception: continue
                # Conservative execution: stop wins ties; a downside opening gap fills at the worse open.
                open_j = float(bar.get("Open", np.nan))
                if low<=trail:
                    stop_fill = min(trail, open_j) if np.isfinite(open_j) and open_j > 0 else trail
                    exit_raw=stop_fill*(1-slippage_pct/100.0-commission_pct/100.0)
                    realized += remaining*((exit_raw-entry)/entry); remaining=0; exit_i=j; break
                while tp_hits<len(tprices) and high>=tprices[tp_hits]:
                    qty=min(0.25,remaining)
                    exit_raw=tprices[tp_hits]*(1-slippage_pct/100.0-commission_pct/100.0)
                    realized += qty*((exit_raw-entry)/entry)
                    remaining-=qty; tp_hits+=1
                    # Progressive trailing: break-even after TP1, then prior-bar low / ATR trail.
                    if tp_hits==1: trail=max(trail,entry)
                    else: trail=max(trail,float(bar["Low"]), close_j-atr_val*1.5)
                if remaining<=1e-9:
                    exit_i=j; break
                # trailing update only after a confirmed target hit
                if tp_hits>0:
                    trail=max(trail,close_j-atr_val*1.5)
            if remaining>1e-9:
                j=min(end_idx-1,len(df)-1)
                exit_raw=float(df.iloc[j]["Close"])*(1-slippage_pct/100.0-commission_pct/100.0)
                realized += remaining*((exit_raw-entry)/entry); exit_i=j
            # Position sizing is based on the configured account risk and stop distance.
            # Include estimated round-trip commission/slippage in the risk budget, then
            # apply the configured maximum position cap. Exposure is a fraction of equity.
            try:
                safe_risk_pct = float(np.clip(float(risk_percent), 0.0, 10.0))
            except Exception:
                safe_risk_pct = 2.0
            try:
                safe_max_position_pct = float(np.clip(float(max_position_pct), 1.0, 100.0))
            except Exception:
                safe_max_position_pct = 20.0
            friction_rate = (max(0.0, float(commission_pct)) * 2.0 + max(0.0, float(slippage_pct)) * 2.0) / 100.0
            effective_stop_distance = ((entry - stop) / entry) + friction_rate
            risk_budget_fraction = safe_risk_pct / 100.0
            exposure = min(
                safe_max_position_pct / 100.0,
                risk_budget_fraction / effective_stop_distance if effective_stop_distance > 0 else 0.0
            )
            exposure = float(np.clip(exposure, 0.0, 1.0))
            if exposure <= 0:
                continue
            entries += 1
            ret=float(realized) * exposure
            equity*=max(0.0001,1+ret); peak=max(peak,equity); max_dd=max(max_dd,(peak-equity)/peak)
            trades.append({"return":ret,"trade_return_on_position":float(realized),"exposure_pct":exposure*100.0,
                           "risk_budget_pct":safe_risk_pct,"max_position_pct":safe_max_position_pct,
                           "effective_stop_distance_pct":effective_stop_distance*100.0,
                           "tp_hits":tp_hits,"bars":int(exit_i-i),"entry":entry})
            next_allowed=max(next_allowed,int(exit_i)+1)
        except Exception:
            continue
    return trades,equity,max_dd,signals,entries,skipped_no_target,skipped_bad_stop


def _summarize_bt(trades,equity,max_dd,signals,entries,skipped_no_target,skipped_bad_stop,bars_used=None):
    rets=np.array([t["return"] for t in trades],dtype=float) if trades else np.array([],dtype=float)
    wins=rets[rets>0]; losses=rets[rets<0]
    gross_win=float(wins.sum()) if len(wins) else 0.0; gross_loss=float(abs(losses.sum())) if len(losses) else 0.0
    pf=(gross_win/gross_loss) if gross_loss>0 else (999.0 if gross_win>0 else 0.0)
    expectancy=float(rets.mean()) if len(rets) else 0.0
    std=float(rets.std(ddof=1)) if len(rets)>1 else 0.0
    # Trade-frequency ratios, deliberately NOT annualized daily Sharpe/Sortino.
    sharpe=(expectancy/std) if std>0 else 0.0
    downside_deviation=float(np.sqrt(np.mean(np.minimum(rets, 0.0) ** 2))) if len(rets) else 0.0
    sortino=(expectancy/downside_deviation) if downside_deviation>0 else 0.0
    period_bars = max(1, int(bars_used if bars_used is not None else sum(t["bars"] for t in trades)))
    cagr=equity**(252/period_bars)-1 if equity>0 and trades else 0.0
    calmar=(cagr/max_dd) if max_dd>0 else 0.0
    return {"trades":len(trades),"closed_trades":len(trades),"open_trades":0,
            "win_rate":(len(wins)/len(rets)*100 if len(rets) else 0.0),"profit_pct":(equity-1)*100,
            "max_drawdown_pct":max_dd*100,"profit_factor":pf,"avg_trade_pct":expectancy*100,
            "expectancy_pct":expectancy*100,"avg_win_pct":(wins.mean()*100 if len(wins) else 0),
            "avg_loss_pct":(losses.mean()*100 if len(losses) else 0),"sharpe":sharpe,"sortino":sortino,
            "calmar":calmar,"signals":signals,"entries":entries,"skipped_no_target":skipped_no_target,
            "skipped_bad_stop":skipped_bad_stop,"tp1_hit_rate":(sum(t["tp_hits"]>=1 for t in trades)/len(trades)*100 if trades else 0),
            "tp2_hit_rate":(sum(t["tp_hits"]>=2 for t in trades)/len(trades)*100 if trades else 0),
            "tp3_hit_rate":(sum(t["tp_hits"]>=3 for t in trades)/len(trades)*100 if trades else 0),
            "tp4_hit_rate":(sum(t["tp_hits"]>=4 for t in trades)/len(trades)*100 if trades else 0),
            "bars_used":sum(t["bars"] for t in trades) if trades else 0}



def _bt_add_historical_alignment(bt, df_w=None, df_m=None):
    """Attach date-by-date 40/35/25 alignment using only completed daily/weekly/monthly bars."""
    out = bt.copy()
    def _score_series(frame):
        if frame is None or frame.empty:
            return pd.Series(dtype=float)
        z = add_indicators(frame.copy())
        close = pd.to_numeric(z.get("Close"), errors="coerce")
        ema20 = pd.to_numeric(z.get("ema20"), errors="coerce")
        ema50 = pd.to_numeric(z.get("ema50"), errors="coerce")
        ema200 = pd.to_numeric(z.get("ema200"), errors="coerce")
        macd = pd.to_numeric(z.get("macd"), errors="coerce")
        macd_signal = pd.to_numeric(z.get("macd_signal"), errors="coerce")
        rsi = pd.to_numeric(z.get("rsi"), errors="coerce")
        slope = pd.to_numeric(z.get("ema20_slope"), errors="coerce")
        complete = z.get("ema200_complete", pd.Series(False, index=z.index)).fillna(False).astype(bool)
        score = (close.gt(ema200).fillna(False).astype(int)*25 + ema20.gt(ema50).fillna(False).astype(int)*20
                 + ema50.gt(ema200).fillna(False).astype(int)*20 + macd.gt(macd_signal).fillna(False).astype(int)*15
                 + rsi.gt(50).fillna(False).astype(int)*10 + slope.gt(0).fillna(False).astype(int)*10).astype(float)
        score = score.where(complete | (score <= 55), 55.0)
        return score
    daily_score = _score_series(out)
    # أعد تكوين الفريمات الأعلى من الشموع اليومية نفسها مع إغلاق الفترة عند نهايتها؛
    # لا نستخدم شمعة أسبوعية/شهرية نهائية قبل تاريخ اكتمالها لتجنب Look-ahead.
    _required_ohlcv = {"Open", "High", "Low", "Close", "Volume"}
    if _required_ohlcv.issubset(out.columns):
        _daily_ohlcv = out[["Open", "High", "Low", "Close", "Volume"]].copy()
        _weekly_raw = _daily_ohlcv.resample("W-FRI", label="right", closed="right").agg(
            {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
        ).dropna(subset=["Open", "High", "Low", "Close"])
        _monthly_raw = _daily_ohlcv.resample("M", label="right", closed="right").agg(
            {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
        ).dropna(subset=["Open", "High", "Low", "Close"])
        weekly_score = _score_series(_weekly_raw)
        monthly_score = _score_series(_monthly_raw)
    else:
        weekly_score = pd.Series(dtype=float)
        monthly_score = pd.Series(dtype=float)
    def _align(series):
        if series.empty:
            return pd.Series(np.nan, index=out.index)
        src = series.copy(); src.index = pd.to_datetime(src.index).normalize()
        target = pd.DatetimeIndex(pd.to_datetime(out.index).normalize())
        return src.reindex(target, method="ffill").set_axis(out.index)
    w = _align(weekly_score); m = _align(monthly_score)
    out["trend_alignment"] = (daily_score*0.40 + w*0.35 + m*0.25).clip(0,100)
    return out

def run_real_backtest(df, max_bars=300, commission_pct=None, slippage_pct=None, monte_carlo_runs=500, risk_percent=2.0, max_position_pct=20.0, df_w=None, df_m=None):
    empty={"trades":0,"closed_trades":0,"open_trades":0,"win_rate":0.0,"profit_pct":0.0,"max_drawdown_pct":0.0,"profit_factor":0.0,"avg_trade_pct":0.0,"expectancy_pct":0.0,"avg_win_pct":0.0,"avg_loss_pct":0.0,"sharpe":0.0,"sortino":0.0,"calmar":0.0,"signals":0,"entries":0,"skipped_no_target":0,"skipped_bad_stop":0,"bars_used":0,"tp1_hit_rate":0.0,"tp2_hit_rate":0.0,"tp3_hit_rate":0.0,"tp4_hit_rate":0.0,"monte_carlo_5pct":0.0,"monte_carlo_median":0.0,"monte_carlo_95pct":0.0,"walk_forward_score":0.0,"oos_return_pct":0.0}
    if df is None or df.empty: return empty
    try:
        bt=add_indicators(df.copy())
        bt=_bt_add_historical_alignment(bt, df_w=df_w, df_m=df_m)
    except Exception:
        return empty
    if bt.empty: return empty
    comm=DEFAULT_COMMISSION_PCT if commission_pct is None else float(commission_pct)
    slip=DEFAULT_SLIPPAGE_PCT if slippage_pct is None else float(slippage_pct)
    warmup=max(BACKTEST_WARMUP,220); test_bars=max(50,int(max_bars)); start=max(warmup,len(bt)-test_bars-1); end=len(bt)-1
    trades,equity,dd,signals,entries,snt,sbs=_simulate_bt_window(bt,start,end,comm,slip,risk_percent,max_position_pct)
    out=_summarize_bt(trades,equity,dd,signals,entries,snt,sbs,bars_used=max(0,end-start)); out["bars_used"]=max(0,end-start)
    out["metric_method_note"] = "شروط الإشارة تطابق بوابة الدخول: VWAP>=60 بلا تعارض للدخول الفوري فقط، وTrend Alignment تاريخي 40/35/25 للاختراق/الارتداد/الفوري من شموع مكتملة فقط؛ Sharpe/Sortino نسبتان على عوائد الصفقات غير سنويتين؛ CAGR على كامل نافذة الاختبار."
    # Monte Carlo on trade returns: distribution of terminal equity.
    if trades and monte_carlo_runs:
        rng=np.random.default_rng(42); r=np.array([t["return"] for t in trades],float); sims=[]
        for _ in range(int(monte_carlo_runs)):
            sample=rng.choice(r,size=len(r),replace=True); sims.append(float(np.prod(np.maximum(0.0001,1+sample))-1)*100)
        out["monte_carlo_5pct"]=float(np.percentile(sims,5)); out["monte_carlo_median"]=float(np.percentile(sims,50)); out["monte_carlo_95pct"]=float(np.percentile(sims,95))
    # OOS حقيقي زمنيًا: تقسيم الجزء النهائي إلى 3 نوافذ متتابعة غير متداخلة.
    # الاستراتيجية ثابتة؛ لا ندّعي تدريب/إعادة ملاءمة نموذج غير موجود.
    n=len(bt); oos=[]
    oos_start=max(warmup, int(n*0.70))
    remaining=max(0,n-oos_start)
    window=max(20, remaining//3) if remaining else 0
    for k in range(3):
        st_idx=oos_start+k*window
        e=(n if k==2 else min(n,oos_start+(k+1)*window))
        if e-st_idx<20: continue
        tr,eq,dd2,sg,en,sn,sb=_simulate_bt_window(bt,st_idx,e,comm,slip,risk_percent,max_position_pct)
        oos.append((eq-1)*100)
    if oos:
        out["oos_return_pct"]=float(np.mean(oos)); out["walk_forward_score"]=float(sum(x>0 for x in oos)/len(oos)*100)
    return out


def estimate_historical_probabilities(bt):
    return tuple(bt.get(k,0.0)/100.0 for k in ["tp1_hit_rate","tp2_hit_rate","tp3_hit_rate","tp4_hit_rate"])


def _clip_score(value, low, high):
    """تحويل قيمة رقمية إلى درجة 0-100 بشكل محافظ."""
    try:
        x = float(value)
    except Exception:
        return np.nan
    if not np.isfinite(x):
        return np.nan
    if high <= low:
        return 50.0
    return float(np.clip((x - low) / (high - low) * 100.0, 0.0, 100.0))


def calculate_trading_rank(row, backtest_enabled=True):
    """ترتيب تداولي مستقل عن التقييم الفني، مع استخدام نتائج الباك تست عند توفرها."""
    components = []

    def add(value, weight):
        if value is not None and np.isfinite(float(value)):
            components.append((float(np.clip(value, 0, 100)), float(weight)))

    # 35% جودة الإشارة الفنية الأساسية
    add(row.get("التقييم", np.nan), 35.0)

    if backtest_enabled:
        trades = row.get("Backtest Trades", np.nan)
        try:
            trades = float(trades)
        except Exception:
            trades = np.nan

        # نستخدم نتائج الباك تست فقط عندما يكون لها عدد صفقات معقول.
        if np.isfinite(trades) and trades >= 10:
            add(row.get("احتمال TP1 التاريخي %", np.nan), 15.0)
            add(_clip_score(row.get("قيمة متوقعة %", np.nan), -2.0, 5.0), 15.0)
            add(_clip_score(row.get("R/R الهدف الأول", np.nan), 0.8, 4.0), 10.0)
            add(row.get("جودة الأهداف", np.nan), 5.0)
            add(row.get("السيولة Ratio", np.nan) if np.isfinite(float(row.get("السيولة Ratio", np.nan))) else np.nan, 2.5)
            add(row.get("Walk Forward Score %", np.nan), 5.0)
            add(_clip_score(row.get("OOS Return %", np.nan), -20.0, 40.0), 5.0)
            # عقوبة خفيفة للـ Drawdown المرتفع، بعد تحويله إلى جودة.
            dd_quality = _clip_score(row.get("Backtest Max DD %", np.nan), 0.0, 30.0)
            if np.isfinite(dd_quality):
                add(100.0 - dd_quality, 2.5)
        else:
            # لو البيانات غير كافية، لا نعطيها وزنًا وهميًا.
            add(row.get("جودة الأهداف", np.nan), 10.0)
            add(_clip_score(row.get("R/R الهدف الأول", np.nan), 0.8, 4.0), 10.0)
            add(row.get("السيولة Ratio", np.nan) if np.isfinite(float(row.get("السيولة Ratio", np.nan))) else np.nan, 5.0)
    else:
        add(row.get("جودة الأهداف", np.nan), 20.0)
        add(_clip_score(row.get("R/R الهدف الأول", np.nan), 0.8, 4.0), 15.0)
        add(row.get("السيولة Ratio", np.nan) if np.isfinite(float(row.get("السيولة Ratio", np.nan))) else np.nan, 15.0)

    if not components:
        return 0.0
    return round(sum(v*w for v,w in components) / sum(w for _,w in components), 2)


def _row_backtest_enabled(row, fallback=True):
    """اعتماد حالة الباك تست المسجلة لكل سهم، لا قيمة واجهة قديمة أو عامة."""
    status = row.get("حالة التحقق", None)
    if status is not None:
        try:
            if not pd.isna(status):
                status_text = str(status).strip()
                if status_text:
                    return "غير مفعل" not in status_text
        except Exception:
            pass
    return bool(fallback)


def apply_trading_ranking(df, backtest_enabled=True):
    """إعادة حساب الترتيب من حالة الباك تست الفعلية لكل صف قبل الفرز."""
    out = df.copy()
    if out.empty:
        return out
    out["الترتيب التداولي"] = out.apply(
        lambda r: calculate_trading_rank(r, _row_backtest_enabled(r, backtest_enabled)), axis=1
    )
    out = out.sort_values(
        ["الترتيب التداولي", "التقييم"],
        ascending=[False, False]
    ).reset_index(drop=True)
    out["الترتيب"] = np.arange(1, len(out) + 1)
    return out




def _select_common_actual_trading_session(frames, symbols=None, valid_col=None, volume_col='Volume'):
    """اختيار أحدث تاريخ تداول فعلي يحقق حد تغطية مشتركًا عبر الأسهم."""
    universe = max(1, len(list(dict.fromkeys(symbols if symbols is not None else list((frames or {}).keys())))))
    min_coverage = max(5, int(np.ceil(0.60 * universe)))
    counts = {}
    for _symbol, _frame in (frames or {}).items():
        if _frame is None or _frame.empty:
            continue
        try:
            _vol = pd.to_numeric(_frame.get(volume_col, pd.Series(index=_frame.index, dtype=float)), errors='coerce')
            _mask = _vol.gt(0) & np.isfinite(_vol)
            if valid_col and valid_col in _frame.columns:
                _mask &= _frame[valid_col].fillna(False).astype(bool)
            _dates = pd.to_datetime(_frame.index[_mask], errors='coerce')
            # السهم يُحسب مرة واحدة فقط في الجلسة حتى لو تكرر صف التاريخ في المصدر.
            _unique_dates = {pd.Timestamp(_date).normalize() for _date in _dates if pd.notna(_date)}
            for _key in _unique_dates:
                counts[_key] = counts.get(_key, 0) + 1
        except Exception:
            continue
    eligible_dates = [d for d, n in counts.items() if n >= min_coverage]
    if not eligible_dates:
        return None, 0, min_coverage
    selected = max(eligible_dates)
    return selected, int(counts.get(selected, 0)), min_coverage


def _count_actual_trading_symbols_on_date(frames, session_date, valid_col=None, volume_col='Volume'):
    """عدد الرموز ذات شمعة OHLCV فعلية في تاريخ محدد؛ كل رمز يُحسب مرة واحدة."""
    target = pd.Timestamp(session_date).normalize()
    count = 0
    for _frame in (frames or {}).values():
        if _frame is None or _frame.empty:
            continue
        try:
            _volume = pd.to_numeric(_frame.get(volume_col, pd.Series(index=_frame.index, dtype=float)), errors='coerce')
            _mask = _volume.gt(0) & np.isfinite(_volume)
            if valid_col and valid_col in _frame.columns:
                _mask &= _frame[valid_col].fillna(False).astype(bool)
            _mask &= pd.to_datetime(_frame.index).normalize() == target
            if bool(np.any(_mask)):
                count += 1
        except Exception:
            continue
    return count


def _build_market_session_calendar_from_frames(frames, symbols=None, valid_col=None, volume_col='Volume'):
    """يبني تقويم جلسات السوق من التواريخ التي حققت تغطية تداول فعلية كافية."""
    requested = list(dict.fromkeys(symbols if symbols is not None else list((frames or {}).keys())))
    minimum = max(5, int(np.ceil(0.60 * max(1, len(requested)))))
    counts = {}
    for _symbol, _frame in (frames or {}).items():
        if _frame is None or _frame.empty:
            continue
        try:
            _volume = pd.to_numeric(_frame.get(volume_col, pd.Series(index=_frame.index, dtype=float)), errors='coerce')
            _valid = _volume.gt(0) & np.isfinite(_volume)
            if valid_col and valid_col in _frame.columns:
                _valid &= _frame[valid_col].fillna(False).astype(bool)
            _dates = pd.to_datetime(_frame.index, errors='coerce')
            _unique = set(_dates[_valid].dropna().normalize())
            for _date in _unique:
                counts[_date] = counts.get(_date, 0) + 1
        except Exception:
            continue
    calendar = sorted(_date for _date, _count in counts.items() if _count >= minimum)
    return pd.DatetimeIndex(calendar), minimum, counts


def _apply_market_session_returns(frames, symbols=None, valid_col=None, lookbacks=(1, 5)):
    """يحسب العوائد على جلسات السوق الفعلية فقط؛ لا يملأ الجلسات المفقودة ولا يقفز فوقها."""
    calendar, minimum, _counts = _build_market_session_calendar_from_frames(
        frames, symbols=symbols, valid_col=valid_col
    )
    if len(calendar) == 0:
        return calendar, minimum
    for _symbol, _frame in (frames or {}).items():
        if _frame is None or _frame.empty or 'Close' not in _frame.columns:
            continue
        try:
            _x = _frame.copy()
            _dates = pd.to_datetime(_x.index, errors='coerce').normalize()
            _close = pd.to_numeric(_x['Close'], errors='coerce')
            _volume = pd.to_numeric(_x.get('Volume', pd.Series(index=_x.index, dtype=float)), errors='coerce')
            _valid = _close.gt(0) & np.isfinite(_close) & _volume.gt(0) & np.isfinite(_volume)
            if valid_col and valid_col in _x.columns:
                _valid &= _x[valid_col].fillna(False).astype(bool)
            _valid &= _dates.notna()
            _observations = pd.DataFrame({'date': _dates[_valid], 'close': _close[_valid].values})
            if _observations.empty:
                _aligned = pd.DataFrame(index=calendar)
            else:
                # آخر سجل صالح فقط لكل جلسة؛ تكرار التاريخ لا يضاعف العائد.
                _observations = _observations.drop_duplicates('date', keep='last').set_index('date').sort_index()
                _aligned = _observations.reindex(calendar)
            for _period in lookbacks:
                _ret = _aligned['close'].pct_change(periods=int(_period), fill_method=None) * 100.0
                _map = _ret.to_dict()
                _target_col = 'ret1' if int(_period) == 1 else f'ret{int(_period)}'
                _frame[_target_col] = [
                    _map.get(_date, np.nan) for _date in pd.to_datetime(_frame.index, errors='coerce').normalize()
                ]
        except Exception:
            for _period in lookbacks:
                _target_col = 'ret1' if int(_period) == 1 else f'ret{int(_period)}'
                _frame[_target_col] = np.nan
    return calendar, minimum


def build_common_market_session(daily_data, symbols):
    """يحدد جلسة واحدة مشتركة بناءً على شموع OHLCV سليمة وحجم تداول موجب."""
    frames = {}
    requested_symbols = list(dict.fromkeys(symbols or []))
    for symbol in requested_symbols:
        try:
            frame = extract_symbol_data(daily_data, symbol)
            if frame is None or frame.empty:
                continue
            close = pd.to_numeric(frame.get('Close'), errors='coerce')
            high = pd.to_numeric(frame.get('High'), errors='coerce')
            low = pd.to_numeric(frame.get('Low'), errors='coerce')
            volume = pd.to_numeric(frame.get('Volume', pd.Series(index=frame.index, dtype=float)), errors='coerce')
            valid = (close.notna() & np.isfinite(close) & close.gt(0) & high.notna() & np.isfinite(high) &
                     low.notna() & np.isfinite(low) & high.ge(low) & volume.gt(0) & np.isfinite(volume))
            for flag_col in ['_volume_missing', '_volume_nonfinite', '_volume_negative']:
                if flag_col in frame.columns:
                    valid &= ~frame[flag_col].fillna(False).astype(bool)
            traded = frame.loc[valid].copy()
            # يكفي وجود جلسة تداول فعلية واحدة لاختيار تاريخ السوق؛
            # صلاحية حساب عائد السهم تُحسم لاحقًا داخل محرك ذكاء السوق.
            if len(traded) >= 1:
                frames[symbol] = traded
        except Exception:
            continue
    session_date, coverage, minimum = _select_common_actual_trading_session(frames, requested_symbols)
    return {'date': session_date, 'coverage': int(coverage), 'minimum_coverage': int(minimum),
            'universe': len(requested_symbols), 'available': session_date is not None}


def build_market_return_proxy(daily_data, symbols, common_session=None):
    """عائد سوق 20 جلسة من الأسهم المتداولة في أحدث جلسة مشتركة ذات تغطية كافية."""
    frames = {}
    requested_symbols = list(dict.fromkeys(symbols or []))
    if daily_data is None or not isinstance(daily_data, pd.DataFrame) or daily_data.empty:
        return 0.0
    for symbol in requested_symbols:
        try:
            frame = extract_symbol_data(daily_data, symbol)
            if frame is None or frame.empty or 'Close' not in frame.columns:
                continue
            close = pd.to_numeric(frame['Close'], errors='coerce')
            high = pd.to_numeric(frame.get('High'), errors='coerce')
            low = pd.to_numeric(frame.get('Low'), errors='coerce')
            volume = pd.to_numeric(frame.get('Volume', pd.Series(index=frame.index, dtype=float)), errors='coerce')
            valid = (close.notna() & np.isfinite(close) & close.gt(0) & high.notna() & np.isfinite(high) &
                     low.notna() & np.isfinite(low) & high.ge(low) & volume.gt(0) & np.isfinite(volume))
            for flag_col in ['_volume_missing', '_volume_nonfinite', '_volume_negative']:
                if flag_col in frame.columns:
                    valid &= ~frame[flag_col].fillna(False).astype(bool)
            traded = frame.loc[valid].copy()
            if len(traded) >= 21:
                frames[symbol] = traded
        except Exception:
            continue
    if common_session is None:
        common_date, _, minimum = _select_common_actual_trading_session(frames, requested_symbols)
    else:
        common_date = pd.Timestamp(common_session).normalize()
        minimum = max(5, int(np.ceil(0.60 * max(1, len(requested_symbols)))))
    if common_date is None or _count_actual_trading_symbols_on_date(frames, common_date) < minimum:
        return 0.0
    returns = []
    for frame in frames.values():
        same_session = frame.loc[pd.to_datetime(frame.index).normalize() == common_date]
        if same_session.empty:
            continue
        history = frame.loc[pd.to_datetime(frame.index).normalize() <= common_date]
        close = pd.to_numeric(history['Close'], errors='coerce').dropna()
        if len(close) < 21:
            continue
        base, last = float(close.iloc[-21]), float(close.iloc[-1])
        if np.isfinite(base) and np.isfinite(last) and base > 0:
            value = (last / base - 1.0) * 100.0
            if np.isfinite(value):
                returns.append(value)
    return float(np.mean(returns)) if returns else 0.0


# =========================================================
# 🧠 MARKET INTELLIGENCE ENGINE — مستقل عن تحليل السهم الفردي
# =========================================================
def build_market_intelligence(daily_data, symbols, common_session=None):
    """يبني مؤشرات سوق متساوية الأوزان من نفس شموع المحرك الفني، مع تدقيق تغطية كل سهم."""
    frames = {}
    audit_rows = []
    requested_symbols = list(dict.fromkeys(symbols or []))
    raw_empty = daily_data is None or getattr(daily_data, 'empty', True)
    for symbol in requested_symbols:
        audit = {'السهم': symbol, 'الحالة': 'مستبعد', 'سبب الاستبعاد': '',
                 'عدد الشموع المستخرجة': 0, 'عدد الإغلاقات الصالحة': 0,
                 'آخر تاريخ': None, 'عائد الجلسة %': np.nan}
        try:
            if raw_empty:
                audit['سبب الاستبعاد'] = 'مصدر التحميل فارغ بالكامل'
                audit_rows.append(audit)
                continue
            # تمييز الرمز غير الموجود في نتيجة التحميل الجماعي عن وجوده ببيانات غير كافية.
            if isinstance(getattr(daily_data, 'columns', None), pd.MultiIndex):
                c0 = daily_data.columns.get_level_values(0)
                c1 = daily_data.columns.get_level_values(1)
                if symbol not in c0 and symbol not in c1:
                    audit['سبب الاستبعاد'] = 'الرمز غير موجود في نتيجة التحميل الجماعي'
                    audit_rows.append(audit)
                    continue
            df = extract_symbol_data(daily_data, symbol)
            if df is None or df.empty:
                audit['سبب الاستبعاد'] = 'لا توجد شموع مستخرجة للسهم'
                audit_rows.append(audit)
                continue
            audit['عدد الشموع المستخرجة'] = int(len(df))
            x = df.copy()
            close = pd.to_numeric(x['Close'], errors='coerce')
            high = pd.to_numeric(x['High'], errors='coerce')
            low = pd.to_numeric(x['Low'], errors='coerce')
            valid_close = (close.notna() & np.isfinite(close) & (close > 0) & high.notna() &
                           np.isfinite(high) & low.notna() & np.isfinite(low) & high.ge(low))
            audit['عدد الإغلاقات الصالحة'] = int(valid_close.sum())
            x = x.loc[valid_close].copy()
            if len(x):
                audit['آخر تاريخ'] = str(pd.Timestamp(x.index[-1]).date())
            raw_vol = pd.to_numeric(x.get('Volume', pd.Series(index=x.index, dtype=float)), errors='coerce')
            vol_flags_ok = pd.Series(True, index=x.index)
            for flag_col in ['_volume_missing', '_volume_nonfinite', '_volume_negative']:
                if flag_col in x.columns:
                    vol_flags_ok &= ~x[flag_col].fillna(False).astype(bool)
            traded_mask = raw_vol.gt(0) & np.isfinite(raw_vol) & vol_flags_ok
            # احتفظ بكل شموع السعر السليمة لحساب العائد والمؤشرات السعرية؛
            # صلاحية الحجم تُستخدم فقط لتحديد جلسة التداول الفعلية والاتساع.
            x['_market_volume_valid'] = traded_mask.reindex(x.index).fillna(False).astype(bool)
            if len(x) < 2:
                audit['سبب الاستبعاد'] = 'أقل من إغلاقين صالحين لحساب عائد الجلسة'
                audit_rows.append(audit)
                continue
            close = pd.to_numeric(x['Close'], errors='coerce')
            x['ret1'] = np.nan  # يُعاد حسابه بعد بناء تقويم جلسات السوق الموحد
            x['ema20'] = close.ewm(span=20, adjust=False, min_periods=20).mean()
            x['ema50'] = close.ewm(span=50, adjust=False, min_periods=50).mean()
            x['ema200'] = close.ewm(span=200, adjust=False, min_periods=200).mean()
            # RSI(14) للسوق ككل: نفس منهجية ta المستخدمة في المحرك الفني.
            x['rsi14'] = ta.momentum.RSIIndicator(close=close, window=14).rsi()
            x['turnover'] = close * pd.to_numeric(x['Volume'], errors='coerce').where(x['_market_volume_valid'], 0).fillna(0)
            x['turnover_ma20'] = x['turnover'].rolling(20, min_periods=5).mean()
            x['turnover_change_pct'] = (x['turnover_ma20'] / x['turnover_ma20'].shift(5).replace(0, np.nan) - 1) * 100
            x['range'] = (pd.to_numeric(x['High'], errors='coerce') - pd.to_numeric(x['Low'], errors='coerce')).replace(0, np.nan)
            x['close_location'] = ((close - pd.to_numeric(x['Low'], errors='coerce')) / x['range']).clip(0, 1)
            frames[symbol] = x
            audit['الحالة'] = 'بيانات قابلة للتحليل'
            audit['سبب الاستبعاد'] = ''
            audit['عائد الجلسة %'] = float(x['ret1'].iloc[-1]) if pd.notna(x['ret1'].iloc[-1]) else np.nan
            if not np.isfinite(audit['عائد الجلسة %']):
                audit['سبب الاستبعاد'] = 'الشموع متاحة لكن عائد آخر جلسة غير صالح'
            audit_rows.append(audit)
        except Exception as exc:
            audit['سبب الاستبعاد'] = f'خطأ أثناء تجهيز بيانات السهم: {type(exc).__name__}'
            audit_rows.append(audit)

    # العائد اليومي لا يُحسب بين آخر شمعتين متاحتين للسهم؛ بل بين جلستين
    # متتاليتين في تقويم السوق، مع اشتراط تداول فعلي في الجلستين.
    market_calendar, _calendar_minimum = _apply_market_session_returns(
        frames, requested_symbols, valid_col='_market_volume_valid', lookbacks=(1,)
    )
    for _audit in audit_rows:
        _sym = _audit.get('السهم')
        if _sym in frames and len(market_calendar):
            _f = frames[_sym]
            _session_rows = _f.loc[pd.to_datetime(_f.index).normalize() == market_calendar[-1]]
            _value = pd.to_numeric(_session_rows.get('ret1'), errors='coerce').dropna()
            _audit['عائد الجلسة %'] = float(_value.iloc[-1]) if len(_value) else np.nan
            if not len(_value):
                _audit['سبب الاستبعاد'] = 'لا يوجد تداول فعلي للسهم في إحدى جلستي السوق المتتاليتين؛ عائد الجلسة غير متاح'

    # لقطة موحدة: لا نقارن سهمًا من جلسة بسهم من جلسة أخرى.
    if common_session is None:
        common_session, common_session_count, min_session_coverage = _select_common_actual_trading_session(
            frames, requested_symbols
        )
    else:
        common_session = pd.Timestamp(common_session).normalize()
        min_session_coverage = max(5, int(np.ceil(0.60 * max(1, len(requested_symbols)))))
        common_session_count = _count_actual_trading_symbols_on_date(frames, common_session)
    full_history_frames = frames
    snapshot_frames = {}
    if common_session is not None:
        for _sym, _frame in frames.items():
            _mask = (pd.to_datetime(_frame.index).normalize() == common_session)
            if '_market_volume_valid' in _frame.columns:
                _mask &= _frame['_market_volume_valid'].fillna(False).astype(bool)
            if bool(np.any(_mask)):
                snapshot_frames[_sym] = _frame.loc[_mask].copy()
            else:
                for _audit in audit_rows:
                    if _audit.get('السهم') == _sym:
                        _audit['الحالة'] = 'مستبعد من الجلسة الموحدة'
                        _audit['سبب الاستبعاد'] = f'لا توجد شمعة تداول فعلية بتاريخ الجلسة الموحدة {common_session.date()}'
                        break
    if common_session is None or common_session_count < min_session_coverage:
        audit_df = pd.DataFrame(audit_rows)
        return {'available': False, 'coverage': 0, 'universe': len(requested_symbols), 'count': 0,
                'audit': audit_df, 'return_count': 0, 'excluded_count': len(requested_symbols),
                'missing_frame_count': len(requested_symbols), 'session_date': None,
                'session_coverage': common_session_count, 'minimum_session_coverage': min_session_coverage,
                'message': 'لا توجد جلسة تداول موحدة بتغطية كافية (60% من الكون وبحد أدنى 5 أسهم).',
                'unchanged': 0, 'advances': 0, 'declines': 0}
    frames = snapshot_frames
    audit_df = pd.DataFrame(audit_rows)
    if not frames:
        return {'available': False, 'coverage': 0, 'universe': len(requested_symbols), 'count': 0,
                'audit': audit_df, 'return_count': 0, 'excluded_count': len(requested_symbols),
                'missing_frame_count': len(requested_symbols),
                'unchanged': 0, 'advances': 0, 'declines': 0}

    rows=[]
    for symbol, x in frames.items():
        z=x.iloc[-1]
        rows.append({'السهم':symbol, 'التاريخ':x.index[-1], 'الإغلاق':z.get('Close',np.nan),
                     'عائد الجلسة %':z.get('ret1',np.nan), 'قيمة التداول':z.get('turnover',np.nan),
                     'فوق EMA20': (float(z['Close'] > z['ema20']) if pd.notna(z.get('ema20')) and pd.notna(z.get('Close')) else np.nan),
                     'فوق EMA50': (float(z['Close'] > z['ema50']) if pd.notna(z.get('ema50')) and pd.notna(z.get('Close')) else np.nan),
                     'فوق EMA200': (float(z['Close']>z['ema200']) if pd.notna(z.get('ema200')) else np.nan),
                     'موقع الإغلاق':z.get('close_location',np.nan), 'RSI(14)':z.get('rsi14',np.nan),
                     'تحسن السيولة %':z.get('turnover_change_pct',np.nan),
                     'القطاع':(get_sector_classification(symbol).get('sector','غير مصنف') if 'get_sector_classification' in globals() else 'غير مصنف')})
    latest=pd.DataFrame(rows)
    valid=pd.to_numeric(latest['عائد الجلسة %'],errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
    advances=int((valid>0.15).sum()); declines=int((valid< -0.15).sum()); unchanged=int(len(valid)-advances-declines)
    if not audit_df.empty:
        audit_df.loc[audit_df['السهم'].isin(latest.loc[latest['عائد الجلسة %'].notna(),'السهم']), 'الحالة'] = 'داخل حساب الاتساع'
        audit_df.loc[(audit_df['الحالة']=='بيانات قابلة للتحليل') & audit_df['عائد الجلسة %'].isna(), 'الحالة'] = 'بيانات موجودة؛ عائد غير صالح'
    turnover=float(latest['قيمة التداول'].sum(skipna=True))
    # قيمة تداول السوق في الجلسات السابقة: جمع آخر قيمة تداول متاحة لكل سهم في كل تاريخ.
    turnover_by_date={}
    daily_returns=[]
    for symbol,x in full_history_frames.items():
        _historical_traded = x.loc[x.get('_market_volume_valid', pd.Series(False, index=x.index)).fillna(False).astype(bool)]
        for dt,z in _historical_traded.tail(30).iterrows():
            turnover_by_date.setdefault(pd.Timestamp(dt).normalize(),[]).append(float(z['turnover']) if pd.notna(z['turnover']) else 0.0)
        # الاتساع التاريخي يُحسب فقط للأسهم ذات تداول صحيح في كل تاريخ،
        # بينما ret1 نفسه محسوب على سلسلة السعر الكاملة لتجنب تضخيم عائد السهم قليل التداول.
        daily_returns.append(_historical_traded['ret1'].rename(symbol))
    # لا نحسب متوسطات سيولة تاريخية ليوم تغطيته أقل من حد الجلسة الموحدة.
    market_turn=pd.Series({d:sum(v) for d,v in turnover_by_date.items() if len(v) >= min_session_coverage}).sort_index()
    avg5=float(market_turn.tail(5).mean()) if len(market_turn)>=1 else np.nan
    avg10=float(market_turn.tail(10).mean()) if len(market_turn)>=1 else np.nan
    avg20=float(market_turn.tail(20).mean()) if len(market_turn)>=1 else np.nan
    adv_turn=float(latest.loc[latest['عائد الجلسة %']>0.15,'قيمة التداول'].sum())
    dec_turn=float(latest.loc[latest['عائد الجلسة %']< -0.15,'قيمة التداول'].sum())
    if adv_turn > 0:
        sell_pressure = min(float(dec_turn) / float(adv_turn), 10.0)
    elif dec_turn > 0:
        sell_pressure = 10.0
    else:
        sell_pressure = np.nan
    breadth=(advances-declines)/max(1,len(valid))*100
    _ema20_valid = pd.to_numeric(latest['فوق EMA20'], errors='coerce').dropna()
    _ema50_valid = pd.to_numeric(latest['فوق EMA50'], errors='coerce').dropna()
    ema20_pct=float(_ema20_valid.mean()*100) if len(_ema20_valid) else np.nan
    ema50_pct=float(_ema50_valid.mean()*100) if len(_ema50_valid) else np.nan
    ema200_valid=latest['فوق EMA200'].notna()
    ema200_pct=float(latest.loc[ema200_valid,'فوق EMA200'].mean()*100) if ema200_valid.any() else np.nan
    avg_return=float(valid.mean()) if len(valid) else 0.0
    close_location=float(latest['موقع الإغلاق'].mean()) if latest['موقع الإغلاق'].notna().any() else np.nan
    rsi_valid=pd.to_numeric(latest['RSI(14)'],errors='coerce').dropna()
    market_rsi=float(rsi_valid.mean()) if len(rsi_valid) else np.nan
    rsi_overbought=int((rsi_valid>=70).sum())
    rsi_oversold=int((rsi_valid<=30).sum())
    rsi_coverage=len(rsi_valid)
    # ثقة حالة السوق تجمع التغطية الفعلية وجودة عائد الجلسة وتغطية RSI.
    _session_den = max(1, int(common_session_count))
    _coverage_component = min(1.0, float(common_session_count) / max(1, len(requested_symbols)))
    _return_component = min(1.0, float(len(valid)) / _session_den)
    _rsi_component = min(1.0, float(rsi_coverage) / _session_den)
    _ema20_coverage_component = min(1.0, float(len(_ema20_valid)) / max(1, len(latest)))
    _ema50_coverage_component = min(1.0, float(len(_ema50_valid)) / max(1, len(latest)))
    _trend_component = (_ema20_coverage_component + _ema50_coverage_component) / 2.0
    market_confidence = round(100.0 * (0.45*_coverage_component + 0.20*_return_component + 0.15*_rsi_component + 0.20*_trend_component), 1)
    market_confidence_label = 'مرتفعة' if market_confidence >= 85 else ('متوسطة' if market_confidence >= 70 else 'منخفضة')
    # مركب وصفي من الاتساع والاتجاه وموقع الإغلاق؛ لا يمثل احتمالًا مضمونًا.
    # الأوزان يعاد تطبيعها على العناصر المتاحة حتى لا تتحول البيانات الناقصة إلى حياد مصطنع.
    _ema20_component = (ema20_pct - 50) * 2 if np.isfinite(ema20_pct) else np.nan
    _ema50_component = (ema50_pct - 50) * 2 if np.isfinite(ema50_pct) else np.nan
    _close_component = float(np.clip((close_location - 0.5) * 100, -50, 50)) if np.isfinite(close_location) else np.nan
    _score_components = [
        (breadth, 0.40), (_ema20_component, 0.30),
        (_ema50_component, 0.20), (_close_component, 0.10)
    ]
    _score_weight = sum(weight for value, weight in _score_components if np.isfinite(value))
    score = (sum(float(value) * weight for value, weight in _score_components if np.isfinite(value)) / _score_weight
             if _score_weight > 0 else 0.0)
    if np.isfinite(sell_pressure):
        if sell_pressure>1.25: score-=10
        elif sell_pressure<0.80: score+=5
    score=float(np.clip(score, -100, 100))
    label='إيجابي قوي' if score>=35 else ('إيجابي' if score>=12 else ('عرضي / محايد' if score>=-12 else ('سلبي' if score>-35 else 'سلبي قوي')))
    # تاريخ الأحد التالي، مع قراءة عينة الجلسات التاريخية التي وقعت يوم الأحد.
    now=pd.Timestamp.now(tz='Africa/Cairo').tz_localize(None).normalize()
    days_to_sun=(6-now.dayofweek)%7
    if days_to_sun==0: days_to_sun=7
    next_sunday=now+pd.Timedelta(days=days_to_sun)
    sunday_by_date={}
    for symbol,x in full_history_frames.items():
        _actual_rows = x.loc[x.get('_market_volume_valid', pd.Series(False, index=x.index)).fillna(False).astype(bool)]
        sunday=_actual_rows[_actual_rows.index.dayofweek==6].tail(30)
        for _dt,_row in sunday.iterrows():
            _ret=_row.get('ret1',np.nan)
            if pd.notna(_ret) and np.isfinite(float(_ret)):
                sunday_by_date.setdefault(pd.Timestamp(_dt).normalize(),[]).append(float(_ret))
    hist=[]
    for _dt,_values in sunday_by_date.items():
        if len(_values) >= min_session_coverage:
            hist.extend(_values)
    sunday_n=len(hist)
    sunday_pos=float(np.mean(np.array(hist)>0)*100) if hist else np.nan
    sunday_median=float(np.median(hist)) if hist else np.nan
    # توجيه مشروط: وزن اتجاه السوق الحالي أكبر من متوسط الأحد التاريخي.
    sunday_score=score*0.75 + (np.clip(sunday_median*8,-20,20) if np.isfinite(sunday_median) else 0)
    next_session_view='ميل صاعد مشروط' if score>=15 else ('ميل هابط / حذر' if score<=-15 else 'تذبذب عرضي مرجح')
    week_view='ميل أسبوعي إيجابي' if score>=20 else ('ميل أسبوعي سلبي' if score<=-20 else 'أسبوع متذبذب / يحتاج تأكيد')
    sector_summary=(latest[latest['القطاع'].ne('غير مصنف')].groupby('القطاع').agg(
        عدد_الأسهم=('السهم','count'), متوسط_العائد=('عائد الجلسة %','mean'), قيمة_التداول=('قيمة التداول','sum'),
        تحسن_السيولة_نسبة=('تحسن السيولة %','mean')
    ).sort_values(['تحسن_السيولة_نسبة','قيمة_التداول'],ascending=False).reset_index())
    sunday_view='ميل إيجابي مشروط' if sunday_score>=12 else ('ميل سلبي / حذر' if sunday_score<=-12 else 'بداية عرضية مرجحة')
    return {'available':True,'coverage':len(frames)/max(1,len(requested_symbols))*100,'universe':len(requested_symbols),'count':len(frames),
            'return_count':int(len(valid)), 'breadth_denominator':int(len(valid)),
            'breadth_coverage_count':int(len(latest)), 'breadth_unchanged':int(unchanged),
            'excluded_count':int(len(requested_symbols)-len(valid)),
            'missing_frame_count':int(len(requested_symbols)-len(frames)), 'audit':audit_df,
            'date':latest['التاريخ'].max(),'session_date':common_session.date().isoformat(),'session_coverage':int(common_session_count),'minimum_session_coverage':int(min_session_coverage),'advances':advances,'declines':declines,'unchanged':unchanged,'breadth':breadth,
            'turnover':turnover,'avg5':avg5,'avg10':avg10,'avg20':avg20,'adv_turn':adv_turn,'dec_turn':dec_turn,
            'sell_pressure':sell_pressure,'breadth_coverage_count':int(len(latest)),'breadth_unchanged':int(unchanged),'ema20_pct':ema20_pct,'ema50_pct':ema50_pct,'ema200_pct':ema200_pct,
            'avg_return':avg_return,'close_location':close_location,'score':float(score),'label':label,'score_available_weight':float(_score_weight*100.0),
            'market_confidence':market_confidence,'market_confidence_label':market_confidence_label,
            'data_quality_score':market_confidence,'data_quality_label':market_confidence_label,
            'confidence_method':'مؤشر اكتمال وجودة تغطية البيانات؛ ليس احتمال نجاح التوقع',
            'ema20_coverage':_ema20_coverage_component*100.0,'ema50_coverage':_ema50_coverage_component*100.0,
            'market_rsi':market_rsi,'rsi_overbought':rsi_overbought,'rsi_oversold':rsi_oversold,'rsi_coverage':rsi_coverage,
            'sunday_date':next_sunday.date().isoformat(),'sunday_n':sunday_n,'sunday_positive':sunday_pos,
            'sunday_median':sunday_median,'sunday_score':float(sunday_score),'sunday_view':sunday_view,
            'next_session_view':next_session_view,'week_view':week_view,'sector_summary':sector_summary,
            'leaders':latest.sort_values('عائد الجلسة %',ascending=False).head(8),
            'laggards':latest.sort_values('عائد الجلسة %',ascending=True).head(8)}



# =========================================================
# 💧 SMART MONEY FLOW & EARLY WARNING RADAR
# مستقل عن معادلة Market Intelligence وقرارات Smart Position Manager
# =========================================================
def _smf_safe_float(value, default=np.nan):
    try:
        out = float(value)
        return out if np.isfinite(out) else default
    except Exception:
        return default


def _smf_prepare_symbol_frame(raw):
    """يبني مؤشرات تدفق السيولة من OHLCV صالح؛ لا يفترض معرفة هوية المتداول."""
    if raw is None or raw.empty:
        return pd.DataFrame()
    x = raw.copy().sort_index()
    x = x[~x.index.duplicated(keep='last')]
    required = ['High', 'Low', 'Close', 'Volume']
    if not all(c in x.columns for c in required):
        return pd.DataFrame()

    # احتفظ بعلامات أخطاء الحجم قبل استبعاد أي شموع سعرية غير سليمة.
    raw_volume = pd.to_numeric(x['Volume'], errors='coerce')
    x['_smf_volume_missing'] = raw_volume.isna()
    if '_volume_missing' in x.columns:
        x['_smf_volume_missing'] |= x['_volume_missing'].fillna(False).astype(bool)
    x['_smf_volume_negative'] = raw_volume.lt(0)
    if '_volume_negative' in x.columns:
        x['_smf_volume_negative'] |= x['_volume_negative'].fillna(False).astype(bool)
    x['_smf_volume_nonfinite'] = raw_volume.notna() & ~np.isfinite(raw_volume)
    if '_volume_nonfinite' in x.columns:
        x['_smf_volume_nonfinite'] |= x['_volume_nonfinite'].fillna(False).astype(bool)
    x['_smf_volume_zero'] = raw_volume.eq(0)

    high = pd.to_numeric(x['High'], errors='coerce')
    low = pd.to_numeric(x['Low'], errors='coerce')
    close = pd.to_numeric(x['Close'], errors='coerce')
    valid_price = (
        np.isfinite(high) & np.isfinite(low) & np.isfinite(close) &
        high.gt(0) & low.gt(0) & close.gt(0) & high.ge(low) &
        close.ge(low) & close.le(high)
    )
    x = x.loc[valid_price].copy()
    if len(x) < 25:
        return pd.DataFrame()

    high = pd.to_numeric(x['High'], errors='coerce')
    low = pd.to_numeric(x['Low'], errors='coerce')
    close = pd.to_numeric(x['Close'], errors='coerce')
    raw_volume = pd.to_numeric(x['Volume'], errors='coerce')
    volume_valid = (
        raw_volume.gt(0) & np.isfinite(raw_volume) &
        ~x['_smf_volume_missing'].fillna(False).astype(bool) &
        ~x['_smf_volume_negative'].fillna(False).astype(bool) &
        ~x['_smf_volume_nonfinite'].fillna(False).astype(bool)
    )
    # لا نسمح للحجم المفقود/السالب/غير المحدود بالدخول في أي مؤشر تدفق.
    volume = raw_volume.where(volume_valid).clip(lower=0)
    volume_for_other_flows = raw_volume.where(volume_valid, 0.0).clip(lower=0)
    valid_volume_count20 = volume.notna().rolling(20, min_periods=15).sum()
    valid_volume_count14 = volume.notna().rolling(14, min_periods=14).sum()
    valid_volume_count5 = volume.notna().rolling(5, min_periods=5).sum()
    rng = (high - low).replace(0, np.nan)
    mfm = (((close - low) - (high - close)) / rng).clip(-1, 1)
    mfv = (mfm * volume).where(volume_valid)
    vol_sum20 = volume.rolling(20, min_periods=15).sum()

    # قيمة التداول تقريبية (إغلاق × حجم) وليست قيمة التداول الرسمية.
    x['smf_turnover_proxy'] = (close * volume).where(volume_valid, np.nan)
    x['smf_turnover_ma20'] = x['smf_turnover_proxy'].rolling(20, min_periods=10).median()
    x['smf_turnover_ratio'] = x['smf_turnover_proxy'] / x['smf_turnover_ma20'].replace(0, np.nan)
    x['smf_close_location'] = ((close - low) / rng).clip(0, 1)
    _cmf20 = mfv.rolling(20, min_periods=15).sum() / vol_sum20.replace(0, np.nan)
    x['smf_cmf'] = _cmf20.where(valid_volume_count20 >= 15)
    x['smf_ad'] = mfv.cumsum()
    signed_volume = np.sign(close.diff()).fillna(0) * volume_for_other_flows
    x['smf_obv'] = signed_volume.cumsum()
    x['smf_obv_delta5'] = (x['smf_obv'] - x['smf_obv'].shift(5)).where(valid_volume_count5 >= 5)
    x['smf_ad_delta5'] = (x['smf_ad'] - x['smf_ad'].shift(5)).where(valid_volume_count5 >= 5)
    x['smf_mfi'] = ta.volume.MFIIndicator(
        high=high, low=low, close=close, volume=volume, window=14
    ).money_flow_index().where(valid_volume_count14 >= 14)
    x['smf_mfi_delta3'] = x['smf_mfi'] - x['smf_mfi'].shift(3)
    x['smf_cmf_delta3'] = x['smf_cmf'] - x['smf_cmf'].shift(3)
    x['smf_ema20'] = close.ewm(span=20, adjust=False, min_periods=20).mean()
    x['smf_ema50'] = close.ewm(span=50, adjust=False, min_periods=50).mean()
    # تُملأ عوائد الجلسات لاحقًا وفق تقويم السوق، لا وفق عدد شموع السهم.
    x['smf_ret1'] = np.nan
    x['smf_ret5'] = np.nan

    obv_up = x['smf_obv_delta5'] > 0
    mfi_up = (x['smf_mfi'] > 50) & (x['smf_mfi_delta3'] > 0)
    cmf_up = (x['smf_cmf'] > 0) & (x['smf_cmf_delta3'] > 0)
    ad_up = x['smf_ad_delta5'] > 0
    price_confirmation = (x['smf_close_location'] >= 0.60) & (x['smf_turnover_ratio'] >= 1.10)
    obv_down = x['smf_obv_delta5'] < 0
    mfi_down = (x['smf_mfi'] < 50) & (x['smf_mfi_delta3'] < 0)
    cmf_down = (x['smf_cmf'] < 0) & (x['smf_cmf_delta3'] < 0)
    ad_down = x['smf_ad_delta5'] < 0
    price_weak = (x['smf_close_location'] <= 0.40) & (x['smf_turnover_ratio'] >= 1.10)
    x['smf_accumulation_score'] = (
        obv_up.astype(float) * 25 + mfi_up.astype(float) * 20 +
        cmf_up.astype(float) * 25 + ad_up.astype(float) * 20 +
        price_confirmation.astype(float) * 10
    )
    x['smf_distribution_score'] = (
        obv_down.astype(float) * 25 + mfi_down.astype(float) * 20 +
        cmf_down.astype(float) * 25 + ad_down.astype(float) * 20 +
        price_weak.astype(float) * 10
    )
    # تجميع هادئ: تحسن OBV/MFI/CMF مع تداول أعلى من المعتاد دون اندفاع سعري.
    x['smf_quiet_accumulation'] = (
        (x['smf_ret5'].abs() <= 2.5) & obv_up & mfi_up & cmf_up &
        (x['smf_turnover_ratio'] >= 0.80)
    )
    x['smf_distribution_during_rise'] = (
        (x['smf_ret5'] >= 1.0) &
        ((x['smf_obv_delta5'] < 0) | (x['smf_cmf'] < 0) | (x['smf_close_location'] < 0.40))
    )
    x['smf_bearish_divergence'] = (x['smf_ret5'] > 1.0) & (x['smf_obv_delta5'] < 0) & (x['smf_cmf'] < 0)
    x['smf_bullish_divergence'] = (x['smf_ret5'] < -1.0) & (x['smf_obv_delta5'] > 0) & (x['smf_cmf'] > 0)
    x['smf_volume_valid'] = volume_valid
    return x.replace([np.inf, -np.inf], np.nan)


def build_smart_money_radar(daily_data, symbols, common_session=None):
    """تجميع/تصريف، تدفق قطاعات، إنذار سوق، واختبار تاريخي بلا بيانات مستقبلية في الإشارة."""
    requested_symbols = list(dict.fromkeys(symbols or []))
    symbols = requested_symbols
    prepared = {}
    universe_audit = []
    for symbol in requested_symbols:
        audit_row = {'السهم': symbol, 'حالة التغطية': 'غير متاح', 'سبب الاستبعاد': 'لم يتم فحص البيانات'}
        try:
            raw = extract_symbol_data(daily_data, symbol)
            frame = _smf_prepare_symbol_frame(raw)
            if not frame.empty:
                prepared[symbol] = frame
                audit_row.update({'حالة التغطية': 'تم تحميل الشموع', 'عدد الشموع': int(len(frame)), 'آخر تاريخ متاح': pd.Timestamp(frame.index[-1]).date().isoformat()})
                audit_row['سبب الاستبعاد'] = ''
            else:
                audit_row.update({'حالة التغطية': 'بيانات غير كافية', 'عدد الشموع': int(len(raw)) if raw is not None else 0,
                                  'سبب الاستبعاد': 'لا توجد 25 شمعة OHLCV صالحة على الأقل أو أعمدة OHLCV ناقصة'})
        except Exception as exc:
            audit_row.update({'حالة التغطية': 'خطأ في قراءة البيانات', 'سبب الاستبعاد': str(exc)[:180]})
        universe_audit.append(audit_row)
    if not prepared:
        return {'available': False, 'message': 'لا توجد شموع OHLCV كافية لحساب مؤشرات تدفق السيولة.'}

    # أحدث لقطة: نستبعد السهم الذي تأخر تاريخه كثيرًا عن أحدث جلسة في الكون.
    all_dates = []
    for _frame in prepared.values():
        _valid_trade = _frame.loc[_frame['smf_volume_valid'] & pd.to_numeric(_frame['Volume'], errors='coerce').gt(0)]
        if not _valid_trade.empty:
            all_dates.extend(pd.to_datetime(_valid_trade.index).normalize().tolist())
    all_dates = sorted(set(all_dates))
    if not all_dates:
        return {'available': False, 'message': 'لا توجد تواريخ تداول فعلية بحجم صالح لبناء رادار السيولة.'}
    if common_session is None:
        latest_date, common_session_count, min_session_coverage = _select_common_actual_trading_session(
            prepared, symbols, valid_col='smf_volume_valid'
        )
    else:
        latest_date = pd.Timestamp(common_session).normalize()
        min_session_coverage = max(5, int(np.ceil(0.60 * max(1, len(requested_symbols)))))
        common_session_count = _count_actual_trading_symbols_on_date(
            prepared, latest_date, valid_col='smf_volume_valid'
        )
    if latest_date is None or common_session_count < min_session_coverage:
        return {'available': False, 'message': 'تغطية رادار السيولة في جلسة السوق الموحدة أقل من الحد الأدنى (60% من الكون وبحد أدنى 5 أسهم).',
                'session_date': latest_date.date().isoformat() if latest_date is not None else None,
                'session_coverage': int(common_session_count), 'minimum_session_coverage': int(min_session_coverage)}
    # توحيد عوائد الرادار مع تقويم جلسات السوق؛ لا نعتبر شمعتين متباعدتين
    # زمنيًا عائد جلسة واحدة أو خمس جلسات.
    _radar_calendar, _radar_calendar_minimum = _apply_market_session_returns(
        prepared, requested_symbols, valid_col='smf_volume_valid', lookbacks=(1, 5)
    )
    for _symbol, _frame in prepared.items():
        _frame['smf_ret1'] = pd.to_numeric(_frame.get('ret1'), errors='coerce')
        _frame['smf_ret5'] = pd.to_numeric(_frame.get('ret5'), errors='coerce')
        # توحيد تغيرات OBV وA/D وMFI وCMF على جلسات السوق الفعلية، لا على عدد شموع السهم.
        # لا نملأ الجلسات التي لم يتداول فيها السهم؛ لذلك تكون المقارنة NaN إذا غاب أحد الطرفين.
        _dates = pd.to_datetime(_frame.index, errors='coerce').normalize()
        _base = _frame.copy()
        _base['_session_date'] = _dates
        _base = _base.loc[_base['_session_date'].notna()].drop_duplicates('_session_date', keep='last').set_index('_session_date').sort_index()
        _aligned = _base.reindex(_radar_calendar)
        _session_deltas = {
            'smf_obv_delta5': pd.to_numeric(_aligned['smf_obv'], errors='coerce').diff(5),
            'smf_ad_delta5': pd.to_numeric(_aligned['smf_ad'], errors='coerce').diff(5),
            'smf_mfi_delta3': pd.to_numeric(_aligned['smf_mfi'], errors='coerce').diff(3),
            'smf_cmf_delta3': pd.to_numeric(_aligned['smf_cmf'], errors='coerce').diff(3),
        }
        for _column, _series in _session_deltas.items():
            _lookup = _series.to_dict()
            _frame[_column] = [_lookup.get(_date, np.nan) for _date in _dates]
        # إعادة حساب درجات التجميع/التصريف بعد توحيد كل نوافذ المؤشرات زمنيًا.
        _obv_up = _frame['smf_obv_delta5'] > 0
        _mfi_up = (_frame['smf_mfi'] > 50) & (_frame['smf_mfi_delta3'] > 0)
        _cmf_up = (_frame['smf_cmf'] > 0) & (_frame['smf_cmf_delta3'] > 0)
        _ad_up = _frame['smf_ad_delta5'] > 0
        _price_confirmation = (_frame['smf_close_location'] >= 0.60) & (_frame['smf_turnover_ratio'] >= 1.10)
        _obv_down = _frame['smf_obv_delta5'] < 0
        _mfi_down = (_frame['smf_mfi'] < 50) & (_frame['smf_mfi_delta3'] < 0)
        _cmf_down = (_frame['smf_cmf'] < 0) & (_frame['smf_cmf_delta3'] < 0)
        _ad_down = _frame['smf_ad_delta5'] < 0
        _price_weak = (_frame['smf_close_location'] <= 0.40) & (_frame['smf_turnover_ratio'] >= 1.10)
        _frame['smf_accumulation_score'] = (
            _obv_up.astype(float) * 25 + _mfi_up.astype(float) * 20 +
            _cmf_up.astype(float) * 25 + _ad_up.astype(float) * 20 +
            _price_confirmation.astype(float) * 10
        )
        _frame['smf_distribution_score'] = (
            _obv_down.astype(float) * 25 + _mfi_down.astype(float) * 20 +
            _cmf_down.astype(float) * 25 + _ad_down.astype(float) * 20 +
            _price_weak.astype(float) * 10
        )
        # إعادة بناء إشارات الرادار المعتمدة على عائد 5 جلسات بعد توحيد التقويم.
        _frame['smf_quiet_accumulation'] = (
            (_frame['smf_ret5'].abs() <= 2.5) &
            (_frame['smf_obv_delta5'] > 0) &
            (_frame['smf_mfi'] > 50) & (_frame['smf_mfi_delta3'] > 0) &
            (_frame['smf_cmf'] > 0) & (_frame['smf_cmf_delta3'] > 0) &
            (_frame['smf_turnover_ratio'] >= 0.80)
        )
        _frame['smf_distribution_during_rise'] = (
            (_frame['smf_ret5'] >= 1.0) &
            ((_frame['smf_obv_delta5'] < 0) | (_frame['smf_cmf'] < 0) | (_frame['smf_close_location'] < 0.40))
        )
        _frame['smf_bearish_divergence'] = (
            (_frame['smf_ret5'] > 1.0) & (_frame['smf_obv_delta5'] < 0) & (_frame['smf_cmf'] < 0)
        )
        _frame['smf_bullish_divergence'] = (
            (_frame['smf_ret5'] < -1.0) & (_frame['smf_obv_delta5'] > 0) & (_frame['smf_cmf'] > 0)
        )

    stock_rows = []
    history_parts = []
    for symbol, frame in prepared.items():
        x = frame.copy()
        sector = get_sector_classification(symbol).get('sector', 'غير مصنف') if 'get_sector_classification' in globals() else 'غير مصنف'
        x['smf_symbol'] = symbol
        x['smf_sector'] = sector
        hist_cols = ['smf_ret1', 'smf_turnover_proxy', 'smf_turnover_ratio', 'smf_cmf',
                     'smf_accumulation_score', 'smf_distribution_score', 'smf_close_location',
                     'smf_ema20', 'smf_ema50', 'Close', 'smf_volume_valid']
        # Do not let missing/zero/invalid-volume bars dilute market breadth or sector flows.
        h = x.loc[x['smf_volume_valid'] & pd.to_numeric(x['Volume'], errors='coerce').gt(0),
                  hist_cols + ['smf_symbol', 'smf_sector']].copy()
        h.index = pd.to_datetime(h.index).normalize()
        if not h.empty:
            history_parts.append(h.rename_axis('التاريخ').reset_index())
        valid_trade_rows = x.loc[x['smf_volume_valid'] & pd.to_numeric(x['Volume'], errors='coerce').gt(0)]
        common_rows = valid_trade_rows.loc[pd.to_datetime(valid_trade_rows.index).normalize() == latest_date]
        last = common_rows.iloc[-1] if not common_rows.empty else (valid_trade_rows.iloc[-1] if not valid_trade_rows.empty else x.iloc[-1])
        last_trade_date = pd.Timestamp(valid_trade_rows.index[-1]).normalize() if not valid_trade_rows.empty else pd.Timestamp(x.index[-1]).normalize()
        age_days = int((latest_date - last_trade_date).days) if not valid_trade_rows.empty else 9999
        volume_valid = bool(not common_rows.empty and last.get('smf_volume_valid', False))
        eligible_for_ranking = bool(volume_valid)
        exclusion_reasons = []
        if common_rows.empty:
            exclusion_reasons.append(f'لا توجد شمعة تداول فعلية في الجلسة الموحدة {latest_date.date()}؛ آخر تداول {last_trade_date.date() if not valid_trade_rows.empty else "غير متاح"}')
        if not volume_valid:
            if bool(last.get('_smf_volume_missing', False)):
                exclusion_reasons.append('الحجم غير متاح من مصدر البيانات (NaN)')
            elif bool(last.get('_smf_volume_nonfinite', False)):
                exclusion_reasons.append('حجم التداول غير محدود/قيمة غير رقمية من المصدر')
            elif bool(last.get('_smf_volume_negative', False)):
                exclusion_reasons.append('قيمة حجم سالبة غير صالحة')
            elif bool(last.get('_smf_volume_zero', False)):
                exclusion_reasons.append('حجم التداول يساوي صفرًا في الشمعة الأخيرة')
            else:
                exclusion_reasons.append('تعذر التحقق من صلاحية حجم التداول')
        stock_rows.append({
                'السهم': symbol, 'القطاع': sector, 'التاريخ': last_trade_date.date().isoformat() if not valid_trade_rows.empty else '',
                'صلاحية القراءة': 'صالحة' if eligible_for_ranking else 'للمراجعة فقط',
                'سبب الاستبعاد': '؛ '.join(exclusion_reasons),
                'عمر البيانات بالأيام': age_days, 'سعر الإغلاق': _smf_safe_float(last.get('Close')),
                'حجم آخر شمعة': _smf_safe_float(last.get('Volume')),
                'حالة الحجم': ('مفقود' if bool(last.get('_smf_volume_missing', False)) else ('غير رقمي' if bool(last.get('_smf_volume_nonfinite', False)) else ('سالب' if bool(last.get('_smf_volume_negative', False)) else ('صفر' if bool(last.get('_smf_volume_zero', False)) else 'موجب')))),
                'عائد 5 جلسات %': _smf_safe_float(last.get('smf_ret5')),
                'OBV Δ5': _smf_safe_float(last.get('smf_obv_delta5')),
                'MFI': _smf_safe_float(last.get('smf_mfi')),
                'CMF20': _smf_safe_float(last.get('smf_cmf')),
                'A/D Δ5': _smf_safe_float(last.get('smf_ad_delta5')),
                'نسبة قيمة التداول': _smf_safe_float(last.get('smf_turnover_ratio')),
                'قوة التجميع': _smf_safe_float(last.get('smf_accumulation_score'), 0),
                'قوة التصريف': _smf_safe_float(last.get('smf_distribution_score'), 0),
                'تجميع هادئ قبل الاختراق': bool(last.get('smf_quiet_accumulation', False)),
                'تصريف أثناء الصعود': bool(last.get('smf_distribution_during_rise', False)),
                'تغطية المؤشرات %': float(np.mean([pd.notna(last.get(k, np.nan)) for k in ['smf_obv_delta5','smf_mfi','smf_cmf','smf_ad_delta5']]) * 100),
                'تباعد سلبي': bool(last.get('smf_bearish_divergence', False)),
                'تباعد إيجابي': bool(last.get('smf_bullish_divergence', False)),
            })
    history = pd.concat(history_parts, ignore_index=True) if history_parts else pd.DataFrame()
    if history.empty:
        return {'available': False, 'message': 'تعذر تكوين سجل تاريخي من الشموع.'}

    # تجميع المؤشرات على مستوى السوق لكل تاريخ؛ كل إشارة تستخدم بيانات ذلك التاريخ وما قبله فقط.
    def _market_day(g):
        ret_all = pd.to_numeric(g['smf_ret1'], errors='coerce')
        ret = ret_all.dropna()
        adv = g[ret_all > 0.15]
        dec = g[ret_all < -0.15]
        adv_turn = pd.to_numeric(adv['smf_turnover_proxy'], errors='coerce').sum(min_count=1)
        dec_turn = pd.to_numeric(dec['smf_turnover_proxy'], errors='coerce').sum(min_count=1)
        total_directional_turnover = (
            (adv_turn if pd.notna(adv_turn) else 0.0) +
            (dec_turn if pd.notna(dec_turn) else 0.0)
        )
        if total_directional_turnover > 0:
            pressure = (min(float(dec_turn) / float(adv_turn), 10.0)
                        if pd.notna(adv_turn) and float(adv_turn) > 0
                        else (10.0 if pd.notna(dec_turn) and float(dec_turn) > 0 else np.nan))
        else:
            pressure = np.nan
        cmf = pd.to_numeric(g['smf_cmf'], errors='coerce').replace([np.inf, -np.inf], np.nan).dropna()
        ema_valid = g.dropna(subset=['smf_ema20', 'Close'])
        ema50_valid = g.dropna(subset=['smf_ema50', 'Close'])
        close_location = pd.to_numeric(g['smf_close_location'], errors='coerce').replace([np.inf, -np.inf], np.nan).dropna()
        turnover_ratio = pd.to_numeric(g['smf_turnover_ratio'], errors='coerce').replace([np.inf, -np.inf], np.nan).dropna()
        turnover = pd.to_numeric(g['smf_turnover_proxy'], errors='coerce').replace([np.inf, -np.inf], np.nan)
        return pd.Series({
            'عدد الأسهم': int(len(ret)),
            'عدد الصاعدة': int((ret_all > 0.15).sum()),
            'عدد الهابطة': int((ret_all < -0.15).sum()),
            'صافي الاتساع %': float(((ret > 0.15).sum() - (ret < -0.15).sum()) / max(1, len(ret)) * 100) if len(ret) else np.nan,
            'قيمة التداول التقديرية': float(turnover.sum(min_count=1)) if turnover.notna().any() else np.nan,
            'ضغط البيع': pressure,
            'متوسط CMF': float(cmf.mean()) if len(cmf) else np.nan,
            'نسبة CMF الإيجابي %': float((cmf > 0).mean() * 100) if len(cmf) else np.nan,
            'عدد CMF الصالح': int(len(cmf)),
            'فوق EMA20 %': float((ema_valid['Close'] > ema_valid['smf_ema20']).mean() * 100) if len(ema_valid) else np.nan,
            'فوق EMA50 %': float((ema50_valid['Close'] > ema50_valid['smf_ema50']).mean() * 100) if len(ema50_valid) else np.nan,
            'عدد EMA20 الصالح': int(len(ema_valid)),
            'متوسط موقع الإغلاق': float(close_location.mean()) if len(close_location) else np.nan,
            'عدد مواقع الإغلاق الصالحة': int(len(close_location)),
            'متوسط التجميع': float(pd.to_numeric(g['smf_accumulation_score'], errors='coerce').mean()),
            'متوسط التصريف': float(pd.to_numeric(g['smf_distribution_score'], errors='coerce').mean()),
            'متوسط نسبة قيمة التداول': float(turnover_ratio.median()) if len(turnover_ratio) else np.nan,
            'عدد نسب التداول الصالحة': int(len(turnover_ratio)),
        })
    market_hist = history.groupby('التاريخ', sort=True).apply(_market_day).sort_index()
    # وسيط نسبة التداول لكل سهم يقلل أثر تغيّر عدد الأسهم المغطاة من جلسة لأخرى.
    market_hist['نسبة التداول للسوق'] = market_hist['متوسط نسبة قيمة التداول']
    # إنذار التدهور: ست مجموعات أدلة مستقلة؛ لا نكرر نقاط CMF في بندين منفصلين.
    # القيم الناقصة لا تُعامل كإشارة سلبية، وتُعرض كتراجع في اكتمال أدلة الإنذار.
    warning_score = pd.Series(0.0, index=market_hist.index)
    warning_confidence = pd.Series(0.0, index=market_hist.index)
    warning_evidence_groups = pd.Series(0, index=market_hist.index, dtype=int)
    warning_reasons = {}
    minimum_market_coverage = max(5, int(np.ceil(0.60 * max(1, len(requested_symbols)))))

    for dt, row in market_hist.iterrows():
        flags = []
        score = 0.0
        available_weight = 0.0
        valid_groups = 0
        breadth_count = int(_smf_safe_float(row.get('عدد الأسهم'), 0))
        if breadth_count < minimum_market_coverage:
            warning_score.loc[dt] = 0.0
            warning_confidence.loc[dt] = 0.0
            warning_evidence_groups.loc[dt] = 0
            warning_reasons[dt] = 'تغطية غير كافية لإصدار إنذار موثوق'
            continue

        # 1) اتساع السوق — 20 نقطة.
        breadth = _smf_safe_float(row.get('صافي الاتساع %'), np.nan)
        if np.isfinite(breadth):
            available_weight += 20; valid_groups += 1
            pts = 20 if breadth <= -30 else 16 if breadth <= -20 else 12 if breadth <= -10 else 6 if breadth <= -5 else 0
            score += pts
            if pts: flags.append('اتساع سلبي واضح')

        # 2) ضغط البيع — 20 نقطة؛ النسبة غير المتاحة لا تتحول إلى صفر.
        pressure = _smf_safe_float(row.get('ضغط البيع'), np.nan)
        if np.isfinite(pressure):
            available_weight += 20; valid_groups += 1
            pts = 20 if pressure >= 2.0 else 16 if pressure >= 1.5 else 12 if pressure > 1.25 else 6 if pressure > 1.05 else 0
            score += pts
            if pts: flags.append('قيمة تداول الهابطين أعلى من الصاعدين')

        # 3) تدفق الأموال — 25 نقطة إجمالاً؛ CMF المتوسط وانتشاره داخل مجموعة واحدة.
        cmf_count = int(_smf_safe_float(row.get('عدد CMF الصالح'), 0))
        cmf_mean = _smf_safe_float(row.get('متوسط CMF'), np.nan)
        cmf_positive = _smf_safe_float(row.get('نسبة CMF الإيجابي %'), np.nan)
        cmf_minimum = max(5, int(np.ceil(0.50 * breadth_count)))
        if cmf_count >= cmf_minimum and (np.isfinite(cmf_mean) or np.isfinite(cmf_positive)):
            available_weight += 25; valid_groups += 1
            cmf_pts = (15 if cmf_mean <= -0.10 else 11 if cmf_mean < -0.05 else 6 if cmf_mean < 0 else 0) if np.isfinite(cmf_mean) else 0
            cmf_breadth_pts = (10 if cmf_positive < 25 else 7 if cmf_positive < 40 else 4 if cmf_positive < 50 else 0) if np.isfinite(cmf_positive) else 0
            pts = min(25, cmf_pts + cmf_breadth_pts)
            score += pts
            if pts: flags.append('ضعف تدفق الأموال وانتشار CMF السلبي')

        # 4) اتجاه EMA20 — 15 نقطة.
        ema_count = int(_smf_safe_float(row.get('عدد EMA20 الصالح'), 0))
        ema_pct = _smf_safe_float(row.get('فوق EMA20 %'), np.nan)
        if ema_count >= max(5, int(np.ceil(0.50 * breadth_count))) and np.isfinite(ema_pct):
            available_weight += 15; valid_groups += 1
            pts = 15 if ema_pct < 25 else 12 if ema_pct < 35 else 8 if ema_pct < 45 else 4 if ema_pct < 50 else 0
            score += pts
            if pts: flags.append('ضعف اتساع الاتجاه فوق EMA20')

        # 5) مشاركة السيولة — 10 نقاط، منفصلة عن قيمة ضغط البيع.
        participation = _smf_safe_float(row.get('نسبة التداول للسوق'), np.nan)
        participation_count = int(_smf_safe_float(row.get('عدد نسب التداول الصالحة'), 0))
        if participation_count >= max(5, int(np.ceil(0.50 * breadth_count))) and np.isfinite(participation):
            available_weight += 10; valid_groups += 1
            pts = 10 if participation < 0.50 else 7 if participation < 0.65 else 4 if participation < 0.75 else 0
            score += pts
            if pts: flags.append('ضعف مشاركة السيولة')

        # 6) موقع الإغلاق داخل الشمعة — 10 نقاط.
        close_count = int(_smf_safe_float(row.get('عدد مواقع الإغلاق الصالحة'), 0))
        close_location = _smf_safe_float(row.get('متوسط موقع الإغلاق'), np.nan)
        if close_count >= max(5, int(np.ceil(0.50 * breadth_count))) and np.isfinite(close_location):
            available_weight += 10; valid_groups += 1
            pts = 10 if close_location < 0.25 else 7 if close_location < 0.35 else 4 if close_location < 0.40 else 0
            score += pts
            if pts: flags.append('إغلاقات قرب قيعان الشموع')

        warning_confidence.loc[dt] = min(100.0, available_weight)
        warning_evidence_groups.loc[dt] = valid_groups
        if available_weight < 70 or valid_groups < 4:
            warning_score.loc[dt] = 0.0
            warning_reasons[dt] = 'تغطية المؤشرات غير كافية لإصدار إنذار موثوق'
        else:
            warning_score.loc[dt] = min(100.0, score)
            warning_reasons[dt] = '، '.join(flags) if flags else 'لا توجد مجموعة إشارات خطر كافية'

    market_hist['درجة إنذار تدهور السيولة'] = warning_score
    market_hist['اكتمال أدلة الإنذار %'] = warning_confidence
    market_hist['مجموعات الأدلة الصالحة'] = warning_evidence_groups
    market_hist['أسباب الإنذار'] = pd.Series(warning_reasons)
    market_hist['مستوى التحذير'] = pd.cut(
        market_hist['درجة إنذار تدهور السيولة'],
        bins=[-0.1, 24.9, 44.9, 54.9, 64.9, 100.1],
        labels=['طبيعي', 'مراقبة مبكرة', 'تحذير', 'إنذار فعلي', 'خطر مرتفع']
    ).astype(str)
    market_hist.loc[market_hist['أسباب الإنذار'].isin(['تغطية غير كافية لإصدار إنذار موثوق', 'تغطية المؤشرات غير كافية لإصدار إنذار موثوق']), 'مستوى التحذير'] = 'تغطية غير كافية'
    market_hist['إنذار'] = (market_hist['درجة إنذار تدهور السيولة'] >= 55) & (~market_hist['أسباب الإنذار'].isin(['لا توجد مجموعة إشارات خطر كافية', 'تغطية غير كافية لإصدار إنذار موثوق', 'تغطية المؤشرات غير كافية لإصدار إنذار موثوق']))

    # السجل التاريخي للأسهم: آخر قراءة صالحة، مع ترتيب التجميع وتقليل ثقة البيانات القديمة.
    stocks = pd.DataFrame(stock_rows)
    if not stocks.empty:
        freshness = (100 - stocks['عمر البيانات بالأيام'] * 10).clip(0, 100)
        stocks['جودة قراءة السهم %'] = stocks['تغطية المؤشرات %'] * freshness / 100
        stocks['قوة التجميع المعدلة'] = stocks['قوة التجميع'] * stocks['جودة قراءة السهم %'] / 100
        stocks['حالة السيولة'] = np.select(
            [stocks['تجميع هادئ قبل الاختراق'], stocks['قوة التجميع المعدلة'] >= 60, stocks['تصريف أثناء الصعود'] | (stocks['قوة التصريف'] >= 60), stocks['تباعد سلبي']],
            ['تجميع هادئ قبل الاختراق', 'تجميع محتمل', 'تصريف أثناء الصعود / تصريف محتمل', 'ضعف خفي / تباعد سلبي'], default='محايد / غير مؤكد'
        )
        stocks['درجة التحذير المبكر'] = np.maximum(
            stocks['قوة التصريف'].fillna(0),
            np.where(stocks['تباعد سلبي'], 55.0, 0.0)
        )
        stocks['مستوى التحذير'] = pd.cut(
            stocks['درجة التحذير المبكر'], bins=[-0.1,24.9,44.9,54.9,64.9,100.1],
            labels=['طبيعي','مراقبة مبكرة','تحذير','إنذار فعلي','خطر مرتفع']
        ).astype(str)
        eligible_stocks = stocks[stocks['صلاحية القراءة'].eq('صالحة')].copy()
        accum_rank = eligible_stocks.sort_values(['قوة التجميع المعدلة', 'نسبة قيمة التداول'], ascending=[False, False]).head(30)
        distribution_rank = eligible_stocks.sort_values(['تصريف أثناء الصعود', 'قوة التصريف', 'نسبة قيمة التداول'], ascending=[False, False, False]).head(30)
    else:
        eligible_stocks = pd.DataFrame()
        accum_rank = pd.DataFrame(); distribution_rank = pd.DataFrame()

    # Audit every requested ticker, including symbols with no usable OHLCV frame.
    prepared_symbols = set(prepared)
    for item in universe_audit:
        if item['السهم'] not in prepared_symbols:
            item.setdefault('حالة التغطية', 'بيانات غير كافية')
    universe_audit_df = pd.DataFrame(universe_audit)
    if not stocks.empty and not universe_audit_df.empty:
        status_map = stocks.set_index('السهم')['صلاحية القراءة'].to_dict()
        reason_map = stocks.set_index('السهم')['سبب الاستبعاد'].to_dict()
        universe_audit_df['حالة التغطية'] = universe_audit_df['السهم'].map(status_map).fillna(universe_audit_df['حالة التغطية'])
        universe_audit_df['سبب الاستبعاد'] = universe_audit_df['السهم'].map(reason_map).fillna(universe_audit_df['سبب الاستبعاد'])
    if not stocks.empty:
        excluded_rows = stocks[stocks['صلاحية القراءة'].ne('صالحة')][['السهم','القطاع','التاريخ','عمر البيانات بالأيام','صلاحية القراءة','سبب الاستبعاد']].copy()
        if not excluded_rows.empty:
            universe_audit_df = pd.concat([universe_audit_df, excluded_rows.rename(columns={'السهم':'السهم','صلاحية القراءة':'حالة التغطية'})], ignore_index=True, sort=False)
    if not universe_audit_df.empty:
        universe_audit_df = universe_audit_df.drop_duplicates(subset=['السهم'], keep='last').sort_values('السهم')

    # خريطة القطاعات: تدفق نسبي مقابل وسيط آخر 20 جلسة؛ الأرقام قيمة تداول تقديرية وليست تدفقات مؤسسية.
    sector_hist = history[history['smf_sector'].ne('غير مصنف')].groupby(['التاريخ', 'smf_sector']).agg(**{
        'قيمة التداول التقديرية': ('smf_turnover_proxy', 'sum'),
        'متوسط العائد %': ('smf_ret1', 'mean'),
        'متوسط CMF': ('smf_cmf', 'mean'),
        'متوسط التجميع': ('smf_accumulation_score', 'mean'),
        'متوسط التصريف': ('smf_distribution_score', 'mean'),
        'متوسط نسبة التداول': ('smf_turnover_ratio', 'median'),
        'عدد الأسهم': ('smf_symbol', 'nunique')
    }).reset_index()
    sector_rows = []
    for sector, g in sector_hist.groupby('smf_sector'):
        g = g.sort_values('التاريخ')
        session_rows = g.loc[pd.to_datetime(g['التاريخ']).dt.normalize() == latest_date]
        if session_rows.empty:
            continue
        last = session_rows.iloc[-1]
        baseline = pd.to_numeric(g.loc[pd.to_datetime(g['التاريخ']).dt.normalize() < latest_date, 'متوسط نسبة التداول'], errors='coerce').tail(20).median()
        current = _smf_safe_float(last['قيمة التداول التقديرية'], 0)
        current_turnover_ratio = _smf_safe_float(last['متوسط نسبة التداول'])
        ratio = current_turnover_ratio / baseline if np.isfinite(baseline) and baseline > 0 and np.isfinite(current_turnover_ratio) else np.nan
        sector_rows.append({
            'القطاع': sector, 'عدد الأسهم': int(last['عدد الأسهم']),
            'قيمة التداول التقديرية': current, 'مقابل وسيط 20 جلسة': ratio,
            'متوسط العائد %': _smf_safe_float(last['متوسط العائد %']),
            'متوسط CMF': _smf_safe_float(last['متوسط CMF']),
            'قوة التجميع': _smf_safe_float(last['متوسط التجميع']),
            'قوة التصريف': _smf_safe_float(last['متوسط التصريف']),
            'قراءة القطاع': ('تحسن تدفق نسبي' if np.isfinite(ratio) and ratio >= 1.25 and _smf_safe_float(last['متوسط CMF'], 0) > 0 else
                             'ضعف / خروج محتمل' if np.isfinite(ratio) and ratio >= 1.15 and _smf_safe_float(last['متوسط CMF'], 0) < 0 else 'متوازن / يحتاج متابعة')
        })
    sector_map = pd.DataFrame(sector_rows)
    if not sector_map.empty:
        sector_map = sector_map.sort_values(['مقابل وسيط 20 جلسة', 'متوسط CMF'], ascending=[False, False])

    # اختبار زمني: إشارة اليوم لا ترى إلا بيانات اليوم والماضي؛ الحدث يقاس في الجلسات الخمس التالية.
    market_returns = (history.groupby('التاريخ')['smf_ret1'].mean().sort_index().dropna())
    # سجل العائد التاريخي متوسط متساوي الأوزان للأسهم ذات عائد جلسة صالح؛ لا نستخدم قيمة التداول كوزن.
    # الاحتفاظ بالتاريخ الكامل للعرض، مع قصر اختبارات الإنذار على جلسات ذات تغطية كافية.
    dates = list(market_hist.index[pd.to_numeric(market_hist['عدد الأسهم'], errors='coerce') >= min_session_coverage])
    test_rows = []
    cooldown_until = -1
    for i, dt in enumerate(dates):
        if i <= cooldown_until or not bool(market_hist.loc[dt, 'إنذار']):
            continue
        future_dates = dates[i+1:i+6]
        if len(future_dates) < 5:
            continue
        fwd = market_returns.reindex(future_dates).dropna()
        if len(fwd) < 5:
            continue
        fwd_total = float(((1 + fwd / 100).prod() - 1) * 100)
        wealth = (1 + fwd / 100).cumprod()
        running_peak = wealth.cummax()
        drawdown = (wealth / running_peak - 1.0) * 100.0
        max_dd = float(drawdown.min()) if len(drawdown) else 0.0
        hit = bool(fwd_total <= -3.0 or max_dd <= -4.0)
        test_rows.append({
            'تاريخ الإنذار': pd.Timestamp(dt).date().isoformat(),
            'درجة الإنذار': float(market_hist.loc[dt, 'درجة إنذار تدهور السيولة']),
            'عائد السوق بعد 5 جلسات %': fwd_total,
            'أقصى هبوط خلال 5 جلسات %': max_dd,
            'النتيجة': 'سبق تدهورًا' if hit else 'إنذار غير مؤكد',
            'الأسباب': market_hist.loc[dt, 'أسباب الإنذار']
        })
        cooldown_until = i + 4
    backtest = pd.DataFrame(test_rows)
    if not backtest.empty:
        hit_rate = float((backtest['النتيجة'] == 'سبق تدهورًا').mean() * 100)
        avg_forward = float(backtest['عائد السوق بعد 5 جلسات %'].mean())
    else:
        hit_rate = np.nan; avg_forward = np.nan
    eligible = max(0, len(market_hist) - 5)
    event_dates = []
    for i in range(max(0, len(dates)-5)):
        dt = dates[i]
        fut_dates = dates[i+1:i+6]
        fwd = market_returns.reindex(fut_dates).dropna()
        if len(fwd) == 5:
            total = float(((1 + fwd / 100).prod() - 1) * 100)
            wealth = (1 + fwd / 100).cumprod()
            running_peak = wealth.cummax()
            drawdown = (wealth / running_peak - 1.0) * 100.0
            if total <= -3.0 or (len(drawdown) and float(drawdown.min()) <= -4.0):
                event_dates.append(dt)
    warned_events = 0
    for event_dt in event_dates:
        pos = dates.index(event_dt)
        prior = dates[max(0, pos-5):pos]
        if any(bool(market_hist.loc[d, 'إنذار']) for d in prior):
            warned_events += 1
    event_coverage = (warned_events / len(event_dates) * 100) if event_dates else np.nan

    latest_market = market_hist.loc[latest_date]
    recent_alerts = market_hist[market_hist['إنذار']].tail(10).reset_index()
    return {
        'available': True, 'as_of': latest_date.date().isoformat(), 'session_date': latest_date.date().isoformat(),
        'session_coverage': int(common_session_count), 'minimum_session_coverage': int(min_session_coverage),
        'universe': len(requested_symbols), 'stocks_covered': int(len(eligible_stocks)),
        'coverage': len(eligible_stocks) / max(1, len(requested_symbols)) * 100,
        'prepared_stocks': len(prepared), 'excluded_stocks': max(0, len(requested_symbols) - len(eligible_stocks)),
        'universe_audit': universe_audit_df, 'stocks': stocks,
        'accumulation': accum_rank, 'distribution': distribution_rank,
        'sector_map': sector_map, 'market_history': market_hist,
        'latest_warning_score': float(latest_market['درجة إنذار تدهور السيولة']),
        'latest_warning_confidence': float(latest_market.get('اكتمال أدلة الإنذار %', 0.0)),
        'latest_warning_evidence_groups': int(_smf_safe_float(latest_market.get('مجموعات الأدلة الصالحة'), 0)),
        'latest_warning_level': str(latest_market.get('مستوى التحذير', 'غير متاح')),
        'latest_warning': bool(latest_market['إنذار']),
        # هذا العدد هو الأسهم ذات عائد جلسة صالح، وليس إجمالي المتداولين في الجلسة.
        'latest_market_coverage': int(_smf_safe_float(latest_market.get('عدد الأسهم'), 0)),
        'latest_cmf_coverage': int(_smf_safe_float(latest_market.get('عدد CMF الصالح'), 0)),
        'latest_ema20_coverage': int(_smf_safe_float(latest_market.get('عدد EMA20 الصالح'), 0)),
        'latest_close_location_coverage': int(_smf_safe_float(latest_market.get('عدد مواقع الإغلاق الصالحة'), 0)),
        'latest_warning_reasons': str(latest_market['أسباب الإنذار']),
        'latest_market_cmf': _smf_safe_float(latest_market['متوسط CMF']),
        'latest_sell_pressure': _smf_safe_float(latest_market['ضغط البيع']),
        'recent_alerts': recent_alerts, 'backtest': backtest,
        'backtest_count': len(backtest), 'hit_rate': hit_rate,
        'avg_forward_5d': avg_forward, 'event_count': len(event_dates),
        'event_coverage': event_coverage, 'eligible_days': eligible,
        'turnover_note': 'قيمة التداول هنا تقديرية = السعر المتاح في الشموع × الحجم. لا تمثل صافي تدفقات مؤسسية أو قيمة تداول رسمية، لأن مصدر الشموع قد يستخدم أسعارًا معدلة.'
    }


def render_smart_money_radar(sm):
    if not sm or not sm.get('available'):
        st.warning((sm or {}).get('message', 'رادار السيولة غير متاح.'))
        return
    st.caption(f"جلسة التداول الموحدة: {sm.get('session_date', sm['as_of'])} | تغطية الأسهم المتداولة فعليًا في الجلسة: {sm.get('session_coverage', sm['stocks_covered'])}/{sm['universe']} | الصالح للترتيب: {sm['stocks_covered']}/{sm['universe']} ({sm['coverage']:.1f}%)")
    if sm['latest_warning']:
        st.error(f"🚨 {sm['latest_warning_level']} — درجة تدهور السيولة {sm['latest_warning_score']:.0f}/100. الأسباب: {sm['latest_warning_reasons']}")
    elif sm['latest_warning_level'] in ('مراقبة مبكرة', 'تحذير'):
        st.warning(f"⚠️ {sm['latest_warning_level']} — درجة الخطر {sm['latest_warning_score']:.0f}/100. الأسباب: {sm['latest_warning_reasons']}")
    else:
        st.success(f"حالة الرادار: {sm['latest_warning_level']} — درجة الخطر: {sm['latest_warning_score']:.0f}/100. تابع تغيرها مع الجلسات القادمة.")
    st.caption('الإنذار احتمالي ومبني على عدة إشارات حجم/سعر؛ لا يضمن التنبؤ بالهبوط ولا يمثل توصية بيع آلية.')
    st.caption(f"تم فحص بيانات {sm.get('prepared_stocks', sm['stocks_covered'])} سهمًا؛ الصالح للترتيب {sm['stocks_covered']}، ويحتاج مراجعة البيانات {sm.get('excluded_stocks', 0)} سهم.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('درجة إنذار السيولة', f"{sm['latest_warning_score']:.0f}/100")
    c2.metric('متوسط CMF للسوق', f"{sm['latest_market_cmf']:.3f}" if np.isfinite(sm['latest_market_cmf']) else 'غير متاح')
    c3.metric('نسبة تداول الهابطين/الصاعدين', f"{sm['latest_sell_pressure']:.2f}x" if np.isfinite(sm['latest_sell_pressure']) else 'غير متاح')
    c4.metric('عوائد صالحة للإنذار', f"{sm['latest_market_coverage']} سهم")
    st.caption(f"اكتمال أدلة الإنذار: {sm.get('latest_warning_confidence', 0):.0f}% | مجموعات الأدلة الصالحة: {sm.get('latest_warning_evidence_groups', 0)}/6 | تغطية CMF: {sm.get('latest_cmf_coverage', 0)} | EMA20: {sm.get('latest_ema20_coverage', 0)} | موقع الإغلاق: {sm.get('latest_close_location_coverage', 0)}")
    st.markdown('#### 🟢 الأسهم ذات التجميع المحتمل')
    if not sm['accumulation'].empty:
        cols = ['السهم','القطاع','أولوية العرض /100','استعداد ما قبل الانطلاق /100','تصنيف الرادار','تحذير الرادار','تجميع هادئ قبل الاختراق','قوة التجميع المعدلة','قوة التصريف','درجة التحذير المبكر','مستوى التحذير','MFI','CMF20','نسبة قيمة التداول','عائد 5 جلسات %','حالة السيولة','تغطية المؤشرات %','جودة قراءة السهم %']
        available_cols = [c for c in cols if c in sm['accumulation'].columns]
        st.dataframe(sm['accumulation'][available_cols].style.format({'قوة التجميع المعدلة':'{:.0f}','قوة التصريف':'{:.0f}','أولوية العرض /100':'{:.1f}','استعداد ما قبل الانطلاق /100':'{:.1f}','MFI':'{:.1f}','CMF20':'{:.3f}','نسبة قيمة التداول':'{:.2f}x','عائد 5 جلسات %':'{:+.2f}%','تغطية المؤشرات %':'{:.0f}%','جودة قراءة السهم %':'{:.0f}%'}), use_container_width=True, hide_index=True)
        st.download_button('⬇️ تنزيل قائمة التجميع والاستعداد CSV', sm['accumulation'][available_cols].to_csv(index=False).encode('utf-8-sig'), 'EGX_Accumulation_Prelaunch.csv', 'text/csv', key='download_accumulation_prelaunch')
    else:
        st.info('لا توجد أسهم ببيانات كافية للترتيب حاليًا.')
    st.markdown('#### 🔴 الأسهم ذات علامات التصريف أو الضعف الخفي')
    if not sm['distribution'].empty:
        cols = ['السهم','القطاع','تصريف أثناء الصعود','قوة التصريف','درجة التحذير المبكر','مستوى التحذير','قوة التجميع المعدلة','MFI','CMF20','نسبة قيمة التداول','عائد 5 جلسات %','تباعد سلبي']
        st.dataframe(sm['distribution'][cols].style.format({'قوة التصريف':'{:.0f}','قوة التجميع المعدلة':'{:.0f}','MFI':'{:.1f}','CMF20':'{:.3f}','نسبة قيمة التداول':'{:.2f}x','عائد 5 جلسات %':'{:+.2f}%'}), use_container_width=True, hide_index=True)
    st.markdown('#### 🧭 خريطة تدفق السيولة بين القطاعات')
    if not sm['sector_map'].empty:
        st.dataframe(sm['sector_map'].style.format({'قيمة التداول التقديرية':'{:,.0f}','مقابل وسيط 20 جلسة':'{:.2f}x','متوسط العائد %':'{:+.2f}%','متوسط CMF':'{:.3f}','قوة التجميع':'{:.1f}','قوة التصريف':'{:.1f}'}), use_container_width=True, hide_index=True)
    st.caption(sm['turnover_note'])
    st.markdown('#### 🚨 آخر إنذارات تدهور السيولة')
    if not sm['recent_alerts'].empty:
        view = sm['recent_alerts'].rename(columns={'التاريخ':'التاريخ'})
        st.dataframe(view[['التاريخ','درجة إنذار تدهور السيولة','اكتمال أدلة الإنذار %','مجموعات الأدلة الصالحة','مستوى التحذير','صافي الاتساع %','ضغط البيع','متوسط CMF','أسباب الإنذار']], use_container_width=True, hide_index=True)
    else:
        st.info('لا توجد إنذارات تاريخية وفق شروط الرادار في الفترة المتاحة.')
    audit = sm.get('universe_audit', pd.DataFrame())
    if isinstance(audit, pd.DataFrame) and not audit.empty:
        excluded = audit[audit.get('حالة التغطية', pd.Series(index=audit.index, dtype=object)).ne('صالحة')].copy()
        if not excluded.empty:
            st.markdown('#### 🩺 مراجعة الأسهم غير الداخلة في ترتيب التجميع والتصريف')
            st.caption('الأسهم دي مش بتختفي: الجدول بيوضح آخر حالة بيانات وسبب عدم إدخالها في ترتيب الإشارات. لا يتم اعتبار نقص الحجم إشارة بيع أو شراء.')
            preferred = [c for c in ['السهم','حالة التغطية','عدد الشموع','آخر تاريخ متاح','التاريخ','عمر البيانات بالأيام','سبب الاستبعاد'] if c in excluded.columns]
            st.dataframe(excluded[preferred], use_container_width=True, hide_index=True)


def render_smart_money_backtest(sm):
    if not sm or not sm.get('available'):
        st.warning('لا توجد بيانات كافية لاختبار الإنذارات.')
        return
    st.markdown('#### 🧪 هل سبق الإنذار هبوط السوق فعلًا؟')
    st.caption('التعريف الاختباري: يعتبر الإنذار ناجحًا إذا حقق مؤشر السوق المتساوي الأوزان عائدًا تراكميًا ≤ -3% أو هبوطًا داخل المسار ≤ -4% خلال الجلسات الخمس التالية. لا تدخل بيانات المستقبل في تكوين إشارة يوم الإنذار؛ تُستخدم فقط لتقييمها بعد ذلك.')
    a,b,c,d = st.columns(4)
    a.metric('عدد الإنذارات المختبرة', f"{sm['backtest_count']}")
    b.metric('نسبة الإنذارات التي تبعها تدهور', f"{sm['hit_rate']:.1f}%" if np.isfinite(sm['hit_rate']) else 'عينة غير كافية')
    c.metric('متوسط عائد السوق بعد 5 جلسات', f"{sm['avg_forward_5d']:+.2f}%" if np.isfinite(sm['avg_forward_5d']) else 'غير متاح')
    d.metric('تغطية أحداث الهبوط بإنذار سابق', f"{sm['event_coverage']:.1f}%" if np.isfinite(sm['event_coverage']) else 'لا توجد أحداث كافية')
    st.caption(f"أحداث الهبوط المرصودة: {sm['event_count']} | جلسات التاريخ المتاحة: {sm['eligible_days']}")
    if not sm['backtest'].empty:
        st.dataframe(sm['backtest'].style.format({'درجة الإنذار':'{:.0f}','عائد السوق بعد 5 جلسات %':'{:+.2f}%','أقصى هبوط خلال 5 جلسات %':'{:+.2f}%'}), use_container_width=True, hide_index=True)
    else:
        st.info('لا توجد إنذارات مؤهلة لها خمس جلسات مستقبلية كاملة في نطاق البيانات الحالي. جرّب فترة تاريخية أطول.')
    st.warning('النتيجة اختبار تاريخي أولي وليست ضمانًا للأداء المستقبلي. يلزم اختبار فترات وأسواق مختلفة ومراعاة نقص البيانات وتحيز بقاء الشركات قبل الاعتماد على الإنذار.')

def render_market_intelligence(mi, smart_money=None):
    market_tab, radar_tab, backtest_tab, guide_tab = st.tabs(['🧠 ذكاء حالة السوق والتوقعات', '💧 رادار السيولة الذكية', '🧪 اختبار الإنذارات', '📘 منهجية القراءة والتنبيهات'])
    with guide_tab:
        st.markdown('''**مصادر الحساب:** الشموع اليومية نفسها المستخدمة في التحليل الفني، دون تحميل أسعار منفصلة.

**توحيد الجلسة:** تُختار أحدث جلسة تداول فعلية تغطي 60% على الأقل من الكون وبحد أدنى 5 أسهم؛ ولا يدخل الاتساع أو تجميع القطاعات إلا سهم له شمعة بحجم موجب في نفس التاريخ. **الاتساع:** مقارنة عائد الأسهم داخل الجلسة الموحدة فقط؛ المقام هو عدد الأسهم ذات عائد جلسة صالح (صاعد + هابط + ثابت)، وقد يقل عن عدد الأسهم المتداولة فعليًا. تعرض الواجهة المقامين لتجنب الالتباس. **السيولة:** الإغلاق × حجم التداول. **نسبة تداول الهابطين/الصاعدين:** قيمة تداول الأسهم الهابطة مقسومة على قيمة تداول الأسهم الصاعدة؛ أقل من 1 تعني أن قيمة تداول الصاعدين أعلى نسبيًا، ولا تثبت وحدها دخول سيولة صافية. **جودة بيانات القراءة:** مقياس اكتمال التغطية وصلاحية المؤشرات، وليس احتمال نجاح التوقع.

**التصنيف الخماسي لحالة السوق:** إيجابي قوي (+35 فأعلى)، إيجابي (+12 إلى أقل من +35)، عرضي/محايد (من -12 إلى أقل من +12)، سلبي (أقل من -12 وأكبر من -35)، وسلبي قوي (-35 فأقل). الدرجة الأساسية تعتمد على الاتساع والاتجاه وموقع الإغلاق وضغط البيع؛ ويُعرض CMF كتأكيد مستقل أو تعارض مع التصنيف ولا يُغيّر الدرجة الأساسية. نقص CMF لا يُعامل كإشارة سلبية.

**RSI السوق:** متوسط RSI(14) للأسهم التي تتوفر لها قراءة صالحة. التشبع الشرائي يبدأ عند 70 والبيعي عند 30، ويُستخدم كتنبيه على اتساع الحالة وليس أمر بيع أو شراء منفردًا.

**توقع الأحد:** قراءة استرشادية تجمع حالة السوق الحالية مع عينة عوائد جلسات الأحد التاريخية المتاحة. لا يُعامل كنسبة نجاح مضمونة أو توصية شراء/بيع.

**رادار السيولة الذكية:** يدمج OBV وMFI وCMF(20) وخط A/D وموقع الإغلاق ونسبة التداول. التجميع/التصريف درجات سلوكية احتمالية وليست إثباتًا لهوية المشتري أو البائع.

**إنذار تدهور السيولة:** يجمع اتساع السوق وضغط تداول الأسهم الهابطة وCMF واتجاه EMA20 وموقع الإغلاق. لا يصدر إنذارًا إذا كانت تغطية الجلسة أقل من 60% من قائمة الأسهم أو أقل من 5 أسهم.

**الاختبار التاريخي:** يقيس ما حدث خلال 5 جلسات بعد الإشارة، ويعرض نسبة الإنذارات التي تبعها تدهور وتغطية أحداث الهبوط بإنذار سابق. الاختبار أولي ويتأثر بقائمة الأسهم الحالية (تحيز البقاء) وبجودة الشموع.

**تنبيه مصدر البيانات:** قيمة التداول في الرادار مؤشر تقريبي من السعر المتاح × الحجم، وليست قيمة تداول رسمية أو صافي تدفقات مؤسسات. قد تكون الأسعار التاريخية معدلة من مزود البيانات.''')
    with market_tab:
        st.header('🧠 ذكاء حالة السوق والتوقعات')
        if not mi.get('available'):
            st.warning(mi.get('message', 'بيانات السوق اليومية غير كافية لبناء قراءة موثوقة. شغّل فحص الأسهم أولاً وتأكد من تحميل الشموع اليومية.'))
            return

        # ألوان دلالية للمربعات؛ القيم مشتقة من نتائج المحرك الفعلية وليست أرقامًا ثابتة.
        score=float(mi.get('score',0) or 0)
        label=str(mi.get('label','عرضي / مختلط'))
        if score >= 35:
            state_color='#16834a'; state_bg='rgba(22,163,74,.16)'; state_icon='🟢'
            state_text='إيجابي قوي: اتساع واتجاه داعمان؛ استمر في تأكيد السيولة وإدارة المخاطر.'
        elif score >= 12:
            state_color='#2f855a'; state_bg='rgba(22,163,74,.10)'; state_icon='🟢'
            state_text='إيجابي: الميل داعم للصعود لكن يلزم تأكيد السيولة وانتقاء الأسهم.'
        elif score <= -35:
            state_color='#991b1b'; state_bg='rgba(220,38,38,.16)'; state_icon='🔴'
            state_text='سلبي قوي: ضعف واسع؛ الأولوية لحماية رأس المال وتجنب الدخول المتسرع.'
        elif score <= -12:
            state_color='#c0392b'; state_bg='rgba(220,38,38,.10)'; state_icon='🔴'
            state_text='سلبي: الميل ضعيف؛ انتظر تحسن الاتساع وضغط البيع قبل زيادة المخاطرة.'
        else:
            state_color='#b7791f'; state_bg='rgba(234,179,8,.14)'; state_icon='🟡'
            state_text='عرضي / محايد: لا يوجد اتجاه حاسم؛ انتقِ الأسهم الأقوى وانتظر تأكيد الحركة.'

        coverage=float(mi.get('coverage',0) or 0)
        coverage_color='#16834a' if coverage>=80 else ('#b7791f' if coverage>=50 else '#c0392b')
        rsi=float(mi.get('market_rsi',np.nan))
        if np.isfinite(rsi):
            if rsi>=70: rsi_label='تشبع شرائي'; rsi_color='#c0392b'; rsi_bg='rgba(220,38,38,.12)'
            elif rsi<=30: rsi_label='تشبع بيعي'; rsi_color='#16834a'; rsi_bg='rgba(22,163,74,.13)'
            elif rsi>=50: rsi_label='زخم إيجابي'; rsi_color='#16834a'; rsi_bg='rgba(22,163,74,.13)'
            else: rsi_label='زخم ضعيف'; rsi_color='#b7791f'; rsi_bg='rgba(234,179,8,.14)'
            rsi_value=f'{rsi:.1f}'
        else:
            rsi_label='غير متاح'; rsi_color='#64748b'; rsi_bg='rgba(148,163,184,.13)'; rsi_value='—'

        sell=float(mi.get('sell_pressure',np.nan))
        if np.isfinite(sell):
            pressure_label='قيمة تداول الهابطين أعلى' if sell>1.25 else ('قيمة تداول الصاعدين أعلى' if sell<.80 else 'تقارب نسبي في قيمة التداول')
            pressure_color='#c0392b' if sell>1.25 else ('#16834a' if sell<.80 else '#b7791f')
            pressure_bg='rgba(220,38,38,.12)' if sell>1.25 else ('rgba(22,163,74,.13)' if sell<.80 else 'rgba(234,179,8,.14)')
            pressure_value=f'{sell:.2f}x'
        else:
            pressure_label='غير متاح'; pressure_color='#64748b'; pressure_bg='rgba(148,163,184,.13)'; pressure_value='—'

        st.caption(f"المصدر: نفس الشموع اليومية للمحرك الفني | جلسة السوق الموحدة: {mi.get('session_date', pd.Timestamp(mi['date']).date())} | الأسهم المتداولة فعليًا: {mi['count']}/{mi['universe']} ({coverage:.1f}%) | جودة بيانات القراءة: {mi.get('data_quality_score', mi.get('market_confidence', 0)):.1f}% ({mi.get('data_quality_label', mi.get('market_confidence_label', 'غير متاحة'))}) | المستبعدون من الجلسة: {mi['universe']-mi['count']}")
        st.markdown(f'''<div style="background:{state_bg};border:1px solid {state_color}55;border-right:6px solid {state_color};padding:16px;border-radius:13px;margin:8px 0 14px 0">
        <div style="font-size:14px;font-weight:700;color:{state_color}">{state_icon} الخلاصة: {label}</div>
        <div style="font-size:15px;line-height:1.8;margin-top:6px">{state_text}</div></div>''',unsafe_allow_html=True)

        def _market_card(title,value,subtitle,color,bg):
            st.markdown(f'''<div style="background:{bg};border:1px solid {color}55;border-radius:12px;padding:13px 14px;min-height:112px">
            <div style="font-size:13px;color:{color};font-weight:700">{title}</div>
            <div style="font-size:25px;font-weight:800;color:{color};margin:5px 0">{value}</div>
            <div style="font-size:12px;line-height:1.5;color:inherit">{subtitle}</div></div>''',unsafe_allow_html=True)

        c1,c2,c3,c4=st.columns(4)
        with c1: _market_card('مؤشر حالة السوق',f'{score:+.1f}',label,state_color,state_bg)
        with c2: _market_card('اتساع السوق',f"{mi['advances']} ↑ / {mi['declines']} ↓",f"{mi['breadth']:+.1f}% من {mi.get('breadth_denominator', mi.get('return_count', 0))} عائد صالح | ثابت {mi.get('breadth_unchanged', mi.get('unchanged', 0))}", '#16834a' if mi['breadth']>0 else '#c0392b' if mi['breadth']<0 else '#64748b', 'rgba(22,163,74,.13)' if mi['breadth']>0 else 'rgba(220,38,38,.12)' if mi['breadth']<0 else 'rgba(148,163,184,.13)')
        with c3: _market_card('متوسط RSI(14)',rsi_value,rsi_label,rsi_color,rsi_bg)
        with c4: _market_card('نسبة تداول الهابطين/الصاعدين',pressure_value,pressure_label,pressure_color,pressure_bg)

        c5,c6,c7,c8=st.columns(4)
        with c5: _market_card('قيمة تداول آخر جلسة',f"{mi['turnover']:,.0f} ج",'إجمالي قيمة التداول للأسهم المتاحة','#2563a6','rgba(59,130,246,.12)')
        with c6: _market_card('الأسهم فوق EMA20',f"{mi['ema20_pct']:.1f}%",'نسبة الأسهم أعلى متوسط 20 جلسة','#16834a' if mi['ema20_pct']>=50 else '#c0392b','rgba(22,163,74,.13)' if mi['ema20_pct']>=50 else 'rgba(220,38,38,.12)')
        with c7: _market_card('الأسهم فوق EMA50',f"{mi['ema50_pct']:.1f}%",'نسبة الأسهم أعلى متوسط 50 جلسة','#16834a' if mi['ema50_pct']>=50 else '#c0392b','rgba(22,163,74,.13)' if mi['ema50_pct']>=50 else 'rgba(220,38,38,.12)')
        with c8: _market_card('جودة بيانات القراءة',f"{mi.get('data_quality_score', mi.get('market_confidence', 0)):.1f}%",f"تغطية {coverage:.1f}% — ليست احتمال نجاح التوقع",coverage_color,'rgba(148,163,184,.13)')

        # تصنيف أكثر تفصيلاً: الدرجة الأصلية تظل كما هي، وCMF عامل تأكيد لا يغيّرها.
        cmf_now = float(smart_money.get('latest_market_cmf', np.nan)) if isinstance(smart_money, dict) else np.nan
        cmf_pos_now = np.nan
        market_hist = smart_money.get('market_history') if isinstance(smart_money, dict) else None
        if isinstance(market_hist, pd.DataFrame) and not market_hist.empty:
            _latest_hist = market_hist.iloc[-1]
            cmf_pos_now = pd.to_numeric(pd.Series([_latest_hist.get('نسبة CMF الإيجابي %')]), errors='coerce').iloc[0]
        detailed_state = label
        if np.isfinite(cmf_now):
            if score >= 12 and cmf_now < 0:
                detailed_state += ' — تأكيد السيولة ضعيف'
            elif score <= -12 and cmf_now > 0:
                detailed_state += ' — تدفق السيولة يعارض الاتجاه السلبي'
            elif score >= 12 and cmf_now >= 0:
                detailed_state += ' — السيولة تؤيد الاتجاه'
            elif score <= -12 and cmf_now < 0:
                detailed_state += ' — السيولة تؤكد الضعف'
            elif -12 <= score < 12 and cmf_now > 0 and np.isfinite(cmf_pos_now) and cmf_pos_now >= 50:
                detailed_state += ' — ميل تجميعي محتمل'
            elif -12 <= score < 12 and cmf_now < 0:
                detailed_state += ' — ميل سيولة سلبي'
        st.subheader('🎯 الحكم النهائي للسوق')
        st.markdown(f'**{detailed_state}** — الدرجة الأساسية {score:+.1f} من 100 تقريبًا، وجودة بيانات القراءة {mi.get('data_quality_score', mi.get('market_confidence', 0)):.1f}%.')
        if np.isfinite(cmf_now):
            st.caption(f'تأكيد تدفق السيولة: متوسط CMF = {cmf_now:+.3f} | نسبة الأسهم ذات CMF الإيجابي: {cmf_pos_now:.1f}%' if np.isfinite(cmf_pos_now) else f'تأكيد تدفق السيولة: متوسط CMF = {cmf_now:+.3f}.')
            if (score >= 12 and cmf_now < 0) or (score <= -12 and cmf_now > 0):
                st.warning('يوجد تعارض بين اتجاه الدرجة الأساسية وCMF؛ لذلك تم تخفيف وصف الحالة إلى قراءة حذرة، دون تغيير الدرجة الأصلية.')
        else:
            st.info('بيانات CMF غير متاحة؛ التصنيف يعتمد على الدرجة الأساسية فقط، وجودة بيانات القراءة تظل منفصلة عن دقة التوقع.')

        # مقارنة آخر 6 جلسات فعلية من سجل الرادار التاريخي، دون إعادة تحميل الشموع.
        if isinstance(market_hist, pd.DataFrame) and not market_hist.empty:
            hist6 = market_hist.tail(6).copy()
            hist6.index = pd.to_datetime(hist6.index).strftime('%Y-%m-%d')
            hist6['درجة السوق'] = (
                0.40 * pd.to_numeric(hist6.get('صافي الاتساع %'), errors='coerce').fillna(0)
                + 0.30 * (pd.to_numeric(hist6.get('فوق EMA20 %'), errors='coerce').fillna(50) - 50) * 2
                + 0.20 * (pd.to_numeric(hist6.get('فوق EMA50 %'), errors='coerce').fillna(50) - 50) * 2
                + 0.10 * ((pd.to_numeric(hist6.get('متوسط موقع الإغلاق'), errors='coerce').fillna(0.5) - 0.5) * 100).clip(-50, 50)
                - np.where(pd.to_numeric(hist6.get('ضغط البيع'), errors='coerce') > 1.25, 10, 0)
                + np.where(pd.to_numeric(hist6.get('ضغط البيع'), errors='coerce') < 0.80, 5, 0)
            ).clip(-100, 100)
            st.subheader('📅 مقارنة آخر 5 جلسات سابقة بالجلسة الحالية')
            st.caption('الدرجة التاريخية محسوبة بنفس أوزان المحرك قدر الإمكان من سجل الرادار؛ أي مؤشر تاريخي ناقص لا يُعامل كإشارة سلبية، ويُستعاض عنه بخط أساس محايد.')
            display_hist = pd.DataFrame({
                'درجة السوق': hist6['درجة السوق'],
                'الصاعد / الهابط': hist6['عدد الصاعدة'].fillna(0).astype(int).astype(str) + ' / ' + hist6['عدد الهابطة'].fillna(0).astype(int).astype(str),
                'صافي الاتساع %': hist6['صافي الاتساع %'],
                'فوق EMA20 %': hist6['فوق EMA20 %'],
                'فوق EMA50 %': hist6['فوق EMA50 %'],
                'ضغط البيع': hist6['ضغط البيع'],
                'متوسط CMF': hist6['متوسط CMF'],
                'CMF إيجابي %': hist6['نسبة CMF الإيجابي %'],
            })
            st.dataframe(display_hist.style.format({'درجة السوق':'{:+.1f}','صافي الاتساع %':'{:+.1f}%','فوق EMA20 %':'{:.1f}%','فوق EMA50 %':'{:.1f}%','ضغط البيع':'{:.2f}x','متوسط CMF':'{:+.3f}','CMF إيجابي %':'{:.1f}%'}), use_container_width=True)
            st.line_chart(display_hist[['درجة السوق']])
        else:
            st.info('سجل الجلسات التاريخي غير متاح في هذه الدورة؛ شغّل رادار السيولة لتكوين مقارنة الجلسات.')

        # تقرير تشخيصي إضافي: يوضح الثابت والمستبعد لكل رمز دون تغيير معادلة الاتساع.
        with st.expander('🔎 تدقيق تغطية واتساع السوق — تفاصيل الأسهم المستبعدة والثابتة', expanded=False):
            audit_table = mi.get('audit', pd.DataFrame())
            unchanged_count = int(mi.get('unchanged', 0))
            return_count = int(mi.get('return_count', mi.get('advances', 0)+mi.get('declines', 0)+unchanged_count))
            a1, a2, a3, a4 = st.columns(4)
            a1.metric('إجمالي القائمة', f"{mi.get('universe', 0)}")
            a2.metric('بيانات مستخرجة', f"{mi.get('count', 0)}")
            a3.metric('عائد صالح للاتساع', f"{return_count}")
            a4.metric('خارج حساب الاتساع', f"{mi.get('excluded_count', 0)}")
            st.caption(f"الصاعد: {mi.get('advances', 0)} | الهابط: {mi.get('declines', 0)} | الثابت ضمن ±0.15%: {unchanged_count} | بدون إطار بيانات: {mi.get('missing_frame_count', 0)}")
            if isinstance(audit_table, pd.DataFrame) and not audit_table.empty:
                excluded_table = audit_table[audit_table['الحالة'].ne('داخل حساب الاتساع')].copy()
                if not excluded_table.empty:
                    st.markdown('**الأسهم التي لم تدخل في حساب الاتساع أو لم يتوفر لها عائد صالح**')
                    st.dataframe(excluded_table, use_container_width=True, hide_index=True)
                with st.expander('عرض تدقيق جميع الأسهم'):
                    st.dataframe(audit_table, use_container_width=True, hide_index=True)
            else:
                st.info('لا تتوفر تفاصيل تدقيق لهذه الدورة.')

        st.subheader('🧭 تفسير المؤشرات والتصرف المقترح')
        explanations=[]
        explanations.append(f"**الاتساع:** {mi['advances']} سهم صاعد مقابل {mi['declines']} سهم هابط؛ {'الأغلبية تميل للصعود' if mi['advances']>mi['declines'] else 'الأغلبية تميل للهبوط' if mi['declines']>mi['advances'] else 'القوى متقاربة'}.")
        explanations.append(f"**السيولة وضغط البيع:** {pressure_label}. الرقم يقارن قيمة تداول الأسهم الهابطة بالصاعدة؛ كلما زاد عن 1 زاد وزن التداول في الأسهم الهابطة.")
        explanations.append(f"**الزخم RSI:** {('متوسط RSI للسوق '+rsi_value+'، '+rsi_label) if np.isfinite(rsi) else 'قراءة RSI غير متاحة لعدد كافٍ من الأسهم'}. التشبع لا يعني انعكاسًا مؤكدًا بمفرده.")
        explanations.append(f"**الاتجاه المتوسط:** {mi['ema20_pct']:.1f}% من الأسهم فوق EMA20 و{mi['ema50_pct']:.1f}% فوق EMA50؛ {'الاتجاه المتوسط داعم نسبيًا' if mi['ema20_pct']>=50 and mi['ema50_pct']>=50 else 'الاتجاه المتوسط لا يقدم تأكيدًا واسعًا حتى الآن'}.")
        for item in explanations: st.markdown('- '+item)
        if np.isfinite(rsi) and rsi>=70:
            st.warning(f"تنبيه زخم: {mi['rsi_overbought']} سهم من أصل {mi['rsi_coverage']} سهم لديه RSI عند 70 أو أعلى. لا تطارد الارتفاعات؛ راقب التهدئة وتأكيد الاتجاه.")
        elif np.isfinite(rsi) and rsi<=30:
            st.info(f"تنبيه زخم: {mi['rsi_oversold']} سهم من أصل {mi['rsi_coverage']} سهم لديه RSI عند 30 أو أقل. التشبع البيعي ليس شراءً تلقائيًا؛ انتظر إشارة ارتداد وتأكيدًا سعريًا.")
        else:
            st.info(f"توزيع RSI: {mi['rsi_overbought']} سهم في التشبع الشرائي و{mi['rsi_oversold']} سهم في التشبع البيعي من أصل {mi['rsi_coverage']} قراءة صالحة.")

        st.subheader('📊 اتجاه السوق واتساعه')
        x1,x2,x3=st.columns(3)
        x1.metric('الأسهم فوق EMA20',f"{mi['ema20_pct']:.1f}%")
        x2.metric('الأسهم فوق EMA50',f"{mi['ema50_pct']:.1f}%")
        x3.metric('الأسهم فوق EMA200',f"{mi['ema200_pct']:.1f}%" if np.isfinite(mi['ema200_pct']) else 'تغطية غير كافية')
        st.subheader('💧 مقارنة السيولة')
        liq=pd.DataFrame({'الفترة':['آخر جلسة','متوسط 5 جلسات','متوسط 10 جلسات','متوسط 20 جلسة'], 'قيمة التداول بالجنيه':[mi['turnover'],mi['avg5'],mi['avg10'],mi['avg20']]})
        st.dataframe(liq.style.format({'قيمة التداول بالجنيه':'{:,.0f}'}),use_container_width=True,hide_index=True)
        st.info(f"متوسط عائد الأسهم المتاحة في آخر جلسة: {mi['avg_return']:+.2f}%؛ ومتوسط موقع الإغلاق داخل نطاق الشمعة: {mi['close_location']:.2f} (كلما اقترب من 1 كان الإغلاق قرب القمة).")

        st.subheader('🗓️ توقع الجلسات القادمة ونهاية الأسبوع')
        n1,n2=st.columns(2)
        n1.metric('الجلسة القادمة',mi['next_session_view'])
        n2.metric('اتجاه الأسبوع',mi['week_view'])
        if not mi['sector_summary'].empty:
            st.markdown('**أداء القطاعات المصنفة المتاحة**')
            st.dataframe(mi['sector_summary'].rename(columns={'القطاع':'القطاع','عدد_الأسهم':'عدد الأسهم','متوسط_العائد':'متوسط العائد %','قيمة_التداول':'قيمة التداول بالجنيه','تحسن_السيولة_نسبة':'تحسن السيولة %'}).style.format({'متوسط العائد %':'{:+.2f}%','قيمة التداول بالجنيه':'{:,.0f}','تحسن السيولة %':'{:+.1f}%'}),use_container_width=True,hide_index=True)
        st.subheader(f"🔮 توقع خاص لجلسة الأحد {mi['sunday_date']}")
        q1,q2,q3=st.columns(3)
        q1.metric('السيناريو المرجح',mi['sunday_view'])
        q2.metric('نسبة الأحد التاريخية الإيجابية',f"{mi['sunday_positive']:.1f}%" if np.isfinite(mi['sunday_positive']) else 'غير متاحة')
        q3.metric('عدد ملاحظات الأحد',f"{mi['sunday_n']:,}")
        st.write(f"متوسط/وسيط عائد جلسات الأحد التاريخية: {mi['sunday_median']:+.2f}%" if np.isfinite(mi['sunday_median']) else 'لا توجد عينة كافية لجلسات الأحد التاريخية.')
        st.caption('التوقع سيناريو احتمالي استرشادي وليس إشارة تنفيذ أو ضماناً. يتأكد الميل الإيجابي إذا اتسع عدد الأسهم الصاعدة وتحسنت السيولة مع تراجع ضغط البيع؛ ويلغى إذا انعكس الاتساع وارتفعت قيمة تداول الأسهم الهابطة بوضوح.')
        lcol,rcol=st.columns(2)
        with lcol:
            st.markdown('**أقوى الأسهم في آخر جلسة**')
            st.dataframe(mi['leaders'][['السهم','عائد الجلسة %','قيمة التداول']].style.format({'عائد الجلسة %':'{:+.2f}%','قيمة التداول':'{:,.0f}'}),use_container_width=True,hide_index=True)
        with rcol:
            st.markdown('**أضعف الأسهم في آخر جلسة**')
            st.dataframe(mi['laggards'][['السهم','عائد الجلسة %','قيمة التداول']].style.format({'عائد الجلسة %':'{:+.2f}%','قيمة التداول':'{:,.0f}'}),use_container_width=True,hide_index=True)
    with radar_tab:
        render_smart_money_radar(smart_money)
    with backtest_tab:
        render_smart_money_backtest(smart_money)

# =========================================================
# ⚡ معالجة سهم واحد
# =========================================================

def build_sector_return_map(daily_data, symbols, common_session=None):
    """عائد 20 جلسة قطاعي ينتهي عند نفس جلسة السوق الموحدة المستخدمة في Master."""
    buckets = {}
    if common_session is None:
        session_context = build_common_market_session(daily_data, symbols)
        common_session = session_context.get('date')
    if common_session is None:
        return {}
    target_date = pd.Timestamp(common_session).normalize()
    for symbol in (symbols or []):
        try:
            sector = get_sector_classification(symbol).get("sector", "غير مصنف")
            if not sector or sector == "غير مصنف":
                continue
            frame = extract_symbol_data(daily_data, symbol)
            if frame is None or frame.empty:
                continue
            close = pd.to_numeric(frame['Close'], errors='coerce')
            high = pd.to_numeric(frame['High'], errors='coerce')
            low = pd.to_numeric(frame['Low'], errors='coerce')
            volume = pd.to_numeric(frame.get('Volume', pd.Series(index=frame.index, dtype=float)), errors='coerce')
            valid = (close.notna() & np.isfinite(close) & close.gt(0) & high.notna() & np.isfinite(high) &
                     low.notna() & np.isfinite(low) & high.ge(low) & volume.gt(0) & np.isfinite(volume))
            for flag_col in ['_volume_missing', '_volume_nonfinite', '_volume_negative']:
                if flag_col in frame.columns:
                    valid &= ~frame[flag_col].fillna(False).astype(bool)
            traded = frame.loc[valid].copy()
            exact = traded.loc[pd.to_datetime(traded.index).normalize() == target_date]
            if exact.empty:
                continue
            history = traded.loc[pd.to_datetime(traded.index).normalize() <= target_date]
            prices = pd.to_numeric(history['Close'], errors='coerce').dropna()
            if len(prices) < 21 or float(prices.iloc[-21]) <= 0:
                continue
            ret = float(prices.iloc[-1]) / float(prices.iloc[-21]) - 1.0
            if np.isfinite(ret):
                buckets.setdefault(sector, []).append(ret)
        except Exception:
            continue
    return {sector: float(np.mean(values)) for sector, values in buckets.items() if values}


def build_sector_return_proxy(daily_data, symbol, symbols):
    """متوسط عائد 20 جلسة لأسهم نفس التصنيف القطاعي المتاحة فقط."""
    try:
        target_sector = get_sector_classification(symbol).get("sector", "غير مصنف")
        if not target_sector or target_sector == "غير مصنف": return np.nan
        vals=[]
        for other in (symbols or []):
            try:
                if get_sector_classification(other).get("sector", "غير مصنف") != target_sector: continue
                frame=extract_symbol_data(daily_data, other)
                if frame is None or len(frame)<21: continue
                close=pd.to_numeric(frame["Close"],errors="coerce").dropna()
                if len(close)>=21 and close.iloc[-21]>0:
                    vals.append((float(close.iloc[-1])/float(close.iloc[-21])-1)*100.0)
            except Exception: continue
        return float(np.mean(vals)) if vals else np.nan
    except Exception:
        return np.nan

def support_bounce_confirmation(df):
    """تأكيد ارتداد من دعم سابق: لمس قريب + إغلاق مسترد + شمعة إيجابية."""
    if df is None or len(df)<3: return False
    x=df.tail(3); last=x.iloc[-1]
    try:
        support=float(last.get("previous_support", np.nan)); low=float(last["Low"]); close=float(last["Close"])
        atrv=float(last.get("atr", close*0.03)); volr=float(last.get("volume_ratio", np.nan))
        if not np.isfinite([support,low,close,atrv]).all() or support<=0 or atrv<=0: return False
        touched=low <= support + atrv*0.35 and low >= support - atrv*0.75
        reclaimed=close > support and close >= float(last["Open"])
        # Missing/invalid volume is not confirmation. Require at least 0.8x its baseline.
        volume_ok=np.isfinite(volr) and volr>=0.8
        return bool(touched and reclaimed and volume_ok)
    except Exception: return False

def process(
    symbol,
    daily,
    weekly,
    monthly,
    capital,
    risk_percent,
    market_return_20=0.0,
    run_backtest=False,
    backtest_bars=300,
    max_position_pct=DEFAULT_MAX_POSITION_PCT,
    commission_pct=DEFAULT_COMMISSION_PCT,
    slippage_pct=DEFAULT_SLIPPAGE_PCT,
    sector_return_map=None,
    prepared_symbol_data=None
):

    clean_symbol = symbol.replace(
        ".CA",
        ""
    )

    try:

        # Reuse the exact frames already extracted during the quality scan.
        # Fallback preserves compatibility for callers outside the main scan.
        if isinstance(prepared_symbol_data, dict) and symbol in prepared_symbol_data:
            df_d, df_w, df_m = prepared_symbol_data[symbol]
        else:
            df_d = extract_symbol_data(daily, symbol)
            df_w = extract_symbol_data(weekly, symbol)
            df_m = extract_symbol_data(monthly, symbol)

        if df_d.empty:

            return {
                "السهم": clean_symbol,
                "الحالة": "❌ لا توجد بيانات يومية"
            }

        if len(df_d) < MIN_DAILY_ROWS:

            return {
                "السهم": clean_symbol,
                "الحالة": "❌ بيانات يومية غير كافية"
            }

        # Always allow the technical engine to rebuild absent/short higher
        # timeframes from its already-merged daily frame (including manual
        # candles). Keep the original minimum-history gates below: deriving a
        # timeframe does not fabricate missing historical bars.
        if len(df_w) < MIN_WEEKLY_ROWS or len(df_m) < MIN_MONTHLY_ROWS:
            derived_w, derived_m = derive_weekly_monthly_from_daily(df_d)
            if len(df_w) < MIN_WEEKLY_ROWS and not derived_w.empty:
                df_w = derived_w
            if len(df_m) < MIN_MONTHLY_ROWS and not derived_m.empty:
                df_m = derived_m

        if df_w.empty:

            return {
                "السهم": clean_symbol,
                "الحالة": "❌ لا توجد بيانات أسبوعية"
            }

        if len(df_w) < MIN_WEEKLY_ROWS:

            return {
                "السهم": clean_symbol,
                "الحالة": "❌ بيانات أسبوعية غير كافية"
            }

        if df_m.empty:

            return {
                "السهم": clean_symbol,
                "الحالة": "❌ لا توجد بيانات شهرية"
            }

        if len(df_m) < MIN_MONTHLY_ROWS:

            return {
                "السهم": clean_symbol,
                "الحالة": "❌ بيانات شهرية غير كافية"
            }

        # تاريخ آخر شمعة يومية تم جلبها فعليًا
        last_candle_date = pd.Timestamp(
            df_d.index[-1]
        ).strftime("%Y-%m-%d")

        # جميع عوائد RS داخل المحرك بصيغة كسر عشري؛ محركات البروكسي تعيد % لذلك نحولها.
        df_d["market_return_20"] = market_return_20 / 100.0
        sector_name = get_sector_classification(symbol).get("sector", "غير مصنف")
        sector_return_20 = (sector_return_map or {}).get(sector_name, np.nan)
        df_d["sector_return_20"] = sector_return_20
        # Account capital is configured in EGP. Never use it directly against a USD quote.
        symbol_currency = SYMBOL_CURRENCIES.get(clean_symbol.upper(), "EGP")
        analysis_capital = capital if symbol_currency == "EGP" else 0.0
        result = analyze(
            df_d,
            df_w,
            df_m,
            analysis_capital,
            risk_percent,
            max_position_pct=max_position_pct,
            commission_pct=commission_pct,
            slippage_pct=slippage_pct
        )
        result["عملة السهم"] = symbol_currency
        if symbol_currency != "EGP":
            result["تنبيه العملة"] = f"السهم مقوم بـ{symbol_currency} بينما رأس مال الحساب بالجنيه المصري؛ تم تعطيل حساب حجم المركز وقيمة المركز والخسارة المسموحة لحين توفير تحويل عملة موثوق."
            for _currency_key in ["_position_size", "_position_value", "_allowed_loss"]:
                if _currency_key in result:
                    result[_currency_key] = np.nan
        else:
            result["تنبيه العملة"] = ""
        result["تاريخ آخر شمعة Close"] = last_candle_date
        # إرفاق آخر إغلاق يومي فعلي من نفس إطار التحليل؛ لا نستخدم سعرًا لحظيًا بديلًا.
        result["آخر Close"] = float(pd.to_numeric(df_d["Close"], errors="coerce").dropna().iloc[-1]) if "Close" in df_d.columns and pd.to_numeric(df_d["Close"], errors="coerce").notna().any() else np.nan
        if run_backtest:
            bt = run_real_backtest(df_d, backtest_bars, commission_pct, slippage_pct, monte_carlo_runs, risk_percent, max_position_pct, df_w=df_w, df_m=df_m)
            result["Backtest Trades"] = bt["trades"]
            result["Backtest Win Rate %"] = round(bt["win_rate"], 1)
            result["Backtest Return %"] = round(bt["profit_pct"], 2)
            result["Backtest Max DD %"] = round(bt["max_drawdown_pct"], 2)
            result["Backtest Profit Factor"] = round(bt["profit_factor"], 2)
            result["Backtest Signals"] = int(bt.get("signals", 0))
            result["Backtest Valid Entries"] = int(bt.get("entries", 0))
            result["Backtest No Target"] = int(bt.get("skipped_no_target", 0))
            result["Backtest Bad Stop"] = int(bt.get("skipped_bad_stop", 0))
            result["Backtest Invalid Indicators"] = 0
            result["Backtest Expectancy %"] = round(bt.get("expectancy_pct",0.0),3)
            result["Backtest Avg Win %"] = round(bt.get("avg_win_pct",0.0),2)
            result["Backtest Avg Loss %"] = round(bt.get("avg_loss_pct",0.0),2)
            result["Backtest Sharpe"] = round(bt.get("sharpe",0.0),2)
            result["Backtest Sortino"] = round(bt.get("sortino",0.0),2)
            result["Backtest Calmar"] = round(bt.get("calmar",0.0),2)
            result["Backtest TP1 Probability %"] = round(bt.get("tp1_hit_rate",0.0),1)
            result["Backtest TP2 Probability %"] = round(bt.get("tp2_hit_rate",0.0),1)
            result["Backtest TP3 Probability %"] = round(bt.get("tp3_hit_rate",0.0),1)
            result["Backtest TP4 Probability %"] = round(bt.get("tp4_hit_rate",0.0),1)
            result["Monte Carlo 5% Return %"] = round(bt.get("monte_carlo_5pct",0.0),2)
            result["Monte Carlo Median Return %"] = round(bt.get("monte_carlo_median",0.0),2)
            result["Monte Carlo 95% Return %"] = round(bt.get("monte_carlo_95pct",0.0),2)
            result["Walk Forward Score %"] = round(bt.get("walk_forward_score",0.0),1)
            result["OOS Return %"] = round(bt.get("oos_return_pct",0.0),2)
            # V9: historical probabilities replace synthetic confidence for trading decisions.
            result["احتمال TP1 التاريخي %"] = round(bt.get("tp1_hit_rate",0.0),1)
            result["احتمال TP2 التاريخي %"] = round(bt.get("tp2_hit_rate",0.0),1)
            result["احتمال TP3 التاريخي %"] = round(bt.get("tp3_hit_rate",0.0),1)
            result["احتمال TP4 التاريخي %"] = round(bt.get("tp4_hit_rate",0.0),1)
            result["قيمة متوقعة %"] = round(bt.get("expectancy_pct",0.0),3)
            result["حالة التحقق"] = ("🟢 قوي" if bt.get("walk_forward_score",0)>=66 and bt.get("expectancy_pct",0)>0 and bt.get("profit_factor",0)>1.1 else "🟡 محايد" if bt.get("trades",0)>=10 else "⚪ بيانات غير كافية")
        else:
            result["Backtest Trades"] = 0
            result["Backtest Win Rate %"] = np.nan
            result["Backtest Return %"] = np.nan
            result["Backtest Max DD %"] = np.nan
            result["Backtest Profit Factor"] = np.nan
            result["Backtest Signals"] = np.nan
            result["Backtest Valid Entries"] = np.nan
            result["Backtest No Target"] = np.nan
            result["Backtest Bad Stop"] = np.nan
            result["Backtest Invalid Indicators"] = np.nan
            for _k in ["Backtest Expectancy %","Backtest Avg Win %","Backtest Avg Loss %","Backtest Sharpe","Backtest Sortino","Backtest Calmar","Backtest TP1 Probability %","Backtest TP2 Probability %","Backtest TP3 Probability %","Backtest TP4 Probability %","Monte Carlo 5% Return %","Monte Carlo Median Return %","Monte Carlo 95% Return %","Walk Forward Score %","OOS Return %","احتمال TP1 التاريخي %","احتمال TP2 التاريخي %","احتمال TP3 التاريخي %","احتمال TP4 التاريخي %","قيمة متوقعة %"]: result[_k]=np.nan
            result["حالة التحقق"]="⚪ Backtest غير مفعل"

        result["السهم"] = clean_symbol
        result["الحالة"] = "✅ تم التحليل"

        return result

    except Exception as e:

        return {
            "السهم": clean_symbol,
            "الحالة": f"❌ {str(e)[:120]}"
        }


# =========================================================
# 🧠 MASTER OPPORTUNITY ENGINE — قراءة موحدة لمخرجات المحركات الحالية
# لا يعيد تحميل الشموع أو حساب المؤشرات؛ يستهلك نتائج المحرك الفني والسوق والسيولة.
# =========================================================
def _master_validate_entry_type(entry_type, entry_distance_ok, pullback_quality=np.nan,
                                support_bounce=False, breakout_state='', volume_ratio=np.nan,
                                bearish_divergence=False):
    """Fail-closed validation of the technical engine's explicit executable entry types."""
    raw = str(entry_type or '').strip()
    normalized = raw.lower()
    distance_ok = bool(entry_distance_ok)
    quality = pd.to_numeric(pd.Series([pullback_quality]), errors='coerce').iloc[0]
    volume = pd.to_numeric(pd.Series([volume_ratio]), errors='coerce').iloc[0]
    breakout = str(breakout_state or '').strip()

    # Exact allow-list: unknown, empty and all waiting/no-signal states must never execute.
    if normalized == 'دخول اختراق':
        ok = bool(breakout == 'اختراق مؤكد' and np.isfinite(volume) and volume >= 1.50 and distance_ok)
        return ok, '' if ok else 'الاختراق يحتاج إغلاقًا مؤكدًا وحجم تداول لا يقل عن 1.50 من المتوسط ومسافة دخول مناسبة'
    if normalized == 'دخول عند pullback':
        # Native score is 0..8; execution also requires a measurable minimum liquidity baseline.
        quality_ok = bool(np.isfinite(quality) and 6.0 <= quality <= 8.0)
        liquidity_ok = bool(np.isfinite(volume) and volume >= 0.80)
        ok = bool(quality_ok and liquidity_ok and distance_ok)
        return ok, '' if ok else 'الـPullback يحتاج درجة فنية 6/8 على الأقل، وحجمًا صالحًا لا يقل عن 0.80 من المتوسط، ومسافة دخول مناسبة'
    if normalized in {'دخول ارتداد دعم مؤكد', 'دخول ارتداد دعم'}:
        # Never trust the label alone: require the explicit Technical Engine confirmation flag.
        if isinstance(support_bounce, str):
            bounce_ok = support_bounce.strip().lower() in {'true', '1', 'yes', 'نعم', 'confirmed', 'مؤكد'}
        elif support_bounce is None:
            bounce_ok = False
        else:
            try:
                bounce_ok = False if pd.isna(support_bounce) else bool(support_bounce)
            except Exception:
                bounce_ok = False
        liquidity_ok = bool(np.isfinite(volume) and volume >= 0.80)
        ok = bool(bounce_ok and liquidity_ok and distance_ok)
        return ok, '' if ok else 'ارتداد الدعم مرفوض: يلزم تأكيد سعري صريح وحجم صالح لا يقل عن 0.80 من المتوسط ومسافة دخول مناسبة'
    if normalized == 'دخول فوري':
        liquidity_ok = bool(np.isfinite(volume) and volume >= 0.80)
        ok = bool(distance_ok and liquidity_ok and not bool(bearish_divergence) and 'خطر اختراق' not in breakout)
        return ok, '' if ok else 'الدخول الفوري مرفوض عند غياب/ضعف الحجم أو امتداد السعر أو دايفرجنس سلبي أو خطر اختراق'
    return False, f'نوع الدخول غير تنفيذي أو غير معروف ({raw or "فارغ"})؛ تم منع التنفيذ لحين تأكيد إشارة صريحة'


def build_master_opportunity_engine(technical_df, market_intelligence=None, smart_money=None):
    """يبني قوائم الفرص من المخرجات الحالية مع بوابة فعلية لحالة السوق والإنذار المبكر."""
    if technical_df is None or technical_df.empty:
        return {'available': False, 'message': 'لا توجد نتائج فنية ناجحة للبناء عليها.'}
    base = technical_df.copy()
    # إعادة بناء الترتيب من حالة Backtest المسجلة في كل صف قبل اختيار أفضل نسخة للسهم.
    # يمنع تمرير ترتيب قديم إلى MASTER بعد تبديل حالة التشغيل في الواجهة.
    if 'حالة التحقق' in base.columns and 'الترتيب التداولي' in base.columns:
        base = apply_trading_ranking(base, backtest_enabled=True)
    if 'السهم' not in base.columns:
        return {'available': False, 'message': 'عمود السهم غير موجود في نتائج المحرك الفني.'}
    base['السهم'] = base['السهم'].astype(str).str.upper().str.replace('.CA', '', regex=False).str.strip()
    base = base[base['السهم'].ne('') & base['السهم'].ne('NAN')].copy()
    if 'الترتيب التداولي' in base.columns:
        base['_master_dedup_rank'] = pd.to_numeric(base['الترتيب التداولي'], errors='coerce').fillna(-1)
        base = base.sort_values('_master_dedup_rank', ascending=False).drop_duplicates('السهم', keep='first').drop(columns=['_master_dedup_rank'])
    else:
        base = base.drop_duplicates('السهم', keep='last')

    def _master_bool(value):
        if value is None:
            return False
        try:
            if pd.isna(value):
                return False
        except Exception:
            pass
        if isinstance(value, str):
            return value.strip().lower() in {'true', '1', 'yes', 'نعم', 'ايجابي', 'إيجابي'}
        try:
            return bool(value)
        except Exception:
            return False

    mi = market_intelligence if isinstance(market_intelligence, dict) else {}
    sm = smart_money if isinstance(smart_money, dict) else {}
    market_available = _master_bool(mi.get('available', False))
    _mi_session = pd.to_datetime(mi.get('session_date', pd.NaT), errors='coerce')
    _sm_session = pd.to_datetime(sm.get('session_date', pd.NaT), errors='coerce')
    _same_market_session = bool(pd.notna(_mi_session) and pd.notna(_sm_session) and _mi_session.normalize() == _sm_session.normalize())
    _mi_confidence = pd.to_numeric(pd.Series([mi.get('market_confidence', np.nan)]), errors='coerce').iloc[0]
    _warning_confidence = pd.to_numeric(pd.Series([sm.get('latest_warning_confidence', np.nan)]), errors='coerce').iloc[0]
    _warning_groups = pd.to_numeric(pd.Series([sm.get('latest_warning_evidence_groups', np.nan)]), errors='coerce').iloc[0]
    _warning_coverage = pd.to_numeric(pd.Series([sm.get('latest_market_coverage', np.nan)]), errors='coerce').iloc[0]
    _warning_universe = pd.to_numeric(pd.Series([sm.get('universe', np.nan)]), errors='coerce').iloc[0]
    _warning_min_coverage = max(5, int(np.ceil(0.60 * _warning_universe))) if np.isfinite(_warning_universe) else 5
    warning_available = bool(
        _master_bool(sm.get('available', False)) and _same_market_session
        and np.isfinite(_warning_confidence) and _warning_confidence >= 70
        and np.isfinite(_warning_groups) and _warning_groups >= 4
        and np.isfinite(_warning_coverage) and _warning_coverage >= _warning_min_coverage
    )
    market_confidence_ok = bool(np.isfinite(_mi_confidence) and _mi_confidence >= 70)
    market_score = pd.to_numeric(pd.Series([mi.get('score', np.nan)]), errors='coerce').iloc[0]
    warning_score = pd.to_numeric(pd.Series([sm.get('latest_warning_score', np.nan)]), errors='coerce').iloc[0]
    warning_level = str(sm.get('latest_warning_level', 'غير متاح')) if warning_available else 'غير متاح'
    warning_on = _master_bool(sm.get('latest_warning', False)) if warning_available else False

    # بوابة السوق: لا توقف كل الأسهم لمجرد ضعف السوق؛ تميّز قوة السهم والسيولة الخاصة به.
    if not market_available or not warning_available or not market_confidence_ok:
        gate_state, gate_factor, gate_action = 'بيانات السوق/الإنذار غير مكتملة أو ثقة السوق منخفضة', 0.85, 'تقليل الثقة؛ يلزم تأكيد إضافي'
    elif np.isfinite(market_score) and market_score <= -15 and warning_on:
        gate_state, gate_factor, gate_action = 'سوق سلبي مع إنذار', 0.72, 'اشتراط جودة أعلى وتأكيد إضافي مع خفض حجم المخاطرة'
    elif warning_on and (str(warning_level).lower().find('مرتفع') >= 0 or (np.isfinite(warning_score) and warning_score >= 65)):
        gate_state, gate_factor, gate_action = 'إنذار سيولة مرتفع', 0.78, 'خفض الأفضلية وحجم المخاطرة؛ يُسمح فقط بالفرص القوية المستوفية لشروط السهم الفردية'
    elif np.isfinite(market_score) and market_score <= -15:
        gate_state, gate_factor, gate_action = 'سوق سلبي', 0.78, 'خفض الأفضلية وتشديد شروط الدخول'
    elif warning_on:
        gate_state, gate_factor, gate_action = 'إنذار مبكر نشط', 0.78, 'خفض الأفضلية ومراقبة تدفق السهم والقطاع'
    elif np.isfinite(market_score) and market_score >= 15:
        gate_state, gate_factor, gate_action = 'سوق إيجابي', 1.05, 'السوق داعم مع ضرورة توافق السهم'
    else:
        gate_state, gate_factor, gate_action = 'سوق عرضي / مختلط', 0.92, 'انتقاء الفرص وعدم مطاردة السعر'


    # بيانات الرادار حسب السهم؛ نستخدم صلاحية القراءة ونحتفظ بسبب الاستبعاد.
    radar_map = {}
    if warning_available:
        # استخدم جدول كل الأسهم المغطاة أولاً، وليس قائمتي Top-30 للعرض فقط.
        all_radar = sm.get('stocks')
        if isinstance(all_radar, pd.DataFrame) and not all_radar.empty and 'السهم' in all_radar.columns:
            for _, rr in all_radar.iterrows():
                sym = str(rr.get('السهم', '')).upper().replace('.CA', '').strip()
                radar_map.setdefault(sym, {}).update(rr.to_dict())
        for key in ('accumulation', 'distribution'):
            rdf = sm.get(key)
            if isinstance(rdf, pd.DataFrame) and not rdf.empty and 'السهم' in rdf.columns:
                for _, rr in rdf.iterrows():
                    sym = str(rr.get('السهم', '')).upper().replace('.CA', '').strip()
                    radar_map.setdefault(sym, {}).update(rr.to_dict())
        audit = sm.get('universe_audit')
        if isinstance(audit, pd.DataFrame) and not audit.empty and 'السهم' in audit.columns:
            for _, rr in audit.iterrows():
                sym = str(rr.get('السهم', '')).upper().replace('.CA', '').strip()
                radar_map.setdefault(sym, {}).update({'حالة تغطية الرادار': rr.get('حالة التغطية'), 'سبب نقص الرادار': rr.get('سبب الاستبعاد')})

    rows=[]
    for _, r in base.iterrows():
        row=r.to_dict(); sym=str(row.get('السهم','')).upper().strip(); radar=radar_map.get(sym,{})
        entry_type=str(row.get('_entry_type', row.get('نوع الدخول','')))
        score=pd.to_numeric(pd.Series([row.get('الترتيب التداولي', row.get('التقييم', np.nan))]),errors='coerce').iloc[0]
        if not np.isfinite(score): score=0.0
        # توحيد السيولة على 0..100: الجودة الصريحة لها الأولوية؛ قوة السيولة القديمة 0..10 تُحوّل؛ ثم Ratio.
        _liq_quality = pd.to_numeric(pd.Series([row.get('جودة السيولة /100', np.nan)]), errors='coerce').iloc[0]
        _liq_legacy = pd.to_numeric(pd.Series([row.get('قوة السيولة', np.nan)]), errors='coerce').iloc[0]
        _liq_ratio = pd.to_numeric(pd.Series([row.get('السيولة Ratio', row.get('_liquidity_ratio', np.nan))]), errors='coerce').iloc[0]
        if np.isfinite(_liq_quality):
            liquidity = float(np.clip(_liq_quality, 0, 100))
            liquidity_source = 'جودة السيولة /100'
        elif np.isfinite(_liq_legacy):
            # الحقل القديم ناتج من مجموع درجتين، كل منهما حتى 5 نقاط.
            liquidity = float(np.clip(_liq_legacy * 10.0, 0, 100))
            liquidity_source = 'قوة السيولة ×10 (تحويل مقياس قديم)'
        elif np.isfinite(_liq_ratio) and _liq_ratio >= 0:
            liquidity = float(np.clip((_liq_ratio - 0.5) / 1.5 * 100.0, 0, 100))
            liquidity_source = 'Liquidity Ratio normalized'
        else:
            liquidity = np.nan
            liquidity_source = 'غير متاح'
        stock_acc=pd.to_numeric(pd.Series([radar.get('قوة التجميع', np.nan)]),errors='coerce').iloc[0]
        stock_dist=pd.to_numeric(pd.Series([radar.get('قوة التصريف', np.nan)]),errors='coerce').iloc[0]
        coverage=pd.to_numeric(pd.Series([radar.get('تغطية المؤشرات %', np.nan)]),errors='coerce').iloc[0]
        data_quality=pd.to_numeric(pd.Series([row.get('_data_quality', row.get('جودة البيانات %', np.nan))]),errors='coerce').iloc[0]
        age_reason = radar.get('سبب نقص الرادار', '')
        if age_reason is None or (isinstance(age_reason, float) and np.isnan(age_reason)):
            age_reason = ''
        age_reason = str(age_reason).strip()
        radar_status_value = radar.get('صلاحية القراءة', '')
        if radar_status_value is None or (isinstance(radar_status_value, float) and np.isnan(radar_status_value)):
            radar_status_value = ''
        radar_status = str(radar_status_value).strip()
        radar_age = pd.to_numeric(pd.Series([radar.get('عمر البيانات بالأيام', np.nan)]), errors='coerce').iloc[0]
        radar_close = pd.to_numeric(pd.Series([radar.get('سعر الإغلاق', np.nan)]), errors='coerce').iloc[0]
        radar_date = pd.to_datetime(radar.get('التاريخ', pd.NaT), errors='coerce')
        _radar_session_matches = bool(pd.notna(radar_date) and pd.notna(_sm_session)
                                      and radar_date.normalize() == _sm_session.normalize())
        radar_valid = (warning_available and _radar_session_matches and radar_status == 'صالحة'
                       and np.isfinite(radar_age) and radar_age == 0
                       and np.isfinite(radar_close) and radar_close > 0 and pd.notna(radar_date)
                       and np.isfinite(coverage) and coverage >= 75.0)
        if not radar_valid:
            # لا نسمح لأي تجميع/تصريف/دايفرجنس قديم أو خارج جلسة السوق بالتأثير على Master.
            stock_acc = np.nan
            stock_dist = np.nan
            radar_negative = False
        if not radar_valid and not age_reason:
            exclusion_reason = radar.get('سبب الاستبعاد', '')
            if exclusion_reason is None or (isinstance(exclusion_reason, float) and np.isnan(exclusion_reason)):
                exclusion_reason = ''
            age_reason = str(exclusion_reason).strip() or 'بيانات الرادار غير متاحة أو قديمة لهذا السهم'
        # عائلة الاتجاهات الثلاثة تُحسب كدليل واحد مترابط، بمكافأة محدودة لا تتضاعف خطيًا.
        trend_votes=sum(bool((lambda _v: np.isfinite(_v) and _v >= 55)(pd.to_numeric(pd.Series([row.get(c, np.nan)]), errors='coerce').iloc[0])) for c in ['قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100','قوة الاتجاه الشهري /100'])
        trend_bonus = 5.0 if trend_votes == 3 else (3.0 if trend_votes == 2 else (1.0 if trend_votes == 1 else 0.0))
        conflicts=[]; supports=[]
        if _master_bool(row.get('RSI Bullish Divergence', False)): supports.append('دايفرجنس إيجابي')
        if _master_bool(row.get('RSI Bearish Divergence', False)): conflicts.append('دايفرجنس سلبي')
        if ('خطر' in str(row.get('حالة الاختراق','')) and not any(x in str(row.get('حالة الاختراق','')) for x in ('لا يوجد خطر','بدون خطر','لا خطر'))): conflicts.append('خطر اختراق كاذب')
        if radar_valid and _master_bool(radar.get('تباعد سلبي', False)): conflicts.append('رادار السيولة يرصد تباعدًا سلبيًا')
        if np.isfinite(stock_dist) and stock_dist >= 65: conflicts.append('قوة تصريف مرتفعة')
        if np.isfinite(stock_acc) and stock_acc >= 60: supports.append('تجميع مرصود من الرادار')
        if np.isfinite(liquidity) and liquidity >= 65: supports.append('سيولة فنية جيدة')
        elif np.isfinite(liquidity) and liquidity < 35: conflicts.append('جودة السيولة ضعيفة')
        # أهلية البيانات: لا توصية تنفيذية إذا غاب الدخول/الوقف/الإغلاق أو كانت الجودة منخفضة.
        entry=pd.to_numeric(pd.Series([row.get('سعر الدخول',np.nan)]),errors='coerce').iloc[0]
        stop=pd.to_numeric(pd.Series([row.get('وقف الخسارة',np.nan)]),errors='coerce').iloc[0]
        tp1=pd.to_numeric(pd.Series([row.get('الهدف الأول',np.nan)]),errors='coerce').iloc[0]
        close_candidates = [row.get('آخر Close', np.nan), row.get('سعر الإغلاق', np.nan), row.get('Close', np.nan), row.get('السعر الحالي', np.nan)]
        close_value = next((pd.to_numeric(pd.Series([v]), errors='coerce').iloc[0] for v in close_candidates
                            if np.isfinite(pd.to_numeric(pd.Series([v]), errors='coerce').iloc[0]) and pd.to_numeric(pd.Series([v]), errors='coerce').iloc[0] > 0), np.nan)
        _close_date_candidates = [row.get('تاريخ آخر شمعة Close', pd.NaT), row.get('تاريخ البيانات', pd.NaT), row.get('التاريخ', pd.NaT)]
        close_date = pd.NaT
        for _date_candidate in _close_date_candidates:
            _parsed_date = pd.to_datetime(_date_candidate, errors='coerce')
            if pd.notna(_parsed_date):
                close_date = _parsed_date
                break
        close_age_days = (pd.Timestamp.today().normalize() - close_date.normalize()).days if pd.notna(close_date) else np.nan
        close_fresh = bool(np.isfinite(close_age_days) and 0 <= close_age_days <= 7)
        close_date_future = bool(pd.notna(close_date) and close_date.normalize() > pd.Timestamp.today().normalize())
        valid_levels = bool(np.isfinite(entry) and entry > 0 and np.isfinite(stop) and 0 < stop < entry
                            and np.isfinite(tp1) and tp1 > entry)
        # صافي العائد/المخاطرة بعد العمولة والانزلاق على جانبي الصفقة.
        _round_trip_cost_pct = (2.0 * (DEFAULT_COMMISSION_PCT + DEFAULT_SLIPPAGE_PCT)) / 100.0
        _entry_net_cost = entry * (1.0 + _round_trip_cost_pct / 2.0) if valid_levels else np.nan
        _stop_net_proceeds = stop * (1.0 - _round_trip_cost_pct / 2.0) if valid_levels else np.nan
        _target_net_proceeds = tp1 * (1.0 - _round_trip_cost_pct / 2.0) if valid_levels else np.nan
        risk_per_share = _entry_net_cost - _stop_net_proceeds if valid_levels else np.nan
        reward_per_share = _target_net_proceeds - _entry_net_cost if valid_levels else np.nan
        risk_reward = reward_per_share / risk_per_share if valid_levels and risk_per_share > 0 else np.nan
        # فحص السعر والمخاطرة مستقل عن صلاحية الرادار؛ لا نخلط بينهما في سبب الرفض.
        target2 = pd.to_numeric(pd.Series([row.get('الهدف الثاني', np.nan)]), errors='coerce').iloc[0]
        target2_present = np.isfinite(target2)
        target2_order_ok = (not target2_present) or (np.isfinite(tp1) and target2 > tp1 and target2 > entry)
        # لا نقبل سعر دخول منفصلًا بصورة غير منطقية عن آخر إغلاق؛ الحدود أوسع للاختراق.
        entry_distance_pct = (abs(entry - close_value) / close_value * 100.0) if (np.isfinite(entry) and entry > 0 and np.isfinite(close_value) and close_value > 0) else np.nan
        # حدود المسافة متسقة مع عائلة الدخول، والأنواع غير المعروفة لا تحصل على استثناء.
        entry_distance_limit = 18.0 if entry_type.strip().lower() == 'دخول اختراق' else 12.0
        entry_distance_ok = bool(np.isfinite(entry_distance_pct) and entry_distance_pct <= entry_distance_limit)
        _pullback_quality = pd.to_numeric(pd.Series([row.get('_pullback_quality', row.get('Pullback Quality', np.nan))]), errors='coerce').iloc[0]
        _volume_ratio = pd.to_numeric(pd.Series([row.get('_volume_ratio', row.get('Volume Ratio', np.nan))]), errors='coerce').iloc[0]
        _support_bounce = _master_bool(row.get('تأكيد ارتداد الدعم', False))
        _breakout_state = str(row.get('حالة الاختراق', '') or '')
        _entry_type_ok, _entry_type_reason = _master_validate_entry_type(
            entry_type, entry_distance_ok, _pullback_quality, _support_bounce,
            _breakout_state, _volume_ratio, _master_bool(row.get('RSI Bearish Divergence', False)))
        close_above_stop = bool(np.isfinite(close_value) and np.isfinite(stop) and close_value > stop)
        radar_date_matches = bool(pd.notna(radar_date) and pd.notna(close_date)
                                  and radar_date.normalize() == close_date.normalize())
        price_levels_ok = bool(valid_levels and target2_order_ok and close_above_stop
                                and np.isfinite(close_value) and close_value > 0)
        risk_reward_ok = bool(np.isfinite(risk_reward) and risk_reward >= 1.0)
        data_quality_ok = bool(np.isfinite(data_quality) and data_quality >= 55)
        close_date_ok = bool(close_fresh and not close_date_future)
        price_data_ok = bool(price_levels_ok and data_quality_ok and risk_reward_ok
                             and close_date_ok and entry_distance_ok)
        gate_factor_stock=gate_factor
        # السهم ذو التدفق الإيجابي النسبي لا يعامل كالسهم الضعيف في سوق هابط.
        if gate_factor > 0.65 and np.isfinite(stock_acc) and stock_acc>=65 and np.isfinite(stock_dist) and stock_dist<45:
            gate_factor_stock=min(1.0, gate_factor_stock+0.12)
        adjusted=float(score)*gate_factor_stock + trend_bonus
        if not close_above_stop: conflicts.append('الإغلاق الحالي عند/تحت وقف الخسارة؛ ممنوع تنفيذ دخول جديد')
        if not radar_date_matches: conflicts.append('تاريخ الرادار غير متطابق مع تاريخ آخر إغلاق فني')
        if not price_data_ok: conflicts.append('بيانات السعر/تاريخ الإغلاق أو ترتيب الدخول والوقف والأهداف أو العائد للمخاطرة غير مستوفية')
        if not _entry_type_ok and _entry_type_reason: conflicts.append(_entry_type_reason)
        if not radar_valid: conflicts.append(age_reason)
        if warning_on: conflicts.append('إنذار السوق: '+str(sm.get('latest_warning_reasons','نشط'))[:150])
        # تصنيف المخاطر: التعارضات الحاسمة تمنع التنفيذ ولا تكتفي بخصم النقاط.
        bearish_div = _master_bool(row.get('RSI Bearish Divergence', False))
        radar_negative = bool(radar_valid and _master_bool(radar.get('تباعد سلبي', False)))
        _breakout_text = str(row.get('حالة الاختراق', '') or '')
        breakout_danger = ('خطر' in _breakout_text and not any(x in _breakout_text for x in ('لا يوجد خطر', 'بدون خطر', 'لا خطر'))) 
        severe_distribution = bool(np.isfinite(stock_dist) and stock_dist >= 75)
        high_distribution = bool(np.isfinite(stock_dist) and stock_dist >= 65)
        weak_liquidity = bool(np.isfinite(liquidity) and liquidity < 35)
        hard_block_reasons=[]; elevated_reasons=[]
        if severe_distribution: hard_block_reasons.append('تصريف حاد >=75/100')
        if breakout_danger and entry_type == 'دخول اختراق': hard_block_reasons.append('خطر اختراق كاذب مع نوع دخول اختراق')
        if high_distribution and (bearish_div or radar_negative): hard_block_reasons.append('تصريف مرتفع متزامن مع إشارة سلبية مستقلة')
        if bearish_div and radar_negative and weak_liquidity: hard_block_reasons.append('توافق دايفرجنس هابط وتباعد رادار وضعف سيولة')
        if high_distribution: elevated_reasons.append('تصريف مرتفع')
        if bearish_div: elevated_reasons.append('دايفرجنس سلبي')
        if breakout_danger: elevated_reasons.append('تحذير اختراق')
        if weak_liquidity: elevated_reasons.append('سيولة ضعيفة')
        # الإنذار العام عامل مخاطرة/تخفيض، وليس حظرًا شاملًا لكل الأسهم.
        # الاستثناء مشروط بقوة السهم الفردية؛ أما الإشارات السلبية الحاسمة فتظل حظرًا.
        market_warning_active = gate_state in {'إنذار سيولة مرتفع', 'سوق سلبي مع إنذار'}
        market_stock_quality = bool(
            np.isfinite(score) and score >= (75 if gate_state == 'سوق سلبي مع إنذار' else 70)
            and np.isfinite(liquidity) and liquidity >= (60 if gate_state == 'سوق سلبي مع إنذار' else 55)
            and (not np.isfinite(stock_dist) or stock_dist < (55 if gate_state == 'سوق سلبي مع إنذار' else 65))
            and not bearish_div and not radar_negative and not breakout_danger
            and not weak_liquidity
        )
        market_stock_block = bool(market_warning_active and not market_stock_quality)
        if market_warning_active:
            elevated_reasons.append('إنذار سوق عام: تخفيض حجم المخاطرة')
        if market_stock_block:
            elevated_reasons.append('قوة السهم الفردية غير كافية لمواجهة إنذار السوق')
        data_block_reasons=[]
        if not radar_valid: data_block_reasons.append('الرادار غير صالح أو غير متاح: ' + (age_reason or 'سبب غير محدد'))
        if not radar_date_matches: data_block_reasons.append('تاريخ الرادار لا يطابق تاريخ الإغلاق الفني')
        if not price_levels_ok:
            if not valid_levels: data_block_reasons.append('مستويات الصفقة غير صالحة: يلزم دخول > وقف، وهدف أول أعلى من الدخول')
            elif not target2_order_ok: data_block_reasons.append('ترتيب الهدف الثاني غير صحيح')
            elif not close_above_stop: data_block_reasons.append('السعر الحالي كسر/لامس وقف الخسارة')
            else: data_block_reasons.append('سعر الإغلاق الحالي غير متاح أو غير صالح')
        if not data_quality_ok: data_block_reasons.append('جودة بيانات السعر أقل من الحد الأدنى 55/100 أو غير متاحة')
        if not risk_reward_ok: data_block_reasons.append('العائد إلى المخاطرة أقل من 1.00 أو غير قابل للحساب')
        if not close_date_ok: data_block_reasons.append('تاريخ الإغلاق مفقود أو قديم أو مستقبلي')
        if not entry_distance_ok: data_block_reasons.append(f'مسافة الدخول {entry_distance_pct:.2f}% تتجاوز الحد {entry_distance_limit:.1f}%' if np.isfinite(entry_distance_pct) else 'مسافة الدخول غير قابلة للحساب')
        if not _entry_type_ok: data_block_reasons.append(_entry_type_reason or 'نوع الدخول غير مستوفٍ لشروط التنفيذ')
        hard_risk_block = bool(hard_block_reasons)
        hard_block = bool(hard_risk_block or data_block_reasons)
        # تجميع المخاطر المترابطة: لا نجمع إشارات التصريف والرادار والدايفرجنس كأنها مستقلة بالكامل.
        # نأخذ أعلى أثر داخل كل عائلة، ثم نضيف فقط العائلات المستقلة نسبيًا.
        flow_risk = max(35 if severe_distribution else (22 if high_distribution else 0), 20 if radar_negative else 0)
        momentum_risk = max(20 if bearish_div else 0, 18 if breakout_danger else 0)
        liquidity_risk = 15 if weak_liquidity else 0
        market_risk = 18 if gate_state == 'سوق سلبي مع إنذار' else (15 if gate_state == 'إنذار سيولة مرتفع' else (10 if gate_state == 'سوق سلبي' else 0))
        data_risk = 8 if (not radar_valid or not price_data_ok) else 0
        risk_score = int(min(100, flow_risk + momentum_risk + liquidity_risk + market_risk + data_risk))
        risk_level = 'حرج' if hard_risk_block else ('مرتفع' if risk_score >= 45 else ('متوسط' if risk_score >= 20 else ('غير مؤهل بياناتيًا' if data_block_reasons else 'منخفض')))
        # خفض الدرجة بالمخاطر الفردية فقط؛ أثر السوق محسوب بالفعل مرة واحدة
        # داخل gate_factor_stock، مع إبقاء market_risk ضمن درجة/مستوى المخاطر المعروضين.
        non_market_risk_score = int(min(100, flow_risk + momentum_risk + liquidity_risk + data_risk))
        adjusted = max(0.0, adjusted - min(22.0, non_market_risk_score * 0.18))
        execution_eligible = bool(price_data_ok and _entry_type_ok and radar_valid and radar_date_matches
                                  and gate_factor_stock > 0.65 and not hard_block and not market_stock_block)
        if hard_risk_block:
            decision = 'ممنوع التنفيذ — خطر فردي حاسم'
            primary_reason = 'خطر فردي حاسم'
        elif data_block_reasons:
            decision = 'تأجيل — بيانات/خطة تنفيذ غير مستوفاة'
            primary_reason = 'بيانات أو خطة تنفيذ'
        elif gate_factor_stock <= 0.65:
            decision = 'تأجيل — معامل بوابة السوق منخفض'
            primary_reason = 'تأثير السوق'
        elif market_stock_block:
            decision = 'تأجيل — قوة السهم غير كافية أمام إنذار السوق'
            primary_reason = 'قوة السهم أمام إنذار السوق'
        elif elevated_reasons:
            decision = 'قبول مشروط — حجم/تأكيد أقل'
            primary_reason = 'مخاطر تستلزم تأكيدًا'
        elif conflicts:
            decision = 'قبول مشروط'
            primary_reason = 'تعارضات غير حاسمة'
        else:
            decision = 'مقبول مبدئيًا'
            primary_reason = 'مستوفٍ مبدئيًا'
        row.update({
            'أفضلية Master /100': round(float(np.clip(adjusted,0,100)),2),
            'بوابة حالة السوق': gate_state,
            'قرار بوابة السوق': gate_action,
            'معامل تأثير السوق': round(gate_factor_stock,2),
            'تأكيد الاتجاه متعدد الفريمات': f'{trend_votes}/3',
            'مكافأة توافق الاتجاه': trend_bonus,
            'توافق المحركات': ' | '.join(supports) if supports else 'لا يوجد تأكيد سيولة مستقل كافٍ',
            'تعارضات ومخاطر': ' | '.join(conflicts) if conflicts else 'لا يوجد تعارض رئيسي مرصود',
            'درجة السيولة الموحدة /100': round(float(liquidity), 2) if np.isfinite(liquidity) else np.nan,
            'مصدر درجة السيولة': liquidity_source,
            'صلاحية شروط نوع الدخول': 'مستوفاة' if _entry_type_ok else 'غير مستوفاة',
            'سبب عدم استيفاء نوع الدخول': _entry_type_reason,
            'قوة التجميع — الرادار': stock_acc,
            'قوة التصريف — الرادار': stock_dist,
            'تغطية مؤشرات الرادار %': coverage,
            'صلاحية بيانات السعر': 'صالحة' if price_data_ok else 'غير صالحة',
            'صلاحية مستويات الصفقة': 'صالحة' if price_levels_ok else 'غير صالحة',
            'صلاحية جودة البيانات': 'صالحة' if data_quality_ok else 'غير صالحة',
            'صلاحية العائد للمخاطرة': 'صالحة' if risk_reward_ok else 'غير صالحة',
            'صلاحية تاريخ الإغلاق': 'صالحة' if close_date_ok else 'غير صالحة',
            'تطابق تاريخ الرادار': 'نعم' if radar_date_matches else 'لا',
            'صلاحية مسافة الدخول': 'صالحة' if entry_distance_ok else 'غير صالحة',
            'الترتيب التداولي المستخدم': round(float(score), 2) if np.isfinite(score) else np.nan,
            'صلاحية الرادار': 'صالحة' if radar_valid else 'غير متاحة / قديمة',
            'صلاحية بيانات التنفيذ': 'صالحة' if execution_eligible else 'غير صالحة للتنفيذ',
            'سبب التأجيل الرئيسي': primary_reason,
            'تشخيص فشل التنفيذ': ' | '.join(data_block_reasons) if data_block_reasons else (' | '.join(hard_block_reasons) if hard_block_reasons else (' | '.join(elevated_reasons) if elevated_reasons else 'لا يوجد')),
            'نسبة العائد إلى المخاطرة': round(float(risk_reward), 2) if np.isfinite(risk_reward) else np.nan,
            'تاريخ الإغلاق صالح': bool(close_fresh),
            'قرار Master': decision,
            'مستوى خطورة Master': risk_level,
            'درجة مخاطر Master /100': risk_score,
            'أهلية التنفيذ': 'مسموح' if execution_eligible else 'ممنوع',
            'سبب منع التنفيذ': ' | '.join(hard_block_reasons + data_block_reasons) if (hard_block_reasons or data_block_reasons) else ('مخاطر تستلزم التأكيد: ' + '، '.join(elevated_reasons) if elevated_reasons else ('تأثير بوابة السوق: ' + gate_action if market_stock_block or gate_factor_stock <= 0.65 else '')),
            'مسافة الدخول عن الإغلاق %': round(float(entry_distance_pct), 2) if np.isfinite(entry_distance_pct) else np.nan,
            '_master_entry_type': entry_type,
            '_master_trend_votes': trend_votes,
        })
        rows.append(row)
    out=pd.DataFrame(rows)
    if out.empty: return {'available':False,'message':'لا توجد صفوف صالحة.'}
    out=out.sort_values('أفضلية Master /100',ascending=False,na_position='last')
    # أنواع الفرص مستقلة؛ السهم قد يظهر في أكثر من قائمة فقط إذا انطبقت شروط النوعين فعلًا.
    execution_ok = out['صلاحية بيانات التنفيذ'].eq('صالحة') & out['أهلية التنفيذ'].eq('مسموح') & ~out['قرار Master'].astype(str).str.contains('ممنوع التنفيذ|تأجيل / مراقبة', regex=True, na=False)
    immediate=out[(out['_master_entry_type']=='دخول فوري') & execution_ok].copy()
    pullback=out[(out['_master_entry_type'].str.contains('Pullback|ارتداد دعم',case=False,na=False)) & execution_ok].copy()
    breakout=out[(out['_master_entry_type']=='دخول اختراق') & (out.get('حالة الاختراق', pd.Series('', index=out.index)).astype(str)=='اختراق مؤكد') & execution_ok].copy()
    accum=out[(pd.to_numeric(out['قوة التجميع — الرادار'],errors='coerce')>=55) & (pd.to_numeric(out['قوة التصريف — الرادار'],errors='coerce')<60) & execution_ok].copy()
    bearish = out['RSI Bearish Divergence'].map(_master_bool) if 'RSI Bearish Divergence' in out.columns else pd.Series(False, index=out.index)
    breakout_risk = out['حالة الاختراق'].astype(str).str.contains('خطر',na=False) if 'حالة الاختراق' in out.columns else pd.Series(False, index=out.index)
    danger=out[(pd.to_numeric(out['قوة التصريف — الرادار'],errors='coerce')>=50) | bearish | breakout_risk].copy()
    # قائمة منفصلة للفرص المؤجلة/المراقبة حتى لا تختفي الأسهم القوية ذات البيانات الناقصة.
    watchlist=out[~execution_ok].copy()
    cols=[c for c in ['السهم','أفضلية Master /100','قرار Master','مستوى خطورة Master','درجة مخاطر Master /100','أهلية التنفيذ','سبب منع التنفيذ','مسافة الدخول عن الإغلاق %','بوابة حالة السوق','قرار بوابة السوق','نوع الدخول','سبب الدخول','سعر الدخول','وقف الخسارة','الهدف الأول','الهدف الثاني','التقييم','الإشارة','قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100','قوة الاتجاه الشهري /100','جودة السيولة /100','درجة السيولة الموحدة /100','مصدر درجة السيولة','حالة السيولة','حالة الاختراق','RSI Divergence','قوة التجميع — الرادار','قوة التصريف — الرادار','تغطية مؤشرات الرادار %','تأكيد الاتجاه متعدد الفريمات','مكافأة توافق الاتجاه','توافق المحركات','تعارضات ومخاطر','صلاحية بيانات السعر','صلاحية مستويات الصفقة','صلاحية جودة البيانات','صلاحية العائد للمخاطرة','صلاحية تاريخ الإغلاق','تطابق تاريخ الرادار','صلاحية مسافة الدخول','الترتيب التداولي المستخدم','صلاحية الرادار','صلاحية بيانات التنفيذ','سبب التأجيل الرئيسي','تشخيص فشل التنفيذ','نسبة العائد إلى المخاطرة','تاريخ الإغلاق صالح'] if c in out.columns]
    return {'available':True,'all':out,'immediate':immediate,'pullback':pullback,'accumulation':accum,'breakout':breakout,'danger':danger,'watchlist':watchlist,'columns':cols,
            'market_gate':{'state':gate_state,'factor':gate_factor,'action':gate_action,'market_score':market_score,'warning_score':warning_score,'warning_level':warning_level,'execution_blocked':False,'market_warning_active':gate_state in {'إنذار سيولة مرتفع','سوق سلبي مع إنذار'},'execution_policy':'الإنذار العام يخفض الأفضلية والمخاطرة؛ الحظر يعتمد على جودة السهم ومخاطره الفردية'}}




def build_prelaunch_radar(technical_df, smart_money_intelligence, market_intelligence=None):
    """دمج خفيف لمخرجات جاهزة؛ لا يقرأ شموعًا ولا يعيد حساب مؤشرات."""
    if not isinstance(technical_df, pd.DataFrame) or technical_df.empty:
        return pd.DataFrame()
    sm = smart_money_intelligence if isinstance(smart_money_intelligence, dict) else {}
    stocks = sm.get('stocks') if sm.get('available') else None
    if not isinstance(stocks, pd.DataFrame) or stocks.empty or 'السهم' not in stocks.columns:
        return pd.DataFrame()
    tech = technical_df.copy()
    radar = stocks.copy()
    if 'السهم' not in tech.columns:
        return pd.DataFrame()
    tech['_symbol_key'] = tech['السهم'].astype(str).str.upper().str.replace('.CA', '', regex=False).str.strip()
    radar['_symbol_key'] = radar['السهم'].astype(str).str.upper().str.replace('.CA', '', regex=False).str.strip()
    keep_tech = [c for c in ['_symbol_key','السهم','التقييم','الإشارة','درجة القوة الفنية بدون السيولة /100',
                             'Relative Strength %','قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100',
                             'قوة الاتجاه الشهري /100','RSI Bearish Divergence','جودة السيولة /100'] if c in tech.columns]
    keep_radar = [c for c in ['_symbol_key','قوة التجميع المعدلة','قوة التجميع','قوة التصريف',
                              'تجميع هادئ قبل الاختراق','نسبة قيمة التداول','تباعد سلبي',
                              'صلاحية القراءة','جودة قراءة السهم %','حالة السيولة','عائد 5 جلسات %','MFI','CMF20'] if c in radar.columns]
    if len(keep_tech) < 3 or len(keep_radar) < 3:
        return pd.DataFrame()
    out = tech[keep_tech].merge(radar[keep_radar].drop_duplicates('_symbol_key', keep='last'), on='_symbol_key', how='inner')
    if out.empty:
        return out
    if 'صلاحية القراءة' in out.columns:
        out = out[out['صلاحية القراءة'].eq('صالحة')].copy()
    if out.empty:
        return out
    def _num(col):
        return pd.to_numeric(out[col], errors='coerce') if col in out.columns else pd.Series(np.nan, index=out.index)
    technical = _num('درجة القوة الفنية بدون السيولة /100').clip(0,100)
    accumulation = _num('قوة التجميع المعدلة').where(_num('قوة التجميع المعدلة').notna(), _num('قوة التجميع')).clip(0,100)
    relative = _num('Relative Strength %')
    relative_score = (50 + relative * 5).clip(0,100)
    turnover = _num('نسبة قيمة التداول').clip(0,2) * 50
    trend_cols = [c for c in ['قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100','قوة الاتجاه الشهري /100'] if c in out.columns]
    trend = out[trend_cols].apply(pd.to_numeric, errors='coerce').mean(axis=1) if trend_cols else pd.Series(np.nan, index=out.index)
    components = pd.DataFrame({'فني':technical,'تجميع':accumulation,'قوة نسبية':relative_score,'قيمة تداول':turnover,'توافق اتجاه':trend})
    weights = {'فني':0.35,'تجميع':0.30,'قوة نسبية':0.15,'قيمة تداول':0.10,'توافق اتجاه':0.10}
    weighted = sum(components[k].fillna(0)*w for k,w in weights.items())
    available_weight = sum(components[k].notna().astype(float)*w for k,w in weights.items())
    out['استعداد ما قبل الانطلاق /100'] = (weighted / available_weight.replace(0,np.nan)).round(1)
    out['تصنيف الرادار'] = np.select(
        [out.get('تجميع هادئ قبل الاختراق', pd.Series(False,index=out.index)).fillna(False).astype(bool) & (out['استعداد ما قبل الانطلاق /100'] >= 65),
         out['استعداد ما قبل الانطلاق /100'] >= 75, out['استعداد ما قبل الانطلاق /100'] >= 60],
        ['تجميع هادئ مرشح','جاهزية مرتفعة للمراقبة','تجميع / مراقبة مبكرة'], default='مراقبة')
    out['تحذير'] = np.select(
        [out.get('تباعد سلبي', pd.Series(False,index=out.index)).fillna(False).astype(bool),
         _num('قوة التصريف').fillna(0) >= 60,
         out.get('RSI Bearish Divergence', pd.Series(False,index=out.index)).fillna(False).astype(bool)],
        ['تباعد سلبي بالرادار','تصريف مرتفع','دايفرجنس RSI سلبي'], default='لا يوجد تحذير راداري واضح')
    mi = market_intelligence if isinstance(market_intelligence, dict) else {}
    if mi.get('available'):
        out['حالة السوق العامة'] = str(mi.get('label','غير متاحة'))
    sort_cols = ['استعداد ما قبل الانطلاق /100']
    out = out.sort_values(sort_cols, ascending=False, na_position='last')
    display_cols = ['السهم','استعداد ما قبل الانطلاق /100','تصنيف الرادار','تحذير','درجة القوة الفنية بدون السيولة /100',
                    'قوة التجميع المعدلة','تجميع هادئ قبل الاختراق','نسبة قيمة التداول','Relative Strength %',
                    'قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100','قوة الاتجاه الشهري /100','حالة السيولة','عائد 5 جلسات %']
    return out[[c for c in display_cols if c in out.columns]].reset_index(drop=True)


def _attach_prelaunch_to_accumulation(smart_money, technical_df, market_intelligence=None):
    """Rank the full eligible radar universe by prelaunch readiness before taking the top 30."""
    if not isinstance(smart_money, dict) or not smart_money.get('available'):
        return smart_money

    prelaunch = build_prelaunch_radar(technical_df, smart_money, market_intelligence)
    if not isinstance(prelaunch, pd.DataFrame) or prelaunch.empty or 'السهم' not in prelaunch.columns:
        return smart_money

    # Start from every valid radar stock, not the already-truncated accumulation top 30.
    all_stocks = smart_money.get('stocks')
    if not isinstance(all_stocks, pd.DataFrame) or all_stocks.empty or 'السهم' not in all_stocks.columns:
        all_stocks = smart_money.get('accumulation')
    if not isinstance(all_stocks, pd.DataFrame) or all_stocks.empty or 'السهم' not in all_stocks.columns:
        return smart_money

    base = all_stocks.copy()
    base['_symbol_key'] = base['السهم'].astype(str).str.upper().str.replace('.CA', '', regex=False).str.strip()
    extra = prelaunch.copy()
    extra['_symbol_key'] = extra['السهم'].astype(str).str.upper().str.replace('.CA', '', regex=False).str.strip()
    extra_cols = [c for c in ['_symbol_key', 'استعداد ما قبل الانطلاق /100', 'تصنيف الرادار', 'تحذير'] if c in extra.columns]
    if len(extra_cols) < 2:
        return smart_money
    extra = extra[extra_cols].drop_duplicates('_symbol_key', keep='last')
    base = base.drop(columns=[c for c in ['استعداد ما قبل الانطلاق /100', 'تصنيف الرادار', 'تحذير الرادار', 'أولوية العرض /100'] if c in base.columns], errors='ignore')
    ranked = base.merge(extra, on='_symbol_key', how='inner', sort=False).drop(columns=['_symbol_key'])
    if ranked.empty:
        return smart_money
    ranked = ranked.rename(columns={'تحذير': 'تحذير الرادار'})

    # Keep readiness transparent; apply warning/distribution penalties only to display priority.
    readiness = pd.to_numeric(ranked.get('استعداد ما قبل الانطلاق /100'), errors='coerce').fillna(0)
    distribution = pd.to_numeric(ranked['قوة التصريف'], errors='coerce').fillna(0) if 'قوة التصريف' in ranked.columns else pd.Series(0.0, index=ranked.index)
    warning = pd.to_numeric(ranked['درجة التحذير المبكر'], errors='coerce').fillna(0) if 'درجة التحذير المبكر' in ranked.columns else pd.Series(0.0, index=ranked.index)
    negative_div = ranked.get('تباعد سلبي', pd.Series(False, index=ranked.index)).fillna(False).astype(bool)
    penalty = np.select([warning >= 60, warning >= 40], [18.0, 9.0], default=0.0)
    penalty = penalty + np.where(distribution >= 60, 12.0, 0.0) + np.where(negative_div, 8.0, 0.0)
    ranked['أولوية العرض /100'] = (readiness - penalty).clip(0, 100).round(1)

    # Deterministic tie-breakers; no changes to the underlying radar calculations.
    sort_cols = ['أولوية العرض /100', 'استعداد ما قبل الانطلاق /100']
    ascending = [False, False]
    for col in ['قوة التجميع المعدلة', 'نسبة قيمة التداول']:
        if col in ranked.columns:
            sort_cols.append(col)
            ascending.append(False)
    ranked = ranked.sort_values(sort_cols, ascending=ascending, na_position='last').head(30).reset_index(drop=True)

    updated = dict(smart_money)
    updated['accumulation'] = ranked
    return updated


@st.fragment
def _render_market_engines_fragment():
    st.header('🧠 ذكاء حالة السوق والتوقعات')
    daily = st.session_state.get('egx_daily_data')
    context = st.session_state.get('egx_market_session_context', {})
    mi = st.session_state.get('egx_market_intelligence', {'available':False})
    sm = st.session_state.get('egx_smart_money_intelligence', {'available':False})
    technical_df = st.session_state.get('egx_df_ok', pd.DataFrame())
    if not isinstance(daily, pd.DataFrame) or daily.empty:
        st.info('ابدأ فحص الأسهم من تبويب المحرك الفني أولًا؛ بعده تقدر تشغل كل محرك بشكل مستقل.')
        return
    asof = str(pd.to_datetime(daily.index).max().date()) if len(daily.index) else 'غير معروف'
    st.caption(f'مصدر الشموع: نفس بيانات المحرك الفني | آخر تاريخ محمّل: {asof} | المحركات لا تعيد تحميل البيانات.')
    c1,c2 = st.columns(2)
    with c1:
        if st.button('🧠 تشغيل / تحديث ذكاء حالة السوق', key='run_market_intelligence_button', use_container_width=True):
            with st.spinner('جاري حساب اتساع السوق وحالة الاتجاه من الشموع المحفوظة...'):
                try:
                    mi = build_market_intelligence(daily, EGX100, common_session=context.get('date') if context.get('available') else None)
                except Exception as exc:
                    mi = {'available':False,'message':f'تعذر حساب ذكاء السوق: {str(exc)[:160]}'}
                st.session_state['egx_market_intelligence'] = mi
    with c2:
        if st.button('💧 تشغيل / تحديث رادار السيولة', key='run_smart_money_button', use_container_width=True):
            with st.spinner('جاري حساب تدفق السيولة والتجميع والتصريف من الشموع المحفوظة...'):
                try:
                    sm = build_smart_money_radar(daily, EGX100, common_session=context.get('date') if context.get('available') else None)
                except Exception as exc:
                    sm = {'available':False,'message':f'تعذر حساب رادار السيولة: {str(exc)[:160]}'}
                st.session_state['egx_smart_money_intelligence'] = sm
                st.session_state.pop('egx_prelaunch_radar', None)
    mi = st.session_state.get('egx_market_intelligence', {'available':False})
    sm = st.session_state.get('egx_smart_money_intelligence', {'available':False})
    sm = _attach_prelaunch_to_accumulation(sm, technical_df, mi)
    if sm.get('available'):
        st.session_state['egx_smart_money_intelligence'] = sm
    if mi.get('available'):
        render_market_intelligence(mi, sm)
    else:
        st.warning(mi.get('message','ذكاء حالة السوق لم يتم تشغيله بعد.'))
        if sm.get('available'):
            st.subheader('💧 رادار السيولة الذكية')
            render_smart_money_radar(sm)
            with st.expander('🧪 اختبار الإنذارات التاريخي', expanded=False):
                render_smart_money_backtest(sm)
        else:
            st.info(sm.get('message','شغّل رادار السيولة من الزر أعلاه عند الحاجة.'))
    if sm.get('available') and isinstance(technical_df, pd.DataFrame) and not technical_df.empty:
        st.caption('تم دمج درجة استعداد ما قبل الانطلاق وتصنيفها داخل جدول التجميع أعلاه لتجنب تكرار نفس الأسهم والبيانات في جدول مستقل.')


# =========================================================
# 🧩 MASTER UI — isolated Streamlit fragment
# Streamlit reruns only this fragment when the Master button is pressed.
# Existing technical-analysis widgets remain mounted and their results are retained.
# =========================================================
@st.fragment
def _render_master_opportunity_fragment(technical_df, market_intelligence, smart_money_intelligence):
    st.markdown("---")
    st.subheader("🧠 MASTER OPPORTUNITY ENGINE V1.4 — CONFLICT & EXECUTION GUARD")
    st.caption("يجمع مخرجات المحرك الفني وحالة السوق ورادار السيولة بعد اكتمال الفحص؛ لا يعيد تحميل الشموع ولا يغيّر إشارات المحركات الأصلية.")
    # Read live session values on every fragment interaction; the market fragment
    # can update these without forcing a full-app rerun.
    market_intelligence = st.session_state.get('egx_market_intelligence', market_intelligence)
    smart_money_intelligence = st.session_state.get('egx_smart_money_intelligence', smart_money_intelligence)
    def _master_payload_signature(payload):
        """بصمة سريعة وقوية نسبيًا: hash لقيم الأعمدة المؤثرة بدل تحويل الجداول لنصوص."""
        if not isinstance(payload, dict):
            return ()
        frame_summaries = []
        signature_columns = {
            'stocks': ['السهم','قوة التجميع المعدلة','قوة التجميع','قوة التصريف','درجة التحذير المبكر','تباعد سلبي','صلاحية القراءة','جودة قراءة السهم %','نسبة قيمة التداول'],
            'accumulation': ['السهم','قوة التجميع المعدلة','درجة التحذير المبكر','استعداد ما قبل الانطلاق /100'],
            'distribution': ['السهم','قوة التصريف','درجة التحذير المبكر','تباعد سلبي'],
            'sector_map': ['القطاع','قيمة التداول التقديرية','قوة التجميع','قوة التصريف'],
            'market_history': ['التاريخ','درجة السوق','صافي الاتساع %','ضغط البيع','متوسط CMF']
        }
        for key, wanted in signature_columns.items():
            value = payload.get(key)
            if isinstance(value, pd.DataFrame):
                cols = [c for c in wanted if c in value.columns]
                sample = value[cols] if cols else value.iloc[:, :min(3, len(value.columns))]
                try:
                    
                    if len(sample):
                        _hashes = pd.util.hash_pandas_object(sample, index=True).to_numpy(dtype='uint64')
                        digest = (int(_hashes.sum(dtype='uint64')), int(np.bitwise_xor.reduce(_hashes)))
                    else:
                        digest = (0, 0)
                except Exception:
                    digest = (len(sample), tuple(map(str, sample.columns)))
                last_index = str(value.index[-1]) if len(value.index) else ''
                frame_summaries.append((key, len(value), len(value.columns), last_index, digest))
        scalar_keys = ('available','as_of','session_date','coverage','score','label','market_state',
                       'latest_warning_score','latest_warning_confidence','latest_warning_evidence_groups','latest_warning_level','latest_warning','latest_market_coverage','latest_cmf_coverage','latest_ema20_coverage','latest_close_location_coverage')
        scalars = tuple((key, str(payload.get(key, ''))) for key in scalar_keys if key in payload)
        return (tuple(frame_summaries), scalars)
    _master_inputs_ready = bool(
        isinstance(market_intelligence, dict) and market_intelligence.get('available') and
        isinstance(smart_money_intelligence, dict) and smart_money_intelligence.get('available')
    )
    if not _master_inputs_ready:
        st.info("لتطبيق بوابة حالة السوق وإنذار السيولة على قرارات الأفضلية، شغّل ذكاء حالة السوق ورادار السيولة أولًا من تبويب ذكاء السوق.")
    if st.button("🚀 تشغيل محرك الأفضلية وتحليل كل الفرص", key="run_master_opportunity_engine", use_container_width=True):
        if not _master_inputs_ready:
            st.warning("شغّل ذكاء حالة السوق ورادار السيولة أولًا حتى تدخل قراءة السوق والإنذار المبكر في قرار الأفضلية.")
        else:
            with st.spinner("🧠 جاري دمج نتائج المحركات وتطبيق بوابة السوق والإنذار المبكر..."):
                master_result = build_master_opportunity_engine(technical_df, market_intelligence, smart_money_intelligence)
                st.session_state['egx_master_result'] = master_result
                _symbols = sorted(technical_df.get('السهم', pd.Series(dtype=str)).astype(str).str.upper().tolist()) if isinstance(technical_df, pd.DataFrame) else []
                _market_sig = _master_payload_signature(market_intelligence)
                _smart_sig = _master_payload_signature(smart_money_intelligence)
                _date_cols = [c for c in ['تاريخ آخر شمعة Close','تاريخ البيانات'] if c in technical_df.columns]
                _date_sig = tuple((c, str(technical_df[c].max())) for c in _date_cols)
                _tech_cols = [c for c in ['السهم','الإشارة','نوع الدخول','سعر الدخول','الإغلاق','Close','درجة القوة الفنية بدون السيولة /100','قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100','قوة الاتجاه الشهري /100','_volume_ratio'] if c in technical_df.columns]
                _tech_digest = int(pd.util.hash_pandas_object(technical_df[_tech_cols], index=True).sum()) if _tech_cols else 0
                st.session_state['egx_master_source_signature'] = (len(technical_df), tuple(_symbols), _date_sig, _tech_digest, _market_sig, _smart_sig)
    master_result = st.session_state.get('egx_master_result')
    _current_symbols = sorted(technical_df.get('السهم', pd.Series(dtype=str)).astype(str).str.upper().tolist()) if isinstance(technical_df, pd.DataFrame) else []
    _current_market_sig = _master_payload_signature(market_intelligence)
    _current_smart_sig = _master_payload_signature(smart_money_intelligence)
    _current_date_cols = [c for c in ['تاريخ آخر شمعة Close','تاريخ البيانات'] if isinstance(technical_df, pd.DataFrame) and c in technical_df.columns]
    _current_date_sig = tuple((c, str(technical_df[c].max())) for c in _current_date_cols) if isinstance(technical_df, pd.DataFrame) else ()
    _current_tech_cols = [c for c in ['السهم','الإشارة','نوع الدخول','سعر الدخول','الإغلاق','Close','درجة القوة الفنية بدون السيولة /100','قوة الاتجاه اليومي /100','قوة الاتجاه الأسبوعي /100','قوة الاتجاه الشهري /100','_volume_ratio'] if isinstance(technical_df, pd.DataFrame) and c in technical_df.columns]
    _current_tech_digest = int(pd.util.hash_pandas_object(technical_df[_current_tech_cols], index=True).sum()) if _current_tech_cols else 0
    _current_signature = (len(technical_df) if isinstance(technical_df, pd.DataFrame) else 0, tuple(_current_symbols), _current_date_sig, _current_tech_digest, _current_market_sig, _current_smart_sig)
    _stored_signature = st.session_state.get('egx_master_source_signature')
    if master_result is not None and _stored_signature is not None and _stored_signature != _current_signature:
        st.warning('مصادر المحركات تغيرت بعد آخر تشغيل لـ Master. النتائج المعروضة قديمة؛ أعد تشغيل المحرك لتحديثها.')
    if master_result is None:
        st.info("اضغط تشغيل محرك الأفضلية بعد اكتمال فحص الأسهم.")
    elif not master_result.get('available'):
        st.warning(master_result.get('message', 'تعذر بناء قوائم الفرص.'))
    else:
            gate = master_result['market_gate']
            g1,g2,g3,g4=st.columns(4)
            g1.metric("حالة السوق", str(gate['state']))
            g2.metric("تأثير بوابة السوق", f"{gate['factor']:.2f}x")
            g3.metric("درجة الإنذار", f"{gate['warning_score']:.1f}" if pd.notna(gate['warning_score']) else "غير متاح")
            g4.metric("مستوى الإنذار", str(gate['warning_level']))
            st.info("قرار البوابة: "+str(gate['action'])+". يتم تخفيض الأفضلية أو تأجيل الدخول حسب الخطر، مع السماح للسهم القوي نسبيًا بسيولة إيجابية بالاحتفاظ بأفضلية أعلى.")
            master_tabs=st.tabs(["🟢 دخول فوري","🟣 تصحيح وارتداد","🟡 تجميع ذكي","🔵 اختراق مؤكد","🔴 تصريف وخطر","🟠 مراقبة / مؤجل","📋 كل الأسهم"])
            groups=[('immediate','BEST IMMEDIATE ENTRY'),('pullback','BEST PULLBACK & BOUNCE'),('accumulation','SMART ACCUMULATION'),('breakout','CONFIRMED BREAKOUT'),('danger','DISTRIBUTION & DANGER RADAR')]
            for tab,(key,label) in zip(master_tabs[:5],groups):
                with tab:
                    part=master_result[key]
                    st.caption(f"{label} — عدد الأسهم: {len(part)}")
                    if part.empty:
                        st.info("لا توجد أسهم مستوفية لشروط هذه القائمة حاليًا.")
                    else:
                        show=part[master_result['columns']].copy()
                        st.dataframe(show,use_container_width=True,hide_index=True)
                        st.download_button("⬇️ تحميل القائمة CSV",part[master_result['columns']].to_csv(index=False).encode('utf-8-sig'),f"EGX_MASTER_{key}.csv","text/csv",key=f"master_csv_{key}")
            with master_tabs[5]:
                watch_df=master_result.get('watchlist', pd.DataFrame())
                st.caption(f"فرص تحتاج تأكيدًا أو تحديث بيانات قبل التنفيذ: {len(watch_df)}")
                if watch_df.empty:
                    st.success("لا توجد فرص مؤجلة حاليًا.")
                else:
                    st.dataframe(watch_df[master_result['columns']],use_container_width=True,hide_index=True)
                    st.download_button("⬇️ تحميل قائمة المراقبة CSV",watch_df[master_result['columns']].to_csv(index=False).encode('utf-8-sig'),"EGX_MASTER_watchlist.csv","text/csv",key="master_csv_watchlist")
            with master_tabs[6]:
                all_df=master_result['all']
                st.caption(f"كل الأسهم الناجحة التي دخلت الدمج: {len(all_df)} — ترتيب من الأعلى للأقل")
                st.dataframe(all_df[master_result['columns']],use_container_width=True,hide_index=True)
                st.download_button("⬇️ تحميل كل نتائج Master CSV",all_df[master_result['columns']].to_csv(index=False).encode('utf-8-sig'),"EGX_MASTER_ALL_OPPORTUNITIES.csv","text/csv",key="master_csv_all")


# =========================================================
# 💼 إدارة المحفظة: تداول + استثمار (Excel/CSV)
# =========================================================

PORTFOLIO_TX_COLUMNS = ["التاريخ", "نوع العملية", "السهم", "الكمية", "السعر", "العمولة", "ملاحظات"]
PORTFOLIO_PRICE_COLUMNS = ["السهم", "السعر الحالي", "ملاحظات"]
PORTFOLIO_ACTIONS = ["شراء تداول", "بيع تداول", "شراء استثمار", "بيع استثمار", "توزيع نقدي", "إيداع نقدي", "سحب نقدي", "منحة أسهم"]


def _portfolio_empty_transactions():
    return pd.DataFrame(columns=PORTFOLIO_TX_COLUMNS)


def _portfolio_empty_prices():
    return pd.DataFrame(columns=PORTFOLIO_PRICE_COLUMNS)


def _portfolio_clean_transactions(frame):
    frame = frame.copy()
    for col in PORTFOLIO_TX_COLUMNS:
        if col not in frame.columns:
            frame[col] = "" if col in ["التاريخ", "نوع العملية", "السهم", "ملاحظات"] else 0.0
    frame = frame[PORTFOLIO_TX_COLUMNS]
    frame["التاريخ"] = pd.to_datetime(frame["التاريخ"], errors="coerce", dayfirst=True).dt.strftime("%Y-%m-%d")
    frame["نوع العملية"] = frame["نوع العملية"].fillna("").astype(str).str.strip()
    frame["السهم"] = frame["السهم"].fillna("").astype(str).str.upper().str.strip()
    for col in ["الكمية", "السعر", "العمولة"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce").fillna(0.0)
    frame["ملاحظات"] = frame["ملاحظات"].fillna("").astype(str)
    return frame


def _portfolio_clean_prices(frame):
    frame = frame.copy()
    for col in PORTFOLIO_PRICE_COLUMNS:
        if col not in frame.columns:
            frame[col] = "" if col != "السعر الحالي" else 0.0
    frame = frame[PORTFOLIO_PRICE_COLUMNS]
    frame["السهم"] = frame["السهم"].fillna("").astype(str).str.upper().str.strip()
    frame["السعر الحالي"] = pd.to_numeric(frame["السعر الحالي"], errors="coerce")
    frame["ملاحظات"] = frame["ملاحظات"].fillna("").astype(str)
    return frame


def _portfolio_latest_daily_close(market_data, symbol):
    """Return the last valid daily Close from the exact frame used by the technical engine."""
    try:
        if not isinstance(market_data, pd.DataFrame) or market_data.empty:
            return np.nan, ""
        target = str(symbol).upper().strip()
        candidates = [target]
        if target.endswith(".CA"):
            candidates.append(target[:-3])
        else:
            candidates.append(target + ".CA")
        part = pd.DataFrame()
        for candidate in candidates:
            part = extract_symbol_data(market_data, candidate)
            if isinstance(part, pd.DataFrame) and not part.empty and "Close" in part.columns:
                break
        if not isinstance(part, pd.DataFrame) or part.empty or "Close" not in part.columns:
            return np.nan, ""
        close = pd.to_numeric(part["Close"], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
        if close.empty:
            return np.nan, ""
        value = float(close.iloc[-1])
        stamp = pd.Timestamp(close.index[-1]).strftime("%Y-%m-%d")
        return (value, stamp) if np.isfinite(value) and value > 0 else (np.nan, "")
    except Exception:
        return np.nan, ""


def _portfolio_calculate(transactions, prices, market_data=None):
    tx = _portfolio_clean_transactions(transactions)
    tx = tx[tx["نوع العملية"].isin(PORTFOLIO_ACTIONS)].copy()
    tx = tx.sort_values(["التاريخ"], na_position="last", kind="stable")
    positions = {}
    cash_flow = 0.0
    realized = 0.0
    realized_trade = 0.0
    realized_invest = 0.0
    dividends = 0.0
    deposits = 0.0
    withdrawals = 0.0
    invalid = 0
    for _, row in tx.iterrows():
        action, sym = row["نوع العملية"], row["السهم"]
        qty, price, fee = float(row["الكمية"]), float(row["السعر"]), float(row["العمولة"])
        if action in ["إيداع نقدي", "سحب نقدي"]:
            amount = qty if qty > 0 else price
            if action == "إيداع نقدي": deposits += amount; cash_flow += amount
            else: withdrawals += amount; cash_flow -= amount
            continue
        if action == "توزيع نقدي":
            amount = qty * price if qty > 0 and price > 0 else price
            dividends += amount
            cash_flow += amount - fee
            continue
        if action == "منحة أسهم":
            if not sym or qty <= 0: invalid += 1; continue
            bucket = "استثمار"
            pos = positions.setdefault((sym, bucket), {"qty": 0.0, "cost": 0.0, "realized": 0.0})
            pos["qty"] += qty
            continue
        if not sym or qty <= 0 or price < 0:
            invalid += 1; continue
        bucket = "تداول" if action in ["شراء تداول", "بيع تداول"] else "استثمار"
        pos = positions.setdefault((sym, bucket), {"qty": 0.0, "cost": 0.0, "realized": 0.0})
        gross = qty * price
        if action in ["شراء تداول", "شراء استثمار"]:
            pos["qty"] += qty
            pos["cost"] += gross + fee
            cash_flow -= gross + fee
        elif action in ["بيع تداول", "بيع استثمار"]:
            if qty > pos["qty"] + 1e-8:
                invalid += 1
                continue
            avg_cost = pos["cost"] / pos["qty"] if pos["qty"] > 0 else 0.0
            pnl = gross - fee - avg_cost * qty
            pos["qty"] -= qty
            pos["cost"] -= avg_cost * qty
            pos["realized"] += pnl
            realized += pnl
            if bucket == "تداول": realized_trade += pnl
            else: realized_invest += pnl
            cash_flow += gross - fee
    price_map = {}
    px = _portfolio_clean_prices(prices)
    if not px.empty:
        px = px.dropna(subset=["السعر الحالي"]).drop_duplicates("السهم", keep="last")
        price_map = dict(zip(px["السهم"], px["السعر الحالي"]))
    holdings = []
    market_value_total = 0.0
    cost_total = 0.0
    unrealized_total = 0.0
    for (sym, bucket), pos in positions.items():
        qty = max(0.0, pos["qty"])
        if qty <= 1e-8: continue
        cost = max(0.0, pos["cost"])
        avg = cost / qty if qty else 0.0
        current = price_map.get(sym, np.nan)
        price_date = "يدوي" if pd.notna(current) else ""
        price_source = "السعر اليدوي" if pd.notna(current) else "غير متاح"
        # Auto price takes priority: same Daily Close frame used by technical scan.
        auto_price, auto_date = _portfolio_latest_daily_close(market_data, sym)
        if np.isfinite(auto_price) and auto_price > 0:
            current, price_date = auto_price, auto_date
            price_source = "آخر إغلاق من بيانات المحرك الفني"
        market_value = qty * current if pd.notna(current) else np.nan
        unrealized = market_value - cost if pd.notna(market_value) else np.nan
        if pd.notna(market_value): market_value_total += market_value
        cost_total += cost
        if pd.notna(unrealized): unrealized_total += unrealized
        holdings.append({"التصنيف": bucket, "السهم": sym, "الكمية الحالية": qty, "متوسط التكلفة": avg, "إجمالي التكلفة": cost,
                         "السعر الحالي": current, "تاريخ السعر": price_date, "مصدر السعر": price_source,
                         "القيمة السوقية": market_value,
                         "ربح/خسارة غير محققة": unrealized, "ربح/خسارة محققة": pos["realized"]})
    hdf = pd.DataFrame(holdings)
    if not hdf.empty: hdf = hdf.sort_values("القيمة السوقية", ascending=False, na_position="last")
    return {"holdings": hdf, "cash": cash_flow, "realized": realized, "realized_trade": realized_trade,
            "realized_invest": realized_invest, "dividends": dividends, "deposits": deposits,
            "withdrawals": withdrawals, "market_value": market_value_total,
            "cost": cost_total, "unrealized": unrealized_total, "invalid": invalid}


if "portfolio_transactions" not in st.session_state:
    st.session_state.portfolio_transactions = _portfolio_empty_transactions()
if "portfolio_prices" not in st.session_state:
    st.session_state.portfolio_prices = _portfolio_empty_prices()

with portfolio_tab:
    st.markdown("---")
    st.header("💼 إدارة المحفظة الاستثمارية والتداول")
    st.caption("سجل موحد للعمليات مع فصل نتائج التداول عن الاستثمار. سعر التقييم يُسحب تلقائيًا من آخر Close يومي محفوظ من المحرك الفني، والسعر اليدوي بديل عند عدم توافر بيانات السهم.")

    with st.expander("📥 استيراد محفظة أو استعادة نسخة احتياطية", expanded=False):
        uploaded_portfolio = st.file_uploader("ارفع نسخة Excel كاملة أو أحد ملفات CSV الاحتياطية", type=["csv", "xlsx"], key="portfolio_upload")
        if uploaded_portfolio is not None:
            upload_token = f"{uploaded_portfolio.name}:{uploaded_portfolio.size}"
            if st.session_state.get("portfolio_last_import_token") != upload_token:
                try:
                    if uploaded_portfolio.name.lower().endswith(".csv"):
                        imported_csv = pd.read_csv(uploaded_portfolio)
                        if "السعر الحالي" in imported_csv.columns:
                            st.session_state.portfolio_prices = _portfolio_clean_prices(imported_csv)
                        else:
                            st.session_state.portfolio_transactions = _portfolio_clean_transactions(imported_csv)
                    else:
                        from io import BytesIO
                        portfolio_xls = pd.ExcelFile(BytesIO(uploaded_portfolio.getvalue()), engine="openpyxl")
                        imported_tx = pd.read_excel(portfolio_xls, sheet_name="العمليات")
                        try: imported_prices = pd.read_excel(portfolio_xls, sheet_name="الأسعار الحالية")
                        except Exception: imported_prices = _portfolio_empty_prices()
                        st.session_state.portfolio_transactions = _portfolio_clean_transactions(imported_tx)
                        st.session_state.portfolio_prices = _portfolio_clean_prices(imported_prices)
                    st.session_state.pop("portfolio_tx_editor", None)
                    st.session_state.pop("portfolio_price_editor", None)
                    st.session_state.portfolio_last_import_token = upload_token
                    st.success("تم استيراد البيانات. راجع الجداول ثم نزّل نسخة احتياطية جديدة.")
                except Exception as exc:
                    st.error(f"تعذر قراءة الملف: {str(exc)[:180]}")

    left, right = st.columns([1.15, 1])
    with left:
        st.subheader("🧾 سجل العمليات")
        st.caption("كل صف يمثل عملية واحدة. الشراء والبيع يُسجلان بالكمية والسعر والعمولة. للتوزيع النقدي: اكتب قيمة التوزيع في خانة السعر والكمية = 1.")
        edited_tx = st.data_editor(
            _portfolio_clean_transactions(st.session_state.portfolio_transactions),
            num_rows="dynamic", use_container_width=True, hide_index=True,
            column_config={
                "التاريخ": st.column_config.TextColumn("التاريخ", help="YYYY-MM-DD"),
                "نوع العملية": st.column_config.SelectboxColumn("نوع العملية", options=PORTFOLIO_ACTIONS, required=True),
                "السهم": st.column_config.TextColumn("السهم (.CA)", help="مثال: COMI.CA"),
                "الكمية": st.column_config.NumberColumn("الكمية / مبلغ الإيداع", min_value=0.0, step=1.0),
                "السعر": st.column_config.NumberColumn("السعر / مبلغ التوزيع", min_value=0.0, step=0.01),
                "العمولة": st.column_config.NumberColumn("العمولة", min_value=0.0, step=0.01),
            }, key="portfolio_tx_editor"
        )
        st.session_state.portfolio_transactions = _portfolio_clean_transactions(edited_tx)
    with right:
        st.subheader("💹 أسعار التقييم الحالية")
        st.caption("الأسعار هنا إدخال يدوي احتياطي فقط؛ السعر التلقائي من آخر Close للمحرك الفني له الأولوية ولا يغيّر تكلفة الشراء.")
        edited_prices = st.data_editor(
            _portfolio_clean_prices(st.session_state.portfolio_prices),
            num_rows="dynamic", use_container_width=True, hide_index=True,
            column_config={
                "السهم": st.column_config.TextColumn("السهم (.CA)"),
                "السعر الحالي": st.column_config.NumberColumn("آخر سعر إغلاق", min_value=0.0, step=0.01),
                "ملاحظات": st.column_config.TextColumn("مصدر / تاريخ السعر"),
            }, key="portfolio_price_editor"
        )
        st.session_state.portfolio_prices = _portfolio_clean_prices(edited_prices)

    # مدير المحفظة لا يحمّل أسعارًا بنفسه؛ يقرأ فقط آخر إطار Daily أنتجه محرك التحليل الفني.
    # لا يتم إنشاء مصدر أسعار موازٍ ولا استدعاء load_data من مدير المحفظة.
    technical_daily_frame = st.session_state.get("technical_daily_frame", pd.DataFrame())
    portfolio_result = _portfolio_calculate(
        st.session_state.portfolio_transactions,
        st.session_state.portfolio_prices,
        technical_daily_frame
    )
    p1, p2, p3, p4, p5 = st.columns(5)
    p1.metric("قيمة الأسهم المسعّرة", f"{portfolio_result['market_value']:,.2f} ج")
    p2.metric("النقدية المحسوبة", f"{portfolio_result['cash']:,.2f} ج")
    p3.metric("ربح/خسارة غير محققة", f"{portfolio_result['unrealized']:,.2f} ج")
    p4.metric("ربح/خسارة محققة", f"{portfolio_result['realized']:,.2f} ج")
    p5.metric("التوزيعات النقدية", f"{portfolio_result['dividends']:,.2f} ج")

    if portfolio_result["invalid"]:
        st.warning(f"يوجد {portfolio_result['invalid']} عملية غير صالحة أو بيع أكبر من الكمية المتاحة؛ راجع سجل العمليات.")
    if not portfolio_result["holdings"].empty:
        unpriced_count = int(portfolio_result["holdings"]["السعر الحالي"].isna().sum())
        if unpriced_count:
            st.warning(f"هناك {unpriced_count} مركز بدون سعر حالي؛ قيمة الأسهم المعروضة جزئية وليست إجمالي قيمة المحفظة.")
    if not portfolio_result["holdings"].empty:
        st.subheader("📊 المراكز الحالية")
        st.dataframe(portfolio_result["holdings"], use_container_width=True, hide_index=True)
    else:
        st.info("أضف عمليات شراء لعرض المراكز الحالية. ابدأ بتسجيل الإيداع النقدي ثم عمليات الشراء.")

    st.subheader("📈 فصل التداول عن الاستثمار")
    trade_actions = ["شراء تداول", "بيع تداول"]
    invest_actions = ["شراء استثمار", "بيع استثمار"]
    tx_valid = _portfolio_clean_transactions(st.session_state.portfolio_transactions)
    trade_rows = tx_valid[tx_valid["نوع العملية"].isin(trade_actions)]
    invest_rows = tx_valid[tx_valid["نوع العملية"].isin(invest_actions)]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**التداول**")
        st.metric("عدد عمليات التداول", len(trade_rows))
        st.metric("صافي الربح المحقق من التداول", f"{portfolio_result['realized_trade']:,.2f} ج")
        trade_unrealized = float(portfolio_result["holdings"].loc[portfolio_result["holdings"]["التصنيف"] == "تداول", "ربح/خسارة غير محققة"].fillna(0).sum()) if not portfolio_result["holdings"].empty else 0.0
        st.metric("ربح/خسارة غير محققة للتداول", f"{trade_unrealized:,.2f} ج")
    with c2:
        st.markdown("**الاستثمار طويل الأجل**")
        st.metric("عدد عمليات الاستثمار", len(invest_rows))
        st.metric("صافي الربح المحقق من الاستثمار", f"{portfolio_result['realized_invest']:,.2f} ج")
        invest_unrealized = float(portfolio_result["holdings"].loc[portfolio_result["holdings"]["التصنيف"] == "استثمار", "ربح/خسارة غير محققة"].fillna(0).sum()) if not portfolio_result["holdings"].empty else 0.0
        st.metric("ربح/خسارة غير محققة للاستثمار", f"{invest_unrealized:,.2f} ج")

    # Export: a multi-sheet Excel backup plus separate CSV files
    try:
        from io import BytesIO
        excel_buffer = BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            _portfolio_clean_transactions(st.session_state.portfolio_transactions).to_excel(writer, sheet_name="العمليات", index=False)
            _portfolio_clean_prices(st.session_state.portfolio_prices).to_excel(writer, sheet_name="الأسعار الحالية", index=False)
            portfolio_result["holdings"].to_excel(writer, sheet_name="المراكز الحالية", index=False)
        excel_bytes = excel_buffer.getvalue()
        st.download_button("⬇️ تنزيل نسخة احتياطية كاملة Excel", excel_bytes, "EGX_Portfolio_Backup.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="portfolio_backup_xlsx")
    except Exception as exc:
        st.warning(f"تعذر تجهيز ملف Excel؛ استخدم ملفات CSV أدناه. التفاصيل: {str(exc)[:120]}")

    exp1, exp2 = st.columns(2)
    with exp1:
        tx_csv = _portfolio_clean_transactions(st.session_state.portfolio_transactions).to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ تصدير سجل العمليات CSV", tx_csv, "EGX_Portfolio_Transactions.csv", "text/csv", key="portfolio_export_tx")
    with exp2:
        px_csv = _portfolio_clean_prices(st.session_state.portfolio_prices).to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ تصدير الأسعار الحالية CSV", px_csv, "EGX_Portfolio_Prices.csv", "text/csv", key="portfolio_export_px")

    st.caption("ملاحظات محاسبية: حساب متوسط تكلفة مرجّح زمنيًا، مع احتساب عمولات الشراء والبيع. المنحة تزيد عدد الأسهم دون زيادة التكلفة. لا تُسجل كسور الأسهم أو الضرائب تلقائيًا إلا بإدخالها ضمن العمولة. احفظ نسخة Excel بعد كل تحديث؛ ملفات Streamlit Cloud المحلية وبيانات الجلسة ليست تخزينًا دائمًا.")


# =========================================================
# 🚀 تشغيل الفحص
# =========================================================

with technical_tab:
    if st.button(
        "🚀 بدء فحص الأسهم",
        use_container_width=True
    ):

        st.session_state['egx_master_result'] = None
        st.session_state['egx_df_ok'] = None
        st.session_state['egx_df_all'] = None
        st.session_state['egx_analysis_timestamp'] = None
        st.session_state['egx_market_intelligence'] = {'available': False, 'message': 'الفحص الجديد بدأ؛ شغّل ذكاء حالة السوق عند الحاجة.'}
        st.session_state['egx_smart_money_intelligence'] = {'available': False, 'message': 'الفحص الجديد بدأ؛ شغّل رادار السيولة عند الحاجة.'}
        st.session_state.pop('egx_prelaunch_radar', None)
        st.info(
            f"📡 جاري فحص {TOTAL_STOCKS} سهم..."
        )

        progress = st.progress(
            0
        )

        status_text = st.empty()

        # =====================================================
        # Daily
        # =====================================================

        with st.spinner(
            "📥 جاري تحميل البيانات اليومية..."
        ):

            daily = load_data(
                EGX100,
                period_daily,
                "1d"
            )
            # Overlay saved manual candles before any technical calculations; same merged frame
            # is then shared with market intelligence and the portfolio manager.
            try:
                manual_patch = _manual_load_candles()
                daily = merge_manual_candles_into_daily(daily, manual_patch)
            except Exception as patch_exc:
                st.warning(f"تعذر دمج الشموع اليدوية؛ سيستمر الفحص ببيانات المصدر الأصلية: {patch_exc}")
            # Publish the exact same Daily frame used by technical analysis for the portfolio manager.
            st.session_state["technical_daily_frame"] = daily
            st.session_state["portfolio_daily_cache"] = daily  # legacy compatibility; same object/source

        progress.progress(
            20
        )

        # =====================================================
        # Weekly
        # =====================================================

        status_text.info(
            "📥 جاري تحميل البيانات الأسبوعية..."
        )

        weekly = load_data(
            EGX100,
            period_weekly,
            "1wk"
        )

        progress.progress(
            40
        )

        # =====================================================
        # Monthly
        # =====================================================

        status_text.info(
            "📥 جاري تحميل البيانات الشهرية..."
        )

        monthly = load_data(
            EGX100,
            period_monthly,
            "1mo"
        )

        progress.progress(
            50
        )

        # =====================================================
        # Data Engine Stats
        # =====================================================

        status_text.info(
            "🔍 جاري فحص جودة البيانات والتغطية..."
        )

        data_engine_stats = []
        # Per-run extraction cache: quality checks and technical processing share
        # the same cleaned OHLCV frames instead of extracting them twice.
        prepared_symbol_data = {}

        for symbol in EGX100:

            df_d_check = extract_symbol_data(
                daily,
                symbol
            )

            df_w_check = extract_symbol_data(
                weekly,
                symbol
            )

            df_m_check = extract_symbol_data(
                monthly,
                symbol
            )

            weekly_source = "مصدر أسبوعي مباشر"
            monthly_source = "مصدر شهري مباشر"
            if len(df_w_check) < MIN_WEEKLY_ROWS or len(df_m_check) < MIN_MONTHLY_ROWS:
                derived_w, derived_m = derive_weekly_monthly_from_daily(df_d_check)
                if len(df_w_check) < MIN_WEEKLY_ROWS and not derived_w.empty:
                    df_w_check = derived_w
                    weekly_source = "مُجمّع من الشموع اليومية"
                if len(df_m_check) < MIN_MONTHLY_ROWS and not derived_m.empty:
                    df_m_check = derived_m
                    monthly_source = "مُجمّع من الشموع اليومية"

            prepared_symbol_data[symbol] = (df_d_check, df_w_check, df_m_check)

            qd = calculate_data_quality(
                df_d_check
            )

            qw = calculate_data_quality(
                df_w_check
            )

            qm = calculate_data_quality(
                df_m_check
            )

            quality = (
                qd["quality"] * 0.50 +
                qw["quality"] * 0.30 +
                qm["quality"] * 0.20
            )

            data_engine_stats.append({

                "symbol": symbol,

                "daily_rows":
                    qd["rows"],

                "weekly_rows":
                    qw["rows"],

                "monthly_rows":
                    qm["rows"],

                "daily_quality":
                    qd["quality"],

                "daily_volume_coverage":
                    qd.get("volume_coverage_pct", 0.0),

                "weekly_quality":
                    qw["quality"],

                "monthly_quality":
                    qm["quality"],

                "weekly_source": weekly_source,
                "monthly_source": monthly_source,

                "data_quality":
                    round(
                        quality,
                        2
                    ),

                "daily_ema200":
                    (
                        "✅"
                        if qd["rows"] >= 200
                        else "⚠️"
                    ),

                "weekly_ema200":
                    (
                        "✅"
                        if qw["rows"] >= 200
                        else "⚠️"
                    ),

                "monthly_ema200":
                    (
                        "✅"
                        if qm["rows"] >= 200
                        else "⚠️"
                    )
            })

        # =====================================================
        # Relative Strength market proxy
        # =====================================================
        market_session_context = build_common_market_session(daily, EGX100)
        market_return_20 = build_market_return_proxy(
            daily, EGX100, common_session=market_session_context.get('date')
        )
        sector_return_map = build_sector_return_map(daily, EGX100, common_session=market_session_context.get('date'))

        # =====================================================
        # التحليل
        # =====================================================

        results = []

        status_text.info(
            f"🧠 جاري تحليل {TOTAL_STOCKS} سهم بالتوازي..."
        )

        with ThreadPoolExecutor(
            max_workers=max_workers
        ) as executor:

            futures = {

                executor.submit(
                    process,
                    symbol,
                    daily,
                    weekly,
                    monthly,
                    capital,
                    risk_percent,
                    market_return_20,
                    run_backtest,
                    backtest_bars,
                    max_position_pct,
                    commission_pct,
                    slippage_pct,
                    sector_return_map,
                    prepared_symbol_data.get(symbol)
                ): symbol

                for symbol in EGX100
            }

            completed = 0

            for future in as_completed(
                futures
            ):

                try:

                    result = future.result()

                    if result:
                        results.append(
                            result
                        )

                except Exception as e:

                    symbol = futures[
                        future
                    ]

                    results.append({

                        "السهم":
                            symbol.replace(
                                ".CA",
                                ""
                            ),

                        "الحالة":
                            f"❌ {str(e)[:120]}"
                    })

                completed += 1

                progress.progress(
                    50 +
                    int(
                        completed /
                        TOTAL_STOCKS *
                        50
                    )
                )

        progress.progress(
            100
        )

        status_text.success(
            "✅ انتهى الفحص بالكامل"
        )

        # لا نشغّل محركات السوق والسيولة تلقائيًا بعد الفحص الفني.
        # نخزن نفس مصدر الشموع والسياق، وتعمل المحركات من أزرار مستقلة داخل تبويبها.
        st.session_state['egx_daily_data'] = daily
        st.session_state['egx_weekly_data'] = weekly
        st.session_state['egx_monthly_data'] = monthly
        # prepared_symbol_data كان مطلوبًا داخل دورة الفحص فقط؛ لا نحتفظ به بعد اكتمالها لتقليل الذاكرة.
        st.session_state['egx_market_session_context'] = market_session_context
        st.session_state['egx_market_intelligence'] = {'available': False, 'message': 'اضغط تشغيل ذكاء حالة السوق عند الحاجة.'}
        st.session_state['egx_smart_money_intelligence'] = {'available': False, 'message': 'اضغط تشغيل رادار السيولة عند الحاجة.'}
        st.session_state.pop('egx_prelaunch_radar', None)

        # =====================================================
        # النتائج
        # =====================================================

        if not results:

            st.error(
                "❌ لم يتم الحصول على أي نتائج."
            )

            st.stop()

        df_all = pd.DataFrame(
            results
        )

        financial_df = pd.DataFrame()
        if run_financial_scan:
            st.subheader("🏦 محرك التحليل المالي")
            with st.spinner("📚 جاري تحميل القوائم المالية وربطها بآخر إغلاق من شموع المحلل الفني..."):
                financial_df = scan_financial_universe(
                    EGX100, daily, None, financial_workers,
                    cost_of_equity_pct, base_growth_pct, terminal_growth_pct, target_pe_multiple
                )

        # =====================================================
        # الأسهم الناجحة
        # =====================================================

        df_ok = df_all[
            df_all["الحالة"] ==
            "✅ تم التحليل"
        ].copy()
        st.session_state['egx_df_all'] = df_all.copy()
        st.session_state['egx_df_ok'] = df_ok.copy()
        st.session_state['egx_financial_df'] = financial_df.copy() if isinstance(financial_df, pd.DataFrame) else pd.DataFrame()

        if not df_ok.empty and "عدد الأهداف الهيكلية" in df_ok.columns:
            no_targets = int((df_ok["عدد الأهداف الهيكلية"] < 1).sum())
            if no_targets:
                st.warning(f"⚠️ {no_targets} سهم بدون مستوى Target هيكلي موثوق؛ النظام لا يخترع أهداف ATR بديلة.")

        # =====================================================
        # التغطية
        # =====================================================

        total = TOTAL_STOCKS

        analyzed = int(
            (
                df_all["الحالة"] ==
                "✅ تم التحليل"
            ).sum()
        )

        failed = total - analyzed

        coverage = (
            analyzed /
            total *
            100
            if total > 0
            else 0
        )

        # =====================================================
        # Data Quality
        # =====================================================

        stats_df = pd.DataFrame(
            data_engine_stats
        )

        if not stats_df.empty:

            avg_quality = float(
                stats_df[
                    "data_quality"
                ].mean()
            )

            daily_coverage = float(
                (
                    stats_df[
                        "daily_rows"
                    ] >= MIN_DAILY_ROWS
                ).mean() * 100
            )

            weekly_coverage = float(
                (
                    stats_df[
                        "weekly_rows"
                    ] >= MIN_WEEKLY_ROWS
                ).mean() * 100
            )

            monthly_coverage = float(
                (
                    stats_df[
                        "monthly_rows"
                    ] >= MIN_MONTHLY_ROWS
                ).mean() * 100
            )
            daily_volume_coverage = float(stats_df["daily_volume_coverage"].mean())

            daily_ema200_coverage = float(
                (
                    stats_df[
                        "daily_rows"
                    ] >= 200
                ).mean() * 100
            )

            weekly_ema200_coverage = float(
                (
                    stats_df[
                        "weekly_rows"
                    ] >= 200
                ).mean() * 100
            )

            monthly_ema200_coverage = float(
                (
                    stats_df[
                        "monthly_rows"
                    ] >= 200
                ).mean() * 100
            )

        else:

            avg_quality = 0
            daily_coverage = 0
            weekly_coverage = 0
            monthly_coverage = 0
            daily_volume_coverage = 0
            daily_ema200_coverage = 0
            weekly_ema200_coverage = 0
            monthly_ema200_coverage = 0

        # =====================================================
        # ملخص الفحص
        # =====================================================

        st.subheader(
            "📊 ملخص الفحص"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "📊 الأسهم المطلوبة",
            total
        )

        c2.metric(
            "✅ تم تحليلها",
            analyzed
        )

        c3.metric(
            "❌ فشل",
            failed
        )

        c4.metric(
            "📡 نسبة التغطية",
            f"{coverage:.1f}%"
        )

        # =====================================================
        # جودة البيانات
        # =====================================================

        st.subheader(
            "📡 جودة البيانات"
        )

        q1, q2, q3, q4, q5 = st.columns(5)

        q1.metric(
            "⭐ جودة الشموع السعرية OHLC",
            f"{avg_quality:.1f}%"
        )

        q2.metric(
            "💧 تغطية الحجم Daily",
            f"{daily_volume_coverage:.1f}%"
        )

        q3.metric(
            "📅 تغطية Daily",
            f"{daily_coverage:.1f}%"
        )

        q4.metric(
            "📆 تغطية Weekly",
            f"{weekly_coverage:.1f}%"
        )

        q5.metric(
            "🗓️ تغطية Monthly",
            f"{monthly_coverage:.1f}%"
        )

        st.subheader(
            "📐 تغطية EMA200 الحقيقي"
        )

        e1, e2, e3 = st.columns(3)

        e1.metric(
            "Daily EMA200",
            f"{daily_ema200_coverage:.1f}%"
        )

        e2.metric(
            "Weekly EMA200",
            f"{weekly_ema200_coverage:.1f}%"
        )

        e3.metric(
            "Monthly EMA200",
            f"{monthly_ema200_coverage:.1f}%"
        )

        # =====================================================
        # الأسهم الناجحة
        # =====================================================

        if not df_ok.empty:

            # ترتيب تداولي: لا يعتمد على Score الفني وحده، بل يدمج جودة الإشارة
            # مع نتائج الباك تست الواقعية عندما تكون متاحة.
            df_ok = apply_trading_ranking(
                df_ok,
                backtest_enabled=run_backtest
            )

            # محرك الأفضلية داخل Streamlit Fragment مستقل: الضغط عليه يعيد تشغيل
            # الجزء الخاص به فقط ولا يعيد تشغيل فحص الأسهم أو يمسح الجداول الأصلية.
            st.session_state['egx_df_ok'] = df_ok.copy()
            st.session_state['egx_df_all'] = df_all.copy()
            st.session_state['egx_analysis_timestamp'] = pd.Timestamp.now().isoformat()
            # =================================================
            # صفحة إشارات الدخول الفوري والاختراق وPullback
            # =================================================
            st.subheader("🚦 إشارات الدخول الفوري والاختراق وPullback")
            st.caption(
                "الإشارات مرتبة حسب الترتيب التداولي. الدخول الفوري بالأخضر، "
                "والاختراق بالأزرق، وPullback باللون البنفسجي. هذه إشارات ناتجة "
                "عن محرك Entry الحالي وليست توصية مضمونة بالتنفيذ."
            )

            signal_cols = [
                "الترتيب", "السهم", "التقييم", "الإشارة", "الاتجاه",
                "نوع الدخول", "سبب الدخول", "نسبة الشراء %", "سعر الدخول",
                "وقف الخسارة", "الهدف الأول", "ربح الهدف الأول %", "R/R الهدف الأول",
                "الهدف الثاني", "ربح الهدف الثاني %", "R/R الهدف الثاني",
                "جودة الأهداف", "مؤشر RSI", "RSI Divergence", "قوة الاتجاه ADX",
                "قوة الاتجاه اليومي /100", "قوة الاتجاه الأسبوعي /100", "قوة الاتجاه الشهري /100",
                "جودة السيولة /100", "حالة السيولة", "حالة الاختراق", "تأكيد ارتداد الدعم",
                "Relative Strength %", "Relative Strength مقابل القطاع %", "التذبذب ATR %",
                "Backtest Trades", "Backtest Win Rate %", "حالة التحقق"
            ]
            signal_cols = [c for c in signal_cols if c in df_ok.columns]
            signal_tabs = st.tabs([
                "🟢 الدخول الفوري",
                "🔵 اختراق مؤكد",
                "🟣 دخول Pullback",
                "🟠 ارتداد دعم مؤكد"
            ])
            signal_types = ["دخول فوري", "دخول اختراق", "دخول عند Pullback", "دخول ارتداد دعم مؤكد"]
            signal_colors = ["#16803c", "#1769aa", "#7540a5", "#b66a18"]
            for signal_tab, signal_type, signal_color in zip(signal_tabs, signal_types, signal_colors):
                with signal_tab:
                    signal_df = df_ok[df_ok["نوع الدخول"].astype(str) == signal_type].copy()
                    if "الترتيب التداولي" in signal_df.columns:
                        signal_df = signal_df.sort_values("الترتيب التداولي", ascending=False)
                    if signal_df.empty:
                        st.info(f"لا توجد حاليًا أسهم تحقق شروط: {signal_type}.")
                    else:
                        st.markdown(
                            f"<div style='padding:8px 12px;border-right:5px solid {signal_color};'>"
                            f"عدد الأسهم المطابقة: <b>{len(signal_df)}</b></div>",
                            unsafe_allow_html=True
                        )
                        st.dataframe(
                            display_with_buy_percentage(signal_df[signal_cols]),
                            use_container_width=True,
                            hide_index=True
                        )
                        signal_csv = signal_df[signal_cols].to_csv(index=False).encode("utf-8-sig")
                        st.download_button(
                            f"⬇️ تحميل إشارات {signal_type}",
                            signal_csv,
                            f"EGX_{signal_type.replace(' ', '_')}_signals.csv",
                            "text/csv",
                            key=f"download_signal_{signal_type}"
                        )

            # =================================================
            # 💧 أسهم قوية فنيًا تنتظر تأكيد السيولة
            # =================================================
            with st.expander("💧 أسهم قوية فنيًا بانتظار تأكيد السيولة", expanded=False):
                liquidity_wait_df = df_ok[
                    df_ok.get("_pending_liquidity_candidate", pd.Series(False, index=df_ok.index)).fillna(False).astype(bool)
                ].copy()
                if not liquidity_wait_df.empty:
                    liquidity_wait_df = liquidity_wait_df.sort_values(
                        ["درجة القوة الفنية بدون السيولة /100", "قوة الاتجاه اليومي /100", "قوة الاتجاه الأسبوعي /100"],
                        ascending=False, na_position="last"
                    )
                    st.caption("القائمة لا تضم إلا سهمًا استوفى شروط إشارة الدخول الفنية، وكانت نسبة حجم التداول وحدها أقل من الحد المطلوب. الحجم المفقود/غير الصالح أو أي عائق فني آخر يمنع إدراج السهم. القائمة للمراقبة وليست إشارة شراء.")
                    wait_cols = [
                        "السهم", "درجة القوة الفنية بدون السيولة /100", "التقييم", "الإشارة",
                        "إعداد فني ينتظر السيولة", "سبب انتظار السيولة", "سعر الدخول", "وقف الخسارة",
                        "الهدف الأول", "الهدف الثاني", "R/R الهدف الأول", "جودة الأهداف",
                        "مؤشر RSI", "قوة الاتجاه ADX", "قوة الاتجاه اليومي /100",
                        "قوة الاتجاه الأسبوعي /100", "قوة الاتجاه الشهري /100",
                        "جودة السيولة /100", "حالة السيولة", "السيولة Ratio", "_volume_ratio", "نسبة الحجم الحالية x", "نسبة الحجم المطلوبة x",
                        "Relative Strength %", "التذبذب ATR %", "تاريخ آخر شمعة Close"
                    ]
                    wait_cols = [c for c in wait_cols if c in liquidity_wait_df.columns]
                    st.metric("عدد الأسهم القوية المنتظرة", len(liquidity_wait_df))
                    st.dataframe(liquidity_wait_df[wait_cols], use_container_width=True, hide_index=True)
                    wait_csv = liquidity_wait_df[wait_cols].to_csv(index=False).encode("utf-8-sig")
                    st.download_button("⬇️ تحميل أسهم بانتظار السيولة CSV", wait_csv, "EGX_stocks_waiting_for_liquidity.csv", "text/csv", key="download_waiting_liquidity")
                else:
                    st.info("لا توجد حاليًا أسهم قوية فنيًا ينطبق عليها أن السيولة هي العائق الوحيد. ده أفضل من إدراج أسهم ضعيفة لمجرد ملء القائمة.")

            # =================================================
            # أفضل الأسهم
            # =================================================

            st.subheader(
                f"🏆 أفضل {min(top_n, len(df_ok))} سهم"
            )

            top_df = df_ok.head(
                top_n
            ).copy()

            preferred_cols = [

                "الترتيب",
                "السهم",
                "الترتيب التداولي",
                "التقييم المالي",
                "الدرجة الاستثمارية",
                "الترتيب الاستثماري",
                "التقييم",
                "نسبة الشراء %",
                "الإشارة",
                "الاتجاه",
                "نوع الدخول",
                "سبب الدخول",
                "سعر الدخول",
                "وقف الخسارة",

                "الهدف الأول",
                "ربح الهدف الأول %",
                "R/R الهدف الأول",
                "سبب الهدف الأول",

                "الهدف الثاني",
                "ربح الهدف الثاني %",
                "R/R الهدف الثاني",
                "سبب الهدف الثاني",

                "الهدف الثالث",
                "ربح الهدف الثالث %",
                "R/R الهدف الثالث",
                "سبب الهدف الثالث",

                "الهدف الرابع",
                "ربح الهدف الرابع %",
                "R/R الهدف الرابع",
                "سبب الهدف الرابع",

                "جودة الأهداف",
                "EMA200",

                "ثقة الهدف الأول %",
                "ثقة الهدف الثاني %",
                "ثقة الهدف الثالث %",
                "ثقة الهدف الرابع %",

                "مؤشر RSI",
                "قوة الاتجاه ADX",
                "التذبذب ATR %",
                "السيولة Ratio",
                "Relative Strength %",
                "Relative Strength مقابل القطاع %",
                "قوة الاتجاه اليومي /100",
                "قوة الاتجاه الأسبوعي /100",
                "قوة الاتجاه الشهري /100",
                "RSI Divergence",
                "جودة السيولة /100",
                "حالة السيولة",
                "حالة الاختراق",
                "تأكيد ارتداد الدعم",
                "عدد الأهداف الهيكلية",
                "Backtest Trades",
                "Backtest Win Rate %",
                "Backtest Return %",
                "Backtest Max DD %",
                "Backtest Profit Factor",
                "Backtest Expectancy %",
                "Backtest Avg Win %",
                "Backtest Avg Loss %",
                "Backtest Sharpe",
                "Backtest Sortino",
                "Backtest Calmar",
                "احتمال TP1 التاريخي %",
                "احتمال TP2 التاريخي %",
                "احتمال TP3 التاريخي %",
                "احتمال TP4 التاريخي %",
                "Walk Forward Score %",
                "OOS Return %",
                "Monte Carlo 5% Return %",
                "Monte Carlo Median Return %",
                "Monte Carlo 95% Return %",
                "حالة التحقق",
                "المدة المتوقعة"
            ]

            existing_cols = [
                c for c in preferred_cols
                if c in top_df.columns
            ]

            top_df = top_df[
                existing_cols
            ]

            top_display = top_df.copy()
            if "تاريخ آخر شمعة Close" in df_ok.columns:
                top_display["تاريخ آخر شمعة Close"] = (
                    top_df["السهم"].map(
                        df_ok.set_index("السهم")["تاريخ آخر شمعة Close"]
                    )
                )

            top_display = top_display.rename(columns={
                "Backtest Trades": "عدد صفقات الباك تست",
                "Backtest Win Rate %": "نسبة الصفقات الرابحة %",
                "Backtest Return %": "عائد الباك تست %",
                "Backtest Max DD %": "أقصى تراجع في الباك تست %",
                "Backtest Profit Factor": "معامل الربح Profit Factor",
                "Backtest Expectancy %": "القيمة المتوقعة لكل صفقة %",
                "Backtest Avg Win %": "متوسط الربح %",
                "Backtest Avg Loss %": "متوسط الخسارة %",
                "Backtest Sharpe": "Sharpe معامل شارب",
                "Backtest Sortino": "Sortino معامل سورتينو",
                "Backtest Calmar": "Calmar معامل كالمار",
                "احتمال TP1 التاريخي %": "احتمال تحقيق الهدف الأول تاريخيًا %",
                "احتمال TP2 التاريخي %": "احتمال تحقيق الهدف الثاني تاريخيًا %",
                "احتمال TP3 التاريخي %": "احتمال تحقيق الهدف الثالث تاريخيًا %",
                "احتمال TP4 التاريخي %": "احتمال تحقيق الهدف الرابع تاريخيًا %",
                "Walk Forward Score %": "درجة Walk-Forward %",
                "OOS Return %": "عائد الاختبار خارج العينة OOS %",
                "Monte Carlo 5% Return %": "أدنى 5% Monte Carlo %",
                "Monte Carlo Median Return %": "الوسيط Monte Carlo %",
                "Monte Carlo 95% Return %": "أعلى 5% Monte Carlo %"
            })
            st.caption(
                "📌 ترتيب الأسهم هنا هو الترتيب التداولي النهائي، وليس التقييم الفني فقط. "
                "عند تفعيل الباك تست يدخل احتمال تحقق TP1 التاريخي والقيمة المتوقعة وR/R وجودة الأهداف وWalk-Forward وOOS ومخاطر التراجع ضمن الترتيب. "
                "لو الباك تست غير كافٍ، النظام يقلل وزنه ولا يخترع نتائج تاريخية."
            )

            st.dataframe(
                display_with_buy_percentage(top_display),
                use_container_width=True,
                hide_index=True
            )

            # =================================================
            # الأسهم القوية
            # =================================================

            strong = df_ok[
                df_ok["التقييم"] > 70
            ].copy()

            st.subheader(
                f"🔥 الأسهم القوية: {len(strong)}"
            )

            if not strong.empty:

                strong = strong[
                    existing_cols
                ].copy()

                if "تاريخ آخر شمعة Close" in df_ok.columns:
                    strong["تاريخ آخر شمعة Close"] = (
                        strong["السهم"].map(
                            df_ok.set_index("السهم")["تاريخ آخر شمعة Close"]
                        )
                    )

                st.dataframe(
                    display_with_buy_percentage(strong),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.warning(
                    "⚠️ لا توجد أسهم قوية حالياً حسب شروط النظام."
                )

            # =================================================
            # جميع الأسهم
            # =================================================

            st.subheader(
                "📋 جميع الأسهم التي تم تحليلها"
            )

            all_display = df_ok[
                existing_cols
            ].copy()

            if "تاريخ آخر شمعة Close" in df_ok.columns:
                all_display["تاريخ آخر شمعة Close"] = df_ok[
                    "تاريخ آخر شمعة Close"
                ].values

            st.dataframe(
                display_with_buy_percentage(all_display),
                use_container_width=True,
                hide_index=True
            )

            # =================================================
            # CSV
            # =================================================

            csv_ok = (
                df_ok[
                    existing_cols
                ]
                .to_csv(
                    index=False
                )
                .encode(
                    "utf-8-sig"
                )
            )

            st.download_button(
                "⬇️ تحميل نتائج الأسهم المحللة",
                csv_ok,
                "EGX_AI_PRO_MAX_V8.2_RESULTS_AR.csv",
                "text/csv",
                use_container_width=True
            )

            # =================================================
            # معلومات المحرك
            # =================================================

            with st.expander(
                "🔬 معلومات المحرك المتقدمة"
            ):

                internal_cols = [

                    "السهم",

                    "_entry_type",
                    "_trend_alignment",
                    "_data_quality",

                    "_ema200_daily",
                    "_ema200_weekly",
                    "_ema200_monthly",

                    "_risk_pct",

                    "_rr1",
                    "_rr2",
                    "_rr3",
                    "_rr4",

                    "_target_quality",

                    "_position_size",
                    "_position_value",

                    "_pullback_quality",
                    "_volume_ratio",
                    "_liquidity_ratio",
                    "_relative_strength",
                    "_structural_target_count",

                    "_obv",
                    "_obv_ma",

                    "_stoch_rsi_k",
                    "_stoch_rsi_d",

                    "_vwap",
                    "_vwap_cumulative",
                    "_vwap_rolling20",
                    "_vwap_score",
                    "_vwap_state",
                    "_vwap_conflict"
                ]

                available_internal = [
                    c for c in internal_cols
                    if c in df_ok.columns
                ]

                internal_df = (
                    df_ok[
                        available_internal
                    ]
                    .rename(
                        columns={

                            "_entry_type":
                                "نوع الدخول",

                            "_trend_alignment":
                                "Trend Alignment",

                            "_data_quality":
                                "جودة البيانات",

                            "_ema200_daily":
                                "Daily EMA200",

                            "_ema200_weekly":
                                "Weekly EMA200",

                            "_ema200_monthly":
                                "Monthly EMA200",

                            "_risk_pct":
                                "المخاطرة %",

                            "_rr1":
                                "R/R TP1",

                            "_rr2":
                                "R/R TP2",

                            "_rr3":
                                "R/R TP3",

                            "_rr4":
                                "R/R TP4",

                            "_target_quality":
                                "جودة الأهداف",

                            "_position_size":
                                "حجم المركز",

                            "_position_value":
                                "قيمة المركز",

                            "_pullback_quality":
                                "Pullback Quality",

                            "_volume_ratio":
                                "Volume Ratio",
                            "_liquidity_ratio":
                                "Liquidity Ratio",
                            "_relative_strength":
                                "Relative Strength %",
                            "_structural_target_count":
                                "عدد الأهداف الهيكلية",

                            "_obv":
                                "OBV",

                            "_obv_ma":
                                "OBV MA",

                            "_stoch_rsi_k":
                                "Stoch RSI K",

                            "_stoch_rsi_d":
                                "Stoch RSI D",

                            "_vwap": "VWAP",
                            "_vwap_cumulative": "VWAP Cumulative",
                            "_vwap_rolling20": "VWAP Rolling 20",
                            "_vwap_score": "VWAP Smart Score /100",
                            "_vwap_state": "VWAP Smart State",
                            "_vwap_conflict": "VWAP Conflict"
                        }
                    )
                )

                st.dataframe(
                    internal_df,
                    use_container_width=True,
                    hide_index=True
                )

            # =================================================
            # تفاصيل الأهداف
            # =================================================

            with st.expander(
                "🎯 تفاصيل Target Engine"
            ):

                target_cols = [

                    "السهم",

                    "سعر الدخول",

                    "الهدف الأول",
                    "نوع الهدف الأول",
                    "سبب الهدف الأول",
                    "ربح الهدف الأول %",
                    "R/R الهدف الأول",

                    "الهدف الثاني",
                    "نوع الهدف الثاني",
                    "سبب الهدف الثاني",
                    "ربح الهدف الثاني %",
                    "R/R الهدف الثاني",

                    "الهدف الثالث",
                    "نوع الهدف الثالث",
                    "سبب الهدف الثالث",
                    "ربح الهدف الثالث %",
                    "R/R الهدف الثالث",

                    "الهدف الرابع",
                    "نوع الهدف الرابع",
                    "سبب الهدف الرابع",
                    "ربح الهدف الرابع %",
                    "R/R الهدف الرابع",

                    "جودة الأهداف"
                ]

                available_target_cols = [
                    c for c in target_cols
                    if c in df_ok.columns
                ]

                st.dataframe(
                    df_ok[
                        available_target_cols
                    ],
                    use_container_width=True,
                    hide_index=True
                )

            # =================================================
            # تفاصيل Entry
            # =================================================

            with st.expander(
                "🎯 تفاصيل Entry Engine"
            ):

                entry_cols = [

                    "السهم",
                    "التقييم",
                    "الإشارة",
                    "الاتجاه",
                    "نوع الدخول",
                    "سبب الدخول",
                    "سعر الدخول",
                    "وقف الخسارة",
                    "جودة الأهداف",
                    "R/R الهدف الأول",
                    "مؤشر RSI",
                    "قوة الاتجاه ADX",
                    "التذبذب ATR %",
                    "EMA200",
                    "احتمال TP1 التاريخي %",
                    "قيمة متوقعة %",
                    "حالة التحقق"
                ]

                available_entry_cols = [
                    c for c in entry_cols
                    if c in df_ok.columns
                ]

                st.dataframe(
                    df_ok[
                        available_entry_cols
                    ],
                    use_container_width=True,
                    hide_index=True
                )

            # =================================================
            # Data Quality Details
            # =================================================

            with st.expander(
                "📡 تفاصيل جودة البيانات لكل سهم"
            ):

                quality_display = (
                    stats_df
                    .rename(
                        columns={

                            "symbol":
                                "السهم",

                            "daily_rows":
                                "شموع Daily",

                            "weekly_rows":
                                "شموع Weekly",

                            "monthly_rows":
                                "شموع Monthly",

                            "daily_quality":
                                "جودة Daily السعرية OHLC %",

                            "daily_volume_coverage":
                                "تغطية الحجم Daily %",

                            "weekly_quality":
                                "جودة Weekly %",

                            "monthly_quality":
                                "جودة Monthly %",

                            "data_quality":
                                "جودة الشموع السعرية OHLC %",

                            "daily_ema200":
                                "Daily EMA200",

                            "weekly_ema200":
                                "Weekly EMA200",

                            "monthly_ema200":
                                "Monthly EMA200"
                        }
                    )
                )

                st.dataframe(
                    quality_display,
                    use_container_width=True,
                    hide_index=True
                )

        # =====================================================
        # 🏦 لوحة التحليل المالي والتقييم الاستثماري
        # =====================================================
        with financial_tab:
            if run_financial_scan and not financial_df.empty:
                st.markdown("---")
                st.header("🏦 التحليل المالي الكامل والتقييم الاستثماري")
                st.caption(
                    "مصادر التحليل المالي: الموقع الرسمي للشركة أولًا، ثم Yahoo Finance وStockAnalysis وMubasher لاستكمال الحقول الناقصة. "
                    "الموقع الرسمي للشركة هو المصدر الأول للقوائم، وكل حقل يحتفظ بمصدره ودرجة ثقته ورابطه. لا يتم تغيير مصدر الأسعار أو محرك التحليل الفني؛ السعر هو آخر Close من محرك Daily."
                )
                f1, f2, f3, f4 = st.columns(4)
                f1.metric("عدد الأسهم في القائمة", len(financial_df))
                f2.metric("تحليل مالي متاح", int(financial_df["التقييم المالي"].notna().sum()) if "التقييم المالي" in financial_df else 0)
                f3.metric("متوسط التقييم المالي", f"{financial_df['التقييم المالي'].mean():.1f}/100" if "التقييم المالي" in financial_df and financial_df["التقييم المالي"].notna().any() else "غير متاح")
                f4.metric("تغطية مالية 50%+", int((financial_df["تغطية البيانات %"] >= 50).sum()) if "تغطية البيانات %" in financial_df else 0)

                financial_cols = [
                    "الترتيب المالي", "ترتيب داخل القطاع", "السهم", "القطاع", "حالة التصنيف",
                    "الحالة المالية", "التقييم المالي", "تغطية البيانات %", "الإيرادات", "نمو الإيرادات %",
                    "صافي الربح", "نمو صافي الربح %", "EPS", "EPS طبيعي 3 سنوات", "ROE %", "ROA %",
                    "هامش صافي الربح %", "إجمالي الديون", "الدين/حقوق الملكية", "Current Ratio",
                    "السعر المعتمد", "عملة السعر", "عملة القوائم", "تحقق العملة", "سبب تحقق العملة", "ملاحظة ملاءمة النماذج",
                    "التدفق النقدي التشغيلي", "Free Cash Flow", "P/E", "P/B", "P/S", "EV/EBITDA",
                    "Dividend Yield %", "قيمة DCF", "قيمة EV/EBITDA", "قيمة Residual Income",
                    "قيمة Graham", "قيمة مضاعف الأرباح", "مضاعف P/E القطاعي", "مضاعف EV/EBITDA القطاعي",
                    "نماذج القطاع", "عدد النماذج المتاحة", "القيمة العادلة", "شراء -10%", "شراء -20%",
                    "شراء -30%", "Upside %", "منهج التقييم", "سبب عدم توافر القيمة العادلة",
                    "حالة اعتماد التقييم", "ثقة التقييم %", "تاريخ آخر قائمة", "تاريخ السعر", "مصدر السعر", "المصدر",
                    "مصادر الحقول", "ثقة مصادر البيانات %", "روابط مصادر الحقول", "رابط StockAnalysis", "رابط Mubasher", "رابط EGX الرسمي", "ملاحظة المصدر"
                ]
                financial_cols = [c for c in financial_cols if c in financial_df.columns]
                fin_top_tab, fin_sector_tab, fin_peer_tab = st.tabs([
                    "🏆 أفضل الأسهم ماليًا", "🧭 تصنيف القطاعات", "📊 مقارنة داخل القطاع"
                ])
                with fin_top_tab:
                    st.dataframe(financial_df[financial_cols].head(20), use_container_width=True, hide_index=True)
                    with st.expander("📋 كل نتائج التحليل المالي للـ199 سهم", expanded=False):
                        st.dataframe(financial_df[financial_cols], use_container_width=True, hide_index=True)
                        csv_fin = financial_df.to_csv(index=False).encode("utf-8-sig")
                        st.download_button(
                            "⬇️ تحميل التحليل المالي لكل الأسهم CSV",
                            csv_fin,
                            "EGX_AI_PRO_MAX_V10_FINANCIAL_SCAN.csv",
                            "text/csv",
                            use_container_width=True
                        )
                with fin_sector_tab:
                    sector_summary = (
                        financial_df.groupby(["القطاع"], dropna=False)
                        .agg(
                            عدد_الأسهم=("السهم", "count"),
                            متوسط_التقييم=("التقييم المالي", "mean"),
                            متوسط_التغطية=("تغطية البيانات %", "mean"),
                            قيم_عادلة_متاحة=("القيمة العادلة", "count")
                        ).reset_index()
                    )
                    sector_summary = sector_summary.rename(columns={
                        "القطاع": "القطاع", "عدد_الأسهم": "عدد الأسهم",
                        "متوسط_التقييم": "متوسط التقييم المالي", "متوسط_التغطية": "متوسط تغطية البيانات %",
                        "قيم_عادلة_متاحة": "عدد القيم العادلة المتاحة"
                    }).sort_values("عدد الأسهم", ascending=False)
                    st.dataframe(sector_summary, use_container_width=True, hide_index=True)
                    classification_cols = [c for c in ["السهم", "القطاع", "حالة التصنيف", "مصدر التصنيف", "قطاع Yahoo", "الصناعة", "نماذج القطاع"] if c in financial_df.columns]
                    st.dataframe(financial_df[classification_cols].sort_values(["القطاع", "السهم"]), use_container_width=True, hide_index=True)
                    review_df = financial_df[financial_df["حالة التصنيف"] == "معلّق للمراجعة"]
                    if not review_df.empty:
                        st.warning("الأسهم التالية موقوف عنها إصدار القيمة العادلة القطاعية لحين مراجعة النشاط: " + "، ".join(review_df["السهم"].astype(str).tolist()))
                with fin_peer_tab:
                    available_sectors = sorted([x for x in financial_df["القطاع"].dropna().unique() if x != "غير مصنف"])
                    if available_sectors:
                        selected_sector = st.selectbox("اختار القطاع للمقارنة", available_sectors, key="financial_peer_sector")
                        peer_df = financial_df[
                            (financial_df["القطاع"] == selected_sector) &
                            (financial_df["حالة التصنيف"] == "معتمد مبدئيًا")
                        ].copy()
                        peer_cols = [c for c in ["ترتيب داخل القطاع", "السهم", "التقييم المالي", "تغطية البيانات %", "ROE %", "ROA %", "نمو الإيرادات %", "نمو صافي الربح %", "P/E", "P/B", "EV/EBITDA", "القيمة العادلة", "Upside %", "ثقة التقييم %"] if c in peer_df.columns]
                        if not peer_df.empty:
                            peer_df = peer_df.sort_values(["التقييم المالي"], ascending=False, na_position="last")
                            st.dataframe(peer_df[peer_cols], use_container_width=True, hide_index=True)
                        else:
                            st.info("لا توجد أسهم مؤكدة التصنيف وذات بيانات مقارنة كافية في القطاع المختار.")
                    else:
                        st.info("لا توجد قطاعات مصنفة حاليًا.")

                st.subheader("🔬 تحليل مالي تفصيلي لسهم")
                financial_symbols = [x.replace(".CA", "") for x in EGX100]
                selected_financial_symbol = st.selectbox("اختار السهم", financial_symbols, index=0, key="financial_detail_symbol")
                selected_yahoo_symbol = selected_financial_symbol + ".CA"
                selected_row = financial_df[financial_df["السهم"] == selected_financial_symbol]
                selected_metrics = selected_row.iloc[0].to_dict() if not selected_row.empty else {}
                snap = get_financial_snapshot(selected_yahoo_symbol)
                d1, d2, d3, d4 = st.columns(4)
                d1.metric("التقييم المالي", f"{selected_metrics.get('التقييم المالي', np.nan):.1f}/100" if pd.notna(selected_metrics.get("التقييم المالي", np.nan)) else "غير متاح")
                d2.metric("ROE", f"{selected_metrics.get('ROE %', np.nan):.1f}%" if pd.notna(selected_metrics.get("ROE %", np.nan)) else "غير متاح")
                d3.metric("ROA", f"{selected_metrics.get('ROA %', np.nan):.1f}%" if pd.notna(selected_metrics.get("ROA %", np.nan)) else "غير متاح")
                d4.metric("هامش صافي الربح", f"{selected_metrics.get('هامش صافي الربح %', np.nan):.1f}%" if pd.notna(selected_metrics.get("هامش صافي الربح %", np.nan)) else "غير متاح")
                st.write(
                    f"**الحالة:** {selected_metrics.get('الحالة المالية', 'غير متاح')}  |  "
                    f"**القطاع:** {selected_metrics.get('القطاع', 'غير متاح')}  |  "
                    f"**حالة التصنيف:** {selected_metrics.get('حالة التصنيف', 'غير متاح')}  |  "
                    f"**الصناعة:** {selected_metrics.get('الصناعة', 'غير متاح')}"
                )
                if selected_metrics.get("سبب عدم توافر القيمة العادلة"):
                    st.caption(f"سبب عدم ظهور القيمة العادلة: {selected_metrics.get('سبب عدم توافر القيمة العادلة')}")
                st.write(
                    f"**القيمة العادلة:** {selected_metrics.get('القيمة العادلة', np.nan):,.2f}  |  "
                    f"**شراء -10%:** {selected_metrics.get('شراء -10%', np.nan):,.2f}  |  "
                    f"**شراء -20%:** {selected_metrics.get('شراء -20%', np.nan):,.2f}  |  "
                    f"**شراء -30%:** {selected_metrics.get('شراء -30%', np.nan):,.2f}"
                    if pd.notna(selected_metrics.get("القيمة العادلة", np.nan)) else "القيمة العادلة غير متاحة لعدم اكتمال مدخلات التقييم."
                )
                if snap.get("error"):
                    st.warning(snap["error"])
                if snap.get("field_urls"):
                    with st.expander("🔎 مصدر كل قائمة ورابط التقرير الأصلي", expanded=False):
                        for _field, _url in snap.get("field_urls", {}).items():
                            st.markdown(f"- **{_field}** — {snap.get('field_sources', {}).get(_field, 'غير محدد')} | ثقة {snap.get('field_confidence', {}).get(_field, 0)}% | {_url}")
                st.caption(f"المصدر: {snap.get('source', 'مصادر مالية متعددة')} | ثقة المصادر: {round(float(np.mean(list(snap.get('field_confidence', {}).values()))),1) if snap.get('field_confidence') else 0}% | آخر قائمة دخل: {_financial_period(snap.get('income'))} | آخر ميزانية: {_financial_period(snap.get('balance'))} | آخر تدفقات نقدية: {_financial_period(snap.get('cashflow'))}")
                tab_income, tab_balance, tab_cash = st.tabs(["📈 قائمة الدخل السنوية", "🏛️ الميزانية العمومية", "💵 التدفقات النقدية"])
                with tab_income:
                    if isinstance(snap.get("income"), pd.DataFrame) and not snap["income"].empty:
                        st.dataframe(snap["income"].T, use_container_width=True)
                    else:
                        st.info("قائمة الدخل السنوية غير متاحة لهذا السهم من المصدر الحالي.")
                with tab_balance:
                    if isinstance(snap.get("balance"), pd.DataFrame) and not snap["balance"].empty:
                        st.dataframe(snap["balance"].T, use_container_width=True)
                    else:
                        st.info("الميزانية العمومية غير متاحة لهذا السهم من المصدر الحالي.")
                with tab_cash:
                    if isinstance(snap.get("cashflow"), pd.DataFrame) and not snap["cashflow"].empty:
                        st.dataframe(snap["cashflow"].T, use_container_width=True)
                    else:
                        st.info("قائمة التدفقات النقدية غير متاحة لهذا السهم من المصدر الحالي.")
                st.info(
                    "منهجية التقييم القطاعي: لكل قطاع مؤشرات مالية وأوزان ومضاعفات P/E وEV/EBITDA خاصة به. "
                    "القيمة العادلة هي وسيط النماذج المسموح بها للقطاع فقط. الأسهم المعلقة للمراجعة لا يصدر لها سعر عادل قطاعي. "
                    "مضاعفات القطاعات افتراضات أولية معلنة وليست متوسطات سوقية مستخرجة آليًا؛ يجب معايرتها لاحقًا ببيانات الشركات النظيرة والإفصاحات الرسمية."
                )
                with st.expander("🧮 معادلات تقدير السعر العادل المستخدمة", expanded=False):
                    st.markdown(
                        "- **DCF:** القيمة الحالية لتدفقات FCF المتوقعة 5 سنوات + القيمة النهائية، ويُستخدم فقط في القطاعات التشغيلية عند توافر التدفقات.\n"
                        "- **EV/EBITDA:** (EBITDA × مضاعف القطاع − الديون + النقد) ÷ عدد الأسهم.\n"
                        "- **Residual Income:** القيمة الدفترية للسهم + القيمة الحالية للدخل المتبقي المتوقع (ROE − تكلفة حقوق الملكية)، ويُستخدم خصوصًا للبنوك والماليات والعقارات.\n"
                        "- **P/E القطاعي:** وسيط EPS لآخر 3 سنوات × مضاعف الربحية الافتراضي للقطاع، مع معامل تعديل عام من الإعدادات.\n"
                        "- **Graham:** يُعرض كمؤشر مرجعي فقط ولا يدخل في القيمة العادلة القطاعية النهائية.\n"
                        "- **التجميع:** وسيط النماذج المتاحة والمسموح بها للقطاع؛ مضاعفات القطاعات أولية وتحتاج معايرة بمقارنات السوق."
                    )

        # =====================================================
        # الأسهم الفاشلة
        # =====================================================

        df_failed = df_all[
            df_all["الحالة"] !=
            "✅ تم التحليل"
        ].copy()
        st.session_state['egx_df_failed'] = df_failed.copy()

        if not df_failed.empty:

            st.subheader(
                f"⚠️ الأسهم التي فشل تحميل/تحليل بياناتها: {len(df_failed)}"
            )

            st.dataframe(
                df_failed[
                    [
                        "السهم",
                        "الحالة"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            csv_failed = (
                df_failed[
                    [
                        "السهم",
                        "الحالة"
                    ]
                ]
                .to_csv(
                    index=False
                )
                .encode(
                    "utf-8-sig"
                )
            )

            st.download_button(
                "⬇️ تحميل قائمة الأخطاء",
                csv_failed,
                "EGX_AI_PRO_MAX_V8_2_ERRORS_AR.csv",
                "text/csv",
                use_container_width=True
            )

        with smart_pm_tab:
            # =====================================================
            # 🧠 مستشار إدارة المركز الذكي — Balanced / Dynamic / Both
            # =====================================================
            st.markdown("---")
            st.header("🧠 مستشار إدارة المركز الذكي")
            st.caption(
                "Balanced: حماية الأرباح بدون خروج متسرع. جني الأرباح الجزئي ديناميكي، "
                "مع فصل كامل بين قواعد التداول والاستثمار، وتجميع السيولة وجودة الاختراق والدعم والمقاومة وATR في درجات قوة ومخاطر قابلة للمراجعة. كل القرارات إرشادية ولا تنفذ أوامر تلقائيًا."
            )

            SMART_PM_STYLE = "balanced"
            SMART_PM_PARTIAL_MODE = "dynamic"
            SMART_PM_SCOPE = "both"

            def _advisor_symbol(value):
                """توحيد رمز السهم لمطابقة بيانات المحركين والمحفظة بأمان."""
                if value is None:
                    return ""
                try:
                    if pd.isna(value):
                        return ""
                except Exception:
                    pass
                return str(value).strip().upper()

            def _spm_num(value):
                try:
                    v = pd.to_numeric(value, errors="coerce")
                    return float(v) if pd.notna(v) and np.isfinite(float(v)) else np.nan
                except Exception:
                    return np.nan

            def _spm_daily_levels(market_data, symbol):
                """مؤشرات فنية وسيولة من بيانات OHLCV؛ مستويات المقارنة تستبعد جلسة اليوم نفسها."""
                empty = {
                    "support": np.nan, "resistance": np.nan, "prior_resistance": np.nan,
                    "atr": np.nan, "volume_ratio": np.nan, "turnover_ratio": np.nan,
                    "avg_turnover20": np.nan, "last_turnover": np.nan, "liquidity_score": np.nan,
                    "close_position": np.nan, "breakout_quality": np.nan, "breakout_margin": np.nan,
                    "close": np.nan, "trend": "غير متاح", "breakout": False,
                    "volume_ok": False, "liquidity_ok": False
                }
                try:
                    if not isinstance(market_data, pd.DataFrame) or market_data.empty:
                        return empty
                    target = str(symbol).upper().strip()
                    candidates = {target, target.replace(".CA", "")}
                    if not target.endswith(".CA"):
                        candidates.add(target + ".CA")
                    part = None
                    if isinstance(market_data.columns, pd.MultiIndex):
                        for level in range(market_data.columns.nlevels):
                            labels = market_data.columns.get_level_values(level)
                            match = next((x for x in labels.unique() if str(x).upper().strip() in candidates), None)
                            if match is not None:
                                try:
                                    x = market_data.xs(match, axis=1, level=level, drop_level=True)
                                    if isinstance(x, pd.Series): x = x.to_frame()
                                    if isinstance(x, pd.DataFrame) and "Close" in x.columns:
                                        part = x
                                        break
                                except Exception:
                                    pass
                    else:
                        part = market_data
                    if part is None or "Close" not in part.columns:
                        return empty
                    d = part.copy()
                    for c in ("Close", "High", "Low", "Volume"):
                        if c in d.columns:
                            d[c] = pd.to_numeric(d[c], errors="coerce")
                    d = d.dropna(subset=["Close"]).tail(100)
                    if len(d) < 21:
                        return empty
                    close = d["Close"]
                    last = _spm_num(close.iloc[-1])
                    low = d["Low"] if "Low" in d.columns else None
                    high = d["High"] if "High" in d.columns else None
                    prev_low = low.shift(1) if low is not None else None
                    prev_high = high.shift(1) if high is not None else None
                    # استخدم آخر 20 جلسة مكتملة قبل الجلسة الحالية لتجنب أن يبتلع السعر الحالي مستوى الدعم/المقاومة.
                    if prev_low is not None:
                        empty["support"] = _spm_num(prev_low.tail(20).min())
                    if prev_high is not None:
                        empty["resistance"] = _spm_num(prev_high.tail(20).max())
                        empty["prior_resistance"] = empty["resistance"]
                    if high is not None and low is not None:
                        prev = close.shift(1)
                        tr = pd.concat([(high-low).abs(), (high-prev).abs(), (low-prev).abs()], axis=1).max(axis=1)
                        empty["atr"] = _spm_num(tr.tail(14).mean())
                        candle_range = _spm_num((high.iloc[-1] - low.iloc[-1]))
                        if np.isfinite(candle_range) and candle_range > 0:
                            empty["close_position"] = float(np.clip((last - low.iloc[-1]) / candle_range, 0, 1))
                    if "Volume" in d.columns:
                        vol = d["Volume"].clip(lower=0)
                        base_vol = _spm_num(vol.shift(1).tail(20).mean())
                        if np.isfinite(base_vol) and base_vol > 0:
                            empty["volume_ratio"] = _spm_num(vol.iloc[-1] / base_vol)
                            empty["volume_ok"] = bool(empty["volume_ratio"] >= 1.20)
                        turnover = close * vol
                        base_turnover = _spm_num(turnover.shift(1).tail(20).mean())
                        last_turnover = _spm_num(turnover.iloc[-1])
                        empty["avg_turnover20"] = base_turnover
                        empty["last_turnover"] = last_turnover
                        if np.isfinite(base_turnover) and base_turnover > 0:
                            empty["turnover_ratio"] = last_turnover / base_turnover
                            empty["liquidity_ok"] = bool(empty["turnover_ratio"] >= 1.20)
                        # درجة السيولة تعتمد على متوسط قيمة التداول بالجنيه، مع تعزيز/خفض نسبي حسب نشاط الجلسة.
                        if np.isfinite(base_turnover) and base_turnover > 0:
                            thresholds = [100_000, 500_000, 2_000_000, 10_000_000]
                            base_score = 20 + 20 * sum(base_turnover >= t for t in thresholds)
                            ratio = empty["turnover_ratio"]
                            activity_adj = 0 if not np.isfinite(ratio) else (10 if ratio >= 1.5 else (5 if ratio >= 1.2 else (-10 if ratio < 0.5 else 0)))
                            empty["liquidity_score"] = float(np.clip(base_score + activity_adj, 0, 100))
                    empty["close"] = last
                    if len(close) >= 50:
                        ema20 = close.ewm(span=20, adjust=False).mean().iloc[-1]
                        ema50 = close.ewm(span=50, adjust=False).mean().iloc[-1]
                        empty["trend"] = "صاعد" if last > ema20 > ema50 else ("هابط" if last < ema20 < ema50 else "عرضي/مختلط")
                    resistance = empty["prior_resistance"]
                    if np.isfinite(last) and np.isfinite(resistance) and resistance > 0:
                        empty["breakout_margin"] = (last / resistance - 1) * 100
                    # جودة الاختراق: تجاوز المقاومة، قوة الإغلاق، الحجم، قيمة التداول، والاتجاه.
                    if np.isfinite(empty["breakout_margin"]) and empty["breakout_margin"] > 0:
                        parts, weights = [], []
                        parts.append(25 if empty["breakout_margin"] >= 1 else (18 if empty["breakout_margin"] >= 0.3 else 10)); weights.append(25)
                        if np.isfinite(empty["volume_ratio"]):
                            parts.append(25 * float(np.clip((empty["volume_ratio"] - 0.8) / 0.8, 0, 1))); weights.append(25)
                        if np.isfinite(empty["turnover_ratio"]):
                            parts.append(20 * float(np.clip((empty["turnover_ratio"] - 0.8) / 0.8, 0, 1))); weights.append(20)
                        if np.isfinite(empty["close_position"]):
                            parts.append(15 * float(np.clip((empty["close_position"] - 0.4) / 0.6, 0, 1))); weights.append(15)
                        if empty["trend"] != "غير متاح":
                            parts.append(15 if empty["trend"] == "صاعد" else (7 if empty["trend"] == "عرضي/مختلط" else 0)); weights.append(15)
                        empty["breakout_quality"] = float(np.clip(sum(parts) / sum(weights) * 100, 0, 100)) if weights else np.nan
                    # الاختراق لا يصبح مؤكداً بمجرد تجاوز المقاومة؛ يلزم حجم قوي وجودة إجمالية مناسبة.
                    empty["breakout"] = bool(
                        np.isfinite(empty["breakout_quality"]) and empty["breakout_quality"] >= 70
                        and np.isfinite(empty["volume_ratio"]) and empty["volume_ratio"] >= 1.20
                        and np.isfinite(empty["breakout_margin"]) and empty["breakout_margin"] > 0
                    )
                    return empty
                except Exception:
                    return empty

            def _spm_market_assessment(levels, price):
                """تجميع أدلة الاتجاه والاختراق والسيولة والدعم والتقلب في قوتين مستقلتين."""
                price = _spm_num(price)
                trend = levels.get("trend", "غير متاح")
                trend_strength = 85.0 if trend == "صاعد" else (20.0 if trend == "هابط" else (50.0 if trend == "عرضي/مختلط" else np.nan))
                breakout_quality = _spm_num(levels.get("breakout_quality"))
                liquidity = _spm_num(levels.get("liquidity_score"))
                support = _spm_num(levels.get("support"))
                atr = _spm_num(levels.get("atr"))
                atr_pct = atr / price * 100 if np.isfinite(atr) and np.isfinite(price) and price > 0 else np.nan
                support_gap = (price / support - 1) * 100 if np.isfinite(price) and price > 0 and np.isfinite(support) and support > 0 else np.nan
                support_strength = (85.0 if support_gap > 5 else (65.0 if support_gap > 2 else (35.0 if support_gap > 0 else 0.0))) if np.isfinite(support_gap) else np.nan
                strength_items = [(trend_strength, 25), (breakout_quality, 30), (liquidity, 20), (support_strength, 25)]
                valid_strength = [(v, w) for v, w in strength_items if np.isfinite(v)]
                strength = sum(v*w for v, w in valid_strength) / sum(w for _, w in valid_strength) if valid_strength else np.nan
                atr_risk = (15.0 if atr_pct < 2 else (30.0 if atr_pct < 4 else (55.0 if atr_pct < 7 else (75.0 if atr_pct < 10 else 90.0)))) if np.isfinite(atr_pct) else np.nan
                support_risk = (100.0 if support_gap <= 0 else (80.0 if support_gap <= 2 else (55.0 if support_gap <= 5 else 25.0))) if np.isfinite(support_gap) else np.nan
                liquidity_risk = 100.0 - liquidity if np.isfinite(liquidity) else np.nan
                trend_risk = 80.0 if trend == "هابط" else (50.0 if trend == "عرضي/مختلط" else (20.0 if trend == "صاعد" else np.nan))
                risk_items = [(atr_risk, 35), (support_risk, 35), (liquidity_risk, 20), (trend_risk, 10)]
                valid_risk = [(v, w) for v, w in risk_items if np.isfinite(v)]
                risk = sum(v*w for v, w in valid_risk) / sum(w for _, w in valid_risk) if valid_risk else np.nan
                return {
                    "strength_score": float(np.clip(strength, 0, 100)) if np.isfinite(strength) else np.nan,
                    "risk_score": float(np.clip(risk, 0, 100)) if np.isfinite(risk) else np.nan,
                    "support_gap": support_gap, "atr_pct": atr_pct,
                    "trend_strength": trend_strength, "support_strength": support_strength,
                    "breakout_quality": breakout_quality, "liquidity_score": liquidity,
                    "strength_label": ("قوي" if strength >= 75 else ("متوسط" if strength >= 50 else "ضعيف")) if np.isfinite(strength) else "غير متاح",
                    "risk_label": ("منخفض" if risk < 35 else ("متوسط" if risk < 60 else ("مرتفع" if risk < 80 else "مرتفع جدًا"))) if np.isfinite(risk) else "غير متاح"
                }

            def _spm_dynamic_partial(pnl, resistance_gap, trend, breakout, target_reached, atr_pct, style=SMART_PM_STYLE,
                                     liquidity_score=np.nan, breakout_quality=np.nan, risk_score=np.nan):
                """نسبة جني أرباح ديناميكية تراعي جودة الاختراق والسيولة والمخاطر المجمعة."""
                if not np.isfinite(pnl) or pnl < 8:
                    return 0.0
                if SMART_PM_PARTIAL_MODE == "fixed":
                    return 15.0
                pct = 10.0 if pnl < 20 else (20.0 if pnl < 40 else 30.0)
                if target_reached:
                    pct += 10.0
                if np.isfinite(resistance_gap) and 0 <= resistance_gap <= 3:
                    pct += 10.0
                if trend == "صاعد" and breakout and np.isfinite(breakout_quality) and breakout_quality >= 80:
                    pct -= 15.0
                elif trend == "صاعد":
                    pct -= 5.0
                elif trend == "هابط":
                    pct += 10.0
                if np.isfinite(atr_pct) and atr_pct >= 7:
                    pct += 5.0
                if np.isfinite(liquidity_score):
                    if liquidity_score < 35:
                        pct += 5.0
                    elif liquidity_score >= 80 and breakout and np.isfinite(breakout_quality) and breakout_quality >= 80:
                        pct -= 5.0
                if np.isfinite(risk_score) and risk_score >= 70:
                    pct += 5.0
                if style == "conservative":
                    pct += 5.0
                elif style == "aggressive":
                    pct -= 5.0
                return float(max(0, min(40, round(pct / 5) * 5)))

            def _spm_whole_share_qty(qty, pct):
                """البيع بعدد أسهم صحيح؛ لا نرفع الكمية تلقائيًا لو النسبة لا تكوّن سهمًا كاملًا."""
                if not np.isfinite(qty) or not np.isfinite(pct) or qty < 1 or pct <= 0:
                    return 0
                return int(min(int(np.floor(qty)), np.floor(qty * pct / 100.0)))

            def _spm_investment_partial(price, fair, score, coverage, confidence, style=SMART_PM_STYLE):
                """تخفيف استثماري ديناميكي لا يعمل إلا مع قيمة عادلة وتغطية وثقة مقبولتين."""
                valid = (np.isfinite(price) and price > 0 and np.isfinite(fair) and fair > 0
                         and np.isfinite(coverage) and coverage >= 50
                         and np.isfinite(confidence) and confidence >= 50
                         and np.isfinite(score))
                if not valid:
                    return 0.0, False, "لا توجد تغطية/ثقة/قيمة عادلة كافية لتقدير تخفيف موثوق."
                premium = (price / fair - 1.0) * 100.0
                if premium < 10:
                    return 0.0, True, f"العلاوة عن القيمة العادلة {premium:.1f}%؛ أقل من حد التخفيف 10%."
                if SMART_PM_PARTIAL_MODE == "fixed":
                    pct = 15.0 if premium >= 20 else 0.0
                elif score < 45:
                    pct = 30.0 if premium >= 20 else 20.0
                elif score < 60:
                    pct = 25.0 if premium >= 20 else 15.0
                elif score < 70:
                    pct = 20.0 if premium >= 20 else 10.0
                else:
                    pct = 10.0 if premium >= 20 else 0.0
                if style == "conservative":
                    pct = min(40.0, pct + 5.0)
                elif style == "aggressive":
                    pct = max(0.0, pct - 5.0)
                return pct, True, f"علاوة سعرية {premium:.1f}% فوق العادل؛ التقييم المالي {score:.1f}/100؛ الأسلوب {style}."

            def _spm_price_distance(price, level):
                return ((level / price) - 1) * 100 if np.isfinite(price) and price > 0 and np.isfinite(level) and level > 0 else np.nan

            # Refresh the reference after the technical scan block has completed in this run.
            technical_daily_frame = st.session_state.get("technical_daily_frame", pd.DataFrame())
            portfolio_holdings_for_advisor = portfolio_result.get("holdings", pd.DataFrame()).copy()
            if portfolio_holdings_for_advisor.empty:
                st.info("سجّل عملية شراء واحدة على الأقل، ثم شغّل الفحص لعرض إدارة مراكزك.")
            else:
                tech_lookup = {}
                if isinstance(df_ok, pd.DataFrame) and not df_ok.empty and "السهم" in df_ok.columns:
                    tech_lookup = {_advisor_symbol(row.get("السهم")): row for _, row in df_ok.iterrows()}
                fin_lookup = {}
                if isinstance(financial_df, pd.DataFrame) and not financial_df.empty and "السهم" in financial_df.columns:
                    fin_lookup = {_advisor_symbol(row.get("السهم")): row for _, row in financial_df.iterrows()}
                manual_price_map = {}
                cleaned_manual_prices = _portfolio_clean_prices(st.session_state.portfolio_prices)
                if not cleaned_manual_prices.empty:
                    manual_price_map = dict(zip(cleaned_manual_prices["السهم"], cleaned_manual_prices["السعر الحالي"]))

                trade_advice_rows, invest_advice_rows = [], []
                for _, holding in portfolio_holdings_for_advisor.iterrows():
                    symbol_full = str(holding.get("السهم", "")).upper().strip()
                    symbol = _advisor_symbol(symbol_full)
                    holding_type = str(holding.get("التصنيف", ""))
                    if SMART_PM_SCOPE == "trading" and holding_type != "تداول":
                        continue
                    if SMART_PM_SCOPE == "investment" and holding_type == "تداول":
                        continue
                    market_price, market_date = _portfolio_latest_daily_close(technical_daily_frame, symbol_full)
                    price_source = "آخر Close من Daily"
                    if not np.isfinite(market_price) or market_price <= 0:
                        manual_price = manual_price_map.get(symbol_full, np.nan)
                        if pd.notna(manual_price) and float(manual_price) > 0:
                            market_price, market_date, price_source = float(manual_price), "يدوي", "السعر اليدوي المدخل بالمحفظة"
                    qty = _spm_num(holding.get("الكمية الحالية", 0)); qty = qty if np.isfinite(qty) else 0.0
                    avg_cost = _spm_num(holding.get("متوسط التكلفة", 0)); avg_cost = avg_cost if np.isfinite(avg_cost) else 0.0
                    pnl_pct = ((market_price / avg_cost) - 1) * 100 if np.isfinite(market_price) and market_price > 0 and avg_cost > 0 else np.nan
                    tech = tech_lookup.get(symbol, {})
                    fin = fin_lookup.get(symbol, {})
                    tech_has_data = (not tech.empty) if isinstance(tech, (pd.Series, pd.DataFrame)) else bool(tech)
                    fin_has_data = (not fin.empty) if isinstance(fin, (pd.Series, pd.DataFrame)) else bool(fin)
                    levels = _spm_daily_levels(technical_daily_frame, symbol_full)
                    support, resistance = levels["support"], levels["resistance"]
                    resistance_gap = _spm_price_distance(market_price, resistance)
                    assessment = _spm_market_assessment(levels, market_price)
                    atr_pct = assessment["atr_pct"]
                    support_broken = bool(np.isfinite(market_price) and np.isfinite(support) and market_price < support)
                    protection_stop = max([v for v in [_spm_num(tech.get("وقف الخسارة", np.nan)) if tech_has_data else np.nan,
                                                           support - 0.5 * levels["atr"] if np.isfinite(support) and np.isfinite(levels["atr"]) else np.nan] if np.isfinite(v) and v > 0], default=np.nan)
                    # ملاحظة: الوقف المعروض إعادة حساب لحظية وليس وقفًا محفوظًا تاريخيًا (لا يوجد تعديل لسجل المحفظة).

                    if str(holding.get("التصنيف", "")) == "تداول":
                        entry = _spm_num(tech.get("سعر الدخول", np.nan)) if tech_has_data else np.nan
                        stop = _spm_num(tech.get("وقف الخسارة", np.nan)) if tech_has_data else np.nan
                        target = _spm_num(tech.get("الهدف الأول", np.nan)) if tech_has_data else np.nan
                        signal = str(tech.get("الإشارة", "غير متاح")) if tech_has_data else "غير متاح"
                        entry_type = str(tech.get("نوع الدخول", "غير متاح")) if tech_has_data else "غير متاح"
                        target_reached = bool(np.isfinite(target) and np.isfinite(market_price) and market_price >= target)
                        partial_pct = _spm_dynamic_partial(
                            pnl_pct, resistance_gap, levels["trend"], levels["breakout"], target_reached, atr_pct,
                            SMART_PM_STYLE, assessment["liquidity_score"], assessment["breakout_quality"], assessment["risk_score"]
                        )
                        sell_qty = _spm_whole_share_qty(qty, partial_pct)
                        if not np.isfinite(market_price) or market_price <= 0:
                            action, reason, change = "بيانات غير كافية", "لا يوجد آخر سعر صالح للمركز.", "تحديث سعر الإغلاق أولًا."
                        elif np.isfinite(stop) and market_price <= stop:
                            action, reason, change = "مراجعة خروج / كسر وقف", "السعر عند أو أسفل وقف المحرك الفني؛ راجع الخروج وفق خطة المخاطر.", "استعادة السعر فوق الوقف بإغلاق مؤكد أو تنفيذ خطة الخروج."
                        elif support_broken:
                            action, reason, change = "تخفيف / مراجعة حماية", "إغلاق السعر أسفل دعم آخر 20 جلسة مكتملة؛ راجع سلامة المركز.", "استعادة الدعم بإغلاق يومي."
                        elif np.isfinite(assessment["risk_score"]) and assessment["risk_score"] >= 80:
                            action, reason, change = "مراجعة مخاطر مرتفعة", f"درجة المخاطر المجمعة {assessment['risk_score']:.1f}/100؛ راجع التقلب والسيولة والمسافة عن الدعم قبل زيادة المركز.", "انخفاض المخاطر دون 60/100 مع ثبات الدعم وتحسن السيولة/الاتجاه."
                        elif target_reached and partial_pct > 0 and sell_qty > 0:
                            action, reason, change = "جني أرباح جزئي ديناميكي", "تم بلوغ الهدف الأول؛ النسبة تتغير حسب الربح والمقاومة والاتجاه والتقلب.", "استمرار الاتجاه والاختراق بحجم تداول قوي قد يقلل الحاجة للتخفيف."
                        elif partial_pct > 0 and sell_qty > 0:
                            action, reason, change = "جني أرباح جزئي / حماية", "الربح المتحقق مع قرب المقاومة/التقلب يبرر دراسة تخفيف جزء فقط.", "إغلاق فوق المقاومة السابقة مع حجم تداول ≥ 1.2 من متوسط 20 جلسة."
                        elif levels["breakout"]:
                            action, reason, change = "احتفاظ / اختراق مؤكد", "إغلاق أعلى المقاومة السابقة مصحوبًا بحجم تداول داعم؛ لا تطارد السعر.", "فشل الاختراق أو كسر الدعم."
                        elif levels["trend"] == "صاعد":
                            action, reason, change = "احتفاظ / رفع وقف الحماية", "الاتجاه اليومي صاعد ولا توجد إشارة خروج؛ راقب الدعم والوقف.", "إغلاق أسفل الدعم أو وقف المحرك الفني."
                        else:
                            action, reason, change = "احتفاظ / انتظار", "لا توجد إشارة خروج مؤكدة ولا اختراق مؤكد؛ تجنب البيع بسبب تذبذب بسيط.", "تحسن الاتجاه واختراق مقاومة بحجم مؤكد أو كسر الدعم."
                        trade_advice_rows.append({
                            "السهم": symbol_full, "النوع": "تداول", "الكمية": qty, "متوسط التكلفة": avg_cost,
                            "آخر Close": market_price, "ربح/خسارة %": pnl_pct, "الدعم": support, "المقاومة": resistance,
                            "البعد عن المقاومة %": resistance_gap, "الاتجاه": levels["trend"],
                            "الاختراق": "مؤكد بحجم" if levels["breakout"] else ("غير مؤكد/لا يوجد" if np.isfinite(levels["prior_resistance"]) else "بيانات غير كافية"),
                            "نسبة جني الأرباح %": partial_pct, "كمية البيع المقترحة (سهم صحيح)": sell_qty,
                            "تفصيل النسبة": (f"الأساس: {10 if pnl_pct < 20 else (20 if pnl_pct < 40 else 30)}%؛ الهدف: {10 if target_reached else 0:+.0f}؛ المقاومة: {10 if np.isfinite(resistance_gap) and 0 <= resistance_gap <= 3 else 0:+.0f}؛ الاتجاه/الاختراق: {-15 if levels['trend'] == 'صاعد' and levels['breakout'] and np.isfinite(assessment['breakout_quality']) and assessment['breakout_quality'] >= 80 else (-5 if levels['trend'] == 'صاعد' else (10 if levels['trend'] == 'هابط' else 0)):+.0f}؛ ATR: {5 if np.isfinite(atr_pct) and atr_pct >= 7 else 0:+.0f}؛ السيولة: {5 if np.isfinite(assessment['liquidity_score']) and assessment['liquidity_score'] < 35 else (-5 if np.isfinite(assessment['liquidity_score']) and assessment['liquidity_score'] >= 80 and levels['breakout'] and np.isfinite(assessment['breakout_quality']) and assessment['breakout_quality'] >= 80 else 0):+.0f}؛ المخاطر المجمعة: {5 if np.isfinite(assessment['risk_score']) and assessment['risk_score'] >= 70 else 0:+.0f} نقطة مئوية. لا بيع إذا الناتج أقل من سهم كامل.") if np.isfinite(pnl_pct) and pnl_pct >= 8 else "الربح أقل من 8% أو غير متاح؛ لا جني أرباح جزئي.",
                            "وقف الحماية المقترح": protection_stop, "وقف المحرك": stop, "الهدف الأول": target,
                            "قرار المستشار": action, "سبب القرار": reason, "شرط تغيير القرار": change,
                            "ATR %": atr_pct, "نسبة حجم التداول": levels["volume_ratio"],
                            "نسبة قيمة التداول للمتوسط": levels["turnover_ratio"], "متوسط قيمة التداول 20 جلسة (جنيه)": levels["avg_turnover20"],
                            "درجة السيولة /100": assessment["liquidity_score"], "جودة الاختراق /100": assessment["breakout_quality"],
                            "قوة المركز /100": assessment["strength_score"], "تصنيف القوة": assessment["strength_label"],
                            "مخاطر المركز /100": assessment["risk_score"], "تصنيف المخاطر": assessment["risk_label"],
                            "المسافة عن الدعم %": assessment["support_gap"],
                            "مساهمة المؤشرات": (f"اتجاه: {assessment['trend_strength']:.0f}/100؛ دعم: {assessment['support_strength']:.0f}/100؛ اختراق: {assessment['breakout_quality']:.0f}/100؛ سيولة: {assessment['liquidity_score']:.0f}/100" if np.isfinite(assessment["strength_score"]) else "بيانات فنية/سيولة غير كافية"),
                            "تاريخ السعر": market_date, "مصدر السعر": price_source
                        })
                    else:
                        fair = _spm_num(fin.get("القيمة العادلة", np.nan)) if fin_has_data else np.nan
                        buy10 = _spm_num(fin.get("شراء -10%", np.nan)) if fin_has_data else np.nan
                        buy20 = _spm_num(fin.get("شراء -20%", np.nan)) if fin_has_data else np.nan
                        fin_score = _spm_num(fin.get("التقييم المالي", np.nan)) if fin_has_data else np.nan
                        coverage = _spm_num(fin.get("تغطية البيانات %", np.nan)) if fin_has_data else np.nan
                        confidence = _spm_num(fin.get("ثقة التقييم %", np.nan)) if fin_has_data else np.nan
                        fin_status = str(fin.get("الحالة المالية", "غير متاح")) if fin_has_data else "غير متاح"
                        sector = str(fin.get("القطاع", "غير متاح")) if fin_has_data else "غير متاح"
                        partial_pct, reliable, partial_reason = _spm_investment_partial(
                            market_price, fair, fin_score, coverage, confidence, SMART_PM_STYLE
                        )
                        sell_qty = _spm_whole_share_qty(qty, partial_pct)
                        if not np.isfinite(market_price) or market_price <= 0:
                            action, reason, change = "بيانات سعر غير كافية", "لا يوجد آخر Close صالح.", "تحديث سعر الإغلاق."
                        elif not reliable:
                            action, reason, change = "احتفاظ / تجميد الزيادة", "التغطية أو الثقة أو القيمة العادلة لا تحقق شروط الاعتماد؛ لا نزود المركز بناءً على هبوط السعر وحده.", "اكتمال البيانات المالية وارتفاع التغطية والثقة إلى 50% على الأقل."
                        elif np.isfinite(fin_score) and fin_score < 45:
                            action, reason, change = "مراجعة تخفيض استثماري", "ضعف واضح في التقييم المالي مع بيانات كافية؛ راجع القوائم والإفصاحات قبل القرار. " + partial_reason, "تحسن مستدام في النتائج والمؤشرات المالية و/أو تراجع العلاوة السعرية."
                        elif np.isfinite(assessment["risk_score"]) and assessment["risk_score"] >= 80:
                            action, reason, change = "تجميد الزيادة / مراجعة المخاطر", f"المؤشرات الفنية المجمعة تشير لمخاطر مرتفعة {assessment['risk_score']:.1f}/100؛ لا نضيف للمركز قبل مراجعة الدعم والسيولة والتقلب، دون إصدار أمر بيع تلقائي.", "انخفاض المخاطر الفنية دون 60/100 مع بقاء التقييم المالي موثوقًا."
                        elif np.isfinite(buy20) and buy20 > 0 and market_price <= buy20:
                            action, reason, change = "زيادة استثمار تدريجية", "خصم 20% أو أكثر من القيمة العادلة مع تغطية وثقة مقبولتين.", "تدهور جوهري في الأساسيات أو تغير القيمة العادلة."
                        elif np.isfinite(buy10) and buy10 > 0 and market_price <= buy10:
                            action, reason, change = "زيادة استثمار على دفعات", "السعر داخل نطاق خصم 10% مع تقييم مالي موثوق؛ الزيادة تدريجية.", "انخفاض هامش الأمان أو تراجع جودة النتائج."
                        elif partial_pct > 0 and sell_qty > 0:
                            action, reason, change = "مراجعة تخفيف جزئي", partial_reason + " الكمية المقترحة مقربة لأسهم صحيحة ولا تُنفذ تلقائيًا.", "عودة السعر قرب القيمة العادلة أو تحسن جوهري يبرر علاوة السعر."
                        elif partial_pct > 0 and sell_qty == 0:
                            action, reason, change = "احتفاظ / كمية أقل من سهم", partial_reason + " النسبة المحسوبة لا تكوّن سهمًا كاملًا؛ لم أرفع الكمية قسرًا.", "زيادة حجم المركز أو ارتفاع نسبة التخفيف بما يسمح ببيع سهم كامل."
                        else:
                            action, reason, change = "احتفاظ استثماري", "لا يوجد خصم كافٍ للزيادة ولا مبالغة سعرية/ضعف مالي يبرر التخفيف. " + partial_reason, "الوصول لخصم 10–20% أو تغير جوهري في الأساسيات."
                        invest_advice_rows.append({
                            "السهم": symbol_full, "النوع": "استثمار", "القطاع": sector, "الكمية": qty,
                            "متوسط التكلفة": avg_cost, "آخر Close": market_price, "ربح/خسارة %": pnl_pct,
                            "القيمة العادلة": fair, "شراء -10%": buy10, "شراء -20%": buy20,
                            "الخصم/العلاوة عن العادل %": ((fair / market_price)-1)*100 if np.isfinite(fair) and np.isfinite(market_price) and market_price > 0 else np.nan,
                            "التقييم المالي": fin_score, "تغطية البيانات %": coverage, "ثقة التقييم %": confidence,
                            "نسبة جني الأرباح المقترحة %": partial_pct, "كمية البيع المقترحة (سهم صحيح)": sell_qty,
                            "تفصيل قرار التخفيف": partial_reason,
                            "الدعم الفني المساعد": support, "المقاومة الفنية المساعدة": resistance,
                            "الاتجاه الفني": levels["trend"], "ATR %": atr_pct,
                            "نسبة حجم التداول": levels["volume_ratio"], "نسبة قيمة التداول للمتوسط": levels["turnover_ratio"],
                            "متوسط قيمة التداول 20 جلسة (جنيه)": levels["avg_turnover20"], "درجة السيولة /100": assessment["liquidity_score"],
                            "جودة الاختراق /100": assessment["breakout_quality"], "قوة المركز /100": assessment["strength_score"],
                            "تصنيف القوة": assessment["strength_label"], "مخاطر المركز /100": assessment["risk_score"],
                            "تصنيف المخاطر": assessment["risk_label"], "المسافة عن الدعم %": assessment["support_gap"],
                            "مساهمة المؤشرات": (f"اتجاه: {assessment['trend_strength']:.0f}/100؛ دعم: {assessment['support_strength']:.0f}/100؛ اختراق: {assessment['breakout_quality']:.0f}/100؛ سيولة: {assessment['liquidity_score']:.0f}/100" if np.isfinite(assessment["strength_score"]) else "بيانات فنية/سيولة غير كافية"),
                            "قرار المستشار": action, "سبب القرار": reason, "شرط تغيير القرار": change,
                            "الحالة المالية": fin_status, "تاريخ السعر": market_date, "مصدر السعر": price_source
                        })

                trade_advice_df = pd.DataFrame(trade_advice_rows)
                invest_advice_df = pd.DataFrame(invest_advice_rows)
                trade_tab, invest_tab = st.tabs(["⚡ إدارة مراكز التداول", "🏦 إدارة مراكز الاستثمار"])
                with trade_tab:
                    st.caption("التحليل الفني هو الأساس. الاختراق لا يُعد مؤكدًا إلا بإغلاق أعلى المقاومة السابقة وحجم تداول لا يقل عن 1.2 من متوسط 20 جلسة عند توافره. كمية البيع المقترحة أسهم صحيحة؛ لو النسبة أقل من سهم كامل فالكمية صفر لتجنب تضخيم البيع.")
                    if trade_advice_df.empty:
                        st.info("لا توجد مراكز تداول مسجلة حاليًا.")
                    else:
                        st.dataframe(trade_advice_df, use_container_width=True, hide_index=True)
                        st.download_button("⬇️ تنزيل إدارة مراكز التداول CSV", trade_advice_df.to_csv(index=False).encode("utf-8-sig"), "EGX_Smart_Trading_Manager.csv", "text/csv", key="spm_trade_csv")
                with invest_tab:
                    st.caption("الأساسيات والقيمة العادلة وهامش الأمان هي أساس قرار الاستثمار، مع عرض القوة والمخاطر الفنية والسيولة كعوامل مساعدة. لا يظهر تخفيف استثماري إلا عند تغطية وثقة لا تقلان عن 50%، وكمية البيع أسهم صحيحة.")
                    if invest_advice_df.empty:
                        st.info("لا توجد مراكز استثمار مسجلة حاليًا.")
                    else:
                        st.dataframe(invest_advice_df, use_container_width=True, hide_index=True)
                        st.download_button("⬇️ تنزيل إدارة مراكز الاستثمار CSV", invest_advice_df.to_csv(index=False).encode("utf-8-sig"), "EGX_Smart_Investment_Manager.csv", "text/csv", key="spm_invest_csv")
                st.caption("وقف الحماية المقترح يعاد حسابه مع كل فحص ولا يُحفظ كتاريخ Trailing Stop؛ لم يتم تغيير دفتر العمليات أو آلية استيراد/تصدير المحفظة. جميع كميات البيع توصيات إرشادية بأسهم صحيحة ولا تنفذ أوامر تلقائيًا.")

        # =====================================================
        # الحالة النهائية
        # =====================================================

        st.success(
            f"""
    🔥 الفحص اكتمل بنجاح

    📊 إجمالي الأسهم: {total}

    ✅ تم تحليل: {analyzed}

    ❌ فشل: {failed}

    📡 نسبة تغطية البيانات: {coverage:.1f}%

    ⭐ متوسط جودة البيانات: {avg_quality:.1f}%

    📅 Daily Coverage: {daily_coverage:.1f}%

    📆 Weekly Coverage: {weekly_coverage:.1f}%

    🗓️ Monthly Coverage: {monthly_coverage:.1f}%

    📐 Daily EMA200 الحقيقي: {daily_ema200_coverage:.1f}%

    📐 Weekly EMA200 الحقيقي: {weekly_ema200_coverage:.1f}%

    📐 Monthly EMA200 الحقيقي: {monthly_ema200_coverage:.1f}%
    """
        )


# Persisted Master view: remains available after unrelated Streamlit reruns.
with technical_tab:
    _saved_master_df = st.session_state.get('egx_df_ok')
    if isinstance(_saved_master_df, pd.DataFrame) and not _saved_master_df.empty:
        _render_master_opportunity_fragment(
            _saved_master_df,
            st.session_state.get('egx_market_intelligence', {'available': False}),
            st.session_state.get('egx_smart_money_intelligence', {'available': False})
        )

with market_tab_main:
    _render_market_engines_fragment()
