from flask import Flask, request, jsonify, render_template
import os
import sys

# Add self to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.queries import save_student_prediction, get_student_records, save_message, get_messages, save_dm, get_dms, delete_dms
from services.preprocessing import preprocess_input
from services.prediction import load_models, run_prediction

# Adjust paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, '..', 'frontend', 'public', 'templates')
STATIC_DIR = os.path.join(BASE_DIR, '..', 'frontend', 'public', 'static')

app = Flask(__name__, 
            template_folder=TEMPLATE_DIR,
            static_folder=STATIC_DIR)

# Load global ML models
try:
    grade_clf, risk_clf, reg_model, scaler = load_models()
except Exception as e:
    print(f"Model load failed: {e}. Run training script first.")

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('index.html')

@app.route('/get_students')
def get_students():
    try:
        return jsonify(get_student_records())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/send_message', methods=['POST'])
def send_message_route():
    try:
        data = request.json
        sender_name = data.get('sender_name', 'Unknown')
        sender_role = data.get('sender_role', 'student')
        msg = data.get('message', '')
        
        if sender_role == 'teacher':
            students = get_student_records()
            for s in students:
                recipient_name = s[1]
                save_dm(sender_name, sender_role, recipient_name, msg)
        else:
            save_dm(sender_name, sender_role, 'admin', msg)
            
        return jsonify({'status': 'Message broadcasted'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_messages')
def get_messages_route():
    try:
        msgs = get_messages()
        # msgs is list of tuples: (id, sender_name, sender_role, message, timestamp)
        msg_list = [{'id': m[0], 'sender_name': m[1], 'sender_role': m[2], 'message': m[3], 'timestamp': m[4]} for m in msgs]
        return jsonify(msg_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
import werkzeug

UPLOAD_FOLDER = os.path.join(STATIC_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/upload_note', methods=['POST'])
def upload_note():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        filename = werkzeug.utils.secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        
        # Return URL to file
        return jsonify({'url': f'/static/uploads/{filename}', 'filename': filename})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/send_dm', methods=['POST'])
def send_dm_route():
    try:
        data = request.json
        save_dm(data.get('sender_name', 'Unknown'), data.get('sender_role', 'student'), data.get('recipient_name', 'Unknown'), data.get('message', ''))
        return jsonify({'status': 'Message sent'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_dms/<user1>/<user2>')
def get_dms_route(user1, user2):
    try:
        msgs = get_dms(user1, user2)
        msg_list = [{'id': m[0], 'sender_name': m[1], 'sender_role': m[2], 'recipient_name': m[3], 'message': m[4], 'timestamp': m[5]} for m in msgs]
        return jsonify(msg_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_my_dms/<user>')
def get_my_dms_route(user):
    try:
        from database.queries import db_query
        msgs = db_query("SELECT id, sender_name, sender_role, recipient_name, message, timestamp FROM direct_messages WHERE sender_name=? OR recipient_name=? ORDER BY timestamp ASC", (user, user))
        msg_list = [{'id': m[0], 'sender_name': m[1], 'sender_role': m[2], 'recipient_name': m[3], 'message': m[4], 'timestamp': m[5]} for m in msgs]
        return jsonify(msg_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/delete_chat/<user1>/<user2>', methods=['DELETE'])
def delete_chat_route(user1, user2):
    try:
        delete_dms(user1, user2)
        return jsonify({'status': 'Chat deleted'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        name = data.get('student_name', 'Unknown')
        
        # 1. Preprocess
        scaled_features = preprocess_input(data, scaler)
        
        # 2. Predict
        grade, risk_level, predicted_score = run_prediction(scaled_features, grade_clf, risk_clf, reg_model)

        # 3. Database Store
        student_id = f"S{hash(name) % 10000}" 
        save_student_prediction(student_id, name, int(data['age']), int(data['gender']), 
                               float(data['attendance']), float(data['study_time']), 
                               int(data['assignments_completed']), float(data['previous_grades']), 
                               grade, risk_level, predicted_score)

        return jsonify({
            'student_id': student_id,
            'grade': grade,
            'risk_level': risk_level,
            'predicted_score': predicted_score,
            'status': 'Pass' if grade != 'F' else 'Fail'
        })
    except Exception as e:
        print(f"Prediction Error: {e}")
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5001)
