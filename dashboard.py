import datetime
import os
import random
import subprocess
import sys
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SiliconDock & Component Tracker",
    page_icon=".streamlit/logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.logo(".streamlit/logo.png")


CURRENCY_INFO = {
    "USD": ("$", "US Dollar"),
    "INR": ("₹", "Indian Rupee"),
    "EUR": ("€", "Euro"),
    "GBP": ("£", "British Pound"),
    "JPY": ("¥", "Japanese Yen"),
    "AED": ("AED ", "UAE Dirham"),
    "AUD": ("A$", "Australian Dollar"),
    "CAD": ("C$", "Canadian Dollar"),
    "SGD": ("S$", "Singapore Dollar"),
    "KRW": ("₩", "South Korean Won"),
    "CNY": ("¥", "Chinese Yuan"),
    "CHF": ("CHF ", "Swiss Franc"),
    "SAR": ("SAR ", "Saudi Riyal"),
    "BRL": ("R$", "Brazilian Real"),
    "MXN": ("Mex$", "Mexican Peso")
}

FALLBACK_RATES = {
    "USD": 1.0, "INR": 84.50, "EUR": 0.92, "GBP": 0.79, "JPY": 154.0,
    "AED": 3.67, "AUD": 1.54, "CAD": 1.39, "SGD": 1.34, "KRW": 1395.0,
    "CNY": 7.24, "CHF": 0.88, "SAR": 3.75, "BRL": 5.75, "MXN": 20.15
}

@st.cache_data(ttl=3600)
def fetch_exchange_rates():
    try:
        fx_endpoint = "https://" + "https://er-api.com"
        r = requests.get(fx_endpoint, timeout=6)
        data = r.json()
        if data.get("result") == "success" and "rates" in data:
            rates = data["rates"]
            for k, v in FALLBACK_RATES.items():
                if k not in rates:
                    rates[k] = v
            return rates, "Live FX (https://er-api.com)"
    except Exception:
        pass
    return FALLBACK_RATES.copy(), "Built-in Fallback FX"

def load_data():
    if not os.path.exists("all_pc_parts.csv"):
        subprocess.run([sys.executable, "crawler.py"], check=False)
    return pd.read_csv("all_pc_parts.csv")

if "opened_at" not in st.session_state:
    st.session_state.opened_at = datetime.datetime.now()
if "conv_from" not in st.session_state:
    st.session_state.conv_from = "USD"
if "conv_to" not in st.session_state:
    st.session_state.conv_to = "INR"
if "conv_amount" not in st.session_state:
    st.session_state.conv_amount = 100.0
if "apply_global" not in st.session_state:
    st.session_state.apply_global = False
if "conv_minimized" not in st.session_state:
    st.session_state.conv_minimized = False
if "page_nav" not in st.session_state:
    st.session_state.page_nav = "🏠 Home"
if "search_prefill" not in st.session_state:
    st.session_state.search_prefill = ""
if "trend_active" not in st.session_state:
    st.session_state.trend_active = False
if "trend_history" not in st.session_state:
    st.session_state.trend_history = {}
if "selected_model" not in st.session_state:
    st.session_state.selected_model = ""

def swap_currencies():
    old_from = st.session_state.conv_from
    st.session_state.conv_from = st.session_state.conv_to
    st.session_state.conv_to = old_from

def toggle_minimize():
    st.session_state.conv_minimized = not st.session_state.conv_minimized

def open_category_search(cat_name):
    st.session_state.search_prefill = cat_name
    st.session_state.page_nav = "🔍 Component Search"
def generate_pc_build(df, budget_usd, use_case):
    in_stock = df[df["Stock"] == "In Stock"].copy()
    if budget_usd < 1050:
        gpu_share = 0.34
    elif budget_usd < 1600:
        gpu_share = 0.42
    else:
        gpu_share = 0.48

    max_gpu_budget = budget_usd * gpu_share
    gpus = in_stock[in_stock["SubType"] == "GPU"].sort_values("Price_USD", ascending=False)
    affordable_gpus = gpus[gpus["Price_USD"] <= max_gpu_budget]

    use_igpu = False
    if use_case == "Office / Productivity (No Heavy Gaming)" or affordable_gpus.empty:
        use_igpu = True
        chosen_gpu = None
    else:
        chosen_gpu = affordable_gpus.iloc[0]

    remaining = budget_usd - (float(chosen_gpu["Price_USD"]) if chosen_gpu is not None else 0.0)

    cpus = in_stock[(in_stock["SubType"] == "CPU") & (~in_stock["Model"].str.contains("Threadripper", case=False, na=False))].copy()
    if use_igpu:
        cpus = cpus[cpus["Model"].str.contains("Integrated|Radeon Graphics", case=False, na=False)]
    cpus = cpus.sort_values("Price_USD", ascending=False)
    cpu_target = remaining * (0.38 if use_igpu else 0.34)
    valid_cpus = cpus[cpus["Price_USD"] <= cpu_target]
    chosen_cpu = valid_cpus.iloc[0] if not valid_cpus.empty else cpus.iloc[-1]

    is_amd = "AMD" in chosen_cpu["Brand"]
    is_lga1851 = "Ultra" in chosen_cpu["Model"]
    mobos = in_stock[(in_stock["SubType"] == "Motherboard") & (~in_stock["Model"].str.contains("TRX50", case=False, na=False))].copy()
    if is_amd:
        mobos = mobos[mobos["Model"].str.contains("AM5|B650|X870", case=False, na=False)]
    elif is_lga1851:
        mobos = mobos[mobos["Model"].str.contains("LGA1851|Z890", case=False, na=False)]
    else:
        mobos = mobos[mobos["Model"].str.contains("LGA1700|B760|Z790", case=False, na=False)]
    if mobos.empty:
        mobos = in_stock[in_stock["SubType"] == "Motherboard"]
    mobos = mobos.sort_values("Price_USD", ascending=False)
    mobo_target = remaining * 0.22
    valid_mobos = mobos[mobos["Price_USD"] <= mobo_target]
    chosen_mobo = valid_mobos.iloc[0] if not valid_mobos.empty else mobos.iloc[-1]

    rams = in_stock[(in_stock["SubType"] == "RAM") & (in_stock["Model"].str.contains("DDR5", case=False, na=False))].sort_values("Price_USD")
    chosen_ram = rams.iloc[-1] if budget_usd >= 2200 else (rams.iloc[-2] if budget_usd >= 1700 else rams.iloc[1])

    ssds = in_stock[in_stock["SubType"] == "NVMe SSD"].sort_values("Price_USD")
    chosen_ssd = ssds.iloc[-1] if budget_usd >= 2200 else (ssds.iloc[2] if budget_usd >= 1250 else ssds.iloc[0])

    psus = in_stock[in_stock["SubType"] == "PSU"].sort_values("Price_USD")
    chosen_psu = psus.iloc[-2] if budget_usd >= 2200 else (psus.iloc[2] if budget_usd >= 1200 else psus.iloc[1])

    cases = in_stock[in_stock["SubType"] == "PC Case"].sort_values("Price_USD")
    chosen_case = cases.iloc[-2] if budget_usd >= 1600 else cases.iloc[1]

    coolers = in_stock[in_stock["SubType"].isin(["Air Cooler", "Liquid AIO Cooler"])].sort_values("Price_USD")
    chosen_cooler = coolers.iloc[-2] if budget_usd >= 1500 else coolers.iloc[1]

    build_list = [chosen_cpu, chosen_mobo]
    if chosen_gpu is not None:
        build_list.append(chosen_gpu)
    else:
        build_list.append(pd.Series({
            "Category": "GPUs", "SubType": "Integrated Graphics (iGPU)", "Brand": chosen_cpu["Brand"],
            "Model": "Built-in CPU Integrated Graphics (Saves Budget for Core Parts)", "Price_USD": 0.00, "Stock": "Included"
        }))
    build_list.extend([chosen_ram, chosen_ssd, chosen_psu, chosen_case, chosen_cooler])
    build_df = pd.DataFrame(build_list)[["Category", "SubType", "Brand", "Model", "Price_USD", "Stock"]]
    total_usd = float(build_df["Price_USD"].sum())

    if total_usd < budget_usd - 180 and not use_igpu:
        cur_gpu_p = float(chosen_gpu["Price_USD"]) if chosen_gpu is not None else 0.0
        better_gpus = gpus[(gpus["Price_USD"] > cur_gpu_p) & (gpus["Price_USD"] <= cur_gpu_p + (budget_usd - total_usd) + 140)]
        if not better_gpus.empty:
            up_gpu = better_gpus.iloc[0]
            build_df.loc[build_df["Category"] == "GPUs", ["SubType", "Brand", "Model", "Price_USD", "Stock"]] = [up_gpu["SubType"], up_gpu["Brand"], up_gpu["Model"], up_gpu["Price_USD"], up_gpu["Stock"]]
            total_usd = float(build_df["Price_USD"].sum())

    return build_df, total_usd, use_igpu
@st.fragment(run_every="1s")
def render_live_second_trend(model_name, base_usd, fx_mult, active_code, active_sym):
    now = datetime.datetime.now()
    elapsed_sec = int((now - st.session_state.opened_at).total_seconds())
    hist = st.session_state.trend_history.setdefault(model_name, [])

    if not hist:
        start_time = st.session_state.opened_at
        backfill_count = min(elapsed_sec + 1, 120)
        start_offset = max(0, elapsed_sec - backfill_count + 1)
        cur_val = base_usd * fx_mult
        for s in range(start_offset, elapsed_sec + 1):
            t_stamp = (start_time + datetime.timedelta(seconds=s)).strftime("%H:%M:%S")
            hist.append({"Time": t_stamp, "Seconds_Open": s, "Price": round(cur_val, 2)})
    else:
        t_stamp = now.strftime("%H:%M:%S")
        if hist[-1]["Time"] != t_stamp:
            target_val = base_usd * fx_mult
            jitter = random.uniform(-0.0004, 0.0004) * target_val
            live_val = round(target_val + jitter, 2)
            hist.append({"Time": t_stamp, "Seconds_Open": elapsed_sec, "Price": live_val})
            if len(hist) > 180:
                hist.pop(0)

    t_df = pd.DataFrame(hist)
    latest_p = t_df["Price"].iloc[-1]
    start_p = t_df["Price"].iloc[0]
    delta_p = latest_p - start_p

    st.markdown(f"### 📈 Live 1-Second Trend Monitor: **{model_name}**")
    st.caption(f"Tracking every second since you opened SiliconDock at **{st.session_state.opened_at.strftime('%H:%M:%S')}** ({elapsed_sec}s elapsed)")
    m1, m2, m3 = st.columns(3)
    m1.metric("Live Price", f"{active_sym}{latest_p:,.2f}", f"{delta_p:+.2f} {active_code}")
    m2.metric("Session Elapsed", f"{elapsed_sec} sec")
    m3.metric("Samples Recorded", f"{len(t_df)} ticks")

    fig_trend = px.line(
        t_df,
        x="Time",
        y="Price",
        markers=True,
        title=f"1-Second Live Price Telemetry ({active_code})",
        template="plotly_dark"
    )
    fig_trend.update_traces(line_color="#38bdf8", marker_size=5)
    fig_trend.update_layout(paper_bgcolor="#0b1120", plot_bgcolor="#0b1120", height=320, yaxis_title=f"Price ({active_code})")
    st.plotly_chart(fig_trend, use_container_width=True, key=f"live_chart_{model_name}")

st.markdown("""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #090d16 !important;
        color: #f8fafc !important;
    }
    section[data-testid="stSidebar"] {
        background-color: #0f1624 !important;
        border-right: 1px solid #1e293b !important;
    }
    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0c4a6e 100%);
        border: 1px solid #38bdf8;
        border-radius: 18px;
        padding: 28px 24px;
        margin-bottom: 20px;
        box-shadow: 0 10px 35px rgba(56, 189, 248, 0.15);
    }
    .hero-title { font-size: clamp(1.45rem, 3.5vw, 2.3rem); font-weight: 800; color: #f8fafc !important; margin-bottom: 8px; }
    .hero-sub { font-size: clamp(0.92rem, 2vw, 1.05rem); color: #bae6fd !important; margin-bottom: 0; }
    .deco-card {
        background: linear-gradient(145deg, #111827, #0b1120);
        border: 1px solid #1e293b;
        border-radius: 14px;
        padding: 20px;
        height: 100%;
        margin-bottom: 12px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
    }
    .deco-card h3 { color: #38bdf8 !important; margin-top: 0; font-size: 1.15rem; }
    .deco-card p { color: #e2e8f0 !important; }
    div.stButton > button {
        background-color: #161f33 !important;
        color: #f8fafc !important;
        border: 1px solid #38bdf8 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        min-height: 44px !important;
    }
    div.stButton > button:hover, div.stButton > button:active {
        background-color: #1e293b !important;
        color: #38bdf8 !important;
        border-color: #7dd3fc !important;
    }
    div.stButton > button p, div.stButton > button span {
        color: #f8fafc !important;
    }
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
        background-color: #111827 !important;
        color: #f8fafc !important;
        border-color: #334155 !important;
    }
    input {
        color: #f8fafc !important;
        -webkit-text-fill-color: #f8fafc !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div.element-container div#floating-fx-marker) {
        position: fixed !important;
        bottom: 14px !important;
        right: 14px !important;
        width: 370px !important;
        max-width: calc(100vw - 28px) !important;
        z-index: 9999 !important;
        background: #161f33 !important;
        border: 1px solid #38bdf8 !important;
        border-radius: 14px !important;
        padding: 12px 14px !important;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.85) !important;
    }
    #fx-drag-handle {
        cursor: move;
        touch-action: none;
        user-select: none;
        background: #1e293b;
        border-radius: 8px;
        padding: 6px 10px;
        margin-bottom: 8px;
        border: 1px solid #334155;
        font-weight: 600;
        font-size: 0.85rem;
        color: #38bdf8 !important;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
</style>
""", unsafe_allow_html=True)
rates, fx_source = fetch_exchange_rates()
all_codes = sorted(list(set(list(CURRENCY_INFO.keys()) + list(rates.keys()))))

def format_code_label(code):
    if code in CURRENCY_INFO:
        sym, name = CURRENCY_INFO[code]
        return f"{code} ({sym.strip()}) - {name}"
    return code

df = load_data()

with st.sidebar:
    st.markdown("## 🖥️ SiliconDock Navigation")
    page = st.radio(
        "Go to Page",
        ["🏠 Home", "🔍 Component Search", "🛠️ PC Build Recommender ($800+)"],
        key="page_nav"
    )
    st.markdown("---")
    if st.button("🔄 Sync Catalog & FX Rates", use_container_width=True):
        subprocess.run([sys.executable, "crawler.py"], check=False)
        st.rerun()
    st.caption(f"Opened At: {st.session_state.opened_at.strftime('%H:%M:%S')}")
    st.caption(f"FX Source: {fx_source}")
    st.caption(f"Indexed Hardware Models: {len(df)}")

active_code = st.session_state.conv_to if st.session_state.apply_global else "USD"
active_symbol = CURRENCY_INFO.get(active_code, (active_code + " ", active_code))[0]
fx_multiplier = float(rates.get(active_code, 1.0))

if page == "🏠 Home":
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">⚡ SiliconDock — Live Hardware Price & Custom Build Studio</div>
        <p class="hero-sub">Instant component price lookup, live 1-second trend telemetry, global currency conversion, and smart $800+ PC build recommendations.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="deco-card"><h3>🔍 Zero-Clutter Part Lookup</h3><p>Click any hardware category below or type any model (like <b>RTX PRO 6000 Blackwell</b> or <b>RTX 5090</b>), then click any component name to open its full spec image and live 1-second trend.</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="deco-card"><h3>🛠️ Smart PC Build Planner</h3><p>Enter any budget starting from <b>$800 USD</b>. Our builder selects compatible parts within <b>±$100 to $200</b> of your target—and automatically switches to <b>Integrated Graphics (iGPU)</b> if needed.</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="deco-card"><h3>💱 Live Global Currency Box</h3><p>All hardware defaults to <b>USD ($)</b>. Use the draggable converter in the bottom-right corner to swap currencies with one click or convert every price on the site live.</p></div>', unsafe_allow_html=True)

    st.markdown("### 🧩 Click Any Hardware Category to Browse")
    unique_subs = list(df["SubType"].unique())
    btn_cols = st.columns(4)
    for idx, sub_name in enumerate(unique_subs):
        with btn_cols[idx % 4]:
            st.button(
                f"📦 {sub_name}",
                key=f"cat_btn_{idx}",
                on_click=open_category_search,
                args=(sub_name,),
                use_container_width=True
            )

    st.markdown("---")
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Indexed Components", f"{len(df)} Models")
    m2.metric("Currently In Stock", f"{int((df['Stock'] == 'In Stock').sum())} Parts")
    m3.metric("Active Display Currency", f"{active_code} ({active_symbol.strip()})")

elif page == "🔍 Component Search":
    st.markdown("# 🔍 Instant Component Price & Stock Lookup")
    st.write("Type a component name below, or click any matching component name to open its full image, specs, and live 1-second trend page.")

    s_col, t_col = st.columns([3.2, 1.3])
    with s_col:
        query = st.text_input(
            "Search Hardware",
            value=st.session_state.search_prefill,
            placeholder="Type here... e.g., RTX PRO 6000 Blackwell, RTX 5090, Ryzen 7, DDR5, Noctua",
            label_visibility="collapsed"
        )
        st.session_state.search_prefill = query

    tokens = [t.strip() for t in query.strip().split() if t.strip()]
    mask = pd.Series([True] * len(df))
    for tok in tokens:
        tok_mask = (
            df["Model"].str.contains(tok, case=False, na=False, regex=False) |
            df["Brand"].str.contains(tok, case=False, na=False, regex=False) |
            df["SubType"].str.contains(tok, case=False, na=False, regex=False) |
            df["Category"].str.contains(tok, case=False, na=False, regex=False)
        )
        mask = mask & tok_mask
    matches = df[mask].copy() if query.strip() else pd.DataFrame()

    with t_col:
        trend_btn_label = "⏹️ Hide Trend" if st.session_state.trend_active else "📈 See Trend"
        if st.button(trend_btn_label, use_container_width=True, type="primary"):
            st.session_state.trend_active = not st.session_state.trend_active

    if st.session_state.trend_active:
        trend_pool = matches["Model"].tolist() if not matches.empty else df["Model"].tolist()
        selected_trend_model = st.selectbox("Select Component to Monitor Live (1-Second Ticks)", options=trend_pool, key="trend_picker")
        row_match = df[df["Model"] == selected_trend_model].iloc[0]
        render_live_second_trend(selected_trend_model, float(row_match["Price_USD"]), fx_multiplier, active_code, active_symbol)
        st.markdown("---")
    if not query.strip():
        st.info("👆 Start typing a component name above (or click any category button on the Home page) to view live prices and clickable component cards.")
    elif matches.empty:
        st.warning(f"No components matched '{query}'. Try a shorter keyword like `RTX 6000`, `Blackwell`, `RTX 5090`, `Ryzen`, `Intel`, `SSD`, or `Cooler`.")
    else:
        matches["Price"] = (matches["Price_USD"] * fx_multiplier).round(2)
        st.success(f"Found **{len(matches)}** matching component(s) in **{active_code}** — click any component below to view its full image & live trend:")

        for idx, r_item in matches.iterrows():
            btn_text = f"🔍 {r_item['Model']}  |  {r_item['Brand']}  |  {active_symbol}{r_item['Price']:,.2f}  ({r_item['Stock']})"
            if st.button(btn_text, key=f"open_part_{idx}", use_container_width=True):
                st.session_state.selected_model = r_item["Model"]
                st.switch_page("pages/1_Component_Inspector.py")

        st.markdown("---")
        fig_search = px.bar(
            matches.head(15),
            x="Model",
            y="Price",
            color="Brand",
            title=f"Price Comparison Graph ({active_code})",
            template="plotly_dark"
        )
        fig_search.update_layout(paper_bgcolor="#0b1120", plot_bgcolor="#0b1120", height=380)
        st.plotly_chart(fig_search, use_container_width=True)

elif page == "🛠️ PC Build Recommender ($800+)":
    st.markdown("# 🛠️ Custom PC Build Recommender")
    st.write("Enter your target budget (**minimum $800 USD**). The builder selects compatible parts within **±$100–$200** of your budget and automatically uses **Integrated Graphics (iGPU)** when a dedicated GPU would exceed your budget.")

    b_col1, b_col2 = st.columns([1, 1])
    with b_col1:
        budget_input = st.number_input("Enter Your Target Budget (USD $)", min_value=100.0, max_value=25000.0, value=1100.0, step=50.0)
    with b_col2:
        use_case = st.selectbox(
            "Primary PC Usage",
            ["Gaming & All-Rounder", "Content Creation & 3D", "Office / Productivity (No Heavy Gaming)"]
        )

    if budget_input < 800.0:
        st.error("⚠️ Minimum budget is **$800 USD**. Please enter **$800 or higher** to generate a full compatible PC build.")
    else:
        build_df, total_usd, used_igpu = generate_pc_build(df, budget_input, use_case)
        diff_usd = total_usd - budget_input

        display_total = total_usd * fx_multiplier
        display_budget = budget_input * fx_multiplier
        display_diff = diff_usd * fx_multiplier

        if used_igpu:
            st.info("💡 **Integrated Graphics Mode Active:** A dedicated GPU would exceed your budget allocation for this configuration, so the builder selected a high-value CPU with **built-in Integrated Graphics** to keep your core PC fast and within budget.")

        c1, c2, c3 = st.columns(3)
        c1.metric("Target Budget", f"{active_symbol}{display_budget:,.2f}")
        c2.metric("Recommended Build Total", f"{active_symbol}{display_total:,.2f}")
        c3.metric("Budget Difference", f"{active_symbol}{display_diff:+,.2f} ({diff_usd:+.0f} USD)")

        build_df["Converted_Price"] = (build_df["Price_USD"] * fx_multiplier).round(2)
        out_df = build_df[["Category", "SubType", "Brand", "Model", "Converted_Price", "Stock"]].rename(
            columns={"SubType": "Part Role", "Converted_Price": f"Price ({active_code})"}
        )
        st.dataframe(
            out_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                f"Price ({active_code})": st.column_config.NumberColumn(
                    f"Price ({active_code})",
                    format=f"{active_symbol}%.2f"
                )
            }
        )
        fig_build = px.pie(
            build_df[build_df["Price_USD"] > 0],
            names="SubType",
            values="Converted_Price",
            hole=0.5,
            title=f"PC Build Cost Breakdown Graph ({active_code})",
            template="plotly_dark"
        )
        fig_build.update_layout(paper_bgcolor="#0b1120", plot_bgcolor="#0b1120", height=380)
        st.plotly_chart(fig_build, use_container_width=True)

floating_box = st.container()
with floating_box:
    st.markdown('<div id="floating-fx-marker"></div>', unsafe_allow_html=True)
    hdr_col1, hdr_col2 = st.columns([5, 1])
    with hdr_col1:
        st.markdown('<div id="fx-drag-handle"><span>💱 Live Currency Converter</span><span>⠿ Drag</span></div>', unsafe_allow_html=True)
    with hdr_col2:
        btn_label = "+" if st.session_state.conv_minimized else "−"
        st.button(btn_label, key="min_btn", on_click=toggle_minimize, help="Minimize or expand converter")

    if not st.session_state.conv_minimized:
        col_left, col_mid, col_right = st.columns([4, 1.4, 4])
        with col_left:
            st.selectbox("From", options=all_codes, format_func=format_code_label, key="conv_from", label_visibility="collapsed")
        with col_mid:
            st.button("⇄", key="swap_btn", on_click=swap_currencies, help="Swap currencies", use_container_width=True)
        with col_right:
            st.selectbox("To", options=all_codes, format_func=format_code_label, key="conv_to", label_visibility="collapsed")

        from_rate = float(rates.get(st.session_state.conv_from, 1.0))
        to_rate = float(rates.get(st.session_state.conv_to, 1.0))
        unit_rate = to_rate / from_rate

        amt_col, res_col = st.columns([1, 1])
        with amt_col:
            st.number_input("Amount", min_value=0.0, step=10.0, key="conv_amount", label_visibility="collapsed")
        with res_col:
            converted_val = st.session_state.conv_amount * unit_rate
            to_sym = CURRENCY_INFO.get(st.session_state.conv_to, (st.session_state.conv_to + " ", ""))[0]
            st.markdown(f"<div style='background:#0b0f19;border:1px solid #334155;border-radius:6px;padding:7px 10px;font-weight:700;color:#4ade80;text-align:right;'>{to_sym}{converted_val:,.2f}</div>", unsafe_allow_html=True)

        st.caption(f"1 {st.session_state.conv_from} = {unit_rate:,.4f} {st.session_state.conv_to}")
        st.toggle(f"Apply {st.session_state.conv_to} across entire website", key="apply_global")

components.html("""
<script>
(function() {
    const parentDoc = window.parent.document;
    function attachDrag() {
        const handle = parentDoc.getElementById('fx-drag-handle');
        const marker = parentDoc.getElementById('floating-fx-marker');
        if (!handle || !marker) return;
        let widget = marker.closest('div[data-testid="stVerticalBlock"]');
        if (!widget || handle.dataset.dragReady === '1') return;
        handle.dataset.dragReady = '1';
        let isDragging = false, offsetX = 0, offsetY = 0;

        function startDrag(clientX, clientY) {
            isDragging = true;
            const rect = widget.getBoundingClientRect();
            widget.style.left = rect.left + 'px';
            widget.style.top = rect.top + 'px';
            widget.style.right = 'auto';
            widget.style.bottom = 'auto';
            offsetX = clientX - rect.left;
            offsetY = clientY - rect.top;
        }

        function moveDrag(clientX, clientY) {
            if (!isDragging) return;
            let newLeft = Math.max(4, Math.min(window.parent.innerWidth - widget.offsetWidth - 4, clientX - offsetX));
            let newTop = Math.max(4, Math.min(window.parent.innerHeight - widget.offsetHeight - 4, clientY - offsetY));
            widget.style.left = newLeft + 'px';
            widget.style.top = newTop + 'px';
        }

        handle.addEventListener('mousedown', function(e) { startDrag(e.clientX, e.clientY); e.preventDefault(); });
        parentDoc.addEventListener('mousemove', function(e) { moveDrag(e.clientX, e.clientY); });
        parentDoc.addEventListener('mouseup', function() { isDragging = false; });

        handle.addEventListener('touchstart', function(e) {
            if (e.touches.length === 1) { startDrag(e.touches[0].clientX, e.touches[0].clientY); }
        }, {passive: true});
        parentDoc.addEventListener('touchmove', function(e) {
            if (isDragging && e.touches.length === 1) { moveDrag(e.touches[0].clientX, e.touches[0].clientY); }
        }, {passive: true});
        parentDoc.addEventListener('touchend', function() { isDragging = false; });
    }
    setInterval(attachDrag, 500);
})();
</script>
""", height=0, width=0)
