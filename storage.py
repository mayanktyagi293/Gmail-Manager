import sqlite3
import os
from datetime import datetime

DB_NAME = "processed_emails.db"

def init_db():
    """Initialize the database and create the table if it doesn't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emails (
            email_id TEXT PRIMARY KEY,
            subject TEXT,
            sender TEXT,
            processed_date TEXT,
            action_required BOOLEAN,
            action_summary TEXT
        )
    ''')
    conn.commit()
    conn.close()

def email_exists(email_id):
    """Check if an email has already been processed."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM emails WHERE email_id = ?', (email_id,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def save_email_result(email_id, subject, sender, action_required, action_summary):
    """Save the analysis result of an email."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    processed_date = datetime.now().isoformat()
    try:
        cursor.execute('''
            INSERT INTO emails (email_id, subject, sender, processed_date, action_required, action_summary)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (email_id, subject, sender, processed_date, action_required, action_summary))
        conn.commit()
    except sqlite3.IntegrityError:
        print(f"Email {email_id} already exists in DB.")
    finally:
        conn.close()

def get_pending_actions_for_today():
    """Retrieve emails that require action processed today."""
    # simple check for now, can be improved to check date string match
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get today's date prefix (YYYY-MM-DD)
    today_prefix = datetime.now().isoformat()[:10]
    
    cursor.execute('''
        SELECT * FROM emails 
        WHERE action_required = 1 
        AND processed_date LIKE ?
    ''', (f'{today_prefix}%',))
    
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_recent_emails(limit=20):
    """Retrieve the most recent processed emails."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM emails 
        ORDER BY processed_date DESC 
        LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows
