import streamlit as st
import httpx
import time

API_BASE = "http://api:8000"


def get_assets():
    try:
        r = httpx.get(f"{API_BASE}/api/v1/assets", params={"limit": 50}, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []


def get_lineage(fqn):
    try:
        r = httpx.get(f"{API_BASE}/api/v1/assets/{fqn}/lineage", timeout=5)
        return r.json() if r.status_code == 200 else {"upstream": [], "downstream": []}
    except Exception:
        return {"upstream": [], "downstream": []}


def run_replay(asset_fqn, change_type, change_detail):
    try:
        r = httpx.post(
            f"{API_BASE}/api/v1/replay",
            json={"asset_fqn": asset_fqn, "change_type": change_type, "change_detail": change_detail},
            timeout=120
        )
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def poll_replay(run_id):
    for _ in range(30):
        try:
            r = httpx.get(f"{API_BASE}/api/v1/replay/{run_id}", timeout=5)
            if r.status_code == 200:
                result = r.json()
                if result["status"] in ("completed", "failed"):
                    return result
            time.sleep(2)
        except Exception:
            pass
    return None


st.set_page_config(page_title="PipelineMedic - Change Risk", page_icon="")
st.title("Change Risk Assessment")

assets = get_assets()

if not assets:
    st.warning("Could not connect to API.")
else:
    col1, col2 = st.columns([1, 1])

    with col1:
        asset_options = [a.get("fullyQualifiedName", a.get("name", "")) for a in assets]
        selected_asset = st.selectbox("Select Asset", options=asset_options)

    with col2:
        change_types = ["column_drop", "column_type_change", "model_removed", "dependency_added"]
        selected_change = st.selectbox("Change Type", options=change_types)

    st.write("**Change Details:**")
    detail_json = st.text_area("Detail (JSON)", '{"column": "example"}', height=100)

    if st.button("Assess Risk"):
        if selected_asset:
            with st.spinner("Running impact analysis..."):
                try:
                    change_detail = eval(detail_json) if detail_json else {}
                except Exception:
                    change_detail = {"detail": detail_json}

                result = run_replay(selected_asset, selected_change, change_detail)

                if result:
                    st.info(f"Analysis started. Run ID: {result['run_id']}")
                    replay_result = poll_replay(result["run_id"])

                    if replay_result:
                        risk_score = replay_result.get("risk_score", 0)

                        if risk_score >= 0.7:
                            st.error(f"HIGH RISK: {risk_score:.2f}")
                        elif risk_score >= 0.4:
                            st.warning(f"MEDIUM RISK: {risk_score:.2f}")
                        else:
                            st.success(f"LOW RISK: {risk_score:.2f}")

                        st.subheader("Impacted Assets:")
                        for asset in replay_result.get("impacted_assets", []):
                            st.write(f"- {asset.get('fqn', 'Unknown')}: {asset.get('impact_type', 'N/A')}")

                        st.subheader("Predicted Failures:")
                        for failure in replay_result.get("predicted_failures", []):
                            st.write(f"- {failure.get('asset', 'Unknown')}: {failure.get('reason', 'N/A')}")

                        st.subheader("Recommendation:")
                        st.write(replay_result.get("recommended_action", "No recommendation"))
                    else:
                        st.warning("Analysis timed out")
                else:
                    st.error("Failed to start analysis")

st.divider()
st.caption("Use this tool before deploying schema changes to understand downstream impact.")
