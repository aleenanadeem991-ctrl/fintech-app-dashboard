
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SmartInvest Robo Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
h1 {
    color: #12345a;
}
h2, h3 {
    color: #234b70;
}
.stMetric {
    background-color: white;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e5eaf0;
}
div[data-testid="stSidebar"] {
    background-color: #eef3f8;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# APPLICATION TITLE
# --------------------------------------------------

st.title("📈 SmartInvest Robo Advisor")
st.markdown(
    "### Intelligent Investment Planning & Portfolio Management"
)

st.write(
    "Build an investment portfolio based on your financial "
    "goals, risk tolerance, and investment horizon."
)

st.divider()


# --------------------------------------------------
# ASSET CLASS DATA
# --------------------------------------------------

ASSETS = {
    "Stocks": {
        "return": 0.11,
        "volatility": 0.20,
        "color": "#2471A3"
    },
    "Bonds": {
        "return": 0.07,
        "volatility": 0.07,
        "color": "#28B463"
    },
    "Gold": {
        "return": 0.08,
        "volatility": 0.15,
        "color": "#F1C40F"
    },
    "Cash": {
        "return": 0.04,
        "volatility": 0.01,
        "color": "#95A5A6"
    }
}

ALLOCATIONS = {
    "Conservative": {
        "Stocks": 20,
        "Bonds": 50,
        "Gold": 15,
        "Cash": 15
    },
    "Moderate": {
        "Stocks": 45,
        "Bonds": 30,
        "Gold": 15,
        "Cash": 10
    },
    "Aggressive": {
        "Stocks": 70,
        "Bonds": 15,
        "Gold": 10,
        "Cash": 5
    }
}


# --------------------------------------------------
# SIDEBAR: INVESTOR PROFILE
# --------------------------------------------------

st.sidebar.title("👤 Investor Profile")

investor_name = st.sidebar.text_input(
    "Investor Name",
    value="Investor"
)

currency = st.sidebar.selectbox(
    "Currency",
    ["USD", "PKR", "GBP", "EUR", "AED", "INR"]
)

investment_amount = st.sidebar.number_input(
    "Investment Amount",
    min_value=100.0,
    value=10000.0,
    step=500.0
)

investment_years = st.sidebar.slider(
    "Investment Horizon (Years)",
    min_value=1,
    max_value=30,
    value=10
)

monthly_contribution = st.sidebar.number_input(
    "Monthly Investment",
    min_value=0.0,
    value=0.0,
    step=100.0
)

st.sidebar.divider()

st.sidebar.subheader("Risk Assessment")

age = st.sidebar.slider(
    "Your Age",
    min_value=18,
    max_value=80,
    value=30
)

risk_tolerance = st.sidebar.select_slider(
    "How comfortable are you with investment risk?",
    options=[
        "Very Low",
        "Low",
        "Medium",
        "High",
        "Very High"
    ],
    value="Medium"
)

investment_experience = st.sidebar.selectbox(
    "Investment Experience",
    [
        "Beginner",
        "Intermediate",
        "Experienced"
    ]
)

financial_goal = st.sidebar.selectbox(
    "Primary Financial Goal",
    [
        "Capital Preservation",
        "Regular Income",
        "Long-Term Growth",
        "Wealth Creation",
        "Retirement Planning"
    ]
)


# --------------------------------------------------
# RISK PROFILING ENGINE
# --------------------------------------------------

risk_scores = {
    "Very Low": 1,
    "Low": 2,
    "Medium": 3,
    "High": 4,
    "Very High": 5
}

experience_scores = {
    "Beginner": 1,
    "Intermediate": 2,
    "Experienced": 3
}

risk_score = risk_scores[risk_tolerance]

# Investment horizon adjustment
if investment_years >= 10:
    risk_score += 0.5
elif investment_years <= 3:
    risk_score -= 0.5

# Age adjustment
if age >= 60:
    risk_score -= 0.5

risk_score = max(1, min(5, risk_score))

if risk_score < 2:
    risk_category = "Conservative"
elif risk_score < 3.5:
    risk_category = "Moderate"
else:
    risk_category = "Aggressive"


# --------------------------------------------------
# PORTFOLIO ALLOCATION
# --------------------------------------------------

allocation = ALLOCATIONS[risk_category]

portfolio_data = []

for asset, percentage in allocation.items():

    amount = investment_amount * percentage / 100

    portfolio_data.append({
        "Asset": asset,
        "Allocation (%)": percentage,
        "Investment Amount": amount,
        "Expected Return (%)": ASSETS[asset]["return"] * 100,
        "Volatility (%)": ASSETS[asset]["volatility"] * 100
    })

portfolio_df = pd.DataFrame(portfolio_data)


# --------------------------------------------------
# EXPECTED PORTFOLIO RETURN
# --------------------------------------------------

expected_return = sum(
    allocation[asset] / 100 * ASSETS[asset]["return"]
    for asset in allocation
)

expected_volatility = np.sqrt(
    sum(
        (allocation[asset] / 100) ** 2
        * ASSETS[asset]["volatility"] ** 2
        for asset in allocation
    )
)

expected_annual_income = investment_amount * expected_return

# --------------------------------------------------
# INVESTMENT PROJECTION
# --------------------------------------------------

years = np.arange(0, investment_years + 1)

base_values = []
optimistic_values = []
pessimistic_values = []

for year in years:

    base = (
        investment_amount * (1 + expected_return) ** year
        +
        monthly_contribution * 12 *
        (
            ((1 + expected_return) ** year - 1)
            / expected_return
            if expected_return != 0 else year
        )
    )

    optimistic_rate = expected_return + expected_volatility * 0.5
    pessimistic_rate = max(
        -0.95,
        expected_return - expected_volatility * 0.5
    )

    optimistic = (
        investment_amount * (1 + optimistic_rate) ** year
        +
        monthly_contribution * 12 *
        (
            ((1 + optimistic_rate) ** year - 1)
            / optimistic_rate
            if optimistic_rate != 0 else year
        )
    )

    pessimistic = (
        investment_amount * (1 + pessimistic_rate) ** year
        +
        monthly_contribution * 12 *
        (
            ((1 + pessimistic_rate) ** year - 1)
            / pessimistic_rate
            if pessimistic_rate != 0 else year
        )
    )

    base_values.append(base)
    optimistic_values.append(optimistic)
    pessimistic_values.append(pessimistic)

projection_df = pd.DataFrame({
    "Year": years,
    "Expected Scenario": base_values,
    "Optimistic Scenario": optimistic_values,
    "Pessimistic Scenario": pessimistic_values
})


# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

st.header("📊 Investment Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Investment Capital",
    f"{currency} {investment_amount:,.2f}"
)

col2.metric(
    "Risk Profile",
    risk_category
)

col3.metric(
    "Expected Annual Return",
    f"{expected_return * 100:.2f}%"
)

col4.metric(
    "Expected Annual Income",
    f"{currency} {expected_annual_income:,.2f}"
)

st.divider()


# --------------------------------------------------
# INVESTOR PROFILE SUMMARY
# --------------------------------------------------

st.header("👤 Investor Assessment")

c1, c2 = st.columns(2)

with c1:
    st.subheader("Investor Information")

    st.write(f"**Name:** {investor_name}")
    st.write(f"**Age:** {age}")
    st.write(f"**Investment Experience:** {investment_experience}")
    st.write(f"**Financial Goal:** {financial_goal}")
    st.write(f"**Investment Horizon:** {investment_years} years")

with c2:
    st.subheader("Risk Assessment")

    st.metric(
        "Risk Score",
        f"{risk_score:.1f} / 5"
    )

    st.success(
        f"Recommended Risk Category: {risk_category}"
    )

    st.write(
        f"**Risk Tolerance:** {risk_tolerance}"
    )

    st.write(
        f"**Estimated Portfolio Volatility:** "
        f"{expected_volatility * 100:.2f}%"
    )

st.divider()


# --------------------------------------------------
# PORTFOLIO ALLOCATION
# --------------------------------------------------

st.header("💼 Recommended Investment Portfolio")

col1, col2 = st.columns(2)

with col1:

    fig_pie = px.pie(
        portfolio_df,
        values="Allocation (%)",
        names="Asset",
        hole=0.45,
        title="Portfolio Asset Allocation",
        color="Asset",
        color_discrete_map={
            asset: ASSETS[asset]["color"]
            for asset in ASSETS
        }
    )

    fig_pie.update_traces(
        textinfo="percent+label"
    )

    st.plotly_chart(
        fig_pie,
        use_container_width=True
    )

with col2:

    fig_bar = px.bar(
        portfolio_df,
        x="Asset",
        y="Investment Amount",
        color="Asset",
        title="Investment Distribution",
        text_auto=".2s",
        color_discrete_map={
            asset: ASSETS[asset]["color"]
            for asset in ASSETS
        }
    )

    fig_bar.update_layout(
        yaxis_title=f"Investment Amount ({currency})"
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True
    )


# --------------------------------------------------
# PORTFOLIO TABLE
# --------------------------------------------------

st.subheader("Portfolio Allocation Details")

display_df = portfolio_df.copy()

display_df["Investment Amount"] = (
    display_df["Investment Amount"].map(
        lambda x: f"{currency} {x:,.2f}"
    )
)

display_df["Expected Return (%)"] = (
    display_df["Expected Return (%)"].map(
        lambda x: f"{x:.2f}%"
    )
)

display_df["Volatility (%)"] = (
    display_df["Volatility (%)"].map(
        lambda x: f"{x:.2f}%"
    )
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# INVESTMENT GROWTH PROJECTION
# --------------------------------------------------

st.header("📈 Future Investment Growth")

st.write(
    "Estimated portfolio value based on different annual "
    "return assumptions."
)

fig_growth = go.Figure()

fig_growth.add_trace(
    go.Scatter(
        x=projection_df["Year"],
        y=projection_df["Expected Scenario"],
        mode="lines+markers",
        name="Expected Scenario",
        line=dict(color="#2471A3", width=3)
    )
)

fig_growth.add_trace(
    go.Scatter(
        x=projection_df["Year"],
        y=projection_df["Optimistic Scenario"],
        mode="lines",
        name="Optimistic Scenario",
        line=dict(color="#28B463", dash="dash")
    )
)

fig_growth.add_trace(
    go.Scatter(
        x=projection_df["Year"],
        y=projection_df["Pessimistic Scenario"],
        mode="lines",
        name="Pessimistic Scenario",
        line=dict(color="#E74C3C", dash="dash")
    )
)

fig_growth.update_layout(
    xaxis_title="Investment Period (Years)",
    yaxis_title=f"Portfolio Value ({currency})",
    hovermode="x unified",
    legend_title="Projection"
)

st.plotly_chart(
    fig_growth,
    use_container_width=True
)

final_value = base_values[-1]

total_invested = (
    investment_amount
    + monthly_contribution * 12 * investment_years
)

estimated_profit = final_value - total_invested

m1, m2, m3 = st.columns(3)

m1.metric(
    "Projected Portfolio Value",
    f"{currency} {final_value:,.2f}"
)

m2.metric(
    "Total Contributions",
    f"{currency} {total_invested:,.2f}"
)

m3.metric(
    "Estimated Investment Gain",
    f"{currency} {estimated_profit:,.2f}"
)

st.divider()


# --------------------------------------------------
# INVESTMENT RECOMMENDATIONS
# --------------------------------------------------

st.header("💡 Robo Advisor Recommendations")

recommendations = {
    "Conservative": [
        "Prioritize capital preservation.",
        "Maintain a relatively high allocation to bonds.",
        "Consider diversified, high-quality fixed-income investments.",
        "Keep sufficient liquid reserves."
    ],

    "Moderate": [
        "Maintain a balanced portfolio of stocks and bonds.",
        "Diversify across different asset classes.",
        "Reinvest returns for long-term growth.",
        "Review portfolio allocation periodically."
    ],

    "Aggressive": [
        "Focus on long-term capital appreciation.",
        "Consider diversified equity exposure.",
        "Be prepared for significant market fluctuations.",
        "Avoid reacting emotionally to short-term market movements."
    ]
}

for recommendation in recommendations[risk_category]:
    st.markdown(f"- {recommendation}")

if financial_goal == "Retirement Planning":
    st.info(
        "Consider reviewing retirement income requirements, "
        "inflation, and withdrawal strategies."
    )

elif financial_goal == "Regular Income":
    st.info(
        "Consider income-generating investments and "
        "the sustainability of distributions."
    )

elif financial_goal == "Capital Preservation":
    st.info(
        "Capital protection and liquidity should remain "
        "important considerations."
    )


# --------------------------------------------------
# DOWNLOAD REPORT
# --------------------------------------------------

st.header("📥 Download Investment Report")

report_df = portfolio_df.copy()

report_df["Investor"] = investor_name
report_df["Currency"] = currency
report_df["Risk Profile"] = risk_category
report_df["Investment Horizon"] = investment_years

csv_data = report_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Portfolio Report (CSV)",
    data=csv_data,
    file_name="SmartInvest_Portfolio_Report.csv",
    mime="text/csv"
)

projection_csv = projection_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Growth Projection (CSV)",
    data=projection_csv,
    file_name="SmartInvest_Growth_Projection.csv",
    mime="text/csv"
)


# --------------------------------------------------
# DISCLAIMER
# --------------------------------------------------

st.divider()

st.subheader("⚠️ Investment Disclaimer")

st.warning("""
SmartInvest Robo Advisor is an educational and illustrative
investment planning application.

The projected returns, asset allocations, and risk estimates
are based on simplified assumptions and are not guarantees
of future performance.

The application does not provide personalized regulated
financial advice, execute trades, or access live market prices.

Actual investment returns may differ substantially.
Investors should independently evaluate their financial
circumstances and consult a qualified financial professional
before making investment decisions.
""")

st.caption(
    "SmartInvest Robo Advisor | Built with Python and Streamlit"
)

