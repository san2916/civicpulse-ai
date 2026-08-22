import sys
from pathlib import Path

# Add the project root (civicpulse-ai) to Python's import path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import requests
import pandas as pd
import os
from dotenv import load_dotenv

from backend.services.priority_service import WEIGHTS, load_priority_table
from backend.services.budget_service import optimize_portfolio
from backend.services.impact_service import simulated_impact
from backend.services.workflow_service import STATUSES
load_dotenv()

st.set_page_config(
    page_title="CivicPulse AI",
    page_icon="CP",
    layout="wide",
)

st.title("CivicPulse AI")
st.subheader("From Citizen Voice to Government Action")
citizen_tab, dashboard_tab = st.tabs(["Citizen Request", "Policymaker Dashboard"])

with citizen_tab:
    st.write("Citizen Development Request")
    with st.form("citizen_request"):
        language = st.selectbox("Language", ["English", "Tamil", "Hindi"])
        state = st.selectbox("State", ["Tamil Nadu", "Karnataka", "Maharashtra", "West Bengal", "Telangana"])
        district = st.selectbox("District", [f"District {index:02d}" for index in range(1, 21)])
        location = st.text_input("Locality", placeholder="Enter your village or locality")
        citizen_text = st.text_area(
            "Describe your problem",
            placeholder="Example: Our village has no drinking water facility.",
            height=140,
        )
        submitted = st.form_submit_button("Submit Request", type="primary")

    if submitted:
        if not location.strip() or len(citizen_text.strip()) < 10:
            st.error("Enter a locality and at least 10 characters describing the problem.")
        else:
            try:
                response = requests.post(
                    f"{os.getenv('BACKEND_URL', 'http://127.0.0.1:8000').rstrip('/')}/requests",
                    json={
                        "language": language,
                        "state": state,
                        "district": district,
                        "location": location.strip(),
                        "citizen_text": citizen_text.strip(),
                    },
                    timeout=5,
                )
                response.raise_for_status()
                result = response.json()
                st.session_state["last_request"] = result
                st.success("Request submitted successfully.")
                st.metric("Request ID", result["request_id"])
                st.write(f"**Detected language:** {result['detected_language']}")
                st.write(f"**Category:** {result['category']} ({result['subcategory']})")
                st.write(f"**Urgency:** {result['urgency']}")
                st.write(f"**Similar requests found:** {result['similar_count']}")
                st.write(f"**Location:** {result['location']}")
                st.write(f"**Status:** {result['status']}")
                st.write(f"**English translation:** {result['translated_text']}")
                st.info(result["summary"])
            except requests.RequestException:
                st.error("The backend is unavailable. Start FastAPI, then submit again.")

    last_request = st.session_state.get("last_request")
    if last_request:
        st.subheader("Request lifecycle")
        st.write(" -> ".join(STATUSES))
        current_index = STATUSES.index(last_request["status"])
        if current_index < len(STATUSES) - 1:
            next_status = STATUSES[current_index + 1]
            if st.button(f"Move to {next_status}"):
                try:
                    response = requests.patch(
                        f"{os.getenv('BACKEND_URL', 'http://127.0.0.1:8000').rstrip('/')}/requests/{last_request['request_id']}/status",
                        json={"status": next_status},
                        timeout=5,
                    )
                    response.raise_for_status()
                    st.session_state["last_request"] = response.json()
                    st.rerun()
                except requests.RequestException:
                    st.error("The backend is unavailable. Start FastAPI, then try again.")

with dashboard_tab:
    st.caption("Synthetic prototype data for demonstration")
    priority_table = load_priority_table(Path(__file__).resolve().parents[1] / "data")
    metric_one, metric_two, metric_three = st.columns(3)
    metric_one.metric("Citizen requests", f"{len(pd.read_csv(Path(__file__).resolve().parents[1] / 'data' / 'citizen_requests.csv')):,}")
    metric_two.metric("Critical areas", int((priority_table["priority"] == "Critical").sum()))
    metric_three.metric("Locations analyzed", len(priority_table))
    st.subheader("Priority Areas")
    st.dataframe(
        priority_table[["location", "state", "district", "top_issue", "request_count", "priority_score", "priority"]].head(15),
        use_container_width=True,
        hide_index=True,
    )
    st.subheader("Geographic Hotspots")
    st.map(priority_table[["latitude", "longitude"]], latitude="latitude", longitude="longitude", size=20)

    selected_location = st.selectbox("Inspect area", priority_table["location"].tolist())
    selected = priority_table.loc[priority_table["location"] == selected_location].iloc[0]
    st.subheader(f"Why is {selected_location} a priority?")
    evidence_one, evidence_two, evidence_three = st.columns(3)
    evidence_one.metric("Priority score", f"{selected['priority_score']:.1f}/100")
    evidence_two.metric("Citizen requests", int(selected["request_count"]))
    evidence_three.metric("Population", f"{int(selected['population']):,}")
    components = pd.DataFrame(
        {
            "Component": ["Citizen demand", "Infrastructure gap", "Population impact", "Vulnerability", "Investment gap"],
            "Score": [selected[name] for name in WEIGHTS],
            "Weight": [f"{weight:.0%}" for weight in WEIGHTS.values()],
        }
    )
    st.bar_chart(components.set_index("Component")["Score"])
    st.dataframe(components, use_container_width=True, hide_index=True)
    st.caption(
        "Score = 30% citizen demand + 25% infrastructure gap + 20% population impact + "
        "15% vulnerability + 10% investment gap. Values are synthetic prototype estimates."
    )

    st.subheader("Budget Simulator")
    budget = st.number_input("Available budget (prototype crore)", min_value=0.0, value=100.0, step=5.0)
    project_rows = pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "projects.csv").head(8)
    candidates = [
        {
            "name": f"{row['category']} initiative - {row['location']}",
            "cost": float(row["estimated_cost_crore"]),
            "beneficiaries": int(row["estimated_beneficiaries"]),
            "priority": float(selected["priority_score"]),
        }
        for _, row in project_rows.iterrows()
    ]
    portfolio = optimize_portfolio(candidates, budget)
    st.write(f"Selected {len(portfolio['selected_projects'])} prototype projects")
    budget_one, budget_two, budget_three = st.columns(3)
    budget_one.metric("Total cost", f"{portfolio['total_cost']:.1f} Cr")
    budget_two.metric("Remaining", f"{portfolio['remaining_budget']:.1f} Cr")
    budget_three.metric("Estimated beneficiaries", f"{portfolio['estimated_beneficiaries']:,}")
    st.dataframe(pd.DataFrame(portfolio["selected_projects"]), use_container_width=True, hide_index=True)

    st.subheader("Impact Monitoring")
    impact = simulated_impact(str(selected["top_issue"]), int(selected["request_count"]), int(selected["population"]))
    st.caption("Simulated before/after results for demonstration; not a causal evaluation.")
    impact_one, impact_two, impact_three = st.columns(3)
    impact_one.metric("Coverage", f"{impact['before_coverage']}% -> {impact['after_coverage']}%")
    impact_two.metric("Complaints", f"{impact['before_complaints']:,} -> {impact['after_complaints']:,}")
    impact_three.metric("Impact score", f"{impact['impact_score']}%")
    impact_chart = pd.DataFrame(
        {"Before": [impact["before_coverage"], impact["before_complaints"]], "After": [impact["after_coverage"], impact["after_complaints"]]},
        index=["Coverage", "Complaints"],
    )
    st.bar_chart(impact_chart)
