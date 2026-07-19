"""
European Bank — Customer Engagement & Retention Dashboard
-----------------------------------------------------------
Run locally in VS Code with:

    pip install streamlit pandas plotly openpyxl
    streamlit run app.py

Expects the source workbook at ./data/European_Bank.xlsx
(sheet "Data" holds the 10,000-row customer table).
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG + BLUE / WHITE THEME
# ────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="European Bank | Retention Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#0B2545"
DEEP_BLUE = "#134074"
BLUE = "#1B6CA8"
MID_BLUE = "#3E8EDE"
SKY_BLUE = "#8ECAE6"
PALE_BLUE = "#EAF3FB"
WHITE = "#FFFFFF"
GRID = "#D6E4F0"
RED_ACCENT = "#E4572E"  # reserved only for "churn / risk" highlights

BLUE_SEQUENCE = [NAVY, DEEP_BLUE, BLUE, MID_BLUE, SKY_BLUE]
CHURN_COLORS = {"Retained": BLUE, "Churned": RED_ACCENT}

PLOTLY_TEMPLATE = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="Segoe UI, Helvetica, Arial", color=NAVY, size=13),
        title=dict(font=dict(color=NAVY, size=17)),
        colorway=BLUE_SEQUENCE,
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
)

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: {PALE_BLUE}; }}
    section[data-testid="stSidebar"] {{
        background-color: {NAVY};
    }}
    /* Text sitting directly on the dark navy sidebar → light font */
    section[data-testid="stSidebar"] * {{ color: {WHITE} !important; }}
    /* ...but widget surfaces that render their OWN light background on top of
       the sidebar (dropdown menus, selected-tag chips, popovers) need dark
       text again, or it disappears against that light surface. */
    section[data-testid="stSidebar"] div[data-baseweb="select"] * {{
        color: {NAVY} !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="popover"] * {{
        color: {NAVY} !important;
    }}
    div[data-baseweb="popover"] {{ background-color: {WHITE}; }}
    section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
        background-color: {SKY_BLUE} !important;
    }}
    section[data-testid="stSidebar"] span[data-baseweb="tag"] * {{
        color: {NAVY} !important;
    }}
    h1, h2, h3 {{ color: {NAVY}; }}
    div[data-testid="stMetricValue"] {{ color: {NAVY}; }}
    div[data-testid="stMetric"] {{
        background-color: {WHITE};
        border: 1px solid {GRID};
        border-left: 6px solid {BLUE};
        border-radius: 10px;
        padding: 14px 16px;
        box-shadow: 0 1px 4px rgba(11, 37, 69, 0.08);
    }}
    div[data-testid="stMetricLabel"] {{ color: {DEEP_BLUE}; }}
    .quadrant-card {{
        background-color: {WHITE};
        border: 1px solid {GRID};
        border-radius: 12px;
        padding: 14px 18px 6px 18px;
        box-shadow: 0 1px 6px rgba(11, 37, 69, 0.07);
        margin-bottom: 18px;
    }}
    .quadrant-title {{
        color: {NAVY};
        font-size: 1.05rem;
        font-weight: 600;
        margin-bottom: 4px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ────────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ────────────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Data")
    df["ChurnLabel"] = df["Exited"].map({0: "Retained", 1: "Churned"})
    df["ActiveLabel"] = df["IsActiveMember"].map({0: "Inactive", 1: "Active"})
    df["CrCardLabel"] = df["HasCrCard"].map({0: "No Card", 1: "Has Card"})
    return df


DATA_PATH = "data/European_Bank.xlsx"
df = load_data(DATA_PATH)

# ────────────────────────────────────────────────────────────────────────────
# SIDEBAR FILTERS
# ────────────────────────────────────────────────────────────────────────────
st.sidebar.title("🏦 Filters")

geo_options = sorted(df["Geography"].unique())
geo_sel = st.sidebar.multiselect("Geography", geo_options, default=geo_options)

gender_options = sorted(df["Gender"].unique())
gender_sel = st.sidebar.multiselect("Gender", gender_options, default=gender_options)

age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
age_range = st.sidebar.slider("Age range", age_min, age_max, (age_min, age_max))

active_only = st.sidebar.radio(
    "Membership status", ["All", "Active only", "Inactive only"], index=0
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Data: European Bank customer table (10,000 rows). "
    "Use the filters above to slice every chart below."
)

mask = (
    df["Geography"].isin(geo_sel)
    & df["Gender"].isin(gender_sel)
    & df["Age"].between(age_range[0], age_range[1])
)
if active_only == "Active only":
    mask &= df["IsActiveMember"] == 1
elif active_only == "Inactive only":
    mask &= df["IsActiveMember"] == 0

fdf = df[mask].copy()

# ────────────────────────────────────────────────────────────────────────────
# HEADER + TOP-LINE KPIs
# ────────────────────────────────────────────────────────────────────────────
st.title("Customer Engagement & Product Utilization Analytics")
st.caption("Retention strategy dashboard · European Bank customer base")

total_customers = len(fdf)
churn_rate = fdf["Exited"].mean() * 100 if total_customers else 0
avg_balance = fdf["Balance"].mean() if total_customers else 0
active_pct = fdf["IsActiveMember"].mean() * 100 if total_customers else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Customers (filtered)", f"{total_customers:,}")
k2.metric("Churn Rate", f"{churn_rate:.1f}%")
k3.metric("Avg. Balance", f"€{avg_balance:,.0f}")
k4.metric("Active Members", f"{active_pct:.1f}%")

st.markdown("")

# ────────────────────────────────────────────────────────────────────────────
# 2x2 QUADRANT LAYOUT — each quadrant uses a different chart type
# ────────────────────────────────────────────────────────────────────────────
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)

# ---- Quadrant 1 (top-left): BAR — Churn rate by Geography -------------------
with row1_col1:
    st.markdown('<div class="quadrant-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="quadrant-title">Q1 · Churn Rate by Geography</div>',
        unsafe_allow_html=True,
    )
    geo_churn = (
        fdf.groupby("Geography")["Exited"].mean().mul(100).reset_index(name="ChurnRate")
        if total_customers
        else pd.DataFrame({"Geography": [], "ChurnRate": []})
    )
    fig1 = px.bar(
        geo_churn,
        x="Geography",
        y="ChurnRate",
        text=geo_churn["ChurnRate"].round(1).astype(str) + "%",
        color="Geography",
        color_discrete_sequence=BLUE_SEQUENCE,
    )
    fig1.update_traces(textposition="outside")
    fig1.update_layout(
        template=PLOTLY_TEMPLATE,
        showlegend=False,
        yaxis_title="Churn rate (%)",
        xaxis_title="",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig1, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---- Quadrant 2 (top-right): DONUT — Engagement segment mix -----------------
with row1_col2:
    st.markdown('<div class="quadrant-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="quadrant-title">Q2 · Engagement Segment Mix</div>',
        unsafe_allow_html=True,
    )
    seg_counts = (
        fdf["EngagementSegment"].value_counts().reset_index()
        if total_customers
        else pd.DataFrame({"EngagementSegment": [], "count": []})
    )
    seg_counts.columns = ["EngagementSegment", "Count"]
    fig2 = px.pie(
        seg_counts,
        names="EngagementSegment",
        values="Count",
        hole=0.55,
        color_discrete_sequence=BLUE_SEQUENCE,
    )
    fig2.update_traces(
        textinfo="percent+label",
        textposition="outside",   # keep labels off the dark wedges, on the white paper
        outsidetextfont=dict(color=NAVY),
        marker=dict(line=dict(color=WHITE, width=2)),
    )
    fig2.update_layout(
        template=PLOTLY_TEMPLATE,
        height=340,
        margin=dict(t=10, b=40, l=40, r=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3),
        showlegend=True,
    )
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---- Quadrant 3 (bottom-left): LINE — Churn rate by age group ---------------
with row2_col1:
    st.markdown('<div class="quadrant-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="quadrant-title">Q3 · Churn Rate by Age Group</div>',
        unsafe_allow_html=True,
    )
    age_order = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    age_churn = (
        fdf.groupby("AgeGroup")["Exited"].mean().mul(100).reindex(
            [a for a in age_order if a in fdf["AgeGroup"].unique()]
        ).reset_index(name="ChurnRate")
        if total_customers
        else pd.DataFrame({"AgeGroup": [], "ChurnRate": []})
    )
    fig3 = px.line(
        age_churn,
        x="AgeGroup",
        y="ChurnRate",
        markers=True,
    )
    fig3.update_traces(line_color=BLUE, marker=dict(size=9, color=DEEP_BLUE))
    fig3.update_layout(
        template=PLOTLY_TEMPLATE,
        yaxis_title="Churn rate (%)",
        xaxis_title="Age group",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ---- Quadrant 4 (bottom-right): BOX — Balance distribution by churn --------
with row2_col2:
    st.markdown('<div class="quadrant-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="quadrant-title">Q4 · Balance Distribution: Retained vs Churned</div>',
        unsafe_allow_html=True,
    )
    fig4 = px.box(
        fdf,
        x="ChurnLabel",
        y="Balance",
        color="ChurnLabel",
        color_discrete_map=CHURN_COLORS,
        points=False,
    )
    fig4.update_layout(
        template=PLOTLY_TEMPLATE,
        showlegend=False,
        xaxis_title="",
        yaxis_title="Balance (€)",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────────────────────
# BONUS ROW — full-width correlation heatmap (extra context, not a quadrant)
# ────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="quadrant-card">', unsafe_allow_html=True)
st.markdown(
    '<div class="quadrant-title">Correlation Snapshot — Key Numeric Drivers</div>',
    unsafe_allow_html=True,
)
num_cols = [
    "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
    "EstimatedSalary", "RelationshipStrengthIndex", "Exited",
]
if total_customers:
    corr = fdf[num_cols].corr()
    fig5 = px.imshow(
        corr,
        color_continuous_scale=[PALE_BLUE, SKY_BLUE, MID_BLUE, DEEP_BLUE, NAVY],
        aspect="auto",
        zmin=-1,
        zmax=1,
    )
    # Per-cell contrast: cells rendered dark (high on the pale→navy scale) get
    # white text; cells rendered light get navy text — so the number is
    # always readable against the square behind it.
    vmin, vmax = -1, 1
    annotations = []
    for row_label in corr.index:
        for col_label in corr.columns:
            val = corr.loc[row_label, col_label]
            norm = (val - vmin) / (vmax - vmin)  # 0 = palest, 1 = darkest (navy)
            text_color = WHITE if norm > 0.6 else NAVY
            annotations.append(
                dict(
                    x=col_label,
                    y=row_label,
                    text=f"{val:.2f}",
                    showarrow=False,
                    font=dict(color=text_color, size=12),
                )
            )
    fig5.update_layout(
        template=PLOTLY_TEMPLATE,
        height=420,
        margin=dict(t=10, b=10, l=10, r=10),
        annotations=annotations,
    )
    st.plotly_chart(fig5, use_container_width=True)
else:
    st.info("No rows match the current filters.")
st.markdown("</div>", unsafe_allow_html=True)

st.caption(
    "Built for the Customer Engagement & Product Utilization Analytics project · "
    "Retention Strategy dashboard"
)