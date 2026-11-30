import streamlit as st

st.set_page_config(
    page_title="Analyze Email",
    page_icon="📧",
    layout="wide"
)

st.sidebar.title("Phishing Detector")
st.sidebar.caption("Local ML Phishing Detector")

st.title("📧 Analyze Email")

st.write(
    "Enter the contents of a suspicious email "
    "to determine whether it may be a phishing attempt."
)

st.divider()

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
        placeholder="Paste the contents of the email here...",
        height=300
    )

    submitted = st.form_submit_button(
        "Analyze Email",
        type="primary",
        use_container_width=True
    )

if submitted:

    if not body.strip():
        st.error("Please enter the email body.")

    else:
        st.subheader("Analysis Results")

        st.warning(
            "The machine learning model has not "
            "been integrated yet."
        )

        st.success("Email input received successfully.")

        with st.expander("Submitted Email"):

            st.write("**Sender:**")
            st.text(sender or "Not provided")

            st.write("**Subject:**")
            st.text(subject or "Not provided")

            st.write("**Email Body:**")
            st.text(body)

st.divider()

st.caption(
    "This application is intended for educational purposes. "
    "A classification result does not guarantee that an email is safe."
)