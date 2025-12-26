"""
Database Models - SQLAlchemy
"""
from datetime import datetime
from database import db

class Drug(db.Model):
    __tablename__ = 'drugs'
    
    id = db.Column(db.Integer, primary_key=True)
    rxcui = db.Column(db.String(20), unique=True, index=True)
    generic_name = db.Column(db.String(128), nullable=False)
    brand_name = db.Column(db.String(128))
    dosage = db.Column(db.String(256))
    route = db.Column(db.String(64))
    form = db.Column(db.String(64))
    
    def __repr__(self):
        return f'<Drug {self.generic_name}>'


class Condition(db.Model):
    __tablename__ = 'conditions'
    
    id = db.Column(db.Integer, primary_key=True)
    medical_name = db.Column(db.String(128), nullable=False)
    common_name = db.Column(db.String(128))
    description = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    severity = db.Column(db.String(32))
    
    def __repr__(self):
        return f'<Condition {self.medical_name}>'


class Interaction(db.Model):
    __tablename__ = 'interactions'
    
    id = db.Column(db.Integer, primary_key=True)
    drug_a_name = db.Column(db.String(128), index=True)
    drug_b_name = db.Column(db.String(128), index=True)
    drug_a_rxcui = db.Column(db.String(20))
    drug_b_rxcui = db.Column(db.String(20))
    severity = db.Column(db.String(32))
    mechanism = db.Column(db.String(256))
    management = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Interaction {self.drug_a_name} - {self.drug_b_name}>'


class PatientSession(db.Model):
    __tablename__ = 'patient_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    symptoms_text = db.Column(db.Text)
    
    # Relationship
    recommendations = db.relationship('Recommendation', backref='session', lazy=True)
    
    def __repr__(self):
        return f'<Session {self.id}>'


class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('patient_sessions.id'))
    condition_name = db.Column(db.String(128))
    drug_name = db.Column(db.String(128))
    confidence = db.Column(db.Float)
    dosage_text = db.Column(db.String(256))
    rationale = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Recommendation {self.id}>'
