import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from database.queries import db_query, save_student_prediction

students = [
    # (name, age, gender, attendance, study_time, assignments, prev_grade, grade, risk_level, score)
    ("Alice Johnson",    20, 0, 92.0, 12, 18, 88.0, "A", "Low",    91.0),
    ("Bob Smith",        21, 1, 75.0,  6, 10, 60.0, "C", "High",   62.0),
    ("Carol Williams",   19, 0, 88.0, 10, 16, 80.0, "B", "Low",    83.0),
    ("David Brown",      22, 1, 65.0,  4,  7, 45.0, "F", "High",   48.0),
    ("Eva Martinez",     20, 0, 95.0, 14, 19, 93.0, "A", "Low",    95.0),
    ("Frank Lee",        21, 1, 82.0,  9, 14, 74.0, "B", "Medium", 76.0),
    ("Grace Kim",        19, 0, 78.0,  7, 11, 68.0, "C", "Medium", 70.0),
    ("Henry Wilson",     23, 1, 55.0,  3,  5, 40.0, "F", "High",   42.0),
    ("Isla Thomas",      20, 0, 90.0, 11, 17, 85.0, "A", "Low",    88.0),
    ("James Taylor",     21, 1, 70.0,  5,  9, 58.0, "D", "High",   60.0),
]

for s in students:
    name, age, gender, attendance, study_time, assignments, prev_grade, grade, risk_level, score = s
    student_id = f"S{hash(name) % 10000}"
    save_student_prediction(student_id, name, age, gender, attendance, study_time, assignments, prev_grade, grade, risk_level, score)
    print(f"Added: {name} | Grade: {grade} | Risk: {risk_level}")

print("\nAll 10 sample student records inserted successfully!")
