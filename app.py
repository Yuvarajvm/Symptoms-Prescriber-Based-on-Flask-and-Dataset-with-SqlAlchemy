"""
Symptom-Based Drug Prescription System
Flask Application with SQLAlchemy and CSV Dataset
"""
from flask import Flask, render_template, request, jsonify
from database import db
import csv
import os

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///prescriber.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'

# Initialize database with app
db.init_app(app)

# Load medical conditions from CSV
def load_conditions_from_csv():
    """Load medical conditions from CSV file"""
    conditions = []
    csv_path = os.path.join('data', 'medical_dataset.csv')
    
    # Check if file exists
    if not os.path.exists(csv_path):
        print(f"⚠️ Warning: {csv_path} not found. Using demo data.")
        return get_demo_conditions()
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                condition = {
                    'name': row['medical_name'],
                    'common_name': row['common_name'],
                    'description': row['description'],
                    'symptoms': row['symptoms'].split(';'),
                    'drug': f"{row['drug_generic']} ({row['drug_brand']})",
                    'dosage': row['dosage'],
                    'instructions': row['instructions'],
                    'severity': row['severity'],
                    'advice': row['advice'],
                    'emergency': row.get('emergency_alert', 'NO').upper() == 'YES'
                }
                conditions.append(condition)
        
        print(f"✅ Loaded {len(conditions)} conditions from CSV")
        return conditions
    
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return get_demo_conditions()


def get_demo_conditions():
    """Fallback demo conditions if CSV not found"""
    return [
        {
            'name': 'COVID-19',
            'common_name': 'Coronavirus / COVID',
            'description': 'Viral infection causing fever, cough, and breathing difficulties',
            'symptoms': ['fever', 'dry cough', 'fatigue', 'loss of taste'],
            'drug': 'Acetaminophen (Tylenol)',
            'dosage': '500-1000 mg every 6 hours',
            'instructions': 'Take for fever and body aches',
            'severity': 'Moderate',
            'advice': 'Get tested immediately. Isolate for 5-10 days',
            'emergency': True
        },
        {
            'name': 'Influenza (Flu)',
            'common_name': 'Flu / High Fever',
            'description': 'You feel really sick with high fever and body aches',
            'symptoms': ['fever', 'cough', 'body aches', 'fatigue'],
            'drug': 'Oseltamivir (Tamiflu)',
            'dosage': '75 mg twice daily for 5 days',
            'instructions': 'Take with food',
            'severity': 'Moderate',
            'advice': 'See doctor if fever > 103°F',
            'emergency': False
        }
    ]


# Load conditions at startup
MEDICAL_CONDITIONS = load_conditions_from_csv()


def predict_from_symptoms(symptoms_text):
    """Predict conditions from symptom text"""
    import re
    
    symptoms_lower = symptoms_text.lower()
    tokens = re.split(r'[,\n\s]+', symptoms_lower)
    tokens = [t.strip() for t in tokens if t.strip()]
    
    results = []
    for condition in MEDICAL_CONDITIONS:
        matches = 0
        for symptom in condition['symptoms']:
            symptom_lower = symptom.strip().lower()
            if any(symptom_lower in token or token in symptom_lower for token in tokens):
                matches += 1
        
        if matches > 0:
            confidence = (matches / len(condition['symptoms'])) * 100
            results.append({
                'condition': condition['name'],
                'common_name': condition['common_name'],
                'description': condition['description'],
                'confidence': round(confidence, 1),
                'drug': condition['drug'],
                'dosage': condition['dosage'],
                'instructions': condition['instructions'],
                'severity': condition['severity'],
                'advice': condition['advice'],
                'emergency': condition.get('emergency', False)
            })
    
    # Sort by confidence
    results.sort(key=lambda x: x['confidence'], reverse=True)
    return results[:5]


# Import models AFTER db.init_app
with app.app_context():
    from models import Drug, Condition, Interaction, PatientSession, Recommendation
    
    # Create tables
    db.create_all()
    print("✅ Database initialized!")


# Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    from models import PatientSession, Recommendation
    
    symptoms = request.form.get('symptoms', '')
    
    # Save session
    session = PatientSession(symptoms_text=symptoms)
    db.session.add(session)
    db.session.commit()
    
    # Get predictions
    results = predict_from_symptoms(symptoms)
    
    # Save recommendations
    for result in results:
        rec = Recommendation(
            session_id=session.id,
            condition_name=result['condition'],
            drug_name=result['drug'],
            confidence=result['confidence'],
            dosage_text=result['dosage']
        )
        db.session.add(rec)
    db.session.commit()
    
    return render_template('results.html', 
                         results=results, 
                         session_id=session.id,
                         symptoms=symptoms)


@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.json
    symptoms = data.get('symptoms', '')
    results = predict_from_symptoms(symptoms)
    return jsonify({'results': results})


@app.route('/api/check-interactions', methods=['POST'])
def api_interactions():
    # Simple demo interaction check
    data = request.json
    drugs = data.get('drugs', [])
    interactions = []
    
    # Add your interaction logic here
    return jsonify({'interactions': interactions})


@app.route('/stats')
def stats():
    """Show dataset statistics"""
    from models import PatientSession, Recommendation
    
    total_sessions = PatientSession.query.count()
    total_recommendations = Recommendation.query.count()
    
    stats_html = f"""
    <html>
    <head><title>System Statistics</title></head>
    <body style="font-family: Arial; padding: 40px; background: #f5f5f5;">
        <h1>📊 System Statistics</h1>
        <div style="background: white; padding: 30px; border-radius: 10px; margin-top: 20px;">
            <h2>Dataset Information</h2>
            <p><strong>Total Conditions:</strong> {len(MEDICAL_CONDITIONS)}</p>
            <p><strong>Emergency Conditions:</strong> {sum(1 for c in MEDICAL_CONDITIONS if c.get('emergency', False))}</p>
            <hr>
            <h2>Usage Statistics</h2>
            <p><strong>Total Analyses:</strong> {total_sessions}</p>
            <p><strong>Total Recommendations:</strong> {total_recommendations}</p>
        </div>
        <br>
        <a href="/" style="color: #4A90E2; text-decoration: none; font-weight: bold;">← Back to Home</a>
    </body>
    </html>
    """
    return stats_html


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Starting Symptom Prescriber...")
    print(f"📊 Loaded {len(MEDICAL_CONDITIONS)} medical conditions")
    print(f"🚨 Emergency conditions: {sum(1 for c in MEDICAL_CONDITIONS if c.get('emergency', False))}")
    print("📍 Access at: http://localhost:5000")
    print("📈 Statistics at: http://localhost:5000/stats")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
