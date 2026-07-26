import streamlit as st
import sqlite3
import pandas as pd
from agent import chat_with_aegis, create_internal_ticket, dispatch_on_call_staff, update_ticket_status

# --- Page Configuration ---
st.set_page_config(
    page_title="Aegis — Enterprise AI Coordinator",
    layout="wide",
    page_icon="🛡️",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern, Premium Styling
st.markdown("""
<style>
    /* Metric Cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        margin-bottom: 10px;
    }
    .metric-val {
        font-size: 24px;
        font-weight: 700;
        color: #00d2ff;
    }
    .metric-label {
        font-size: 12px;
        color: #a0aec0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Employee Banner */
    .role-banner-emp {
        background: linear-gradient(90deg, #1C4532 0%, #22543D 100%);
        border-left: 5px solid #38A169;
        padding: 16px 24px;
        border-radius: 10px;
        margin-bottom: 24px;
    }
    
    /* Tech Header Banner */
    .role-banner-tech {
        background: linear-gradient(90deg, #1A365D 0%, #2A4365 100%);
        border-left: 5px solid #3182CE;
        padding: 16px 24px;
        border-radius: 10px;
        margin-bottom: 24px;
    }

    /* Ticket Card */
    .ticket-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Helper DB Functions
def get_db_connection():
    return sqlite3.connect('aegis.db')

def fetch_tickets():
    conn = get_db_connection()
    try:
        df = pd.read_sql_query("SELECT id, caller_name, department, issue_type, location, priority, summary, status, assigned_to, resolution_notes, created_at FROM tickets ORDER BY id DESC", conn)
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df

def fetch_oncall():
    conn = get_db_connection()
    try:
        df = pd.read_sql_query("SELECT department, staff_name, phone, status FROM on_call", conn)
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df

def reset_oncall_status(dept, new_status="READY"):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE on_call SET status = ? WHERE department = ?", (new_status, dept))
    conn.commit()
    conn.close()

# --- SIDEBAR: Persona Switcher ---
st.sidebar.title("🛡️ Aegis Portal")
st.sidebar.markdown("---")

role = st.sidebar.radio(
    "Select Your Role:",
    ["👤 Employee / Customer", "🛠️ Support Technician"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.caption("🔒 **System Boundary:** Dell Pro Max GB10")
st.sidebar.caption("🛡️ **Security:** 100% Air-Gapped Local Inference")

tickets_df = fetch_tickets()
oncall_df = fetch_oncall()


# ==============================================================================
# 👤 ROLE 1: EMPLOYEE / CUSTOMER PORTAL
# ==============================================================================
if "employee" in role.lower():
    st.markdown("""
    <div class="role-banner-emp">
        <h2 style="margin:0; color:#FFFFFF;">👤 Employee Self-Service Support Portal</h2>
        <p style="margin:5px 0 0 0; color:#CBD5E0;">Submit a new IT, Facilities, or Security ticket, or track the live status of your requests.</p>
    </div>
    """, unsafe_allow_html=True)

    emp_tab1, emp_tab2 = st.tabs(["➕ Submit Support Ticket", "🔍 Track Ticket Status"])

    # --- TAB 1: SUBMIT NEW TICKET ---
    with emp_tab1:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("📝 Quick Incident Form")
            st.caption("Submit a structured request directly to the support queue.")

            with st.form("employee_ticket_form", clear_on_submit=True):
                caller_name = st.text_input("Your Name:", value="Employee")
                dept_name = st.selectbox("Department:", ["Engineering", "Finance", "HR", "Operations", "Sales", "Executive"])
                issue_type = st.selectbox("Category:", ["IT", "Facilities", "Security"])
                location = st.text_input("Physical Location:", placeholder="e.g. Server Room B, 3rd Floor Breakroom")
                priority = st.selectbox("Urgency / Priority:", ["Low", "Medium", "High", "CRITICAL"])
                summary = st.text_area("Problem Summary / Description:", placeholder="Describe what happened or what assistance is needed...")

                submit_btn = st.form_submit_button("🚀 Submit Support Ticket")

                if submit_btn:
                    if not summary or not location:
                        st.error("Please provide both a location and problem description.")
                    else:
                        ticket_res = create_internal_ticket(
                            caller_name=caller_name,
                            department=dept_name,
                            issue_type=issue_type,
                            location=location,
                            priority=priority,
                            summary=summary
                        )
                        import json
                        res_obj = json.loads(ticket_res)
                        
                        if priority in ["High", "CRITICAL"]:
                            dept_map = {"IT": "IT Helpdesk", "Facilities": "Facilities", "Security": "Security"}
                            dispatch_on_call_staff(dept_map.get(issue_type, "Facilities"))
                            st.error(f"🚨 **CRITICAL INCIDENT LOGGED (Ticket #{res_obj.get('ticket_id')})**: Emergency on-call team has been dispatched!")
                        else:
                            st.success(f"✅ **Ticket #{res_obj.get('ticket_id')} Created**: Support team has received your request.")
                        st.rerun()

        with col2:
            st.subheader("💬 AI Support Assistant (Aegis Chat)")
            st.caption("Prefer conversational help? Report your issue in natural language.")

            if "emp_chat" not in st.session_state:
                st.session_state.emp_chat = [
                    {"role": "assistant", "content": "Hello! I am Aegis, Acme Corp's AI Support Assistant. Describe your issue (e.g. 'Laptop screen broken in Room 204') and I will log it for you."}
                ]

            for msg in st.session_state.emp_chat:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])

            user_msg = st.chat_input("Describe your IT or Facilities problem...")
            if user_msg:
                st.session_state.emp_chat.append({"role": "user", "content": user_msg})
                with st.chat_message("user"):
                    st.write(user_msg)

                with st.chat_message("assistant"):
                    with st.spinner("Aegis processing your request..."):
                        reply = chat_with_aegis(user_msg, role_context="employee")
                        st.write(reply)
                        st.session_state.emp_chat.append({"role": "assistant", "content": reply})
                        st.rerun()

    # --- TAB 2: TRACK MY TICKET STATUS ---
    with emp_tab2:
        st.subheader("📋 Support Request Live Status")

        if not tickets_df.empty:
            # Display clean customer-facing table
            display_df = tickets_df[['id', 'summary', 'issue_type', 'location', 'priority', 'status', 'assigned_to', 'created_at']].copy()
            display_df.columns = ['Ticket ID', 'Issue Summary', 'Category', 'Location', 'Priority', 'Status', 'Assigned Tech', 'Date Logged']
            
            st.dataframe(display_df, use_container_width=True, height=280)

            st.markdown("---")
            st.subheader("🔍 Ticket Detail Inspector")
            
            ticket_ids = tickets_df['id'].tolist()
            selected_id = st.selectbox("Select Ticket ID to View Details:", ticket_ids)
            
            if selected_id:
                t = tickets_df[tickets_df['id'] == selected_id].iloc[0]
                
                status_color = "🟢" if t['status'] == 'Resolved' else ("🟣" if t['status'] == 'In Progress' else "🔵")
                
                st.markdown(f"""
                <div class="ticket-card">
                    <h4>Ticket #{t['id']} — {t['summary']}</h4>
                    <p><b>Status:</b> {status_color} <b>{t['status']}</b> &nbsp;|&nbsp; <b>Priority:</b> {t['priority']} &nbsp;|&nbsp; <b>Category:</b> {t['issue_type']}</p>
                    <p><b>Caller:</b> {t['caller_name']} ({t['department']}) &nbsp;|&nbsp; <b>Location:</b> {t['location']}</p>
                    <p><b>Assigned Technician:</b> {t['assigned_to']}</p>
                    <p><b>Resolution Notes:</b> {t['resolution_notes'] if t['resolution_notes'] else '<i>Pending technician resolution...</i>'}</p>
                    <p><small style="color:#A0AEC0;">Logged at: {t['created_at']}</small></p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("You have no active support tickets recorded.")


# ==============================================================================
# 🛠️ ROLE 2: SUPPORT TECHNICIAN WORKBENCH
# ==============================================================================
else:
    st.markdown("""
    <div class="role-banner-tech">
        <h2 style="margin:0; color:#FFFFFF;">🛠️ Support Technician Command Center</h2>
        <p style="margin:5px 0 0 0; color:#E2E8F0;">Internal workbench for helpdesk engineers to triage tickets, assign technicians, update resolution notes, and manage on-call alerts.</p>
    </div>
    """, unsafe_allow_html=True)

    # Top Metric Summary Cards for Technicians
    open_cnt = len(tickets_df[tickets_df['status'] == 'Open']) if not tickets_df.empty else 0
    prog_cnt = len(tickets_df[tickets_df['status'] == 'In Progress']) if not tickets_df.empty else 0
    res_cnt = len(tickets_df[tickets_df['status'] == 'Resolved']) if not tickets_df.empty else 0
    crit_cnt = len(tickets_df[tickets_df['priority'].isin(['High', 'CRITICAL'])]) if not tickets_df.empty else 0

    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{open_cnt}</div><div class="metric-label">Open Queue</div></div>', unsafe_allow_html=True)
    with mc2:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{prog_cnt}</div><div class="metric-label">In Progress</div></div>', unsafe_allow_html=True)
    with mc3:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{res_cnt}</div><div class="metric-label">Resolved</div></div>', unsafe_allow_html=True)
    with mc4:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:#FF4B4B;">{crit_cnt}</div><div class="metric-label">High / Critical</div></div>', unsafe_allow_html=True)

    tech_tab1, tech_tab2 = st.tabs(["📝 Ticket Resolution Workbench", "💬 Aegis Tech Co-Pilot & Master DB"])

    with tech_tab1:
        col_w1, col_w2 = st.columns([1, 1])

        with col_w1:
            st.subheader("🔧 Manage Ticket & Update Status")

            if not tickets_df.empty:
                ticket_options = [f"Ticket #{row['id']}: {row['summary']} ({row['priority']})" for _, row in tickets_df.iterrows()]
                selected_option = st.selectbox("Select Ticket to Manage:", ticket_options)

                selected_id = int(selected_option.split(":")[0].replace("Ticket #", "").strip())
                selected_ticket = tickets_df[tickets_df['id'] == selected_id].iloc[0]

                st.markdown(f"""
                **Reporter:** {selected_ticket['caller_name']} ({selected_ticket['department']})  
                **Location:** `{selected_ticket['location']}` | **Category:** `{selected_ticket['issue_type']}`  
                **Logged At:** `{selected_ticket['created_at']}`
                """, unsafe_allow_html=True)

                st.divider()

                with st.form("tech_update_form"):
                    new_status = st.selectbox(
                        "Update Status:",
                        ["Open", "In Progress", "Resolved", "Closed"],
                        index=["Open", "In Progress", "Resolved", "Closed"].index(selected_ticket['status']) if selected_ticket['status'] in ["Open", "In Progress", "Resolved", "Closed"] else 0
                    )

                    assigned_tech = st.selectbox(
                        "Assign Technician:",
                        ["Unassigned", "Alex Rivera (IT)", "Sarah Jenkins (Facilities)", "Marcus Vance (Security)"],
                        index=0
                    )

                    res_notes = st.text_area("Technician Resolution & Work Notes:", value=selected_ticket['resolution_notes'] or "")

                    submit_update = st.form_submit_button("💾 Save Ticket Updates")
                    if submit_update:
                        update_ticket_status(selected_id, new_status, assigned_tech, res_notes)
                        st.success(f"✅ Ticket #{selected_id} updated successfully!")
                        st.rerun()
            else:
                st.info("No tickets currently in the database.")

        with col_w2:
            st.subheader("📟 On-Call Dispatch Management")
            if not oncall_df.empty:
                st.dataframe(oncall_df, use_container_width=True)

                st.markdown("**Reset On-Call Status:**")
                c1, c2, c3 = st.columns(3)
                with c1:
                    if st.button("Reset Facilities"):
                        reset_oncall_status("Facilities", "READY")
                        st.rerun()
                with c2:
                    if st.button("Reset IT Helpdesk"):
                        reset_oncall_status("IT Helpdesk", "READY")
                        st.rerun()
                with c3:
                    if st.button("Reset Security"):
                        reset_oncall_status("Security", "READY")
                        st.rerun()

    with tech_tab2:
        col_c1, col_c2 = st.columns([1, 1])

        with col_c1:
            st.subheader("🤖 Aegis Tech Co-Pilot")
            st.caption("Ask Aegis for diagnostic steps, SOPs, or natural language database updates.")

            if "tech_messages" not in st.session_state:
                st.session_state.tech_messages = [
                    {"role": "assistant", "content": "Greetings Technician. I am Aegis Co-Pilot. I can help with diagnostic SOPs, ticket lookups, or executing database updates."}
                ]

            for msg in st.session_state.tech_messages:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])

            tech_input = st.chat_input("Ask Aegis Co-Pilot (e.g. 'Mark ticket 1 as Resolved and add notes: replaced AC compressor')...")
            if tech_input:
                st.session_state.tech_messages.append({"role": "user", "content": tech_input})
                with st.chat_message("user"):
                    st.write(tech_input)

                with st.chat_message("assistant"):
                    with st.spinner("Aegis Co-Pilot analyzing..."):
                        reply = chat_with_aegis(tech_input, role_context="tech")
                        st.write(reply)
                        st.session_state.tech_messages.append({"role": "assistant", "content": reply})
                        st.rerun()

        with col_c2:
            st.subheader("📊 Complete Master Ticket Database Matrix")
            if not tickets_df.empty:
                st.dataframe(tickets_df, use_container_width=True, height=450)
            else:
                st.info("No tickets recorded.")
