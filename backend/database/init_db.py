import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', '..', 'database', 'student_database.db')

# Ensure dir
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create Tables
    cursor.execute("DROP TABLE IF EXISTS users")
    cursor.execute("DROP TABLE IF EXISTS students")
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS students (
                        student_id TEXT PRIMARY KEY,
                        name TEXT,
                        age INTEGER,
                        gender INTEGER)''')
                        
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        username TEXT PRIMARY KEY,
                        password TEXT,
                        role TEXT,
                        student_id TEXT)''')
                        
    cursor.execute('''CREATE TABLE IF NOT EXISTS academic_records (
                        record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        student_id TEXT,
                        attendance REAL,
                        study_hours REAL,
                        assignments INTEGER,
                        prev_grade REAL,
                        predicted_grade TEXT,
                        risk_level TEXT,
                        score REAL,
                        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS support_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender_name TEXT,
                        sender_role TEXT,
                        message TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # Seed User Accounts
    cursor.execute("INSERT OR REPLACE INTO users (username, password, role) VALUES ('admin', 'admin', 'teacher')")
    cursor.execute("INSERT OR REPLACE INTO users (username, password, role, student_id) VALUES ('Alex Johnson', 'pass99', 'student', 'S1001')")

    # Seed Sample Record for Alex Johnson
    cursor.execute("INSERT OR REPLACE INTO students (student_id, name, age, gender) VALUES ('S1001', 'Alex Johnson', 20, 1)")
    cursor.execute("INSERT INTO academic_records (student_id, attendance, prev_grade, predicted_grade, risk_level, score) VALUES ('S1001', 92.5, 88.0, 'A', 'Low', 94.2)")

    conn.commit()
    conn.close()
    print(f"Database initialized and seeded: {DB_PATH}")

if __name__ == '__main__':
    init_db()
