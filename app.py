from datetime import date

import streamlit as st

import database as db

# --- Setup ---
STAGES = ["Applied", "OA", "Interview", "Offer", "Rejected"]
st.title("Job Application Tracker")
db.create_table()  # does nothing if the table already exists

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