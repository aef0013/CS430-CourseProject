import streamlit as st

from core.classifier import (
    analyze_email,
    model_exists
)

from core.database import (
    init_database,
    save_scan
)


st.set_page_config(
    page_title="Analyze Email",
    page_icon="📧",
    layout="wide"
)

init_database()

# Sidebar
st.sidebar.title("Phishing Detector")
st.sidebar.caption("Local ML Phishing Detector")

# Page header
st.title("📧 Analyze Email")

st.write(
    "Enter the contents of an email to determine "
    "whether it may be a phishing attempt using "
    "local machine learning."
)

# Check model availability
if not model_exists():

    st.error(
        "The machine learning model is unavailable."
    )

    st.code(
        "python training/train_model.py",
        language="bash"
    )

    st.stop()

st.divider()

# Email input form
with st.form("email_analysis_form"):

    sender = st.text_input(
        "Sender Email Address (Optional)",
        placeholder="sender@example.com"
    )

    subject = st.text_input(
        "Email Subject",
        placeholder="Enter the email subject"
    )

    body = st.text_area(
        "Email Body",
        placeholder="Paste the email contents here...",
        height=300
    )

    submitted = st.form_submit_button(
        "Analyze Email",
        type="primary",
        use_container_width=True
    )

# Process submitted email
if submitted:

    # Clear previous results
    st.session_state.pop("analysis_result", None)

    if not body.strip():

        st.error("Please enter the email body.")

    else:

        try:

            with st.spinner("Analyzing email..."):

                # Run machine learning classification
                result = analyze_email(
                    subject=subject,
                    body=body
                )

                # Save results to SQLite
                scan_id = save_scan(
                    sender=sender,
                    subject=subject,
                    body=body,
                    prediction=result["prediction"],
                    confidence=result["confidence"]
                )

                # Preserve results during page reruns
                st.session_state["analysis_result"] = {
                    **result,
                    "scan_id": scan_id,
                    "sender": sender,
                    "subject": subject,
                    "body": body
                }

        except Exception as error:

            st.error(
                f"Unable to complete analysis: {error}"
            )

# Display analysis results
if "analysis_result" in st.session_state:

    result = st.session_state["analysis_result"]

    st.divider()

    st.subheader("Analysis Results")

    if result["prediction"] == "Phishing":

        st.error(
            "Potential Phishing Email Detected",
            icon="🚨"
        )

        st.write(
            "The machine learning model identified "
            "patterns associated with phishing emails."
        )

    else:

        st.success(
            "Likely Legitimate Email",
            icon="✅"
        )

        st.write(
            "The machine learning model classified "
            "this email as likely legitimate."
        )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Classification",
        result["prediction"]
    )

    col2.metric(
        "Model Confidence",
        f'{result["confidence"]:.1%}'
    )

    col3.metric(
        "Scan ID",
        result["scan_id"]
    )

    st.divider()

    st.subheader("Classification Probabilities")

    st.write(
        f'**Phishing:** '
        f'{result["phishing_probability"]:.1%}'
    )

    st.progress(
        result["phishing_probability"]
    )

    st.write(
        f'**Legitimate:** '
        f'{result["legitimate_probability"]:.1%}'
    )

    st.progress(
        result["legitimate_probability"]
    )

    st.caption(
        "These values represent model-estimated "
        "probabilities, not verified security risk."
    )

    with st.expander("Analyzed Email"):

        st.write("**Sender:**")
        st.text(
            result["sender"] or "Not provided"
        )

        st.write("**Subject:**")
        st.text(
            result["subject"] or "No Subject"
        )

        st.write("**Email Body:**")
        st.text(result["body"])

    st.success(
        f'Analysis #{result["scan_id"]} '
        "was saved to the database."
    )

    st.page_link(
        "pages/2_Scan_History.py",
        label="View Scan History",
        icon="📋"
    )

st.divider()

st.caption(
    "This application is intended for educational "
    "purposes. Machine learning classifications "
    "do not guarantee that an email is safe."
)