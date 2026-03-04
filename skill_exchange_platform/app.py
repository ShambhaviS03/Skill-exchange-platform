"""
Skill Exchange Platform - Complete DBMS Mini Project
Python + Streamlit + SQLite
Demonstrates ER design, normalization, CRUD, JOIN queries
"""

import streamlit as st
import sqlite3
import pandas as pd
from database import init_db, get_db_connection, register_user, offer_skill, request_skill

st.set_page_config(page_title="Skill Exchange Platform", layout="wide")

st.title("🛠️ Skill Exchange Platform")
st.markdown("---")

# Initialize database on first run
init_db()

# Sidebar navigation - UPDATED with View Users
page = st.sidebar.selectbox("Navigate", ["📝 Register User", "👥 View Users", "➕ Offer Skill", "🔍 Request Skill", "🔄 View Exchanges"])

if page == "📝 Register User":
    st.header("👤 Register New User")
    with st.form("user_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name")
        with col2:
            email = st.text_input("Email")
        submitted = st.form_submit_button("✅ Register")
        if submitted:
            if register_user(name, email):
                st.success("🎉 User registered successfully!")
                st.balloons()
            else:
                st.error("❌ Email already exists!")

elif page == "👥 View Users":  # ← NEW PAGE
    st.header("👥 Registered Users")
    st.markdown("*All users in the database*")
    
    conn = get_db_connection()
    query = """
    SELECT user_id, name, email, created_at 
    FROM Users 
    ORDER BY created_at DESC
    """
    df_users = pd.read_sql_query(query, conn)
    conn.close()
    
    if not df_users.empty:
        st.dataframe(df_users, use_container_width=True, hide_index=False)
        col1, col2, col3 = st.columns(3)
        col1.metric("📊 Total Users", len(df_users))
        col2.metric("👤 Latest User", df_users.iloc[0]['name'])
        col3.metric("📧 Unique Emails", df_users['email'].nunique())
    else:
        st.info("😔 No users registered yet! Register some first.")

elif page == "➕ Offer Skill":
    st.header("✨ Offer a Skill You Can Teach")
    with st.form("offer_form"):
        col1, col2 = st.columns(2)
        with col1:
            user_email = st.text_input("Your Email")
        with col2:
            skill = st.text_input("Skill Name")
        submitted = st.form_submit_button("➕ Offer Skill")
        if submitted:
            if offer_skill(user_email, skill):
                st.success("✅ Skill offered!")
            else:
                st.error("❌ User not found or error!")

elif page == "🔍 Request Skill":
    st.header("🎯 Request a Skill You Want to Learn")
    with st.form("request_form"):
        col1, col2 = st.columns(2)
        with col1:
            user_email = st.text_input("Your Email")
        with col2:
            skill = st.text_input("Skill Name")
        submitted = st.form_submit_button("🔍 Request Skill")
        if submitted:
            if request_skill(user_email, skill):
                st.success("✅ Skill request added!")
            else:
                st.error("❌ User not found or error!")

elif page == "🔄 View Exchanges":
    st.header("🔗 Potential Skill Exchanges")
    st.markdown("*Matches where someone offers what another requests*")
    
    conn = get_db_connection()
    query = """
    SELECT 
        u1.name AS Offerer,
        os.skill_name AS Skill,
        u2.name AS Requester,
        u1.email AS Offerer_Email,
        u2.email AS Requester_Email
    FROM offered_skills os
    JOIN Users u1 ON os.user_id = u1.user_id
    JOIN requested_skills rs ON os.skill_name = rs.skill_name
    JOIN Users u2 ON rs.user_id = u2.user_id
    WHERE u1.user_id != u2.user_id
    GROUP BY u1.user_id, u2.user_id, os.skill_name
    ORDER BY os.skill_name
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        st.metric("Total Matches Found", len(df))
    else:
        st.info("😔 No exchanges yet. Add more skills!")
