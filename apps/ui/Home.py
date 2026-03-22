import streamlit as st
import httpx
import time
import json
from datetime import datetime
import random

API_BASE = "http://api:8000"

st.set_page_config(page_title="PipelineMedic", page_icon="", layout="wide")

st.title("PipelineMedic")
st.markdown("### Intelligent Data Pipeline Diagnosis & Change Impact Analysis")

def check_health():
    try:
        r = httpx.get(f"{API_BASE}/health", timeout=3)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None

def get_incidents(severity=None, limit=20):
    try:
        params = {"limit": limit}
        if severity:
            params["severity"] = severity
        r = httpx.get(f"{API_BASE}/api/v1/incidents", params=params, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []

def get_assets(limit=50):
    try:
        r = httpx.get(f"{API_BASE}/api/v1/assets", params={"limit": limit}, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []

def run_diagnosis_with_progress(incident_id: str, status_container, progress_bar, result_container):
    try:
        diag_req = httpx.post(
            f"{API_BASE}/api/v1/diagnose",
            json={"incident_id": incident_id},
            timeout=120
        )
        if diag_req.status_code == 200:
            result = diag_req.json()
            run_id = result['run_id']
            
            status_container.info(f"🔄 Diagnosis running... (ID: `{run_id}`)")
            start_time = time.time()
            
            for i in range(60):
                time.sleep(2)
                elapsed = int(time.time() - start_time)
                status_req = httpx.get(f"{API_BASE}/api/v1/diagnose/{run_id}", timeout=5)
                if status_req.status_code == 200:
                    status = status_req.json()
                    progress_bar.progress((i + 1) / 60, text=f"Analyzing... ({elapsed}s)")
                    
                    if status["status"] == "completed":
                        progress_bar.empty()
                        status_container.success("✅ Diagnosis Complete!")
                        display_diagnosis_result(status, result_container)
                        return
                    elif status["status"] == "failed":
                        progress_bar.empty()
                        status_container.error("❌ Diagnosis Failed")
                        result_container.json(status)
                        return
                
            status_container.warning("⏱️ Diagnosis timed out")
    except Exception as e:
        status_container.error(f"Error: {e}")

def run_replay_with_progress(asset_fqn: str, change_type: str, change_detail: dict, status_container, progress_bar, result_container):
    try:
        replay_req = httpx.post(
            f"{API_BASE}/api/v1/replay",
            json={
                "asset_fqn": asset_fqn,
                "change_type": change_type,
                "change_detail": change_detail
            },
            timeout=120
        )
        if replay_req.status_code == 200:
            result = replay_req.json()
            run_id = result['run_id']
            
            status_container.info(f"🔄 Analyzing change impact... (ID: `{run_id}`)")
            start_time = time.time()
            
            for i in range(60):
                time.sleep(2)
                elapsed = int(time.time() - start_time)
                status_req = httpx.get(f"{API_BASE}/api/v1/replay/{run_id}", timeout=5)
                if status_req.status_code == 200:
                    status = status_req.json()
                    progress_bar.progress((i + 1) / 60, text=f"Calculating impact... ({elapsed}s)")
                    
                    if status["status"] == "completed":
                        progress_bar.empty()
                        status_container.success("✅ Analysis Complete!")
                        display_replay_result(status, result_container)
                        return
                    elif status["status"] == "failed":
                        progress_bar.empty()
                        status_container.error("❌ Analysis Failed")
                        result_container.json(status)
                        return
                
            status_container.warning("⏱️ Analysis timed out")
    except Exception as e:
        status_container.error(f"Error: {e}")

def display_diagnosis_result(status: dict, container):
    with container.container():
        col1, col2, col3 = st.columns(3)
        
        confidence = status.get("confidence", 0)
        if confidence >= 0.7:
            conf_color = "green"
            conf_label = "High"
        elif confidence >= 0.4:
            conf_color = "orange"
            conf_label = "Medium"
        else:
            conf_color = "red"
            conf_label = "Low"
        
        with col1:
            st.metric("Confidence", f"{conf_label} ({confidence:.0%})", delta_color=conf_color)
        with col2:
            blast = status.get("blast_radius", [])
            st.metric("Affected Assets", len(blast) if blast else 0)
        with col3:
            needs_review = confidence < 0.5
            st.metric("Human Review", "Required" if needs_review else "Not Needed", 
                     delta_color="orange" if needs_review else "green")
        
        st.divider()
        
        st.subheader("🎯 Root Cause")
        root_cause = status.get("root_cause", "Unknown")
        if len(root_cause) > 500:
            with st.expander("View full root cause analysis"):
                st.info(root_cause)
        else:
            st.info(root_cause)
        
        st.divider()
        
        st.subheader("💥 Blast Radius")
        blast = status.get("blast_radius", [])
        if blast:
            for asset in blast[:10]:
                sev = asset.get("severity", "medium")
                sev_icon = "🔴" if sev in ("critical", "high") else "🟡" if sev == "medium" else "🟢"
                impact = asset.get("impact_type", "unknown")
                fqn = asset.get("fqn", "unknown")
                prob = asset.get("breakage_probability", 0)
                st.write(f"{sev_icon} `{fqn}` - {impact} (breakage: {prob:.0%})")
        else:
            st.success("No downstream assets affected")
        
        st.divider()
        
        st.subheader("🔧 Recommended Fix")
        fix = status.get("recommended_fix", "No fix recommendation available")
        if len(fix) > 500:
            with st.expander("View full fix recommendation"):
                st.code(fix, language="sql")
        else:
            st.code(fix, language="sql")
        
        st.divider()
        
        st.subheader("📝 Status Update Draft")
        update = status.get("status_update_draft", "")
        if update:
            st.info(update)
        
        sources = status.get("sources", [])
        if sources:
            st.caption("**Sources consulted:** " + ", ".join([f"`{s}`" for s in sources if s]))

def display_replay_result(status: dict, container):
    with container.container():
        risk_score = status.get("risk_score", 0)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if risk_score >= 0.7:
                st.error(f"🚨 HIGH RISK: {risk_score:.0%}")
            elif risk_score >= 0.4:
                st.warning(f"⚠️ MEDIUM RISK: {risk_score:.0%}")
            else:
                st.success(f"✅ LOW RISK: {risk_score:.0%}")
        
        with col2:
            impacted = status.get("impacted_assets", [])
            st.metric("Impacted Assets", len(impacted) if impacted else 0)
        
        with col3:
            failures = status.get("predicted_failures", [])
            st.metric("Predicted Failures", len(failures) if failures else 0)
        
        st.divider()
        
        st.subheader("🎯 Impact Assessment")
        if impacted:
            for asset in impacted[:10]:
                fqn = asset.get("fqn", "unknown")
                impact_type = asset.get("impact_type", "unknown")
                sev = asset.get("severity", "medium")
                sev_icon = "🔴" if sev in ("critical", "high") else "🟡"
                st.write(f"{sev_icon} `{fqn}` - {impact_type}")
        else:
            st.info("No impacted assets identified")
        
        st.divider()
        
        st.subheader("⚠️ Predicted Failures")
        if failures:
            for f in failures[:10]:
                st.write(f"• `{f.get('asset', 'unknown')}`: {f.get('reason', 'Unknown reason')}")
        else:
            st.success("No specific failures predicted")
        
        st.divider()
        
        st.subheader("💡 Recommended Action")
        action = status.get("recommended_action", "No recommendation available")
        if len(action) > 500:
            with st.expander("View full recommendation"):
                st.warning(action)
        else:
            st.warning(action)

health = check_health()
incidents = get_incidents(limit=100)
assets = get_assets()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Assets", len(assets))
with col2:
    open_incidents = len([i for i in incidents if i.get("status") == "open"])
    st.metric("Open Incidents", open_incidents)
with col3:
    critical = len([i for i in incidents if i.get("severity") == "critical"])
    st.metric("Critical Incidents", critical)
with col4:
    if health:
        st.metric("System Status", health.get("status", "unknown").title())
    else:
        st.metric("System Status", "Offline", delta_color="off")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["📊 Asset Map", "🔍 Incident Diagnosis", "⚡ Change Risk", "📋 Replay Simulator"])

with tab1:
    st.header("Asset Catalog")
    if assets:
        for asset in assets[:15]:
            with st.expander(f"📊 {asset.get('fullyQualifiedName', asset.get('name', 'Unknown'))}"):
                st.write(f"**Description:** {asset.get('description', 'No description')}")
                st.write(f"**Service:** {asset.get('service', 'N/A')}")
    else:
        st.info("No assets found. Ensure the API is running and OpenMetadata is connected.")

with tab2:
    st.header("Incident Diagnosis")
    st.write("Select an incident and run AI-powered root cause analysis")
    
    if incidents:
        incident_options = {f"[{i.get('severity', '?').upper()}] {i.get('title', 'Unknown')}": i.get("id") for i in incidents}
        selected = st.selectbox("Choose incident", options=list(incident_options.keys()))
        
        if selected:
            inc_id = incident_options[selected]
            
            if st.button("🚀 Run Diagnosis", type="primary"):
                status_container = st.empty()
                progress_bar = st.progress(0, text="Initializing...")
                result_container = st.empty()
                run_diagnosis_with_progress(inc_id, status_container, progress_bar, result_container)
    else:
        st.info("No incidents available.")

with tab3:
    st.header("Change Risk Assessment")
    st.write("Simulate the impact of schema changes before deploying")
    
    asset_options = [a.get("fullyQualifiedName", a.get("name", "")) for a in assets]
    selected_asset = st.selectbox("Select Asset", options=asset_options if asset_options else ["No assets available"])

    change_types = {
        "column_drop": "🔴 Column Drop",
        "column_type_change": "🟡 Type Change", 
        "model_removed": "🔴 Model Removed",
        "dependency_added": "🟢 Dependency Added"
    }
    selected_change = st.selectbox("Change Type", options=list(change_types.keys()), format_func=lambda x: change_types[x])

    col_detail = st.text_input("Change Detail (JSON)", '{"column": "example_column"}')

    if st.button("⚡ Assess Risk", type="primary"):
        if selected_asset and selected_asset != "No assets available":
            status_container = st.empty()
            progress_bar = st.progress(0, text="Initializing...")
            result_container = st.empty()
            
            change_detail = {}
            if col_detail:
                try:
                    change_detail = json.loads(col_detail)
                except json.JSONDecodeError:
                    change_detail = {"detail": col_detail}
            
            run_replay_with_progress(selected_asset, selected_change, change_detail, 
                                   status_container, progress_bar, result_container)
        else:
            st.warning("Please select an asset first")

with tab4:
    st.header("Change Replay Simulator")
    st.write("Visualize the before/after impact of proposed changes")

    st.info("Upload a dbt manifest to analyze change impact")

    uploaded = st.file_uploader("Upload dbt manifest.json", type="json")
    if uploaded:
        if st.button("Analyze Manifest"):
            st.success("Manifest uploaded successfully. Impact analysis would run here.")

st.divider()

col_refresh, col_time = st.columns([1, 3])
with col_refresh:
    if st.button("🔄 Refresh Data"):
        st.rerun()
with col_time:
    st.caption(f"Last refresh: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
