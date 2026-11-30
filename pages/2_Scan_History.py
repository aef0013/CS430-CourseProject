import streamlit as st
import pandas as pd

from core.database import (
    init_database,
    get_scans,
    get_statistics,
    delete_scan
)

st.set_page_config(
    page_title="Scan History",
    page_icon="📋",
    layout="wide"
)

init_database()

st.sidebar.title("Phishing Detector")
st.sidebar.caption("Local ML Phishing Detector")

st.title("📋 Scan History")

st.write(
    "View previously analyzed emails and "
    "their classification results."
)

st.divider()

# Database statistics
stats = get_statistics()

col1, col2, col3 = st.columns(3)

col1.metric("Total Scans", stats["total"])
col2.metric("Phishing", stats["phishing"])
col3.metric("Likely Legitimate", stats["legitimate"])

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
        ["All", "Phishing", "Legitimate"]
    )

# Retrieve filtered records
records = get_scans(
    search=search,
    prediction=classification
)

st.subheader("Analysis Records")

if not records:

    st.info("No matching analysis records found.")

else:

    df = pd.DataFrame(records)

    df["confidence"] = df["confidence"] * 100

    st.dataframe(
        df[[
            "id",
            "sender",
            "subject",
            "prediction",
            "confidence",
            "created_at"
        ]],
        hide_index=True,
        use_container_width=True,
        column_config={
            "id": "Scan ID",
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

    st.caption(f"{len(records)} matching record(s)")

    st.divider()

    # View individual records
    st.subheader("View Analysis Details")

    record_options = {
        record["id"]: (
            f'#{record["id"]} - '
            f'{record["subject"] or "No Subject"}'
        )
        for record in records
    }

    selected_id = st.selectbox(
        "Select a record",
        options=list(record_options.keys()),
        format_func=lambda scan_id: record_options[scan_id]
    )

    selected = next(
        record for record in records
        if record["id"] == selected_id
    )

    if selected["prediction"] == "Phishing":
        st.error("Classification: Phishing")
    else:
        st.success("Classification: Likely Legitimate")

    st.metric(
        "Model Confidence",
        f'{selected["confidence"] * 100:.1f}%'
    )

    st.write("**Sender:**")
    st.text(selected["sender"] or "Not provided")

    st.write("**Subject:**")
    st.text(selected["subject"] or "No Subject")

    st.write("**Email Body:**")
    st.text(selected["body"])

    st.write("**Analysis Date (UTC):**")
    st.text(selected["created_at"])

    st.divider()

    # Record deletion
    confirm_delete = st.checkbox(
        "Confirm deletion of this record",
        key=f'confirm_delete_{selected_id}'
    )

    if st.button(
        "Delete Record",
        disabled=not confirm_delete
    ):
        delete_scan(selected_id)
        st.rerun()

st.divider()

st.caption(
    "Analysis records are stored locally "
    "in a SQLite database."
)