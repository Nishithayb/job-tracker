import streamlit as st

# --- Setup ---
STAGES = ["Applied", "OA", "Interview", "Offer", "Rejected"]
st.title("Job Application Tracker")

# --- Storage (lasts only for the current browser session) ---
if "applications" not in st.session_state:
    st.session_state.applications = []

# --- Sidebar form to add an application ---
with st.sidebar.form("add_application", clear_on_submit=True):
    st.header("Add application")
    company = st.text_input("Company")
    role = st.text_input("Role")
    salary = st.text_input("Salary")
    stage = st.selectbox("Stage", STAGES)
    date_applied = st.date_input("Date applied")
    link = st.text_input("Job link")
    submitted = st.form_submit_button("Add")

# --- Save the entry (company and role are required) ---
if submitted:
    if company.strip() and role.strip():
        st.session_state.applications.append({
            "company": company.strip(),
            "role": role.strip(),
            "salary": salary.strip(),
            "stage": stage,
            "date": date_applied,
            "link": link.strip(),
        })
        st.sidebar.success("Added!")
    else:
        st.sidebar.error("Company and role are required.")

# --- Show all applications as a list ---
if not st.session_state.applications:
    st.info("No applications yet. Add one from the sidebar.")

for app in st.session_state.applications:
    with st.container(border=True):
        st.subheader(f"{app['role']} at {app['company']}")
        st.write(f"**Stage:** {app['stage']}")
        st.write(f"**Salary:** {app['salary'] or 'Not specified'}")
        st.write(f"**Applied on:** {app['date']:%d %b %Y}")
        if app["link"]:
            st.markdown(f"[Job link]({app['link']})")