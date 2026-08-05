"""
Customer Engagement & Product Utilization Analytics for Retention Strategy
Streamlit Dashboard
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Customer Engagement & Retention Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Data loading & feature engineering
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/European_Bank.csv")

    # Engagement profile classification
    def classify(row):
        if row["IsActiveMember"] == 1 and row["NumOfProducts"] >= 2:
            return "Active Engaged"
        if row["IsActiveMember"] == 0 and row["Balance"] > 100000:
            return "Inactive High-Balance"
        if row["IsActiveMember"] == 1 and row["NumOfProducts"] == 1:
            return "Active but Low-Product"
        if row["IsActiveMember"] == 0:
            return "Inactive Disengaged"
        return "Other"

    df["EngagementProfile"] = df.apply(classify, axis=1)

    # Relationship Strength Index (0-100): blends activity + product depth + tenure
    df["RelationshipStrengthIndex"] = (
        (df["IsActiveMember"] * 40)
        + (df["NumOfProducts"].clip(upper=3) / 3 * 40)
        + (df["Tenure"].clip(upper=10) / 10 * 20)
    ).round(1)

    df["SalaryBalanceMismatch"] = np.where(
        (df["Balance"] == 0) & (df["EstimatedSalary"] > df["EstimatedSalary"].median()),
        "High Salary / Zero Balance",
        "Normal",
    )

    return df


df = load_data()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.title("🔎 Filters")

geo_filter = st.sidebar.multiselect(
    "Geography", options=sorted(df["Geography"].unique()), default=list(df["Geography"].unique())
)
gender_filter = st.sidebar.multiselect(
    "Gender", options=sorted(df["Gender"].unique()), default=list(df["Gender"].unique())
)
active_filter = st.sidebar.selectbox(
    "Activity Status", options=["All", "Active Only", "Inactive Only"], index=0
)
product_range = st.sidebar.slider(
    "Number of Products", int(df["NumOfProducts"].min()), int(df["NumOfProducts"].max()),
    (int(df["NumOfProducts"].min()), int(df["NumOfProducts"].max()))
)
balance_range = st.sidebar.slider(
    "Balance Range (€)", float(df["Balance"].min()), float(df["Balance"].max()),
    (float(df["Balance"].min()), float(df["Balance"].max()))
)
salary_range = st.sidebar.slider(
    "Estimated Salary Range (€)", float(df["EstimatedSalary"].min()), float(df["EstimatedSalary"].max()),
    (float(df["EstimatedSalary"].min()), float(df["EstimatedSalary"].max()))
)
age_range = st.sidebar.slider(
    "Age Range", int(df["Age"].min()), int(df["Age"].max()),
    (int(df["Age"].min()), int(df["Age"].max()))
)

f = df[
    df["Geography"].isin(geo_filter)
    & df["Gender"].isin(gender_filter)
    & df["NumOfProducts"].between(*product_range)
    & df["Balance"].between(*balance_range)
    & df["EstimatedSalary"].between(*salary_range)
    & df["Age"].between(*age_range)
]
if active_filter == "Active Only":
    f = f[f["IsActiveMember"] == 1]
elif active_filter == "Inactive Only":
    f = f[f["IsActiveMember"] == 0]

st.sidebar.markdown("---")
st.sidebar.caption(f"**{len(f):,}** customers match current filters (of {len(df):,} total)")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🏦 Customer Engagement & Product Utilization Analytics")
st.caption("Retention strategy dashboard — behavior over demographics")

# ---------------------------------------------------------------------------
# KPI row
# ---------------------------------------------------------------------------
k1, k2, k3, k4, k5 = st.columns(5)

overall_churn = f["Exited"].mean() * 100 if len(f) else 0
active_churn = f.loc[f["IsActiveMember"] == 1, "Exited"].mean() * 100 if (f["IsActiveMember"] == 1).any() else 0
inactive_churn = f.loc[f["IsActiveMember"] == 0, "Exited"].mean() * 100 if (f["IsActiveMember"] == 0).any() else 0
single_product_churn = f.loc[f["NumOfProducts"] == 1, "Exited"].mean() * 100 if (f["NumOfProducts"] == 1).any() else 0
multi_product_churn = f.loc[f["NumOfProducts"] >= 2, "Exited"].mean() * 100 if (f["NumOfProducts"] >= 2).any() else 0

k1.metric("Overall Churn Rate", f"{overall_churn:.1f}%")
k2.metric("Active Member Churn", f"{active_churn:.1f}%")
k3.metric("Inactive Member Churn", f"{inactive_churn:.1f}%", delta=f"{active_churn-inactive_churn:.1f} pp vs active", delta_color="inverse")
k4.metric("Single-Product Churn", f"{single_product_churn:.1f}%")
k5.metric("Multi-Product Churn", f"{multi_product_churn:.1f}%", delta=f"{single_product_churn-multi_product_churn:.1f} pp vs single", delta_color="inverse")

st.markdown("---")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Engagement vs Churn",
    "🧩 Product Utilization",
    "💰 High-Value Disengaged",
    "🧮 Retention Strength Scoring",
])

# --- Tab 1: Engagement vs churn --------------------------------------------
with tab1:
    st.subheader("Engagement vs Churn Overview")
    c1, c2 = st.columns(2)

    with c1:
        eng = f.groupby("IsActiveMember")["Exited"].mean().reset_index()
        eng["IsActiveMember"] = eng["IsActiveMember"].map({0: "Inactive", 1: "Active"})
        fig = px.bar(eng, x="IsActiveMember", y="Exited", color="IsActiveMember",
                     labels={"Exited": "Churn Rate"}, title="Churn Rate: Active vs Inactive",
                     color_discrete_sequence=["#EF553B", "#00CC96"])
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        prof = f.groupby("EngagementProfile")["Exited"].agg(["mean", "count"]).reset_index()
        prof.columns = ["EngagementProfile", "ChurnRate", "Count"]
        fig2 = px.bar(prof.sort_values("ChurnRate"), x="ChurnRate", y="EngagementProfile",
                      orientation="h", title="Churn Rate by Engagement Profile",
                      labels={"ChurnRate": "Churn Rate"}, color="ChurnRate",
                      color_continuous_scale="RdYlGn_r")
        fig2.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Engagement Profile Breakdown")
    st.dataframe(
        prof.assign(ChurnRate=lambda d: (d["ChurnRate"] * 100).round(1).astype(str) + "%")
            .rename(columns={"ChurnRate": "Churn Rate", "Count": "# Customers"}),
        use_container_width=True, hide_index=True,
    )

# --- Tab 2: Product utilization --------------------------------------------
with tab2:
    st.subheader("Product Utilization Impact Analysis")
    c1, c2 = st.columns(2)

    with c1:
        pnum = f.groupby("NumOfProducts")["Exited"].agg(["mean", "count"]).reset_index()
        pnum.columns = ["NumOfProducts", "ChurnRate", "Count"]
        fig3 = px.bar(pnum, x="NumOfProducts", y="ChurnRate", text="Count",
                      title="Churn Rate by Number of Products",
                      labels={"ChurnRate": "Churn Rate", "NumOfProducts": "# Products"},
                      color="ChurnRate", color_continuous_scale="RdYlGn_r")
        fig3.update_yaxes(tickformat=".0%")
        fig3.update_traces(texttemplate="n=%{text}", textposition="outside")
        st.plotly_chart(fig3, use_container_width=True)

    with c2:
        f["ProductTier"] = np.where(f["NumOfProducts"] == 1, "Single-Product", "Multi-Product")
        tier = f.groupby("ProductTier")["Exited"].mean().reset_index()
        fig4 = px.pie(tier, names="ProductTier", values="Exited", title="Relative Churn Share: Single vs Multi-Product",
                      color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Credit Card Ownership vs Retention")
    cc = f.groupby("HasCrCard")["Exited"].mean().reset_index()
    cc["HasCrCard"] = cc["HasCrCard"].map({0: "No Card", 1: "Has Card"})
    fig5 = px.bar(cc, x="HasCrCard", y="Exited", color="HasCrCard",
                  labels={"Exited": "Churn Rate"}, title="Credit Card Ownership vs Churn")
    fig5.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig5, use_container_width=True)

# --- Tab 3: High-value disengaged detector ----------------------------------
with tab3:
    st.subheader("High-Value Disengaged Customer Detector")
    st.markdown("Customers with **high balance** but **low engagement** represent the highest silent-churn risk.")

    balance_threshold = st.slider("Balance threshold (€) for 'high value'", 0, int(df["Balance"].max()), 100000, step=5000)

    at_risk = f[(f["Balance"] >= balance_threshold) & (f["IsActiveMember"] == 0)]
    st.metric("At-Risk Premium Customers (this filter)", f"{len(at_risk):,}")
    if len(at_risk):
        st.metric("Churn Rate Among These Customers", f"{at_risk['Exited'].mean()*100:.1f}%")

    c1, c2 = st.columns(2)
    with c1:
        scatter = f.sample(min(2000, len(f)), random_state=42) if len(f) else f
        fig6 = px.scatter(scatter, x="Balance", y="EstimatedSalary", color="IsActiveMember",
                           symbol="Exited", title="Balance vs Salary (colored by activity)",
                           labels={"IsActiveMember": "Active"},
                           color_continuous_scale="RdYlGn")
        fig6.add_vline(x=balance_threshold, line_dash="dash", line_color="red")
        st.plotly_chart(fig6, use_container_width=True)

    with c2:
        st.dataframe(
            at_risk[["CustomerId", "Surname", "Geography", "Balance", "EstimatedSalary",
                     "NumOfProducts", "Tenure", "Exited"]].sort_values("Balance", ascending=False).head(50),
            use_container_width=True, hide_index=True,
        )

    st.subheader("Salary–Balance Mismatch Detection")
    mismatch = f.groupby("SalaryBalanceMismatch")["Exited"].agg(["mean", "count"]).reset_index()
    mismatch.columns = ["Segment", "ChurnRate", "Count"]
    st.dataframe(
        mismatch.assign(ChurnRate=lambda d: (d["ChurnRate"] * 100).round(1).astype(str) + "%"),
        use_container_width=True, hide_index=True,
    )

# --- Tab 4: Retention strength scoring --------------------------------------
with tab4:
    st.subheader("Retention Strength Scoring")
    st.markdown(
        "**Relationship Strength Index (0–100)** blends activity status, product depth, and tenure "
        "into a single 'stickiness' score."
    )

    fig7 = px.histogram(f, x="RelationshipStrengthIndex", color="Exited", nbins=20, barmode="overlay",
                         title="Distribution of Relationship Strength Index by Churn Outcome",
                         labels={"Exited": "Churned"}, opacity=0.7)
    st.plotly_chart(fig7, use_container_width=True)

    bins = pd.cut(f["RelationshipStrengthIndex"], bins=[0, 25, 50, 75, 100],
                   labels=["0-25 (Weak)", "25-50 (Fragile)", "50-75 (Solid)", "75-100 (Sticky)"])
    tier_churn = f.groupby(bins, observed=True)["Exited"].agg(["mean", "count"]).reset_index()
    tier_churn.columns = ["Strength Tier", "ChurnRate", "Count"]
    fig8 = px.bar(tier_churn, x="Strength Tier", y="ChurnRate", text="Count",
                  title="Churn Rate by Relationship Strength Tier",
                  labels={"ChurnRate": "Churn Rate"}, color="ChurnRate", color_continuous_scale="RdYlGn_r")
    fig8.update_yaxes(tickformat=".0%")
    fig8.update_traces(texttemplate="n=%{text}", textposition="outside")
    st.plotly_chart(fig8, use_container_width=True)

    st.caption(
        "Interpretation: customers scoring below 25 churn at a substantially higher rate than "
        "those above 75, confirming that engagement depth — not balance alone — drives retention."
    )

st.markdown("---")
st.caption("Data: European Bank customer dataset (10,000 records) · Dashboard built with Streamlit")
