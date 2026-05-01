import pandas as pd

def preprocess_input(data, scaler):
    # Mapping raw JSON to features
    features = pd.DataFrame([{
        'age': float(data['age']),
        'gender': int(data['gender']),
        'study_time': float(data['study_time']),
        'attendance': float(data['attendance']),
        'assignments_completed': int(data['assignments_completed']),
        'previous_grades': float(data['previous_grades']),
        'participation': int(data['participation'])
    }])
    
    return scaler.transform(features)
