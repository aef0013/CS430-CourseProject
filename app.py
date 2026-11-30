import streamlit as st
import platform
import sklearn

st.set_page_config(
    page_title="Phishing Detector",
    page_icon="🛡️",
    layout="wide"
)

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

# Analysis statistics
st.subheader("Analysis Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Emails Analyzed", 0)
col2.metric("Phishing Detected", 0)
col3.metric("Likely Legitimate", 0)
col4.metric("Phishing Rate", "N/A")

st.divider()

# Recent analysis
st.subheader("Recent Analysis")

st.info("No emails have been analyzed yet.")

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

    st.success("Application initialized successfully.")