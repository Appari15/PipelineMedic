import streamlit as st
import httpx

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


st.set_page_config(page_title="PipelineMedic - Asset Map", page_icon="")
st.title("Asset Map")

assets = get_assets()

if not assets:
    st.warning("Could not connect to API. Ensure services are running.")
else:
    st.success(f"Found {len(assets)} assets")

    search = st.text_input("Search assets", "")

    filtered = [a for a in assets if search.lower() in a.get("fullyQualifiedName", "").lower()]

    for asset in filtered:
        fqn = asset.get("fullyQualifiedName", asset.get("name", ""))
        with st.expander(f"📊 {fqn}"):
            col1, col2 = st.columns([1, 2])

            with col1:
                st.write(f"**Service:** {asset.get('service', 'N/A')}")
                st.write(f"**Description:** {asset.get('description', 'No description')}")

            with col2:
                st.write("**Lineage:**")
                lineage = get_lineage(fqn)

                upstream = lineage.get("upstream", [])
                downstream = lineage.get("downstream", [])

                if upstream:
                    st.write("⬆️ Upstream:")
                    for u in upstream[:5]:
                        st.write(f"  - {u.get('fqn', 'Unknown')}")
                else:
                    st.write("⬆️ Upstream: None")

                if downstream:
                    st.write("⬇️ Downstream:")
                    for d in downstream[:5]:
                        st.write(f"  - {d.get('fqn', 'Unknown')}")
                else:
                    st.write("⬇️ Downstream: None")
