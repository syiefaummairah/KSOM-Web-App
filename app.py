import html
import pickle

import numpy as np
import pandas as pd
import streamlit as st

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Customer Lifestyle Grouping System",
    page_icon="🏃",
    layout="centered"
)

# =====================================================
# 2. THEME: friendly, colourful, card-based
# =====================================================

st.markdown("""
<style>
    /* ---------- Blue page, white text everywhere by default ---------- */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: linear-gradient(160deg, #0F3166 0%, #1B58A6 55%, #2A74C9 100%) !important;
        background-attachment: fixed !important;
    }
    [data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div { background: #0B2A57 !important; }
    :where(.stApp) :where(p, span, label, li, div, h1, h2, h3, h4, h5, summary, small, td, th) {
        color: #FFFFFF !important;
    }
    .block-container { padding-top: 1.2rem; max-width: 860px; }

    @keyframes fadeUp { from {opacity:0; transform:translateY(12px);} to {opacity:1; transform:none;} }

    /* ---------- Hero ---------- */
    .hero {
        background: linear-gradient(120deg, #2D7BDB 0%, #4F9DEB 100%);
        border: 1px solid rgba(255,255,255,.35); border-radius: 20px;
        padding: 28px 30px; margin-bottom: 14px; position: relative; overflow: hidden;
        box-shadow: 0 10px 28px rgba(5,25,60,.35);
    }
    .hero h1 { font-size: 30px; margin: 0 0 6px; padding: 0; font-weight: 600; }
    .hero p { color: #FFFFFF !important; font-size: 15px; margin: 0; max-width: 540px; line-height: 1.55; }
    .hero .big { position: absolute; right: 22px; top: 8px; font-size: 76px; }
    .steps { display: flex; gap: 8px; margin-top: 16px; flex-wrap: wrap; }
    .step { background: rgba(255,255,255,.22); border-radius: 999px; padding: 5px 13px; font-size: 13px; }
    .step b { background: #FFFFFF; color: #0F3166 !important; border-radius: 50%; display: inline-block;
              width: 18px; height: 18px; text-align: center; font-size: 11px; line-height: 18px; margin-right: 6px; }

    /* ---------- Glass cards ---------- */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255,255,255,.10) !important; border-radius: 16px !important;
        border: 1px solid rgba(255,255,255,.28) !important;
    }
    .card-head { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
    .card-head .ic { width: 34px; height: 34px; border-radius: 10px; display: flex;
                     align-items: center; justify-content: center; font-size: 18px; }
    .card-head .t { font-weight: 600; font-size: 15px; }
    .card-head .s { color: #CFE2F8 !important; font-size: 12px; }

    /* ---------- Buttons: white pills, dark text ---------- */
    .stButton > button {
        border-radius: 999px; font-weight: 500; width: 100%;
        border: 1px solid rgba(255,255,255,.6); background: #FFFFFF !important;
        transition: all .15s ease;
    }
    .stButton > button, .stButton > button * { color: #0F3166 !important; }
    .stButton > button:hover { background: #E3EEFB !important; transform: translateY(-1px); }

    /* ---------- Result ---------- */
    .result { border-radius: 20px; padding: 24px 26px; animation: fadeUp .5s ease; margin: 6px 0 14px;
              border: 1px solid rgba(255,255,255,.4); box-shadow: 0 10px 28px rgba(5,25,60,.35); }
    .result .avatar { font-size: 54px; line-height: 1; }
    .result .kicker { font-size: 12px; letter-spacing: .08em; }
    .result .name { font-size: 26px; font-weight: 600; margin: 4px 0 6px; }
    .result .desc { font-size: 15px; line-height: 1.6; }
    .result-row { display: flex; gap: 18px; align-items: center; }

    .section { font-size: 19px; font-weight: 600; margin: 24px 0 4px; }
    .hint { color: #CFE2F8 !important; font-size: 13px; margin-bottom: 10px; }

    .panel { background: rgba(255,255,255,.10); border: 1px solid rgba(255,255,255,.28);
             border-radius: 16px; padding: 16px 18px; margin: 8px 0; animation: fadeUp .5s ease; }

    /* ---------- Traits ---------- */
    .trait { display: flex; gap: 10px; align-items: center; padding: 8px 0; font-size: 14px;
             border-bottom: 1px dashed rgba(255,255,255,.25); }
    .trait:last-child { border-bottom: none; }
    .arrow { width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center;
             justify-content: center; font-weight: 700; flex: none; }
    .up { background: #DCEEFF; color: #0F3166 !important; }
    .down { background: #FFE2CE; color: #8A3A0E !important; }
    .flat { background: #E5ECF4; color: #334155 !important; }

    /* ---------- Health snapshot ---------- */
    .snap { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; }
    .tile { border-radius: 12px; padding: 12px 14px; }
    .tile .l { font-size: 12px; }
    .tile .v { font-size: 18px; font-weight: 600; margin: 2px 0; }
    .tile .j { font-size: 12px; font-weight: 500; }
    .good { background: #E6F5EC; color: #1F6B45 !important; }
    .okay { background: #FFF3D6; color: #7A5200 !important; }
    .alert { background: #FDE6E1; color: #A63B22 !important; }
    .good *, .okay *, .alert * { color: inherit !important; }

    /* ---------- Programmes ---------- */
    .prog { display: flex; gap: 14px; align-items: center; background: rgba(255,255,255,.12);
            border: 1px solid rgba(255,255,255,.28); border-radius: 14px; padding: 14px 16px; margin: 8px 0;
            transition: all .18s ease; animation: fadeUp .5s ease; }
    .prog:hover { transform: translateY(-2px); background: rgba(255,255,255,.2);
                  box-shadow: 0 8px 20px rgba(5,25,60,.35); }
    .prog .pi { width: 46px; height: 46px; border-radius: 12px; background: rgba(255,255,255,.9);
                display: flex; align-items: center; justify-content: center; font-size: 24px; flex: none; }
    .prog .pn { font-weight: 600; font-size: 15px; }
    .prog .ps { color: #CFE2F8 !important; font-size: 12px; }

    .warn { background: #FFF3D6; border-radius: 12px; padding: 12px 14px; font-size: 14px; margin: 10px 0; }
    .warn, .warn * { color: #7A5200 !important; }

    /* ---------- Expanders ---------- */
    [data-testid="stExpander"] { background: rgba(255,255,255,.10); border-radius: 14px;
                                 border: 1px solid rgba(255,255,255,.28); }
    [data-testid="stExpander"] details, [data-testid="stExpander"] summary { background: transparent !important; }

    /* ---------- Map ---------- */
    .som-map { display: grid; gap: 4px; margin: 6px 0; }
    .som-cell { height: 36px; border-radius: 6px; display: flex; align-items: center;
                justify-content: center; font-size: 12px; font-weight: 600; }
    .legend { font-size: 12px; color: #CFE2F8 !important; margin-top: 8px; }
    .legend .sw { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin: 0 5px 0 12px; }

    /* ---------- Comparison bars ---------- */
    .zrow { display: grid; grid-template-columns: 150px 1fr 90px; gap: 10px; align-items: center;
            font-size: 13px; margin: 7px 0; }
    .zbar { position: relative; height: 10px; background: rgba(255,255,255,.2); border-radius: 5px; }
    .zbar .mid { position: absolute; left: 50%; top: -3px; width: 2px; height: 16px; background: #FFFFFF; }
    .zbar .fill { position: absolute; top: 0; height: 10px; border-radius: 5px; }
    .zval { text-align: right; color: #CFE2F8 !important; font-size: 12px; }

    hr { border-color: rgba(255,255,255,.3) !important; }
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. LOAD TRAINED KSOM MODEL AND SCALER
# =====================================================

@st.cache_resource
def load_models():
    with open("ksom_model.pkl", "rb") as file:
        som = pickle.load(file)
    with open("scaler.pkl", "rb") as file:
        scaler = pickle.load(file)
    return som, scaler


som, scaler = load_models()


# =====================================================
# 4. CLUSTER INFORMATION AND RECOMMENDATIONS
# =====================================================

cluster_information = {

    0: {
        "name": "Active Daily Movers with Low Workout Frequency",
        "description": (
            "Customers in this group have high daily step counts "
            "but participate in fewer structured workouts. "
            "They also show higher average stress levels."
        ),
        "programmes": [
            "Stress Management and Mindfulness Programme",
            "Workplace Wellness Programme",
            "Group Fitness Activities"
        ]
    },

    1: {
        "name": "Frequent Exercisers with Higher BMI",
        "description": (
            "Customers in this group exercise frequently and "
            "have a higher average BMI. They also show relatively "
            "low stress levels."
        ),
        "programmes": [
            "Balanced Nutrition Programme",
            "Sleep Improvement Programme",
            "Fitness Progress Monitoring"
        ]
    },

    2: {
        "name": "Balanced Lifestyle with Longer Sleep Duration",
        "description": (
            "Customers in this group have longer sleep durations, "
            "good diet quality and relatively high physical activity."
        ),
        "programmes": [
            "Healthy Lifestyle Maintenance Programme",
            "Preventive Health Awareness Programme",
            "Community Fitness Activities"
        ]
    },

    3: {
        "name": "Low Physical Activity with Lower BMI",
        "description": (
            "Customers in this group have lower daily step counts "
            "and relatively low workout frequency."
        ),
        "programmes": [
            "Beginner-Friendly Exercise Programme",
            "Daily Step Challenge",
            "Walking and Recreational Activity Programme"
        ]
    }
}

# Look and feel of each group (add more entries if you have more clusters)
CLUSTER_STYLE = {
    0: {"icon": "🚶", "colour": "#2563A6", "colour2": "#3B8BD9"},
    1: {"icon": "💪", "colour": "#D9601F", "colour2": "#F08A4B"},
    2: {"icon": "🌿", "colour": "#1F8A5B", "colour2": "#3FB683"},
    3: {"icon": "🐢", "colour": "#7C5CD6", "colour2": "#A38BEA"},
}
DEFAULT_STYLE = {"icon": "📊", "colour": "#2563A6", "colour2": "#3B8BD9"}
MAP_COLOURS = ["#257de0", "#f47230", "#00b894", "#7c5cd6",
               "#f2a600", "#ee7fac", "#008a17", "#ec4647"]

FEATURES = ["Age", "BMI", "Workout_Freq", "Avg_Steps",
            "Monthly_Spend", "Stress_Level", "Sleep_Hours", "Diet_Quality"]

FEATURE_LABELS = {
    "Age": "Age", "BMI": "BMI", "Workout_Freq": "Workouts per week",
    "Avg_Steps": "Daily steps", "Monthly_Spend": "Monthly spending",
    "Stress_Level": "Stress level", "Sleep_Hours": "Sleep",
    "Diet_Quality": "Diet quality",
}
FEATURE_PHRASE = {
    "Age": "age", "BMI": "BMI", "Workout_Freq": "workout frequency",
    "Avg_Steps": "daily step count", "Monthly_Spend": "monthly spending",
    "Stress_Level": "stress level", "Sleep_Hours": "sleep time",
    "Diet_Quality": "diet quality",
}

# Range of each variable in the 500 training customers (used for the warning)
TRAIN_RANGE = {
    "Age": (20, 59), "BMI": (11.7, 38.7), "Workout_Freq": (0, 6),
    "Avg_Steps": (3001, 11984), "Monthly_Spend": (41, 259),
    "Stress_Level": (1, 9), "Sleep_Hours": (3.1, 10.0), "Diet_Quality": (1, 9),
}

# Example customers A to D from the assignment
EXAMPLES = {
    "A": dict(age=50, bmi=28.0, workout_freq=6, avg_steps=6638, monthly_spend=60, stress_level=3, sleep_hours=7.9, diet_quality=5),
    "B": dict(age=28, bmi=34.1, workout_freq=7, avg_steps=2000, monthly_spend=87, stress_level=3, sleep_hours=7.0, diet_quality=6),
    "C": dict(age=44, bmi=23.0, workout_freq=5, avg_steps=8000, monthly_spend=300, stress_level=5, sleep_hours=8.0, diet_quality=3),
    "D": dict(age=25, bmi=21.0, workout_freq=8, avg_steps=10000, monthly_spend=200, stress_level=7, sleep_hours=6.0, diet_quality=4),
}
DEFAULTS = dict(age=30, bmi=25.0, workout_freq=3, avg_steps=7000,
                monthly_spend=150, stress_level=5, sleep_hours=7.0, diet_quality=5)

for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


def load_values(values):
    for key, value in values.items():
        st.session_state[key] = value


# =====================================================
# 5. HELPER FUNCTIONS FOR THE INTERFACE
# =====================================================

def programme_icon(name):
    n = name.lower()
    rules = [("stress", "🧘"), ("mindful", "🧘"), ("nutrition", "🥗"), ("diet", "🥗"),
             ("sleep", "😴"), ("step", "👟"), ("walking", "👟"), ("workplace", "💼"),
             ("monitor", "📈"), ("beginner", "🌱"), ("community", "🤝"), ("group", "🤝"),
             ("preventive", "🩺"), ("maintenance", "🌿"), ("fitness", "🏋️"), ("exercise", "🏋️")]
    for word, icon in rules:
        if word in n:
            return icon
    return "✨"


def level(value, cuts):
    """cuts = [(upper_limit, label, css_class), ...] checked in order."""
    for limit, label, css in cuts:
        if value < limit:
            return label, css
    return cuts[-1][1], cuts[-1][2]


def snapshot_tiles(v):
    """Simple traffic-light summary of the customer's own numbers."""
    items = []
    bmi_l, bmi_c = level(v["BMI"], [(18.5, "Below healthy range", "okay"), (25, "Healthy range", "good"),
                                    (30, "Above healthy range", "okay"), (999, "High", "alert")])
    items.append(("BMI", f'{v["BMI"]:.1f}', bmi_l, bmi_c))
    w_l, w_c = level(v["Workout_Freq"], [(2, "Low", "alert"), (3, "Light", "okay"), (999, "Good", "good")])
    items.append(("Workouts", f'{int(v["Workout_Freq"])} days/week', w_l, w_c))
    s_l, s_c = level(v["Avg_Steps"], [(5000, "Low", "alert"), (7500, "Moderate", "okay"), (10 ** 9, "Good", "good")])
    items.append(("Daily steps", f'{int(v["Avg_Steps"]):,}', s_l, s_c))
    st_l, st_c = level(v["Stress_Level"], [(4, "Low", "good"), (7, "Moderate", "okay"), (99, "High", "alert")])
    items.append(("Stress", f'{int(v["Stress_Level"])} / 10', st_l, st_c))
    sl_l, sl_c = level(v["Sleep_Hours"], [(6, "Too short", "alert"), (7, "A bit short", "okay"),
                                          (9.01, "Good", "good"), (99, "Long", "okay")])
    items.append(("Sleep", f'{v["Sleep_Hours"]:.1f} hours', sl_l, sl_c))
    d_l, d_c = level(v["Diet_Quality"], [(4, "Poor", "alert"), (7, "Fair", "okay"), (99, "Good", "good")])
    items.append(("Diet quality", f'{int(v["Diet_Quality"])} / 10', d_l, d_c))
    return "".join(
        f'<div class="tile {c}"><div class="l">{l}</div><div class="v">{val}</div><div class="j">{j}</div></div>'
        for l, val, j, c in items)


def standout_traits(z):
    """Plain-language sentences about what is unusual for this customer."""
    pairs = sorted(zip(FEATURES, z), key=lambda p: -abs(p[1]))
    rows = []
    for name, value in pairs:
        if abs(value) < 0.5:
            continue
        strength = "much " if abs(value) >= 1.0 else ""
        direction = "higher" if value > 0 else "lower"
        css, arrow = ("up", "↑") if value > 0 else ("down", "↓")
        rows.append(f'<div class="trait"><div class="arrow {css}">{arrow}</div>'
                    f'<div>Your <b>{FEATURE_PHRASE[name]}</b> is {strength}{direction} than the average customer.</div></div>')
        if len(rows) == 3:
            break
    if not rows:
        rows.append('<div class="trait"><div class="arrow flat">=</div>'
                    '<div>Your profile is close to the average customer on every measure.</div></div>')
    return "".join(rows)


def render_map(weights, winner_xy):
    """The KSOM grid. Colour = cluster (x position). Pulsing dot = this customer."""
    m, n = weights.shape[0], weights.shape[1]
    if m * n > 400:
        return ""
    cells = []
    for j in range(n):
        for i in range(m):
            colour = MAP_COLOURS[i % len(MAP_COLOURS)]
            here = (i, j) == tuple(winner_xy)
            style = f"background:{colour}{'dd' if here else '40'};"
            if here:
                style += "border:3px solid #FFFFFF;"
            cells.append(f'<div class="som-cell" style="{style}">{"📍 You" if here else ""}</div>')
    grid = (f'<div class="som-map" style="grid-template-columns:repeat({m},1fr);">'
            + "".join(cells) + "</div>")
    legend = "".join(
        f'<span class="sw" style="background:{MAP_COLOURS[k % len(MAP_COLOURS)]}"></span>'
        f'{html.escape(cluster_information.get(k, {}).get("name", f"Cluster {k}"))}'
        for k in range(m))
    return grid + f'<div class="legend">{legend}</div>'


def render_comparison(z):
    rows = []
    for name, value in zip(FEATURES, z):
        v = float(np.clip(value, -3, 3))
        width = abs(v) / 3 * 50
        left = 50 if v >= 0 else 50 - width
        colour = "#8CC8FF" if v >= 0 else "#FFB27A"
        if abs(value) < 0.5:
            word = "about average"
        else:
            word = ("much " if abs(value) >= 1 else "") + ("higher" if value > 0 else "lower")
        rows.append(
            f'<div class="zrow"><div>{FEATURE_LABELS[name]}</div>'
            f'<div class="zbar"><div class="mid"></div>'
            f'<div class="fill" style="left:{left}%;width:{width}%;background:{colour}"></div></div>'
            f'<div class="zval">{word}</div></div>')
    return "".join(rows)


def card_head(icon, title, sub, bg):
    st.markdown(
        f'<div class="card-head"><div class="ic" style="background:{bg}">{icon}</div>'
        f'<div><div class="t">{title}</div><div class="s">{sub}</div></div></div>',
        unsafe_allow_html=True)


# =====================================================
# 6. HERO HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <div class="big">🏃‍♀️</div>
    <h1>Find your lifestyle group</h1>
    <p>Tell us about your daily habits. Our AI model (a Kohonen Self-Organizing Map)
       compares you with other customers and suggests wellness programmes that suit you.</p>
    <div class="steps">
        <span class="step"><b>1</b>Enter your details</span>
        <span class="step"><b>2</b>See your group</span>
        <span class="step"><b>3</b>Get programmes</span>
    </div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("📊 About the System")
    st.write("This system applies the KSOM neural network model "
             "to identify customer lifestyle groups.")
    st.divider()
    st.subheader("Lifestyle Variables")
    st.markdown("""
    - Age
    - BMI
    - Workout Frequency
    - Average Daily Steps
    - Monthly Spending
    - Stress Level
    - Sleep Hours
    - Diet Quality
    """)
    st.divider()
    st.caption("Developed as a Neural Networks Assignment.")


# =====================================================
# 7. STEP 1: INPUT (sliders, grouped by topic)
# =====================================================

st.markdown('<div class="section">Step 1 · Tell us about yourself</div>', unsafe_allow_html=True)
st.markdown('<div class="hint">Move the sliders. Your result updates instantly. '
            'Or try one of the example customers.</div>', unsafe_allow_html=True)

b = st.columns(5)
for col, name in zip(b[:4], EXAMPLES):
    col.button(f"Customer {name}", on_click=load_values, args=(EXAMPLES[name],), key=f"ex_{name}")
b[4].button("Reset", on_click=load_values, args=(DEFAULTS,), key="reset")

left, right = st.columns(2)

with left:
    with st.container(border=True):
        card_head("🧍", "About you", "Age and body measurements", "#E3EEFB")
        age = st.slider("Age (years)", 15, 80, key="age")
        bmi = st.slider("BMI", 10.0, 50.0, step=0.1, key="bmi",
                        help="Body Mass Index = weight (kg) divided by height (m) squared.")
    with st.container(border=True):
        card_head("👟", "Activity", "How much you move", "#E6F5EC")
        workout_freq = st.slider("Workout days per week", 0, 10, key="workout_freq")
        avg_steps = st.slider("Average daily steps", 0, 20000, step=100, key="avg_steps")

with right:
    with st.container(border=True):
        card_head("🧠", "Wellbeing", "Rest, mood and food", "#EFE8FB")
        stress_level = st.slider("Stress level (1 = calm, 10 = very stressed)", 1, 10, key="stress_level")
        sleep_hours = st.slider("Sleep per night (hours)", 2.0, 12.0, step=0.1, key="sleep_hours")
        diet_quality = st.slider("Diet quality (1 = poor, 10 = excellent)", 1, 10, key="diet_quality")
    with st.container(border=True):
        card_head("💳", "Spending", "Fitness services per month", "#FFF3D6")
        monthly_spend = st.slider("Monthly spending (RM)", 0, 400, step=1, key="monthly_spend")


# =====================================================
# 8. KSOM PREDICTION
# =====================================================

customer = {
    "Age": age, "BMI": bmi, "Workout_Freq": workout_freq, "Avg_Steps": avg_steps,
    "Monthly_Spend": monthly_spend, "Stress_Level": stress_level,
    "Sleep_Hours": sleep_hours, "Diet_Quality": diet_quality,
}

try:
    customer_data = pd.DataFrame([customer])

    # Scale input using the fitted StandardScaler
    customer_scaled = scaler.transform(customer_data)
    z = customer_scaled[0]

    # Find the winning KSOM neuron
    winner = som.winner(z)

    # Predicted cluster (same rule as the original code)
    cluster = winner[0]
    result = cluster_information[cluster]
    style = CLUSTER_STYLE.get(cluster, DEFAULT_STYLE)

    weights = som.get_weights()
    distance = float(np.linalg.norm(z - weights[winner[0], winner[1]]))
    outside = [FEATURE_LABELS[f] for f in FEATURES
               if not TRAIN_RANGE[f][0] <= customer[f] <= TRAIN_RANGE[f][1]]

    # ---------------- STEP 2: your group ----------------
    st.markdown('<div class="section">Step 2 · Your lifestyle group</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="result" style="background:linear-gradient(120deg,{style['colour']},{style['colour2']});">
        <div class="result-row">
            <div class="avatar">{style['icon']}</div>
            <div>
                <div class="kicker">YOU BELONG TO GROUP {cluster}</div>
                <div class="name">{html.escape(result['name'])}</div>
                <div class="desc">{html.escape(result['description'])}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if outside:
        st.markdown(
            '<div class="warn">⚠️ <b>Heads up:</b> your value for '
            + html.escape(", ".join(outside))
            + " is outside the range of the customers the model learned from, "
              "so this result is less certain.</div>",
            unsafe_allow_html=True)

    st.markdown('<div class="panel"><b>What stands out about you</b>'
                f'{standout_traits(z)}</div>', unsafe_allow_html=True)

    st.markdown('<div class="panel"><b>Your health snapshot</b>'
                '<div style="margin:8px 0" class="snap">'
                f'{snapshot_tiles(customer)}</div>'
                '<div class="hint" style="margin:6px 0 0">A simple guide only, not medical advice.</div></div>',
                unsafe_allow_html=True)

    # ---------------- STEP 3: programmes ----------------
    st.markdown('<div class="section">Step 3 · Programmes picked for you</div>', unsafe_allow_html=True)
    st.markdown('<div class="hint">Suggested for customers in your group.</div>', unsafe_allow_html=True)
    for i, programme in enumerate(result["programmes"], 1):
        st.markdown(
            f'<div class="prog"><div class="pi">{programme_icon(programme)}</div>'
            f'<div><div class="pn">{html.escape(programme)}</div>'
            f'<div class="ps">Recommendation {i} of {len(result["programmes"])}</div></div></div>',
            unsafe_allow_html=True)

    # ---------------- extras ----------------
    st.markdown('<div class="section">Explore more</div>', unsafe_allow_html=True)

    with st.expander("📈  How do you compare with the average customer?"):
        st.markdown(f'<div class="hint">Bars to the right of the line mean higher than average, '
                    f'to the left mean lower.</div>{render_comparison(z)}', unsafe_allow_html=True)

    map_html = render_map(weights, winner)
    if map_html:
        with st.expander("🗺️  Where are you on the map?"):
            st.markdown('<div class="hint">The model arranges all lifestyle types on a map. '
                        'Customers who look alike sit close together.</div>' + map_html,
                        unsafe_allow_html=True)

    with st.expander("ℹ️  How does this work?"):
        st.markdown("""
        1. Your numbers are converted to the same scale the model was trained on.
        2. The KSOM finds the map position (neuron) whose pattern is most similar to yours.
        3. That position belongs to a lifestyle group, and each group has suggested programmes.

        The suggestions describe the *average* member of the group, not you personally.
        Please speak to a coach or a health professional before changing your routine.
        """)

    with st.expander("🔧  Technical details"):
        st.write(f"Predicted cluster: **{cluster}**")
        st.write(f"Winning neuron: **({winner[0]}, {winner[1]})**")
        st.write(f"Distance to the winning neuron (standardised units): **{distance:.2f}**. "
                 "A smaller distance means a closer match.")

except Exception as e:
    st.error(f"Prediction error: {e}")


# =====================================================
# 9. FOOTER
# =====================================================

st.divider()
st.markdown(
    """
    <div style="text-align:center; color:#CFE2F8 !important; font-size:13px;">
        Customer Lifestyle Grouping System |
        Powered by Kohonen Self-Organizing Maps (KSOM)
    </div>
    """,
    unsafe_allow_html=True)