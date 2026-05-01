import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LinearRegression
from sklearn.metrics import accuracy_score
import joblib

# 1. Generate Synthetic Dataset (Enhanced for Full Plan)
def generate_data(n=1500):
    np.random.seed(42)
    data = {
        'age': np.random.randint(18, 25, n),
        'gender': np.random.randint(0, 2, n),
        'study_time': np.random.uniform(2, 20, n),
        'attendance': np.random.uniform(40, 100, n),
        'assignments_completed': np.random.randint(5, 20, n),
        'previous_grades': np.random.uniform(30, 100, n),
        'participation': np.random.randint(0, 3, n) # 0: Low, 1: Med, 2: High
    }
    
    df = pd.DataFrame(data)
    
    # Calculate target (Score 0-100)
    df['final_score'] = (
        df['study_time'] * 1.5 + 
        df['attendance'] * 0.4 + 
        df['previous_grades'] * 0.3 + 
        df['assignments_completed'] * 1.2 + 
        df['participation'] * 3 +
        np.random.normal(0, 5, n)
    )
    df['final_score'] = df['final_score'].clip(0, 100)
    
    # Target 1: Pass/Fail
    df['pass_fail'] = (df['final_score'] >= 50).astype(int)
    
    # Target 2: Grade (A, B, C, D, F)
    def assign_grade(score):
        if score >= 85: return 'A'
        if score >= 70: return 'B'
        if score >= 55: return 'C'
        if score >= 40: return 'D'
        return 'F'
    df['grade_code'] = df['final_score'].apply(assign_grade)
    
    # Target 3: Risk Level (0: Low, 1: Medium, 2: High)
    def assign_risk(score):
        if score >= 75: return 0 # Low
        if score >= 50: return 1 # Medium
        return 2 # High
    df['risk_level'] = df['final_score'].apply(assign_risk)
    
    return df

df = generate_data()
df.to_csv('student_performance_data.csv', index=False)
print("Enhanced Dataset created successfully.")

# 2. Preprocessing
X = df.drop(['final_score', 'pass_fail', 'grade_code', 'risk_level'], axis=1)
y_grade = df['grade_code']
y_risk = df['risk_level']
y_reg = df['final_score']

X_train, X_test, y_train_grade, y_test_grade = train_test_split(X, y_grade, test_size=0.2, random_state=42)
_, _, y_train_risk, y_test_risk = train_test_split(X, y_risk, test_size=0.2, random_state=42)
_, _, y_train_reg, y_test_reg = train_test_split(X, y_reg, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 3. Model Training & Comparison (Decision Tree, Random Forest, Gradient Boosting)
models = {
    'Decision Tree': DecisionTreeClassifier(random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
    'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42)
}

best_model = None
best_acc = 0

print("\n--- Model Comparison (Grade Prediction) ---")
for name, model in models.items():
    model.fit(X_train_scaled, y_train_grade)
    acc = accuracy_score(y_test_grade, model.predict(X_test_scaled))
    print(f"{name} Accuracy: {acc:.4f}")
    if acc > best_acc:
        best_acc = acc
        best_model = model

# Train dedicated risk model
risk_model = RandomForestClassifier(n_estimators=100, random_state=42)
risk_model.fit(X_train_scaled, y_train_risk)

# Train regression model
reg_model = LinearRegression()
reg_model.fit(X_train_scaled, y_train_reg)

# 4. Save Best Models
joblib.dump(best_model, 'grade_classifier.pkl')
joblib.dump(risk_model, 'risk_classifier.pkl')
joblib.dump(reg_model, 'linear_regression_model.pkl')
joblib.dump(scaler, 'scaler.pkl')

print(f"\nTraining Complete. Best model saved: {type(best_model).__name__}")
