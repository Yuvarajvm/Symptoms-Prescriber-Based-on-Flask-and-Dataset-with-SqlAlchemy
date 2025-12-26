"""
Business Logic Services - ML, RxNorm, DDInter
"""
import re
import requests
from config import Config

# ============================================
# ML Service - Prediction Logic
# ============================================

DEMO_CONDITIONS = [
    {
        'name': 'Influenza (Flu)',
        'common_name': 'Flu / High Fever',
        'description': 'You feel really sick with high fever, body aches, and severe fatigue',
        'symptoms': ['fever', 'cough', 'sore throat', 'headache', 'body aches', 'fatigue'],
        'drug': 'Oseltamivir (Tamiflu)',
        'dosage': '75 mg orally twice daily for 5 days',
        'instructions': 'Take 1 pill twice a day for 5 days with food',
        'severity': 'Moderate',
        'advice': 'See doctor if fever > 103°F or symptoms worsen'
    },
    {
        'name': 'Common Cold',
        'common_name': 'Cold / Runny Nose',
        'description': 'Stuffy nose, sneezing, mild cough - feeling under the weather',
        'symptoms': ['runny nose', 'cough', 'sneezing', 'congestion', 'sore throat'],
        'drug': 'Paracetamol (Tylenol)',
        'dosage': '500-1000 mg every 6 hours (max 4g/day)',
        'instructions': 'Take 1-2 tablets every 6 hours as needed',
        'severity': 'Mild',
        'advice': 'See doctor if symptoms last > 10 days'
    },
    {
        'name': 'Migraine',
        'common_name': 'Severe Headache',
        'description': 'Intense throbbing headache, often on one side, with nausea',
        'symptoms': ['headache', 'throbbing headache', 'nausea', 'sensitivity to light', 'sensitivity to sound'],
        'drug': 'Ibuprofen (Advil)',
        'dosage': '400 mg at onset; repeat after 6-8 hours',
        'instructions': 'Take 2 tablets at onset of headache',
        'severity': 'Moderate',
        'advice': 'See doctor if sudden severe headache occurs'
    },
    {
        'name': 'Hypertension',
        'common_name': 'High Blood Pressure',
        'description': 'Often no symptoms, but may cause headaches or dizziness',
        'symptoms': ['high blood pressure', 'headache', 'dizziness', 'blurred vision'],
        'drug': 'Lisinopril (Zestril)',
        'dosage': '10 mg once daily',
        'instructions': 'Take 1 tablet once daily at the same time',
        'severity': 'Moderate',
        'advice': 'Regular monitoring required - see doctor'
    },
    {
        'name': 'Type 2 Diabetes',
        'common_name': 'High Blood Sugar / Diabetes',
        'description': 'Frequent urination, always thirsty, tired, and blurred vision',
        'symptoms': ['frequent urination', 'increased thirst', 'fatigue', 'blurred vision', 'weight loss'],
        'drug': 'Metformin (Glucophage)',
        'dosage': '500 mg twice daily with meals',
        'instructions': 'Take 1 tablet with breakfast and dinner',
        'severity': 'Moderate',
        'advice': 'Regular monitoring required - see doctor'
    },
    {
        'name': 'Gastroenteritis',
        'common_name': 'Stomach Flu / Food Poisoning',
        'description': 'Nausea, vomiting, diarrhea, and stomach cramps',
        'symptoms': ['nausea', 'vomiting', 'diarrhea', 'abdominal pain', 'stomach pain'],
        'drug': 'Loperamide (Imodium)',
        'dosage': '4 mg initially, then 2 mg after each loose stool',
        'instructions': 'Take 2 capsules initially, then 1 after each episode',
        'severity': 'Mild',
        'advice': 'See doctor if severe dehydration or blood in stool'
    },
    {
        'name': 'Allergic Rhinitis',
        'common_name': 'Hay Fever / Allergies',
        'description': 'Sneezing, itchy eyes, runny nose, especially during pollen season',
        'symptoms': ['sneezing', 'itchy eyes', 'runny nose', 'congestion', 'watery eyes'],
        'drug': 'Loratadine (Claritin)',
        'dosage': '10 mg once daily',
        'instructions': 'Take 1 tablet once daily in the morning',
        'severity': 'Mild',
        'advice': 'See doctor if symptoms interfere with sleep'
    },
    {
        'name': 'Acute Bronchitis',
        'common_name': 'Chest Cold / Bad Cough',
        'description': 'Persistent cough with mucus, chest discomfort, and mild fever',
        'symptoms': ['persistent cough', 'cough', 'mucus', 'chest discomfort', 'chest pain'],
        'drug': 'Dextromethorphan (Robitussin)',
        'dosage': '15-30 mg every 4 hours (max 120 mg/day)',
        'instructions': 'Take 1-2 teaspoons every 4 hours for cough',
        'severity': 'Mild',
        'advice': 'See doctor if cough persists > 3 weeks'
    }
]

def predict_from_symptoms(symptoms_text):
    """
    Predict conditions from symptom text using pattern matching
    In production, replace with actual ML model
    """
    symptoms_lower = symptoms_text.lower()
    tokens = re.split(r'[,\n\s]+', symptoms_lower)
    tokens = [t.strip() for t in tokens if t.strip()]
    
    results = []
    for condition in DEMO_CONDITIONS:
        matches = 0
        for symptom in condition['symptoms']:
            if any(symptom in token or token in symptom for token in tokens):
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
                'advice': condition['advice']
            })
    
    # Sort by confidence
    results.sort(key=lambda x: x['confidence'], reverse=True)
    return results[:5]


# ============================================
# RxNorm Service - Drug Normalization
# ============================================

def normalize_drug_name(drug_name):
    """Normalize drug name using RxNorm API"""
    try:
        url = f"{Config.RXNORM_API_BASE}/approximateTerm.json?term={drug_name}"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        if 'approximateGroup' in data:
            candidates = data['approximateGroup'].get('candidate', [])
            if candidates:
                return {
                    'rxcui': candidates[0].get('rxcui'),
                    'name': candidates[0].get('name'),
                    'score': candidates[0].get('score')
                }
    except Exception as e:
        print(f"RxNorm API Error: {e}")
    
    return None


# ============================================
# DDInter Service - Drug Interactions
# ============================================

DEMO_INTERACTIONS = [
    {
        'drug_a': 'Ibuprofen',
        'drug_b': 'Aspirin',
        'severity': 'Moderate',
        'mechanism': 'Both are NSAIDs - increased bleeding risk',
        'management': 'Avoid concurrent use. Space doses by 8+ hours if needed.'
    },
    {
        'drug_a': 'Metformin',
        'drug_b': 'Alcohol',
        'severity': 'Major',
        'mechanism': 'Increased risk of lactic acidosis',
        'management': 'Avoid or limit alcohol consumption while taking Metformin.'
    }
]

def check_drug_interactions(drug_list):
    """
    Check for drug-drug interactions
    In production, query actual DDInter database
    """
    interactions = []
    
    for i in range(len(drug_list)):
        for j in range(i + 1, len(drug_list)):
            drug_a = drug_list[i].lower()
            drug_b = drug_list[j].lower()
            
            # Check demo interactions
            for interaction in DEMO_INTERACTIONS:
                if (interaction['drug_a'].lower() in drug_a and interaction['drug_b'].lower() in drug_b) or \
                   (interaction['drug_a'].lower() in drug_b and interaction['drug_b'].lower() in drug_a):
                    interactions.append({
                        'drug_a': drug_list[i],
                        'drug_b': drug_list[j],
                        'severity': interaction['severity'],
                        'mechanism': interaction['mechanism'],
                        'management': interaction['management']
                    })
    
    return interactions
