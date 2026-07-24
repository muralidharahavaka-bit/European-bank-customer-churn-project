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
# PAGE CONFIG + GREEN / WHITE THEME
# ────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="European Bank | Retention Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DARK_GREEN = "#0B3D24"
FOREST_GREEN = "#146B3A"
GREEN = "#2E9E4F"
MINT_GREEN = "#7FCB9C"
PALE_GREEN = "#EAF7EE"
WHITE = "#FFFFFF"
GRID = "#D7ECDD"
RED_ACCENT = "#D7263D"  # reserved only for "churn / risk" highlights

GREEN_SEQUENCE = [DARK_GREEN, FOREST_GREEN, GREEN, MINT_GREEN, PALE_GREEN]
CHURN_COLORS = {"Retained": GREEN, "Churned": RED_ACCENT}

PLOTLY_TEMPLATE = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="Segoe UI, Helvetica, Arial", color=DARK_GREEN, size=13),
        title=dict(font=dict(color=DARK_GREEN, size=17)),
        colorway=GREEN_SEQUENCE,
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
)

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: {PALE_GREEN}; }}
    section[data-testid="stSidebar"] {{
        background-color: {DARK_GREEN};
    }}
    section[data-testid="stSidebar"] * {{ color: {WHITE} !important; }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] * {{
        color: {DARK_GREEN} !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="popover"] * {{
        color: {DARK_GREEN} !important;
    }}
    div[data-baseweb="popover"] {{ background-color: {WHITE}; }}
    section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
        background-color: {MINT_GREEN} !important;
    }}
    section[data-testid="stSidebar"] span[data-baseweb="tag"] * {{
        color: {DARK_GREEN} !important;
    }}
    h1, h2, h3 {{ color: {DARK_GREEN}; }}
    div[data-testid="stMetricValue"] {{ color: {DARK_GREEN}; }}
    div[data-testid="stMetric"] {{
        background-color: {WHITE};
        border: 1px solid {GRID};
        border-left: 6px solid {GREEN};
        border-radius: 10px;
        padding: 14px 16px;
        box-shadow: 0 1px 4px rgba(11, 61, 36, 0.08);
    }}
    div[data-testid="stMetricLabel"] {{ color: {FOREST_GREEN}; }}
    .quadrant-card {{
        background-color: {WHITE};
        border: 1px solid {GRID};
        border-radius: 12px;
        padding: 14px 18px 6px 18px;
        box-shadow: 0 1px 6px rgba(11, 61, 36, 0.07);
        margin-bottom: 18px;
    }}
    .quadrant-title {{
        color: {DARK_GREEN};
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


def chart_card(title):
    """Context-manager-style helper that opens/closes the card wrapper div."""
    st.markdown('<div class="quadrant-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="quadrant-title">{title}</div>', unsafe_allow_html=True)


def end_card():
    st.markdown("</div>", unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# ROW 1 — Engagement vs Churn Overview
# ────────────────────────────────────────────────────────────────────────────
row1_col1, row1_col2 = st.columns(2)

# ---- Chart 1: BAR — Churn rate by Engagement Segment ------------------------
with row1_col1:
    chart_card("Chart 1 · Churn Rate by Engagement Segment")
    seg_churn = (
        fdf.groupby("EngagementSegment")["Exited"].mean().mul(100).reset_index(name="ChurnRate")
        if total_customers
        else pd.DataFrame({"EngagementSegment": [], "ChurnRate": []})
    )
    fig1 = px.bar(
        seg_churn,
        x="EngagementSegment",
        y="ChurnRate",
        text=seg_churn["ChurnRate"].round(1).astype(str) + "%",
        color="EngagementSegment",
        color_discrete_sequence=GREEN_SEQUENCE,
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
    end_card()

# ---- Chart 2: DONUT — Engagement segment mix -------------------------------
with row1_col2:
    chart_card("Chart 2 · Engagement Segment Mix")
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
        color_discrete_sequence=GREEN_SEQUENCE,
    )
    fig2.update_traces(
        textinfo="percent+label",
        textposition="outside",
        outsidetextfont=dict(color=DARK_GREEN),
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
    end_card()

# ────────────────────────────────────────────────────────────────────────────
# ROW 2 — Product Utilization Analysis
# ────────────────────────────────────────────────────────────────────────────
row2_col1, row2_col2 = st.columns(2)

# ---- Chart 3: BAR — Churn rate by Number of Products -----------------------
with row2_col1:
    chart_card("Chart 3 · Churn Rate by Number of Products")
    prod_churn = (
        fdf.groupby("NumOfProducts")["Exited"].mean().mul(100).reset_index(name="ChurnRate")
        if total_customers
        else pd.DataFrame({"NumOfProducts": [], "ChurnRate": []})
    )
    fig3 = px.bar(
        prod_churn,
        x="NumOfProducts",
        y="ChurnRate",
        text=prod_churn["ChurnRate"].round(1).astype(str) + "%",
        color_discrete_sequence=[GREEN],
    )
    fig3.update_traces(textposition="outside")
    fig3.update_layout(
        template=PLOTLY_TEMPLATE,
        showlegend=False,
        yaxis_title="Churn rate (%)",
        xaxis_title="Number of products",
        xaxis=dict(tickmode="linear"),
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig3, use_container_width=True)
    end_card()

# ---- Chart 4: GROUPED BAR — Single vs Multi-product retention -------------
with row2_col2:
    chart_card("Chart 4 · Single vs Multi-Product Retention")
    tier_mix = (
        fdf.groupby(["ProductTier", "ChurnLabel"]).size().reset_index(name="Count")
        if total_customers
        else pd.DataFrame({"ProductTier": [], "ChurnLabel": [], "Count": []})
    )
    fig4 = px.bar(
        tier_mix,
        x="ProductTier",
        y="Count",
        color="ChurnLabel",
        barmode="group",
        color_discrete_map=CHURN_COLORS,
    )
    fig4.update_layout(
        template=PLOTLY_TEMPLATE,
        yaxis_title="Number of customers",
        xaxis_title="",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
        legend_title_text="",
    )
    st.plotly_chart(fig4, use_container_width=True)
    end_card()

# ────────────────────────────────────────────────────────────────────────────
# ROW 3 — Financial Commitment vs Engagement
# ────────────────────────────────────────────────────────────────────────────
row3_col1, row3_col2 = st.columns(2)

# ---- Chart 5: SCATTER — Balance vs Salary, colored by churn ----------------
with row3_col1:
    chart_card("Chart 5 · Balance vs Salary (Mismatch Detection)")
    if total_customers:
        sample = fdf.sample(min(2000, total_customers), random_state=42)
        fig5 = px.scatter(
            sample,
            x="EstimatedSalary",
            y="Balance",
            color="ChurnLabel",
            color_discrete_map=CHURN_COLORS,
            opacity=0.55,
        )
        fig5.update_traces(marker=dict(size=6))
    else:
        fig5 = px.scatter(pd.DataFrame({"EstimatedSalary": [], "Balance": []}))
    fig5.update_layout(
        template=PLOTLY_TEMPLATE,
        xaxis_title="Estimated salary (€)",
        yaxis_title="Balance (€)",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
        legend_title_text="",
    )
    st.plotly_chart(fig5, use_container_width=True)
    end_card()

# ---- Chart 6: BOX — Balance distribution by churn status -------------------
with row3_col2:
    chart_card("Chart 6 · Balance Distribution: Retained vs Churned")
    fig6 = px.box(
        fdf,
        x="ChurnLabel",
        y="Balance",
        color="ChurnLabel",
        color_discrete_map=CHURN_COLORS,
        points=False,
    )
    fig6.update_layout(
        template=PLOTLY_TEMPLATE,
        showlegend=False,
        xaxis_title="",
        yaxis_title="Balance (€)",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig6, use_container_width=True)
    end_card()

# ────────────────────────────────────────────────────────────────────────────
# ROW 4 — Retention Strength Assessment
# ────────────────────────────────────────────────────────────────────────────
row4_col1, row4_col2 = st.columns(2)

# ---- Chart 7: LINE — Churn rate by Age Group -------------------------------
with row4_col1:
    chart_card("Chart 7 · Churn Rate by Age Group")
    age_order = ["18-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    age_churn = (
        fdf.groupby("AgeGroup")["Exited"].mean().mul(100).reindex(
            [a for a in age_order if a in fdf["AgeGroup"].unique()]
        ).reset_index(name="ChurnRate")
        if total_customers
        else pd.DataFrame({"AgeGroup": [], "ChurnRate": []})
    )
    fig7 = px.line(
        age_churn,
        x="AgeGroup",
        y="ChurnRate",
        markers=True,
    )
    fig7.update_traces(line_color=RED_ACCENT, marker=dict(size=9, color=FOREST_GREEN))
    fig7.update_layout(
        template=PLOTLY_TEMPLATE,
        yaxis_title="Churn rate (%)",
        xaxis_title="Age group",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig7, use_container_width=True)
    end_card()

# ---- Chart 8: HISTOGRAM — Relationship Strength Index by churn status ------
with row4_col2:
    chart_card("Chart 8 · Relationship Strength Index by Churn Status")
    fig8 = px.histogram(
        fdf,
        x="RelationshipStrengthIndex",
        color="ChurnLabel",
        color_discrete_map=CHURN_COLORS,
        barmode="overlay",
        nbins=30,
        opacity=0.65,
    )
    fig8.update_layout(
        template=PLOTLY_TEMPLATE,
        xaxis_title="Relationship strength index",
        yaxis_title="Number of customers",
        height=340,
        margin=dict(t=10, b=10, l=10, r=10),
        legend_title_text="",
    )
    st.plotly_chart(fig8, use_container_width=True)
    end_card()

# ────────────────────────────────────────────────────────────────────────────
# BONUS ROW — full-width correlation heatmap (extra context)
# ────────────────────────────────────────────────────────────────────────────
chart_card("Chart 9 · Correlation Snapshot — Key Numeric Drivers")
num_cols = [
    "CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
    "EstimatedSalary", "RelationshipStrengthIndex", "Exited",
]
if total_customers:
    corr = fdf[num_cols].corr()
    fig9 = px.imshow(
        corr,
        color_continuous_scale=[RED_ACCENT, WHITE, GREEN],
        aspect="auto",
        zmin=-1,
        zmax=1,
    )
    annotations = []
    for row_label in corr.index:
        for col_label in corr.columns:
            val = corr.loc[row_label, col_label]
            text_color = WHITE if abs(val) > 0.55 else DARK_GREEN
            annotations.append(
                dict(
                    x=col_label,
                    y=row_label,
                    text=f"{val:.2f}",
                    showarrow=False,
                    font=dict(color=text_color, size=12),
                )
            )
    fig9.update_layout(
        template=PLOTLY_TEMPLATE,
        height=420,
        margin=dict(t=10, b=10, l=10, r=10),
        annotations=annotations,
    )
    st.plotly_chart(fig9, use_container_width=True)
else:
    st.info("No rows match the current filters.")
end_card()

st.caption(
    "Built for the Customer Engagement & Product Utilization Analytics project · "
    "Retention Strategy dashboard"
)
