import sqlite3
import os

# Adjust path for modular structure
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', '..', 'database', 'student_database.db')

def db_query(query, params=(), one=False):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(query, params)
    rv = cursor.fetchall()
    conn.commit()
    conn.close()
    return (rv[0] if rv else None) if one else rv

def get_student_records():
    return db_query('''
        SELECT s.student_id, s.name, a.attendance, a.prev_grade, a.predicted_grade, a.risk_level, a.score, a.date
        FROM students s
        LEFT JOIN academic_records a ON s.student_id = a.student_id
        GROUP BY s.student_id
        ORDER BY a.date DESC
    ''')

def save_student_prediction(student_id, name, age, gender, attendance, study_time, assignments, prev_grade, grade, risk_level, score):
    # 1. Update/Insert into Students
    db_query("INSERT OR IGNORE INTO students (student_id, name, age, gender) VALUES (?, ?, ?, ?)",
             (student_id, name, age, gender))

    # 2. Store Academic Record
    db_query('''INSERT INTO academic_records (student_id, attendance, study_hours, assignments, prev_grade, predicted_grade, risk_level, score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
             (student_id, attendance, study_time, assignments, prev_grade, grade, risk_level, score))

def save_message(sender_name, sender_role, message):
    db_query("INSERT INTO support_messages (sender_name, sender_role, message) VALUES (?, ?, ?)",
             (sender_name, sender_role, message))

def get_messages():
    return db_query("SELECT id, sender_name, sender_role, message, timestamp FROM support_messages ORDER BY timestamp DESC")

def save_dm(sender_name, sender_role, recipient_name, message):
    db_query("INSERT INTO direct_messages (sender_name, sender_role, recipient_name, message) VALUES (?, ?, ?, ?)",
             (sender_name, sender_role, recipient_name, message))

def get_dms(user1, user2):
    return db_query("SELECT id, sender_name, sender_role, recipient_name, message, timestamp FROM direct_messages WHERE (sender_name=? AND recipient_name=?) OR (sender_name=? AND recipient_name=?) ORDER BY timestamp ASC", (user1, user2, user2, user1))

def delete_dms(user1, user2):
    db_query("DELETE FROM direct_messages WHERE (sender_name=? AND recipient_name=?) OR (sender_name=? AND recipient_name=?)", (user1, user2, user2, user1))
