"""
Database module for Skill Exchange Platform
Handles SQLite connection, table creation, CRUD operations
Demonstrates DBMS concepts: Keys, Relationships, Normalization, JOINs
"""

import sqlite3
import streamlit as st
import pandas as pd


DB_FILE = "skill_exchange.db"

def get_db_connection():
    """Create persistent SQLite connection with foreign keys enabled"""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def init_db():
    """Create all tables with proper constraints (PK, FK, UNIQUE)"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Users table (Entity 1)
    c.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # OfferedSkills table (1:N relationship with Users)
    c.execute('''
        CREATE TABLE IF NOT EXISTS offered_skills (
            skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES Users (user_id) ON DELETE CASCADE
        )
    ''')
    
    # RequestedSkills table (1:N relationship with Users)
    c.execute('''
        CREATE TABLE IF NOT EXISTS requested_skills (
            req_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES Users (user_id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()
    st.session_state.db_initialized = True

def register_user(name: str, email: str) -> bool:
    """CRUD: CREATE - Insert new user"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("INSERT INTO Users (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def offer_skill(user_email: str, skill_name: str) -> bool:
    """CRUD: CREATE - Add offered skill (with FK check)"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Get user_id first (demonstrates SELECT before INSERT)
    c.execute("SELECT user_id FROM Users WHERE email=?", (user_email,))
    user = c.fetchone()
    
    if user:
        c.execute("INSERT INTO offered_skills (user_id, skill_name) VALUES (?, ?)", 
                 (user[0], skill_name))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False

def request_skill(user_email: str, skill_name: str) -> bool:
    """CRUD: CREATE - Add requested skill"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute("SELECT user_id FROM Users WHERE email=?", (user_email,))
    user = c.fetchone()
    
    if user:
        c.execute("INSERT INTO requested_skills (user_id, skill_name) VALUES (?, ?)", 
                 (user[0], skill_name))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False

def get_exchanges():
    """CRUD: READ - Complex JOIN query for exchanges (demonstrates relationships)"""
    conn = get_db_connection()
    query = """
    SELECT 
        u1.name AS Offerer, os.skill_name AS Skill, u2.name AS Requester
    FROM offered_skills os
    JOIN Users u1 ON os.user_id = u1.user_id
    JOIN requested_skills rs ON os.skill_name = rs.skill_name
    JOIN Users u2 ON rs.user_id = u2.user_id
    WHERE u1.user_id != u2.user_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df
