
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from azure.storage.blob import ContainerClient
from io import BytesIO

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Cloud Cost Optimization Engine",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0e1525;
        color: #ffffff;
    }

    [data-testid="stSidebar"] {
        background-color: #111c30;
    }

    [data-testid="stMetric"] {
        background-color: #1b263b;
        border: 1px solid #334155;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #60a5fa;
    }

    h1, h2, h3 {
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# AZURE DATA INTEGRATION
# --------------------------------------------------

required_files = [
    "cloud_cost_recommendations.csv",
    "department_savings.csv",
    "engine_validation.csv",
    "monthly_cost_analysis.csv",
    "priority_summary.csv",
    "resource_cost_ranking.csv",
    "savings_summary.csv",
    "service_savings.csv",
    "top_optimization_opportunities.csv"
]

@st.cache_data(ttl=300, show_spinner=False)
def load_azure_data(sas_url):

    datasets = {}

    with ContainerClient.from_container_url(sas_url) as client:

        for filename in required_files:

            blob = client.get_blob_client(filename)

            content = blob.download_blob().readall()

            datasets[filename] = pd.read_csv(
                BytesIO(content)
            )

    return datasets


# --------------------------------------------------
# HEADER AND AUTHENTICATION
# --------------------------------------------------

st.title("☁️ Cloud Cost Optimization Engine")

st.caption(
    "Microsoft Azure | Cloud Analytics | FinOps | "
    "Resource Optimization"
)

sas_url = os.getenv("AZURE_RESULTS_SAS_URL", "")

if not sas_url:
    st.warning("Azure authentication is not configured.")
    st.stop()

try:
    with st.spinner("Retrieving datasets from Azure..."):
        datasets = load_azure_data(sas_url)

except Exception:
    st.error(
        "Unable to retrieve Azure datasets. "
        "Check the SAS permissions and expiry."
    )
    st.stop()

st.success("Connected to Azure Blob Storage")

st.info(
    "Academic simulation: All cloud costs are synthetic. "
    "Savings represent estimated optimization scenarios, "
    "not actual Azure billing reductions."
)

resources = datasets[
    "cloud_cost_recommendations.csv"
].copy()

monthly = datasets[
    "monthly_cost_analysis.csv"
].copy()

validation = datasets[
    "engine_validation.csv"
].copy()

# Derive current costs from optimized costs and savings
resources["Current_Monthly_Cost"] = (
    resources["Optimized_Monthly_Cost_USD"]
    + resources["Monthly_Savings_USD"]
)

resources["Current_Annual_Cost"] = (
    resources["Optimized_Annual_Cost_USD"]
    + resources["Annual_Savings_USD"]
)

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

filter_columns = {
    "Service Type": "Service_Type",
    "Department": "Department",
    "Region": "Region",
    "Priority": "Priority"
}

filtered = resources.copy()

for label, column in filter_columns.items():

    options = sorted(
        resources[column].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options,
        default=options
    )

    filtered = filtered[
        filtered[column].isin(selected)
    ]

st.sidebar.divider()

st.sidebar.caption("Data Source")
st.sidebar.write("Azure Blob Storage")

st.sidebar.caption("Dataset Type")
st.sidebar.write("Synthetic Cloud Usage Data")

st.sidebar.caption("Analysis Period")
st.sidebar.write("August 12 – December 9, 2026")

if filtered.empty:
    st.warning("No resources match the selected filters.")
    st.stop()

# --------------------------------------------------
# DYNAMIC KPI CALCULATIONS
# --------------------------------------------------

monthly_cost = filtered["Current_Monthly_Cost"].sum()

monthly_savings = filtered["Monthly_Savings_USD"].sum()

annual_cost = filtered["Current_Annual_Cost"].sum()

annual_savings = filtered["Annual_Savings_USD"].sum()

optimized_monthly = filtered[
    "Optimized_Monthly_Cost_USD"
].sum()

optimized_annual = filtered[
    "Optimized_Annual_Cost_USD"
].sum()

reduction = (
    monthly_savings / monthly_cost * 100
    if monthly_cost > 0 else 0
)

total_resources = filtered["Resource_Name"].nunique()

opportunities = (
    filtered["Savings_Rate"] > 0
).sum()

# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Executive Overview",
    "Cost Analytics",
    "Resource Utilization",
    "Recommendations",
    "Data Quality"
])

# --------------------------------------------------
# TAB 1: EXECUTIVE OVERVIEW
# --------------------------------------------------

with tab1:

    st.subheader("Cloud Cost Performance")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Monthly Cloud Cost",
        f"${monthly_cost:,.2f}"
    )

    c2.metric(
        "Estimated Monthly Savings",
        f"${monthly_savings:,.2f}"
    )

    c3.metric(
        "Estimated Annual Savings",
        f"${annual_savings:,.2f}"
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Potential Cost Reduction",
        f"{reduction:.2f}%"
    )

    c5.metric(
        "Total Resources",
        total_resources
    )

    c6.metric(
        "Optimization Opportunities",
        int(opportunities)
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        comparison = pd.DataFrame({
            "Scenario": ["Current", "Optimized"],
            "Annual Cost": [
                annual_cost,
                optimized_annual
            ]
        })

        fig = px.bar(
            comparison,
            x="Scenario",
            y="Annual Cost",
            color="Scenario",
            text_auto=".2f",
            title="Annual Cost: Before vs After",
            color_discrete_map={
                "Current": "#60a5fa",
                "Optimized": "#22c55e"
            },
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        priority = (
            filtered["Priority"]
            .value_counts()
            .reset_index()
        )

        priority.columns = ["Priority", "Resources"]

        fig = px.pie(
            priority,
            names="Priority",
            values="Resources",
            hole=0.55,
            title="Optimization Priority Distribution",
            color="Priority",
            color_discrete_map={
                "High": "#ef4444",
                "Medium": "#f59e0b",
                "Low": "#22c55e",
                "Monitor": "#94a3b8"
            },
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    service = filtered.groupby(
        "Service_Type",
        as_index=False
    )["Annual_Savings_USD"].sum()

    service = service.sort_values(
        "Annual_Savings_USD",
        ascending=False
    )

    fig = px.bar(
        service,
        x="Service_Type",
        y="Annual_Savings_USD",
        color="Service_Type",
        text_auto=".2f",
        title="Estimated Annual Savings by Service",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# TAB 2: CLOUD COST ANALYTICS
# --------------------------------------------------

with tab2:

    st.subheader("Cloud Expenditure Analysis")

    left, right = st.columns(2)

    with left:

        service_cost = filtered.groupby(
            "Service_Type",
            as_index=False
        )["Current_Monthly_Cost"].sum()

        fig = px.pie(
            service_cost,
            names="Service_Type",
            values="Current_Monthly_Cost",
            hole=0.45,
            title="Monthly Cost by Service",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        department = filtered.groupby(
            "Department",
            as_index=False
        )["Current_Monthly_Cost"].sum()

        fig = px.bar(
            department,
            x="Department",
            y="Current_Monthly_Cost",
            color="Department",
            text_auto=".2f",
            title="Monthly Cost by Department",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    region = filtered.groupby(
        "Region",
        as_index=False
    )["Current_Monthly_Cost"].sum()

    fig = px.bar(
        region,
        x="Region",
        y="Current_Monthly_Cost",
        color="Region",
        text_auto=".2f",
        title="Monthly Cost by Region",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Historical Monthly Cost Trend")

    st.caption(
        "Portfolio-wide historical trend. "
        "This chart is not affected by resource filters."
    )

    fig = px.line(
        monthly,
        x="Month",
        y="Average_Daily_Cost",
        markers=True,
        title="Average Daily Cloud Cost by Month",
        template="plotly_dark"
    )

    fig.update_xaxes(type="category")

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "August and December contain partial months. "
        "Average daily cost is used for fair comparison."
    )

    st.dataframe(
        monthly,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# TAB 3: RESOURCE UTILIZATION
# --------------------------------------------------

with tab3:

    st.subheader("Resource Utilization Analysis")

    avg_utilization = filtered[
        "Average_Utilization"
    ].mean()

    underutilized = filtered[
        filtered["Average_Utilization"] < 15
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Utilization",
        f"{avg_utilization:.2f}%"
    )

    c2.metric(
        "Underutilized Resources",
        len(underutilized)
    )

    c3.metric(
        "Underutilized Monthly Cost",
        f"${underutilized['Current_Monthly_Cost'].sum():,.2f}"
    )

    fig = px.scatter(
        filtered,
        x="Average_Utilization",
        y="Current_Monthly_Cost",
        color="Service_Type",
        size="Current_Monthly_Cost",
        hover_name="Resource_Name",
        hover_data=["Department", "Region", "Priority"],
        title="Resource Cost vs Average Utilization",
        template="plotly_dark"
    )

    fig.add_vline(
        x=15,
        line_dash="dash",
        line_color="red",
        annotation_text="Underutilization Threshold"
    )

    fig.add_vline(
        x=40,
        line_dash="dash",
        line_color="orange",
        annotation_text="Low Utilization Threshold"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Underutilized Resources")

    st.dataframe(
        underutilized[[
            "Resource_Name",
            "Service_Type",
            "Department",
            "Average_Utilization",
            "Underutilized_Days",
            "Current_Monthly_Cost",
            "Priority"
        ]].round(2),
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# TAB 4: OPTIMIZATION RECOMMENDATIONS
# --------------------------------------------------

with tab4:

    st.subheader("Cloud Optimization Recommendations")

    top = filtered[
        filtered["Annual_Savings_USD"] > 0
    ].nlargest(10, "Annual_Savings_USD")

    fig = px.bar(
        top,
        x="Annual_Savings_USD",
        y="Resource_Name",
        color="Priority",
        orientation="h",
        text_auto=".2f",
        title="Top 10 Optimization Opportunities",
        color_discrete_map={
            "High": "#ef4444",
            "Medium": "#f59e0b",
            "Low": "#22c55e",
            "Monitor": "#94a3b8"
        },
        template="plotly_dark"
    )

    fig.update_yaxes(
        categoryorder="total ascending"
    )

    st.plotly_chart(fig, use_container_width=True)

    department_savings = filtered.groupby(
        "Department",
        as_index=False
    )["Annual_Savings_USD"].sum()

    fig = px.bar(
        department_savings,
        x="Department",
        y="Annual_Savings_USD",
        color="Department",
        text_auto=".2f",
        title="Estimated Annual Savings by Department",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Resource-Level Recommendations")

    recommendation_columns = [
        "Resource_Name",
        "Service_Type",
        "Department",
        "Region",
        "Average_Utilization",
        "Priority",
        "Recommendation",
        "Recommendation_Reason",
        "Savings_Percentage",
        "Monthly_Savings_USD",
        "Annual_Savings_USD"
    ]

    recommendations = filtered.sort_values(
        ["Priority_Order", "Annual_Savings_USD"],
        ascending=[True, False]
    )[recommendation_columns]

    st.dataframe(
        recommendations.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Filtered Recommendations",
        data=recommendations.to_csv(index=False),
        file_name="cloud_optimization_recommendations.csv",
        mime="text/csv"
    )

# --------------------------------------------------
# TAB 5: DATA QUALITY AND CLOUD INTEGRATION
# --------------------------------------------------

with tab5:

    st.subheader("Cloud Integration Status")

    c1, c2, c3 = st.columns(3)

    c1.metric("Azure Datasets Loaded", len(datasets))
    c2.metric("Portfolio Resources", len(resources))
    c3.metric("Validation Checks", len(validation))

    st.success(
        "All nine analytical datasets retrieved "
        "from Azure Blob Storage."
    )

    st.subheader("Recommendation Engine Validation")

    st.dataframe(
        validation,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Available Cloud Datasets")

    dataset_summary = pd.DataFrame([
        {
            "Dataset": filename,
            "Rows": data.shape[0],
            "Columns": data.shape[1],
            "Source": "Azure Blob Storage"
        }
        for filename, data in datasets.items()
    ])

    st.dataframe(
        dataset_summary,
        use_container_width=True,
        hide_index=True
    )

    selected_file = st.selectbox(
        "Select Dataset to Download",
        required_files
    )

    st.download_button(
        label="Download Selected Dataset",
        data=datasets[selected_file].to_csv(index=False),
        file_name=selected_file,
        mime="text/csv"
    )

    st.subheader("Project Architecture")

    st.code("""
Synthetic Cloud Usage Dataset
            |
            v
    Azure Blob Storage
            |
            v
    Python Data Analytics
            |
            v
      SQLite Analytics
            |
            v
   Recommendation Engine
            |
            v
   Azure Results Storage
            |
            v
    Streamlit Dashboard
    """, language="text")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Cloud Cost Optimization & Recommendation Engine | "
    "Sanjay Vemula | Florida Atlantic University | "
    "Cloud Computing Project | 2026"
)
