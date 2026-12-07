import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from utils import (
    REQUIRED_COLUMNS, validate_dataframe, event_metrics, department_metrics,
    build_email_prompt, build_report_prompt, fill_placeholders,
    find_unfilled_placeholders
)

load_dotenv()
st.set_page_config(page_title="Event Registration Insight & Mailer", page_icon="📊", layout="wide")
st.title("📊 Event Registration Insight & Mailer")
st.caption("AI-23 Mini-Project | Streamlit · Groq API · Pandas")

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "Groq API key", value=os.getenv("GROQ_API_KEY", ""),
        type="password", help="Alternatively set GROQ_API_KEY in .env or Streamlit Secrets."
    )
    model = st.text_input(
    "Groq model",
    value="openai/gpt-oss-120b"
)
    st.info("The API receives only aggregate data or generic placeholders. No email addresses are collected or sent.")

uploaded = st.file_uploader("Upload event_registrations.csv", type=["csv"])
if uploaded is None:
    st.info("Upload the sample CSV from the `data` folder to begin.")
    st.stop()

try:
    df = pd.read_csv(uploaded)
except Exception as exc:
    st.error(f"Could not read this CSV: {exc}")
    st.stop()

ok, message = validate_dataframe(df)
if not ok:
    st.error(message)
    st.stop()
if df.empty:
    st.error("The uploaded CSV is empty. Please upload a file containing registration rows.")
    st.stop()

st.success(f"Loaded {len(df)} registration records.")
st.subheader("Data preview")
st.dataframe(df, use_container_width=True, hide_index=True)

# All calculations and filters are performed by pandas, never by the LLM.
events = event_metrics(df)
departments = department_metrics(df)

c1, c2, c3 = st.columns(3)
c1.metric("Registrations", f"{len(df):,}")
c2.metric("Attended", f"{int((df['attended'].astype(str).str.strip().str.lower() == 'yes').sum()):,}")
attendance_values = (df["attended"].astype(str).str.strip().str.lower() == "yes")
c3.metric("Overall attendance rate", f"{attendance_values.mean() * 100:.1f}%")

st.subheader("Attendance dashboard by event")
st.dataframe(events, use_container_width=True, hide_index=True)
st.bar_chart(events.set_index("event_name")[["attendance_rate_pct"]])

st.subheader("Attendance dashboard by department")
st.dataframe(departments, use_container_width=True, hide_index=True)
st.bar_chart(departments.set_index("department")[["attendance_rate_pct"]])

st.subheader("AI email drafts")
event_options = sorted(df["event_name"].dropna().astype(str).unique().tolist())
selected_event = st.selectbox("Select event", event_options)
event_df = df[df["event_name"].astype(str) == selected_event].copy()
department_options = sorted(event_df["department"].dropna().astype(str).unique().tolist())
selected_department = st.selectbox("Select department", department_options)
group_df = event_df[event_df["department"].astype(str) == selected_department]
attendee_rows = group_df[group_df["attended"].astype(str).str.strip().str.lower() == "yes"]
absent_rows = group_df[group_df["attended"].astype(str).str.strip().str.lower() == "no"]

email_type = st.selectbox("Email type", ["Thank-you (attended)", "We-missed-you (absent)", "Invite (new event)"])
if email_type.startswith("Thank"):
    eligible = attendee_rows
    kind = "thank_you"
elif email_type.startswith("We"):
    eligible = absent_rows
    kind = "missed_you"
else:
    eligible = group_df
    kind = "invite"

if eligible.empty:
    st.warning("There are no registrations in this group for the selected email type.")
else:
    ids = eligible["reg_id"].astype(str).tolist()
    selected_reg_id = st.selectbox("Choose registration ID", ids)
    # The name is entered locally and is never included in the API prompt.
    attendee_name = st.text_input("Name for preview (kept local; not sent to Groq)", value="Attendee")
    if kind == "invite":
        new_event = st.text_input("New event name", value="Upcoming Workshop")
    else:
        new_event = ""
    if st.button("Generate email with Groq", type="primary"):
        if not api_key:
            st.error("Add your Groq API key in the sidebar or configure GROQ_API_KEY.")
        else:
            try:
                client = Groq(api_key=api_key)
                prompt = build_email_prompt(kind, selected_event, selected_department, new_event)
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You write concise, respectful college event emails. Follow the requested placeholders exactly."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.4,
                    max_tokens=450,
                )
                template = response.choices[0].message.content or ""
                filled = fill_placeholders(
                    template,
                    {"name": attendee_name.strip() or "Attendee",
                     "event": new_event if kind == "invite" else selected_event,
                     "department": selected_department}
                )
                remaining = find_unfilled_placeholders(filled)
                st.session_state["last_email"] = filled
                st.session_state["last_email_remaining"] = remaining
            except Exception as exc:
                st.error(f"Groq API request failed: {exc}")

if "last_email" in st.session_state:
    st.markdown("#### Email preview")
    st.text_area("Generated email", st.session_state["last_email"], height=220)
    remaining = st.session_state.get("last_email_remaining", [])
    if remaining:
        st.error("Unfilled placeholders remain: " + ", ".join(remaining))
    else:
        st.success("Placeholder check passed: no unfilled placeholders remain.")
    st.download_button("Download email preview", st.session_state["last_email"], file_name="email_preview.txt")

st.divider()
st.subheader("HOD event report")
if st.button("Generate one-paragraph HOD report"):
    if not api_key:
        st.error("Add your Groq API key in the sidebar or configure GROQ_API_KEY.")
    else:
        try:
            # Only aggregated, non-identifying metrics are sent to the LLM.
            report_data = events.to_dict(orient="records")
            report_prompt = build_report_prompt(report_data, len(df))
            client = Groq(api_key=api_key)
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are an academic event reporting assistant. Be factual and concise."},
                    {"role": "user", "content": report_prompt}
                ],
                temperature=0.2,
                max_tokens=300,
            )
            report = response.choices[0].message.content or "No report was returned."
            st.write(report)
            st.download_button("Download HOD report", report, file_name="hod_event_report.txt")
        except Exception as exc:
            st.error(f"Groq API request failed: {exc}")

st.caption("Responsible AI: use synthetic or approved data only. Do not upload confidential information.")
