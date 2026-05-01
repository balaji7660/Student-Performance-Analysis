import os
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, '..', 'models')

def load_models():
    grade_clf = joblib.load(os.path.join(MODEL_DIR, 'grade_classifier.pkl'))
    risk_clf = joblib.load(os.path.join(MODEL_DIR, 'risk_classifier.pkl'))
    reg = joblib.load(os.path.join(MODEL_DIR, 'linear_regression_model.pkl'))
    sc = joblib.load(os.path.join(MODEL_DIR, 'scaler.pkl'))
    return grade_clf, risk_clf, reg, sc

def run_prediction(features, grade_clf, risk_clf, reg_model):
    grade = grade_clf.predict(features)[0]
    risk_code = int(risk_clf.predict(features)[0])
    risk_map = {0: 'Low', 1: 'Medium', 2: 'High'}
    risk_level = risk_map[risk_code]
    predicted_score = round(float(reg_model.predict(features)[0]), 2)
    predicted_score = min(max(predicted_score, 0.0), 100.0)
    
    return grade, risk_level, predicted_score
