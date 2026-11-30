import streamlit as st

st.set_page_config(
    page_title="Scan History",
    page_icon="📋",
    layout="wide"
)

st.sidebar.title("Phishing Detector")
st.sidebar.caption("Local ML Phishing Detector")

st.title("📋 Scan History")

st.write(
    "View previously analyzed emails and "
    "their classification results."
)

st.divider()

col1, col2, col3 = st.columns(3)

col1.metric("Total Scans", 0)
col2.metric("Phishing", 0)
col3.metric("Likely Legitimate", 0)

st.divider()

# Search and filter options
col1, col2 = st.columns([3, 1])

with col1:
    search = st.text_input(
        "Search Emails",
        placeholder="Search by sender or subject..."
    )

with col2:
    classification = st.selectbox(
        "Classification",
        [
            "All",
            "Phishing",
            "Legitimate"
        ]
    )

st.subheader("Analysis Records")

st.info(
    "No analysis records found. "
    "Previously analyzed emails will appear here."
)

st.caption(
    "Analysis records will be stored locally "
    "using a SQLite database."
)