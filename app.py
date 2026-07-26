import streamlit as st
import sqlite3
import pandas as pd
from agent import chat_with_aegis

st.set_page_config(page_title="Aegis AI Coordinator", layout="wide", page_icon="🛡️")

st.title("🛡️ Aegis — Air-Gapped Enterprise Service Desk & Dispatcher")

# Split layout: Chatbot on Left, Live Command Center on Right
col1, col2 = st.columns([1, 1])

with col1:
    st.header("💬 Chat with Aegis")
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello, I am Aegis, Acme Corp's Enterprise AI Support Coordinator. How can I assist you with IT or Facilities today?"}
        ]
        
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            
    user_input = st.chat_input("Report an IT, Facilities, or Security issue here...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)
            
        with st.chat_message("assistant"):
            with st.spinner("Aegis is processing local tool calls..."):
                reply = chat_with_aegis(user_input)
                st.write(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
                st.rerun()

with col2:
    st.header("📊 Live Command Center")
    
    conn = sqlite3.connect('aegis.db')
    
    st.subheader("🚨 Support & Incident Tickets")
    try:
        tickets_df = pd.read_sql_query("SELECT id, caller_name, issue_type, location, priority, summary, status, created_at FROM tickets ORDER BY id DESC", conn)
        st.dataframe(tickets_df, use_container_width=True)
    except Exception as e:
        st.info("No tickets recorded yet.")
        
    st.subheader("📟 On-Call Dispatch Status")
    try:
        oncall_df = pd.read_sql_query("SELECT department, staff_name, phone, status FROM on_call", conn)
        st.dataframe(oncall_df, use_container_width=True)
    except Exception as e:
        st.info("No on-call data loaded.")
        
    conn.close()
