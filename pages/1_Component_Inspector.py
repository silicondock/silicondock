import datetime
import random
import urllib.parse
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from part_images import get_component_svg

st.set_page_config(
    page_title="Component Details | SiliconDock",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

CURRENCY_INFO = {
    "USD": ("$", "US Dollar"), "INR": ("₹", "Indian Rupee"), "EUR": ("€", "Euro"),
    "GBP": ("£", "British Pound"), "JPY": ("¥", "Japanese Yen"), "AED": ("AED ", "UAE Dirham"),
    "AUD": ("A$", "Australian Dollar"), "CAD": ("C$", "Canadian Dollar"), "SGD": ("S$", "Singapore Dollar"),
    "KRW": ("₩", "South Korean Won"), "CNY": ("¥", "Chinese Yuan"), "CHF": ("CHF ", "Swiss Franc"),
    "SAR": ("SAR ", "Saudi Riyal"), "BRL": ("R$", "Brazilian Real"), "MXN": ("Mex$", "Mexican Peso")
}

FALLBACK_RATES = {
    "USD": 1.0, "INR": 84.50, "EUR": 0.92, "GBP": 0.79, "JPY": 154.0,
    "AED": 3.67, "AUD": 1.54, "CAD": 1.39, "SGD": 1.34, "KRW": 1395.0,
    "CNY": 7.24, "CHF": 0.88, "SAR": 3.75, "BRL": 5.75, "MXN": 20.15
}

@st.cache_data(ttl=3600)
def fetch_rates():
    try:
        r = requests.get("https://" + "https://er-api.com", timeout=6)
        data = r.json()
        if data.get("result") == "success" and "rates" in data:
            return data["rates"]
    except Exception:
        pass
    return FALLBACK_RATES.copy()

st.markdown("""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #090d16 !important;
        color: #f8fafc !important;
    }
    div.stButton > button {
        background-color: #161f33 !important;
        color: #f8fafc !important;
        border: 1px solid #38bdf8 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        min-height: 44px !important;
    }
    div.stButton > button p { color: #f8fafc !important; }
    .spec-box {
        background: #111827;
        border: 1px solid #1e293b;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 14px;
    }
</style>
""", unsafe_allow_html=True)

if "opened_at" not in st.session_state:
    st.session_state.opened_at = datetime.datetime.now()
if "trend_history" not in st.session_state:
    st.session_state.trend_history = {}

if st.button("← Back"):
    st.switch_page("dashboard.py")

df = pd.read_csv("all_pc_parts.csv")
rates = fetch_rates()

active_code = st.session_state.get("conv_to", "USD") if st.session_state.get("apply_global", False) else "USD"
active_sym = CURRENCY_INFO.get(active_code, (active_code + " ", active_code))[0]
fx_mult = float(rates.get(active_code, 1.0))

chosen = st.session_state.get("selected_model", df["Model"].iloc[0])
if chosen not in df["Model"].values:
    chosen = df["Model"].iloc[0]

row = df[df["Model"] == chosen].iloc[0]
price_converted = round(float(row["Price_USD"]) * fx_mult, 2)
price_str = f"{active_sym}{price_converted:,.2f} ({active_code})"
svg_html = get_component_svg(row["Brand"], row["SubType"], row["Model"], price_str, row["Stock"])

col_img, col_info = st.columns([1.25, 1])
with col_img:
    st.markdown(svg_html, unsafe_allow_html=True)

with col_info:
    st.markdown(f"""
    <div class="spec-box">
        <h2 style="color:#38bdf8; margin-top:0;">{row['Model']}</h2>
        <p><b>Category:</b> {row['Category']} ({row['SubType']})</p>
        <p><b>Manufacturer:</b> {row['Brand']}</p>
        <p><b>Live Price:</b> <span style="color:#4ade80; font-size:1.3rem; font-weight:700;">{price_str}</span></p>
        <p><b>Stock Status:</b> {row['Stock']}</p>
        <p><b>Last Updated:</b> {row['Last_Updated']}</p>
    </div>
    """, unsafe_allow_html=True)
    q_url = "https://" + "https://google.com" + urllib.parse.quote_plus(str(row["Model"]))
    st.link_button("🖼️ View Real Product Photos on Google Images", q_url, use_container_width=True)

st.markdown("---")

@st.fragment(run_every="1s")
def live_inspector_trend(model_name, base_usd):
    now = datetime.datetime.now()
    elapsed = int((now - st.session_state.opened_at).total_seconds())
    hist = st.session_state.trend_history.setdefault(model_name, [])

    if not hist:
        start_t = st.session_state.opened_at
        start_off = max(0, elapsed - 60)
        cur_v = round(base_usd * fx_mult, 2)
        for s in range(start_off, elapsed + 1):
            ts = (start_t + datetime.timedelta(seconds=s)).strftime("%H:%M:%S")
            hist.append({"Time": ts, "Price": cur_v})
    else:
        ts = now.strftime("%H:%M:%S")
        if hist[-1]["Time"] != ts:
            target_v = base_usd * fx_mult
            jitter = random.uniform(-0.0004, 0.0004) * target_v
            hist.append({"Time": ts, "Price": round(target_v + jitter, 2)})
            if len(hist) > 180:
                hist.pop(0)

    t_df = pd.DataFrame(hist)
    st.subheader(f"📈 Live 1-Second Price Telemetry ({elapsed}s since session opened)")
    fig = px.line(t_df, x="Time", y="Price", markers=True, template="plotly_dark")
    fig.update_traces(line_color="#38bdf8", marker_size=5)
    fig.update_layout(paper_bgcolor="#0b1120", plot_bgcolor="#0b1120", height=320, yaxis_title=f"Price ({active_code})")
    st.plotly_chart(fig, use_container_width=True, key=f"insp_chart_{model_name}")

live_inspector_trend(chosen, float(row["Price_USD"]))
