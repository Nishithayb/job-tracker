from datetime import date

import streamlit as st

import analyzer
import database as db

# --- Setup ---
STAGES = ["Applied", "OA", "Interview", "Offer", "Rejected"]
st.set_page_config(page_title="Job Application Tracker", layout="wide")
db.create_table()  # does nothing if the table already exists

# --- Sidebar form to add an application ---
st.sidebar.header("🛠️ Your Skills")
my_skills = st.sidebar.text_area(
    "List your skills (comma or line separated)",
    value="Python, SQL, Docker, AWS, React, Git, REST API",
    help="The analyzer compares these with the job description.")
st.sidebar.divider()

st.sidebar.header("🔑 API Settings")
api_key = st.sidebar.text_input(
    "API Key (Optional override)", type="password",
    help="Leave blank to use the key in .streamlit/secrets.toml.")
st.sidebar.divider()

st.sidebar.header("➕ Add New Application")
with st.sidebar.form("add_application", clear_on_submit=True):
    company = st.text_input("Company Name*")
    role = st.text_input("Role / Position*")
    salary = st.text_input("Salary / Compensation")
    stage = st.selectbox("Stage", STAGES)
    date_applied = st.date_input("Date Applied")
    link = st.text_input("Job Link")
    submitted = st.form_submit_button("Add")

# --- Save the entry (company and role are required) ---
if submitted:
    if company.strip() and role.strip():
        db.add_application(company.strip(), role.strip(), salary.strip(),
                           stage, date_applied, link.strip())
        st.sidebar.success("Added!")
    else:
        st.sidebar.error("Company and role are required.")


# --- Sidebar filters ---
st.sidebar.header("Filter")
stage_filter = st.sidebar.selectbox("Filter by stage", ["All"] + STAGES)
search = st.sidebar.text_input("Search company or role")


# --- Save a new stage when its dropdown changes ---
def change_stage(app_id):
    db.update_stage(app_id, st.session_state[f"stage_{app_id}"])


tracker_tab, analyzer_tab = st.tabs(["💼 Application Tracker", "🤖 AI Job Analyzer"])

with tracker_tab:
    st.title("💼 Application Tracker")
    # --- Dashboard cards (always count all applications) ---
    stats = db.get_stats()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total", stats["total"], border=True)
    col2.metric("Interviews", stats["interviews"], border=True)
    col3.metric("Offers", stats["offers"], border=True)
    col4.metric("Response rate", f"{stats['response_rate']:.0f}%", border=True)

    # --- Show the filtered applications as a list ---
    applications = db.get_applications(stage_filter, search.strip())
    if not stats["total"]:
        st.info("No applications yet. Add one from the sidebar.")
    elif not applications:
        st.info("No applications match your filters.")

    for app in applications:
        with st.container(border=True):
            st.subheader(f"{app['role']} at {app['company']}")
            st.write(f"**Salary:** {app['salary'] or 'Not specified'}")
            st.write(f"**Applied on:** {date.fromisoformat(app['applied_on']):%d %b %Y}")
            if app["link"]:
                st.markdown(f"[Job link]({app['link']})")
            st.selectbox("Stage", STAGES, index=STAGES.index(app["stage"]),
                         key=f"stage_{app['id']}", on_change=change_stage, args=(app["id"],))
            st.button("Delete", key=f"delete_{app['id']}",
                      on_click=db.delete_application, args=(app["id"],))

# --- Job description analyzer ---
with analyzer_tab:
    st.title("🤖 AI Job Analyzer")
    st.write("Paste a job description below to analyze required skills "
             "against your skill profile.")
    left, right = st.columns(2)
    use_ai = left.toggle("Enable AI Mode",
                         help="Off: keyword matching. On: analysis by Groq.")
    right.selectbox("AI Model Provider", ["Groq (GPT-OSS 120B)"],
                    disabled=not use_ai)
    job_description = st.text_area(
        "Paste Job Description Here", height=250,
        placeholder="Paste the requirements or description from the job posting...")
    if st.button("Analyze Job Description", type="primary"):
        if not job_description.strip():
            st.warning("Paste a job description first.")
        else:
            with st.spinner("Analyzing..."):
                if use_ai:
                    result = analyzer.analyze_with_ai(job_description, my_skills, api_key)
                else:
                    result = analyzer.analyze_with_keywords(job_description, my_skills)
            st.divider()
            if result["message"]:
                st.warning(result["message"])
            st.caption(f"Result produced by: {result['mode']} mode")
            if not result["required"]:
                st.warning("No skills were found in this description.")
            else:
                st.metric("Match Score", f"{result['score']:.1f}%")
                st.caption("ℹ️ **Note:** This score represents the **share of listed "
                           "requirements you already cover**, not a prediction of "
                           "getting hired.")
                if result["summary"]:
                    st.subheader("💡 Summary & Insights")
                    st.write(result["summary"])
                missing_col, matched_col = st.columns(2)
                missing_col.subheader("❌ Missing Skills")
                if result["missing"]:
                    missing_col.markdown(
                        "\n".join(f"- **{s}**" for s in result["missing"]))
                else:
                    missing_col.success(
                        "Great job! You cover all detected skill requirements.")
                matched_col.subheader("✅ Matched Skills")
                if result["have"]:
                    matched_col.markdown(
                        "\n".join(f"- **{s}**" for s in result["have"]))
                else:
                    matched_col.write("None yet.")