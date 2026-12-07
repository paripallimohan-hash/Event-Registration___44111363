import re
import pandas as pd

REQUIRED_COLUMNS = [
    "reg_id", "event_name", "department", "year_of_study",
    "registered_on", "attended", "feedback_score"
]

def validate_dataframe(df):
    if df is None or len(df.columns) == 0:
        return False, "The CSV has no columns."
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return False, "Missing required columns: " + ", ".join(missing)
    if df.empty:
        return False, "The CSV contains no registration rows."
    if not df["attended"].astype(str).str.strip().str.lower().isin(["yes", "no"]).all():
        return False, "The 'attended' column must contain only Yes or No."
    years = pd.to_numeric(df["year_of_study"], errors="coerce")
    if years.isna().any() or not years.isin([1, 2, 3, 4]).all():
        return False, "'year_of_study' must contain values from 1 to 4."
    feedback = pd.to_numeric(df["feedback_score"], errors="coerce")
    valid_feedback = feedback.dropna()
    if not valid_feedback.between(1, 5).all():
        return False, "'feedback_score' must be blank or a number from 1 to 5."
    return True, "Valid dataset."

def _normalise_attended(series):
    return series.astype(str).str.strip().str.lower().eq("yes")

def event_metrics(df):
    work = df.copy()
    work["_attended"] = _normalise_attended(work["attended"])
    work["feedback_score"] = pd.to_numeric(work["feedback_score"], errors="coerce")
    result = work.groupby("event_name", dropna=False).agg(
        registrations=("reg_id", "count"),
        attendees=("_attended", "sum"),
        average_feedback=("feedback_score", "mean")
    ).reset_index()
    result["attendance_rate_pct"] = (
        result["attendees"] / result["registrations"].replace(0, pd.NA) * 100
    ).fillna(0).round(1)
    result["average_feedback"] = result["average_feedback"].round(2)
    return result

def department_metrics(df):
    work = df.copy()
    work["_attended"] = _normalise_attended(work["attended"])
    work["feedback_score"] = pd.to_numeric(work["feedback_score"], errors="coerce")
    result = work.groupby("department", dropna=False).agg(
        registrations=("reg_id", "count"),
        attendees=("_attended", "sum"),
        average_feedback=("feedback_score", "mean")
    ).reset_index()
    result["attendance_rate_pct"] = (
        result["attendees"] / result["registrations"].replace(0, pd.NA) * 100
    ).fillna(0).round(1)
    result["average_feedback"] = result["average_feedback"].round(2)
    return result

def build_email_prompt(kind, event, department, new_event=""):
    descriptions = {
        "thank_you": "Write a warm thank-you email to a student who attended the event.",
        "missed_you": "Write a polite, supportive email to a registered student who did not attend. Invite them to future activities without blame.",
        "invite": "Write an engaging invitation email for a new college event."
    }
    event_value = new_event if kind == "invite" and new_event else event
    return (
        f"{descriptions[kind]}\n"
        f"Event: {event_value}\nDepartment: {department}\n"
        "Use the exact placeholders {name}, {event}, and {department} in the email body. "
        "Do not invent dates, venues, links, or contact details. Include a subject line. "
        "Return only the email text. Do not include real names or email addresses."
    )

def build_report_prompt(event_records, total_registrations):
    return (
        "Write exactly one concise paragraph for the Head of Department (HOD). "
        "Summarise registration and attendance patterns and feedback across events. "
        "Use only the supplied computed figures; do not invent explanations or numbers.\n"
        f"Total registrations: {total_registrations}\n"
        f"Computed event metrics: {event_records}"
    )

def fill_placeholders(template, values):
    result = template
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    return result

def find_unfilled_placeholders(text):
    return sorted(set(re.findall(r"\{[a-zA-Z_][a-zA-Z0-9_]*\}", text)))
