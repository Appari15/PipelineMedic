import streamlit as st
import httpx
import time

API_BASE = "http://api:8000"


def get_incidents(severity=None, limit=20):
    try:
        params = {"limit": limit}
        if severity:
            params["severity"] = severity
        r = httpx.get(f"{API_BASE}/api/v1/incidents", params=params, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []


def run_diagnosis(incident_id):
    try:
        r = httpx.post(
            f"{API_BASE}/api/v1/diagnose",
            json={"incident_id": incident_id},
            timeout=120
        )
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def poll_diagnosis(run_id):
    for _ in range(30):
        try:
            r = httpx.get(f"{API_BASE}/api/v1/diagnose/{run_id}", timeout=5)
            if r.status_code == 200:
                result = r.json()
                if result["status"] in ("completed", "failed"):
                    return result
            time.sleep(2)
        except Exception:
            pass
    return None


st.set_page_config(page_title="PipelineMedic - Incident Diagnosis", page_icon="")
st.title("Incident Diagnosis")

incidents = get_incidents()

if not incidents:
    st.warning("No incidents found. Ensure the API is running.")
else:
    severity_filter = st.multiselect(
        "Filter by severity",
        options=["critical", "high", "medium", "low"],
        default=["critical", "high", "medium", "low"]
    )

    filtered = [i for i in incidents if i.get("severity") in severity_filter]
    st.info(f"Showing {len(filtered)} of {len(incidents)} incidents")

    for inc in filtered:
        severity = inc.get("severity", "medium")
        severity_color = {"critical": "red", "high": "orange", "medium": "yellow", "low": "green"}.get(severity, "gray")

        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:
                st.write(f"**{inc.get('title', 'Unknown')}**")
                st.caption(f"Asset: {inc.get('affected_asset', 'N/A')} | Created: {inc.get('created_at', 'N/A')}")

            with col2:
                st.write(f":{severity_color}[{severity.upper()}]")

            with col3:
                if st.button("Diagnose", key=f"diag_{inc.get('id')}"):
                    with st.spinner("Running AI diagnosis..."):
                        result = run_diagnosis(inc.get("id"))
                        if result:
                            st.info(f"Diagnosis started. Run ID: {result['run_id']}")
                            diag_result = poll_diagnosis(result["run_id"])
                            if diag_result:
                                st.json(diag_result)
                            else:
                                st.warning("Diagnosis timed out")
                        else:
                            st.error("Failed to start diagnosis")

            st.divider()
