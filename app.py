import streamlit as st
import platform
import sklearn
import pandas as pd

from core.database import (
    init_database,
    get_statistics,
    get_scans
)

st.set_page_config(
    page_title="Phishing Detector",
    page_icon="🛡️",
    layout="wide"
)

# Initialize database
init_database()

# Sidebar
st.sidebar.title("Phishing Detector")
st.sidebar.caption("Local ML Phishing Detector")

# Page header
st.title("🛡️ Phishing Detector")
st.subheader("Dashboard")

st.write(
    "A locally hosted machine learning application "
    "for detecting phishing emails."
)

st.divider()

# Retrieve database statistics
stats = get_statistics()

total = stats["total"]
phishing = stats["phishing"]
legitimate = stats["legitimate"]

phishing_rate = (
    phishing / total * 100
    if total > 0 else 0
)

# Analysis overview
st.subheader("Analysis Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Emails Analyzed", total)
col2.metric("Phishing Detected", phishing)
col3.metric("Likely Legitimate", legitimate)
col4.metric(
    "Phishing Rate",
    f"{phishing_rate:.1f}%" if total else "N/A"
)

st.divider()

# Recent analysis
st.subheader("Recent Analysis")

recent_scans = get_scans(limit=5)

if recent_scans:

    df = pd.DataFrame(recent_scans)

    df["confidence"] = df["confidence"] * 100

    df = df[[
        "sender",
        "subject",
        "prediction",
        "confidence",
        "created_at"
    ]]

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "sender": "Sender",
            "subject": "Subject",
            "prediction": "Classification",
            "confidence": st.column_config.NumberColumn(
                "Confidence",
                format="%.1f%%"
            ),
            "created_at": "Date (UTC)"
        }
    )

else:
    st.info("No emails have been analyzed yet.")

st.divider()

# Quick actions
st.subheader("Quick Actions")

col1, col2 = st.columns(2)

with col1:
    st.page_link(
        "pages/1_Analyze_Email.py",
        label="Analyze an Email",
        icon="📧"
    )

with col2:
    st.page_link(
        "pages/2_Scan_History.py",
        label="View Scan History",
        icon="📋"
    )

st.divider()

# System information
with st.expander("System Information"):

    col1, col2, col3 = st.columns(3)

    col1.metric("Python", platform.python_version())
    col2.metric("Operating System", platform.system())
    col3.metric("Scikit-learn", sklearn.__version__)

    st.success("Database connection successful.")