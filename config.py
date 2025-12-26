"""
Configuration Settings
"""
import os

class Config:
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///prescriber.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # App
    DEBUG = True
    TESTING = False
    
    # ML Model
    MODEL_PATH = 'ml/model.pkl'
    
    # External APIs
    RXNORM_API_BASE = 'https://rxnav.nlm.nih.gov/REST'
