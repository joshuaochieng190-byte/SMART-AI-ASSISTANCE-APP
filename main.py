import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import hashlib
from datetime import datetime, timedelta
import json
import os
from dataclasses import dataclass
from typing import List, Dict, Optional
import random
import math

# Fix for Python 3.12+ SQLite datetime adapter deprecation warning
import sqlite3

sqlite3.register_adapter(
    datetime,
    lambda val: val.isoformat()
)
sqlite3.register_converter(
    "TIMESTAMP",
    lambda val: datetime.fromisoformat(val)
)


# Database initialization
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('smart_doctor.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Users table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS users
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                username
                                TEXT
                                UNIQUE
                                NOT
                                NULL,
                                password_hash
                                TEXT
                                NOT
                                NULL,
                                full_name
                                TEXT
                                NOT
                                NULL,
                                role
                                TEXT
                                NOT
                                NULL,
                                created_at
                                TIMESTAMP
                                DEFAULT
                                CURRENT_TIMESTAMP,
                                last_login
                                TIMESTAMP,
                                is_active
                                BOOLEAN
                                DEFAULT
                                1
                            )
                            ''')

        # Patients table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS patients
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                patient_number
                                TEXT
                                UNIQUE
                                NOT
                                NULL,
                                first_name
                                TEXT
                                NOT
                                NULL,
                                last_name
                                TEXT
                                NOT
                                NULL,
                                date_of_birth
                                DATE
                                NOT
                                NULL,
                                gender
                                TEXT
                                NOT
                                NULL,
                                phone
                                TEXT,
                                email
                                TEXT,
                                address
                                TEXT,
                                emergency_contact
                                TEXT,
                                created_at
                                TIMESTAMP
                                DEFAULT
                                CURRENT_TIMESTAMP,
                                updated_at
                                TIMESTAMP
                                DEFAULT
                                CURRENT_TIMESTAMP
                            )
                            ''')

        # Patient Vitals table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS patient_vitals
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                patient_id
                                INTEGER
                                NOT
                                NULL,
                                recorded_date
                                TIMESTAMP
                                DEFAULT
                                CURRENT_TIMESTAMP,
                                height
                                REAL,
                                weight
                                REAL,
                                bmi
                                REAL,
                                blood_pressure_systolic
                                INTEGER,
                                blood_pressure_diastolic
                                INTEGER,
                                heart_rate
                                INTEGER,
                                respiratory_rate
                                INTEGER,
                                temperature
                                REAL,
                                oxygen_saturation
                                REAL,
                                blood_glucose
                                REAL,
                                notes
                                TEXT,
                                recorded_by
                                INTEGER,
                                FOREIGN
                                KEY
                            (
                                patient_id
                            ) REFERENCES patients
                            (
                                id
                            ),
                                FOREIGN KEY
                            (
                                recorded_by
                            ) REFERENCES users
                            (
                                id
                            )
                                )
                            ''')

        # Visits table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS visits
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                patient_id
                                INTEGER
                                NOT
                                NULL,
                                user_id
                                INTEGER
                                NOT
                                NULL,
                                visit_date
                                TIMESTAMP
                                DEFAULT
                                CURRENT_TIMESTAMP,
                                chief_complaint
                                TEXT,
                                notes
                                TEXT,
                                FOREIGN
                                KEY
                            (
                                patient_id
                            ) REFERENCES patients
                            (
                                id
                            ),
                                FOREIGN KEY
                            (
                                user_id
                            ) REFERENCES users
                            (
                                id
                            )
                                )
                            ''')

        # Check if symptoms table exists and if it has the right columns
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='symptoms'")
        table_exists = self.cursor.fetchone()

        if table_exists:
            # Check if table has the correct columns
            self.cursor.execute("PRAGMA table_info(symptoms)")
            columns = [column[1] for column in self.cursor.fetchall()]

            # If table has old schema, drop it and recreate
            if 'duration_value' not in columns:
                self.cursor.execute("DROP TABLE symptoms")
                table_exists = None

        if not table_exists:
            # Symptoms table
            self.cursor.execute('''
                                CREATE TABLE symptoms
                                (
                                    id             INTEGER PRIMARY KEY AUTOINCREMENT,
                                    visit_id       INTEGER NOT NULL,
                                    name           TEXT    NOT NULL,
                                    severity       INTEGER,
                                    duration_value INTEGER,
                                    duration_unit  TEXT,
                                    progression    TEXT,
                                    notes          TEXT,
                                    FOREIGN KEY (visit_id) REFERENCES visits (id)
                                )
                                ''')

        # Check if lab_results table exists
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='lab_results'")
        lab_table_exists = self.cursor.fetchone()

        if not lab_table_exists:
            # Lab Results table
            self.cursor.execute('''
                                CREATE TABLE IF NOT EXISTS lab_results
                                (
                                    id
                                    INTEGER
                                    PRIMARY
                                    KEY
                                    AUTOINCREMENT,
                                    visit_id
                                    INTEGER
                                    NOT
                                    NULL,
                                    test_category
                                    TEXT,
                                    test_name
                                    TEXT
                                    NOT
                                    NULL,
                                    result_value
                                    TEXT,
                                    normal_range
                                    TEXT,
                                    unit
                                    TEXT,
                                    notes
                                    TEXT,
                                    test_date
                                    TIMESTAMP
                                    DEFAULT
                                    CURRENT_TIMESTAMP,
                                    FOREIGN
                                    KEY
                                (
                                    visit_id
                                ) REFERENCES visits
                                (
                                    id
                                )
                                    )
                                ''')

        # Diagnoses table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS diagnoses
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                visit_id
                                INTEGER
                                NOT
                                NULL,
                                condition
                                TEXT
                                NOT
                                NULL,
                                confidence
                                REAL
                                NOT
                                NULL,
                                evidence
                                TEXT,
                                confirmed
                                BOOLEAN
                                DEFAULT
                                0,
                                confirmed_by
                                INTEGER,
                                confirmed_at
                                TIMESTAMP,
                                FOREIGN
                                KEY
                            (
                                visit_id
                            ) REFERENCES visits
                            (
                                id
                            ),
                                FOREIGN KEY
                            (
                                confirmed_by
                            ) REFERENCES users
                            (
                                id
                            )
                                )
                            ''')

        # Prescriptions and Advice table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS prescriptions_advice
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                condition
                                TEXT
                                NOT
                                NULL,
                                prescription
                                TEXT,
                                advice
                                TEXT,
                                prevention
                                TEXT,
                                created_at
                                TIMESTAMP
                                DEFAULT
                                CURRENT_TIMESTAMP
                            )
                            ''')

        # Visit Prescriptions table
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS visit_prescriptions
                            (
                                id
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                visit_id
                                INTEGER
                                NOT
                                NULL,
                                condition
                                TEXT
                                NOT
                                NULL,
                                prescription
                                TEXT,
                                advice
                                TEXT,
                                prevention
                                TEXT,
                                FOREIGN
                                KEY
                            (
                                visit_id
                            ) REFERENCES visits
                            (
                                id
                            )
                            )
                            ''')

        self.conn.commit()

        # Create default admin user if not exists
        self.cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        if not self.cursor.fetchone():
            password_hash = hashlib.sha256('password'.encode()).hexdigest()
            self.cursor.execute(
                "INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                ('admin', password_hash, 'System Administrator', 'admin')
            )
            self.conn.commit()

        # Populate prescriptions and advice data
        prescriptions_data = [
            ('Malaria',
             'Prescription: Artemisinin-based combination therapy (ACT) such as Artemether-Lumefantrine\n'
             'Dosage: Adult: 4 tablets twice daily for 3 days\n'
             'Pediatric: Weight-based dosing\n'
             'Supportive: Paracetamol for fever, ORS for dehydration',
             'Advice: Rest adequately, maintain hydration with clean water, eat nutritious food, '
             'use insecticide-treated bed nets, complete full course of medication',
             'Prevention: Use insecticide-treated bed nets, indoor residual spraying, '
             'eliminate stagnant water around homes, take prophylactic medication when traveling to high-risk areas'),

            ('Typhoid Fever',
             'Prescription: Ciprofloxacin 500mg twice daily for 10 days (adults)\n'
             'Alternative: Azithromycin 1g once daily for 5 days\n'
             'Pediatric: Cefixime 8mg/kg/day in two divided doses for 7-10 days',
             'Advice: Maintain hydration, eat easily digestible foods, avoid dairy products initially, '
             'practice strict hand hygiene, complete full course of antibiotics',
             'Prevention: Drink boiled or treated water, eat thoroughly cooked food, '
             'practice good hand hygiene, get vaccinated if in high-risk groups'),

            ('Cholera',
             'Prescription: Doxycycline 300mg single dose (adults)\n'
             'Alternative: Azithromycin 1g single dose\n'
             'Pediatric: Erythromycin 12.5mg/kg/dose 4 times daily for 3 days\n'
             'Essential: ORS for rehydration, IV fluids for severe cases',
             'Advice: Continue breastfeeding for infants, introduce soft foods gradually, '
             'monitor for signs of dehydration, seek immediate care for severe symptoms',
             'Prevention: Drink only treated/boiled water, eat well-cooked foods, '
             'wash hands with soap, use proper sanitation, avoid raw seafood'),

            ('Dysentery',
             'Prescription: Ciprofloxacin 500mg twice daily for 3 days (adults)\n'
             'Pediatric: Cefixime 8mg/kg/day in two divided doses for 5 days\n'
             'Supportive: ORS for dehydration, Zinc supplementation for children',
             'Advice: Maintain hydration, eat bland foods initially, avoid dairy and spicy foods, '
             'practice hand hygiene, complete full course of antibiotics',
             'Prevention: Wash hands with soap, drink safe water, eat properly cooked food, '
             'use proper sanitation, avoid street food in high-risk areas'),

            ('Schistosomiasis',
             'Prescription: Praziquantel 40mg/kg in two divided doses (adults and children)\n'
             'For severe cases: Corticosteroids may be prescribed before antiparasitic treatment',
             'Advice: Avoid swimming or wading in freshwater sources, wear protective footwear, '
             'seek early treatment for symptoms, follow-up testing after treatment',
             'Prevention: Avoid contact with contaminated water, use proper sanitation, '
             'wear protective clothing when near water sources, community-wide treatment programs'),

            ('Tuberculosis',
             'Prescription: Standard 6-month regimen:\n'
             'Intensive phase (2 months): Isoniazid, Rifampicin, Pyrazinamide, Ethambutol daily\n'
             'Continuation phase (4 months): Isoniazid and Rifampicin daily\n'
             'Directly Observed Therapy (DOT) recommended',
             'Advice: Take all medications exactly as prescribed, never miss a dose, '
             'cover mouth when coughing, ensure good ventilation at home, eat nutritious food',
             'Prevention: BCG vaccination, avoid close contact with TB patients, '
             'ensure good ventilation, complete treatment if infected, screen high-risk groups'),

            ('HIV/AIDS',
             'Prescription: Antiretroviral Therapy (ART) based on current guidelines:\n'
             'First-line: Tenofovir + Lamivudine + Dolutegravir\n'
             'Prophylaxis: Cotrimoxazole for opportunistic infections',
             'Advice: Take ART consistently, attend regular medical appointments, '
             'maintain healthy lifestyle, practice safe sex, join support groups',
             'Prevention: Practice safe sex (condoms), use PrEP for high-risk individuals, '
             'avoid sharing needles, ensure all blood products are screened, mother-to-child transmission prevention'),

            ('Pneumonia',
             'Prescription: Amoxicillin 500mg three times daily for 7 days (adults)\n'
             'Severe cases: Amoxicillin-clavulanate or respiratory fluoroquinolones\n'
             'Pediatric: Amoxicillin 90mg/kg/day in two divided doses for 7-10 days',
             'Advice: Get adequate rest, maintain hydration, use humidifier, '
             'avoid smoking, complete full course of antibiotics, follow up if not improving',
             'Prevention: Get pneumococcal and flu vaccines, practice good hand hygiene, '
             'avoid smoking, manage chronic conditions, treat upper respiratory infections promptly'),

            ('Urinary Tract Infection',
             'Prescription: Nitrofurantoin 100mg twice daily for 5 days (women)\n'
             'Alternative: Trimethoprim-sulfamethoxazole twice daily for 3 days\n'
             'Men: 7-day course of antibiotics recommended',
             'Advice: Increase fluid intake, urinate frequently, avoid irritants (caffeine, alcohol), '
             'use heating pad for discomfort, complete full course of antibiotics',
             'Prevention: Drink plenty of water, urinate after intercourse, wipe front to back, '
             'avoid irritating feminine products, wear cotton underwear'),

            ('Hepatitis A',
             'Prescription: Supportive care only:\n'
             'Rest, adequate nutrition, avoid alcohol\n'
             'For severe cases: Hospitalization for monitoring',
             'Advice: Rest the liver by avoiding alcohol and certain medications, '
             'eat small, balanced meals, stay hydrated, avoid strenuous activity',
             'Prevention: Get hepatitis A vaccine, practice good hand hygiene, '
             'drink safe water, eat properly cooked food, avoid raw shellfish'),

            ('Meningitis',
             'Prescription: Bacterial meningitis (empiric before culture):\n'
             'Ceftriaxone 2g IV every 12 hours + Vancomycin dosed by weight\n'
             'Add Dexamethasone before or with first antibiotic dose\n'
             'Viral meningitis: Supportive care only',
             'Advice: Rest in quiet environment, use pain relievers for headache, '
             'stay hydrated, avoid bright lights, complete full course of antibiotics',
             'Prevention: Get meningococcal vaccine, practice good hand hygiene, '
             'avoid close contact with infected individuals, complete prophylactic antibiotics if exposed'),

            ('Anemia',
             'Prescription: Iron deficiency anemia:\n'
             'Ferrous sulfate 325mg three times daily with meals\n'
             'Vitamin C 500mg with iron to enhance absorption\n'
             'Folic acid 1mg daily if deficient',
             'Advice: Eat iron-rich foods (red meat, beans, leafy greens), '
             'take iron supplements with vitamin C, avoid tea/coffee with meals, '
             'treat underlying cause of blood loss',
             'Prevention: Eat balanced diet rich in iron and vitamins, '
             'regular health check-ups, treat parasitic infections promptly, '
             'women of childbearing age should ensure adequate iron intake')
        ]

        # Check if prescriptions data already exists
        self.cursor.execute("SELECT COUNT(*) FROM prescriptions_advice")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.executemany(
                "INSERT INTO prescriptions_advice (condition, prescription, advice, prevention) VALUES (?, ?, ?, ?)",
                prescriptions_data
            )
            self.conn.commit()


# Enhanced ML Models for Diagnosis with Kenya/Nyanza region focus
class DiagnosisEngine:
    def __init__(self):
        # Malaria - Very common in Nyanza region
        self.malaria_symptoms = {
            'primary': ['Fever', 'Chills', 'Headache', 'Sweating', 'Fatigue'],
            'secondary': ['Nausea', 'Vomiting', 'Muscle pain', 'Joint pain', 'Abdominal pain',
                          'Diarrhea', 'Anemia', 'Cough', 'Chest pain', 'Rapid breathing',
                          'Rapid heart rate', 'Confusion', 'Seizures', 'Coma', 'Yellow skin', 'Dark urine'],
            'weights': {
                'Fever': 0.95, 'Chills': 0.90, 'Sweating': 0.85, 'Headache': 0.80, 'Fatigue': 0.75,
                'Nausea': 0.60, 'Vomiting': 0.60, 'Muscle pain': 0.55, 'Joint pain': 0.55,
                'Abdominal pain': 0.50, 'Diarrhea': 0.45, 'Anemia': 0.70, 'Cough': 0.40,
                'Chest pain': 0.35, 'Rapid breathing': 0.65, 'Rapid heart rate': 0.60,
                'Confusion': 0.75, 'Seizures': 0.80, 'Coma': 0.85, 'Yellow skin': 0.70, 'Dark urine': 0.65
            }
        }

        # Typhoid Fever - Common in Kenya
        self.typhoid_symptoms = {
            'primary': ['Fever', 'Headache', 'Abdominal pain', 'Constipation', 'Weakness'],
            'secondary': ['Fatigue', 'Sweating', 'Dry cough', 'Loss of appetite', 'Weight loss',
                          'Diarrhea', 'Nausea', 'Vomiting', 'Skin rash', 'Rose spots', 'Enlarged spleen'],
            'weights': {
                'Fever': 0.90, 'Headache': 0.75, 'Abdominal pain': 0.85, 'Constipation': 0.80,
                'Weakness': 0.70, 'Fatigue': 0.65, 'Sweating': 0.60, 'Dry cough': 0.45,
                'Loss of appetite': 0.75, 'Weight loss': 0.60, 'Diarrhea': 0.55,
                'Nausea': 0.50, 'Vomiting': 0.50, 'Skin rash': 0.40, 'Rose spots': 0.85,
                'Enlarged spleen': 0.80
            }
        }

        # Cholera - Waterborne disease common in the region
        self.cholera_symptoms = {
            'primary': ['Watery diarrhea', 'Vomiting', 'Dehydration', 'Leg cramps'],
            'secondary': ['Fever', 'Abdominal pain', 'Nausea', 'Thirst', 'Dry mouth',
                          'Low blood pressure', 'Rapid heart rate', 'Sunken eyes', 'Skin turgor'],
            'weights': {
                'Watery diarrhea': 0.95, 'Vomiting': 0.80, 'Dehydration': 0.90, 'Leg cramps': 0.75,
                'Fever': 0.40, 'Abdominal pain': 0.70, 'Nausea': 0.65, 'Thirst': 0.80,
                'Dry mouth': 0.75, 'Low blood pressure': 0.85, 'Rapid heart rate': 0.80,
                'Sunken eyes': 0.85, 'Skin turgor': 0.80
            }
        }

        # Dysentery - Common in the region
        self.dysentery_symptoms = {
            'primary': ['Bloody diarrhea', 'Abdominal pain', 'Fever', 'Nausea'],
            'secondary': ['Vomiting', 'Dehydration', 'Urgency to defecate', 'Mucus in stool',
                          'Tenesmus', 'Loss of appetite', 'Fatigue', 'Weight loss'],
            'weights': {
                'Bloody diarrhea': 0.95, 'Abdominal pain': 0.85, 'Fever': 0.75, 'Nausea': 0.70,
                'Vomiting': 0.60, 'Dehydration': 0.80, 'Urgency to defecate': 0.85,
                'Mucus in stool': 0.80, 'Tenesmus': 0.85, 'Loss of appetite': 0.65,
                'Fatigue': 0.60, 'Weight loss': 0.55
            }
        }

        # Schistosomiasis (Bilharzia) - Common around Lake Victoria
        self.schistosomiasis_symptoms = {
            'primary': ['Abdominal pain', 'Diarrhea', 'Blood in stool', 'Blood in urine'],
            'secondary': ['Fever', 'Fatigue', 'Enlarged liver', 'Enlarged spleen', 'Rash',
                          'Itching', 'Weight loss', 'Cough', 'Headache', 'Muscle pain'],
            'weights': {
                'Abdominal pain': 0.80, 'Diarrhea': 0.75, 'Blood in stool': 0.90, 'Blood in urine': 0.90,
                'Fever': 0.60, 'Fatigue': 0.65, 'Enlarged liver': 0.85, 'Enlarged spleen': 0.85,
                'Rash': 0.70, 'Itching': 0.75, 'Weight loss': 0.60, 'Cough': 0.50,
                'Headache': 0.45, 'Muscle pain': 0.40
            }
        }

        # Tuberculosis
        self.tb_symptoms = {
            'primary': ['Cough', 'Fever', 'Night sweats', 'Weight loss'],
            'secondary': ['Fatigue', 'Chest pain', 'Shortness of breath', 'Loss of appetite',
                          'Sputum production', 'Hemoptysis', 'Chills', 'Weakness', 'Swollen lymph nodes'],
            'weights': {
                'Cough': 0.90, 'Fever': 0.75, 'Night sweats': 0.85, 'Weight loss': 0.85,
                'Fatigue': 0.70, 'Chest pain': 0.75, 'Shortness of breath': 0.70,
                'Loss of appetite': 0.75, 'Sputum production': 0.80, 'Hemoptysis': 0.90,
                'Chills': 0.65, 'Weakness': 0.60, 'Swollen lymph nodes': 0.55
            }
        }

        # HIV/AIDS
        self.hiv_symptoms = {
            'primary': ['Fever', 'Fatigue', 'Weight loss', 'Swollen lymph nodes'],
            'secondary': ['Night sweats', 'Diarrhea', 'Oral thrush', 'Skin rash', 'Muscle pain',
                          'Joint pain', 'Sore throat', 'Headache', 'Nausea', 'Vomiting'],
            'weights': {
                'Fever': 0.75, 'Fatigue': 0.80, 'Weight loss': 0.85, 'Swollen lymph nodes': 0.90,
                'Night sweats': 0.75, 'Diarrhea': 0.70, 'Oral thrush': 0.85, 'Skin rash': 0.75,
                'Muscle pain': 0.60, 'Joint pain': 0.60, 'Sore throat': 0.55, 'Headache': 0.50,
                'Nausea': 0.45, 'Vomiting': 0.45
            }
        }

        # Pneumonia
        self.pneumonia_symptoms = {
            'primary': ['Cough', 'Fever', 'Shortness of breath', 'Chest pain'],
            'secondary': ['Chills', 'Fatigue', 'Muscle aches', 'Headache', 'Sweating',
                          'Loss of appetite', 'Confusion', 'Sputum production', 'Rapid breathing'],
            'weights': {
                'Cough': 0.90, 'Fever': 0.85, 'Shortness of breath': 0.85, 'Chest pain': 0.80,
                'Chills': 0.75, 'Fatigue': 0.70, 'Muscle aches': 0.60, 'Headache': 0.55,
                'Sweating': 0.65, 'Loss of appetite': 0.60, 'Confusion': 0.75,
                'Sputum production': 0.80, 'Rapid breathing': 0.85
            }
        }

        # Urinary Tract Infection
        self.uti_symptoms = {
            'primary': ['Painful urination', 'Frequent urination', 'Urgency to urinate', 'Abdominal pain'],
            'secondary': ['Fever', 'Chills', 'Nausea', 'Vomiting', 'Back pain', 'Blood in urine',
                          'Cloudy urine', 'Strong odor', 'Fatigue'],
            'weights': {
                'Painful urination': 0.95, 'Frequent urination': 0.90, 'Urgency to urinate': 0.85,
                'Abdominal pain': 0.75, 'Fever': 0.60, 'Chills': 0.55, 'Nausea': 0.50,
                'Vomiting': 0.45, 'Back pain': 0.70, 'Blood in urine': 0.85, 'Cloudy urine': 0.75,
                'Strong odor': 0.70, 'Fatigue': 0.55
            }
        }

        # Hepatitis A
        self.hepatitis_a_symptoms = {
            'primary': ['Fever', 'Fatigue', 'Loss of appetite', 'Nausea', 'Abdominal pain'],
            'secondary': ['Vomiting', 'Diarrhea', 'Dark urine', 'Yellow skin', 'Yellow eyes',
                          'Joint pain', 'Itching', 'Light-colored stools'],
            'weights': {
                'Fever': 0.75, 'Fatigue': 0.80, 'Loss of appetite': 0.85, 'Nausea': 0.80,
                'Abdominal pain': 0.75, 'Vomiting': 0.70, 'Diarrhea': 0.60, 'Dark urine': 0.90,
                'Yellow skin': 0.95, 'Yellow eyes': 0.95, 'Joint pain': 0.55, 'Itching': 0.70,
                'Light-colored stools': 0.85
            }
        }

        # Meningitis
        self.meningitis_symptoms = {
            'primary': ['Fever', 'Headache', 'Stiff neck', 'Sensitivity to light'],
            'secondary': ['Nausea', 'Vomiting', 'Confusion', 'Seizures', 'Drowsiness',
                          'Skin rash', 'Muscle pain', 'Fatigue'],
            'weights': {
                'Fever': 0.85, 'Headache': 0.90, 'Stiff neck': 0.95, 'Sensitivity to light': 0.90,
                'Nausea': 0.70, 'Vomiting': 0.70, 'Confusion': 0.85, 'Seizures': 0.90,
                'Drowsiness': 0.80, 'Skin rash': 0.75, 'Muscle pain': 0.55, 'Fatigue': 0.60
            }
        }

        # Anemia
        self.anemia_symptoms = {
            'primary': ['Fatigue', 'Weakness', 'Pale skin', 'Shortness of breath'],
            'secondary': ['Dizziness', 'Headache', 'Cold hands/feet', 'Chest pain', 'Irregular heartbeat',
                          'Brittle nails', 'Hair loss', 'Craving non-food items'],
            'weights': {
                'Fatigue': 0.90, 'Weakness': 0.85, 'Pale skin': 0.85, 'Shortness of breath': 0.80,
                'Dizziness': 0.75, 'Headache': 0.70, 'Cold hands/feet': 0.65, 'Chest pain': 0.75,
                'Irregular heartbeat': 0.80, 'Brittle nails': 0.60, 'Hair loss': 0.55,
                'Craving non-food items': 0.50
            }
        }

        # Regional prevalence factors for Nyanza region
        self.regional_factors = {
            'malaria': 0.85,  # Very high prevalence
            'typhoid': 0.70,  # High prevalence
            'cholera': 0.60,  # Moderate prevalence
            'dysentery': 0.65,  # Moderate-high prevalence
            'schistosomiasis': 0.75,  # High prevalence near Lake Victoria
            'tb': 0.55,  # Moderate prevalence
            'hiv': 0.60,  # Moderate prevalence
            'pneumonia': 0.50,  # Common but not specific to region
            'uti': 0.45,  # Common everywhere
            'hepatitis_a': 0.55,  # Moderate prevalence
            'meningitis': 0.40,  # Lower prevalence
            'anemia': 0.65  # High due to malnutrition and malaria
        }

    def calculate_confidence(self, symptoms_dict, patient_symptoms, age, gender):
        """Enhanced confidence calculation with weighted scoring"""
        total_weight = 0
        matched_weight = 0
        primary_matched = 0
        primary_total = len(symptoms_dict['primary'])

        # Check primary symptoms with higher weight
        for symptom in symptoms_dict['primary']:
            if symptom in patient_symptoms:
                primary_matched += 1
                weight = symptoms_dict['weights'].get(symptom, 0.8)
                matched_weight += weight
            total_weight += 0.8

        # Check secondary symptoms
        for symptom in symptoms_dict['secondary']:
            if symptom in patient_symptoms:
                weight = symptoms_dict['weights'].get(symptom, 0.5)
                matched_weight += weight
            total_weight += 0.5

        # Calculate base confidence
        if total_weight == 0:
            base_confidence = 0
        else:
            base_confidence = (matched_weight / total_weight) * 100

        # Bonus for matching primary symptoms
        primary_bonus = (primary_matched / primary_total) * 15 if primary_total > 0 else 0

        # Age and gender adjustments
        age_adjustment = self.get_age_adjustment(age)
        gender_adjustment = self.get_gender_adjustment(gender)

        # Combine all factors
        final_confidence = min(95, base_confidence + primary_bonus + age_adjustment + gender_adjustment)

        return max(0, final_confidence)

    def get_age_adjustment(self, age):
        """Get age-based risk adjustment"""
        if age < 5:
            return 10  # Higher risk for young children
        elif age < 18:
            return 5  # Moderate risk for children/adolescents
        elif age > 65:
            return 8  # Higher risk for elderly
        else:
            return 0  # No adjustment for adults

    def get_gender_adjustment(self, gender):
        """Get gender-based risk adjustment"""
        if gender.lower() == 'female':
            return 3  # Slightly higher risk for females in some conditions
        else:
            return 0

    def predict_malaria(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.malaria_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['malaria']

        # Seasonal adjustment (higher during rainy seasons)
        month = datetime.now().month
        if month in [3, 4, 5, 10, 11, 12]:  # Rainy seasons in Kenya
            confidence *= 1.1

        evidence = []
        if 'Fever' in symptoms:
            evidence.append("High fever is the hallmark symptom of malaria")
        if 'Chills' in symptoms:
            evidence.append("Cyclical chills are characteristic of malaria")
        if 'Sweating' in symptoms:
            evidence.append("Profuse sweating occurs during malaria episodes")
        if 'Headache' in symptoms:
            evidence.append("Severe headache is common in malaria")
        if 'Anemia' in symptoms:
            evidence.append("Anemia is a common complication of malaria")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_typhoid(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.typhoid_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['typhoid']

        evidence = []
        if 'Fever' in symptoms:
            evidence.append("Sustained fever is typical of typhoid")
        if 'Abdominal pain' in symptoms:
            evidence.append("Abdominal pain is common in typhoid fever")
        if 'Constipation' in symptoms:
            evidence.append("Constipation is more common than diarrhea in typhoid")
        if 'Rose spots' in symptoms:
            evidence.append("Rose spots are characteristic of typhoid fever")
        if 'Weakness' in symptoms:
            evidence.append("Profound weakness is typical in typhoid")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_cholera(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.cholera_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['cholera']

        evidence = []
        if 'Watery diarrhea' in symptoms:
            evidence.append("Rice-water stools are characteristic of cholera")
        if 'Vomiting' in symptoms:
            evidence.append("Vomiting often accompanies diarrhea in cholera")
        if 'Dehydration' in symptoms:
            evidence.append("Rapid dehydration is a hallmark of cholera")
        if 'Leg cramps' in symptoms:
            evidence.append("Muscle cramps are common due to electrolyte loss")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_dysentery(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.dysentery_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['dysentery']

        evidence = []
        if 'Bloody diarrhea' in symptoms:
            evidence.append("Blood in stool is characteristic of dysentery")
        if 'Abdominal pain' in symptoms:
            evidence.append("Severe abdominal pain is common in dysentery")
        if 'Tenesmus' in symptoms:
            evidence.append("Urgency to defecate is typical of dysentery")
        if 'Fever' in symptoms:
            evidence.append("Fever indicates inflammatory dysentery")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_schistosomiasis(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.schistosomiasis_symptoms, symptoms, age, gender)

        # Apply regional factor (higher near Lake Victoria)
        confidence *= self.regional_factors['schistosomiasis']

        evidence = []
        if 'Blood in urine' in symptoms:
            evidence.append("Blood in urine is characteristic of urinary schistosomiasis")
        if 'Blood in stool' in symptoms:
            evidence.append("Blood in stool indicates intestinal schistosomiasis")
        if 'Abdominal pain' in symptoms:
            evidence.append("Abdominal pain is common in chronic infection")
        if 'Enlarged liver' in symptoms or 'Enlarged spleen' in symptoms:
            evidence.append("Organ enlargement indicates chronic schistosomiasis")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_tb(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.tb_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['tb']

        evidence = []
        if 'Cough' in symptoms:
            evidence.append("Persistent cough for more than 2 weeks is classic for TB")
        if 'Night sweats' in symptoms:
            evidence.append("Drenching night sweats are characteristic of TB")
        if 'Weight loss' in symptoms:
            evidence.append("Unexplained weight loss is common in TB")
        if 'Hemoptysis' in symptoms:
            evidence.append("Coughing up blood is a serious TB symptom")
        if 'Fever' in symptoms:
            evidence.append("Low-grade fever, especially in the evening, is common in TB")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_hiv(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.hiv_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['hiv']

        evidence = []
        if 'Weight loss' in symptoms:
            evidence.append("Unexplained weight loss is common in HIV")
        if 'Swollen lymph nodes' in symptoms:
            evidence.append("Lymphadenopathy is characteristic of HIV infection")
        if 'Fatigue' in symptoms:
            evidence.append("Chronic fatigue is common in HIV")
        if 'Fever' in symptoms:
            evidence.append("Persistent fever can indicate HIV infection")
        if 'Night sweats' in symptoms:
            evidence.append("Night sweats are common in HIV")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_pneumonia(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.pneumonia_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['pneumonia']

        evidence = []
        if 'Cough' in symptoms:
            evidence.append("Productive cough is a primary symptom of pneumonia")
        if 'Fever' in symptoms:
            evidence.append("High fever is common in bacterial pneumonia")
        if 'Shortness of breath' in symptoms:
            evidence.append("Difficulty breathing is a key symptom of pneumonia")
        if 'Chest pain' in symptoms:
            evidence.append("Sharp chest pain, especially when breathing deeply, indicates pneumonia")
        if 'Sputum production' in symptoms:
            evidence.append("Colored sputum is characteristic of bacterial pneumonia")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_uti(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.uti_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['uti']

        # Gender adjustment (higher in females)
        if gender.lower() == 'female':
            confidence *= 1.2

        evidence = []
        if 'Painful urination' in symptoms:
            evidence.append("Dysuria is the hallmark symptom of UTI")
        if 'Frequent urination' in symptoms:
            evidence.append("Increased urinary frequency is common in UTI")
        if 'Urgency to urinate' in symptoms:
            evidence.append("Urgency is a classic symptom of UTI")
        if 'Abdominal pain' in symptoms:
            evidence.append("Lower abdominal pain is common in UTI")
        if 'Blood in urine' in symptoms:
            evidence.append("Hematuria can occur in UTI")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_hepatitis_a(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.hepatitis_a_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['hepatitis_a']

        evidence = []
        if 'Yellow skin' in symptoms or 'Yellow eyes' in symptoms:
            evidence.append("Jaundice is characteristic of hepatitis A")
        if 'Dark urine' in symptoms:
            evidence.append("Dark urine is due to bilirubin in hepatitis")
        if 'Loss of appetite' in symptoms:
            evidence.append("Anorexia is common in hepatitis A")
        if 'Nausea' in symptoms:
            evidence.append("Nausea is typical in hepatitis A")
        if 'Fatigue' in symptoms:
            evidence.append("Fatigue is common in viral hepatitis")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_meningitis(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.meningitis_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['meningitis']

        # Age adjustment (higher in children and young adults)
        if age < 20:
            confidence *= 1.2

        evidence = []
        if 'Stiff neck' in symptoms:
            evidence.append("Nuchal rigidity is classic for meningitis")
        if 'Headache' in symptoms:
            evidence.append("Severe headache is common in meningitis")
        if 'Fever' in symptoms:
            evidence.append("Fever is common in bacterial meningitis")
        if 'Sensitivity to light' in symptoms:
            evidence.append("Photophobia is characteristic of meningitis")
        if 'Confusion' in symptoms:
            evidence.append("Altered mental status indicates meningitis")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def predict_anemia(self, symptoms, age, gender):
        confidence = self.calculate_confidence(self.anemia_symptoms, symptoms, age, gender)

        # Apply regional factor
        confidence *= self.regional_factors['anemia']

        # Gender adjustment (higher in females)
        if gender.lower() == 'female':
            confidence *= 1.15

        evidence = []
        if 'Fatigue' in symptoms:
            evidence.append("Fatigue is the most common symptom of anemia")
        if 'Pale skin' in symptoms:
            evidence.append("Pallor is characteristic of anemia")
        if 'Shortness of breath' in symptoms:
            evidence.append("Dyspnea occurs due to reduced oxygen carrying capacity")
        if 'Weakness' in symptoms:
            evidence.append("Weakness is common in anemia")
        if 'Dizziness' in symptoms:
            evidence.append("Dizziness occurs due to reduced oxygen to brain")

        return {
            'confidence': min(95, confidence),
            'evidence': '; '.join(evidence) if evidence else "Limited evidence based on reported symptoms"
        }

    def get_prescription_advice(self, condition):
        """Get prescription and advice for a specific condition"""
        prescriptions = {
            'Malaria': {
                'prescription': 'Artemisinin-based combination therapy (ACT) such as Artemether-Lumefantrine\n'
                                'Dosage: Adult: 4 tablets twice daily for 3 days\n'
                                'Pediatric: Weight-based dosing\n'
                                'Supportive: Paracetamol for fever, ORS for dehydration',
                'advice': 'Rest adequately, maintain hydration with clean water, eat nutritious food, '
                          'use insecticide-treated bed nets, complete full course of medication',
                'prevention': 'PREVENTION MEASURES:\n'
                              '• Use insecticide-treated bed nets every night\n'
                              '• Indoor residual spraying\n'
                              '• Eliminate stagnant water around homes\n'
                              '• Take prophylactic medication when traveling to high-risk areas\n\n'
                              'DIETARY RECOMMENDATIONS:\n'
                              '• Drink plenty of fluids (water, coconut water, ORS)\n'
                              '• Eat easily digestible foods: porridge, rice, bananas\n'
                              '• Include protein: eggs, fish, chicken soup\n'
                              '• Fresh fruits rich in vitamin C: oranges, mangoes, papaya\n'
                              '• Avoid: spicy foods, alcohol, caffeine during treatment'
            },
            'Typhoid Fever': {
                'prescription': 'Ciprofloxacin 500mg twice daily for 10 days (adults)\n'
                                'Alternative: Azithromycin 1g once daily for 5 days\n'
                                'Pediatric: Cefixime 8mg/kg/day in two divided doses for 7-10 days',
                'advice': 'Maintain hydration, eat easily digestible foods, avoid dairy products initially, '
                          'practice strict hand hygiene, complete full course of antibiotics',
                'prevention': 'PREVENTION MEASURES:\n'
                              '• Drink only boiled or treated water\n'
                              '• Eat thoroughly cooked food (avoid street food)\n'
                              '• Practice good hand hygiene with soap\n'
                              '• Get typhoid vaccine if in high-risk groups\n\n'
                              'DIETARY RECOMMENDATIONS:\n'
                              '• High-calorie, high-protein diet for recovery\n'
                              '• Soft foods: mashed potatoes, rice porridge, bananas\n'
                              '• Plenty of fluids: clean water, coconut water, fruit juices\n'
                              '• Protein sources: boiled eggs, fish, chicken (well-cooked)\n'
                              '• Avoid: raw vegetables, dairy initially, spicy/fried foods'
            },
            'Cholera': {
                'prescription': 'Doxycycline 300mg single dose (adults)\n'
                                'Alternative: Azithromycin 1g single dose\n'
                                'Pediatric: Erythromycin 12.5mg/kg/dose 4 times daily for 3 days\n'
                                'Essential: ORS for rehydration, IV fluids for severe cases',
                'advice': 'Continue breastfeeding for infants, introduce soft foods gradually, '
                          'monitor for signs of dehydration, seek immediate care for severe symptoms',
                'prevention': 'Drink only treated/boiled water, eat well-cooked foods, '
                              'wash hands with soap, use proper sanitation, avoid raw seafood'
            },
            'Dysentery': {
                'prescription': 'Ciprofloxacin 500mg twice daily for 3 days (adults)\n'
                                'Pediatric: Cefixime 8mg/kg/day in two divided doses for 5 days\n'
                                'Supportive: ORS for dehydration, Zinc supplementation for children',
                'advice': 'Maintain hydration, eat bland foods initially, avoid dairy and spicy foods, '
                          'practice hand hygiene, complete full course of antibiotics',
                'prevention': 'Wash hands with soap, drink safe water, eat properly cooked food, '
                              'use proper sanitation, avoid street food in high-risk areas'
            },
            'Schistosomiasis': {
                'prescription': 'Praziquantel 40mg/kg in two divided doses (adults and children)\n'
                                'For severe cases: Corticosteroids may be prescribed before antiparasitic treatment',
                'advice': 'Avoid swimming or wading in freshwater sources, wear protective footwear, '
                          'seek early treatment for symptoms, follow-up testing after treatment',
                'prevention': 'Avoid contact with contaminated water, use proper sanitation, '
                              'wear protective clothing when near water sources, community-wide treatment programs'
            },
            'Tuberculosis': {
                'prescription': 'Standard 6-month regimen:\n'
                                'Intensive phase (2 months): Isoniazid, Rifampicin, Pyrazinamide, Ethambutol daily\n'
                                'Continuation phase (4 months): Isoniazid and Rifampicin daily\n'
                                'Directly Observed Therapy (DOT) recommended',
                'advice': 'Take all medications exactly as prescribed, never miss a dose, '
                          'cover mouth when coughing, ensure good ventilation at home, eat nutritious food',
                'prevention': 'BCG vaccination, avoid close contact with TB patients, '
                              'ensure good ventilation, complete treatment if infected, screen high-risk groups'
            },
            'HIV/AIDS': {
                'prescription': 'Antiretroviral Therapy (ART) based on current guidelines:\n'
                                'First-line: Tenofovir + Lamivudine + Dolutegravir\n'
                                'Prophylaxis: Cotrimoxazole for opportunistic infections',
                'advice': 'Take ART consistently, attend regular medical appointments, '
                          'maintain healthy lifestyle, practice safe sex, join support groups',
                'prevention': 'Practice safe sex (condoms), use PrEP for high-risk individuals, '
                              'avoid sharing needles, ensure all blood products are screened, mother-to-child transmission prevention'
            },
            'Pneumonia': {
                'prescription': 'Amoxicillin 500mg three times daily for 7 days (adults)\n'
                                'Severe cases: Amoxicillin-clavulanate or respiratory fluoroquinolones\n'
                                'Pediatric: Amoxicillin 90mg/kg/day in two divided doses for 7-10 days',
                'advice': 'Get adequate rest, maintain hydration, use humidifier, '
                          'avoid smoking, complete full course of antibiotics, follow up if not improving',
                'prevention': 'Get pneumococcal and flu vaccines, practice good hand hygiene, '
                              'avoid smoking, manage chronic conditions, treat upper respiratory infections promptly'
            },
            'Urinary Tract Infection': {
                'prescription': 'Nitrofurantoin 100mg twice daily for 5 days (women)\n'
                                'Alternative: Trimethoprim-sulfamethoxazole twice daily for 3 days\n'
                                'Men: 7-day course of antibiotics recommended',
                'advice': 'Increase fluid intake, urinate frequently, avoid irritants (caffeine, alcohol), '
                          'use heating pad for discomfort, complete full course of antibiotics',
                'prevention': 'Drink plenty of water, urinate after intercourse, wipe front to back, '
                              'avoid irritating feminine products, wear cotton underwear'
            },
            'Hepatitis A': {
                'prescription': 'Supportive care only:\n'
                                'Rest, adequate nutrition, avoid alcohol\n'
                                'For severe cases: Hospitalization for monitoring',
                'advice': 'Rest the liver by avoiding alcohol and certain medications, '
                          'eat small, balanced meals, stay hydrated, avoid strenuous activity',
                'prevention': 'Get hepatitis A vaccine, practice good hand hygiene, '
                              'drink safe water, eat properly cooked food, avoid raw shellfish'
            },
            'Meningitis': {
                'prescription': 'Bacterial meningitis (empiric before culture):\n'
                                'Ceftriaxone 2g IV every 12 hours + Vancomycin dosed by weight\n'
                                'Add Dexamethasone before or with first antibiotic dose\n'
                                'Viral meningitis: Supportive care only',
                'advice': 'Rest in quiet environment, use pain relievers for headache, '
                          'stay hydrated, avoid bright lights, complete full course of antibiotics',
                'prevention': 'Get meningococcal vaccine, practice good hand hygiene, '
                              'avoid close contact with infected individuals, complete prophylactic antibiotics if exposed'
            },
            'Anemia': {
                'prescription': 'Iron deficiency anemia:\n'
                                'Ferrous sulfate 325mg three times daily with meals\n'
                                'Vitamin C 500mg with iron to enhance absorption\n'
                                'Folic acid 1mg daily if deficient',
                'advice': 'Eat iron-rich foods (red meat, beans, leafy greens), '
                          'take iron supplements with vitamin C, avoid tea/coffee with meals, '
                          'treat underlying cause of blood loss',
                'prevention': 'Eat balanced diet rich in iron and vitamins, '
                              'regular health check-ups, treat parasitic infections promptly, '
                              'women of childbearing age should ensure adequate iron intake'
            }
        }

        return prescriptions.get(condition, {
            'prescription': 'Consult a healthcare professional for proper diagnosis and treatment',
            'advice': 'Rest adequately, maintain hydration, eat nutritious food, seek medical attention if symptoms worsen',
            'prevention': 'Practice good hygiene, drink safe water, eat properly cooked food, get regular check-ups'
        })

    def analyze_symptoms(self, symptoms, age, gender):
        """Analyze symptoms for all diseases with enhanced accuracy"""
        results = []

        # Get predictions for all diseases
        predictions = [
            ('Malaria', self.predict_malaria(symptoms, age, gender)),
            ('Typhoid Fever', self.predict_typhoid(symptoms, age, gender)),
            ('Cholera', self.predict_cholera(symptoms, age, gender)),
            ('Dysentery', self.predict_dysentery(symptoms, age, gender)),
            ('Schistosomiasis', self.predict_schistosomiasis(symptoms, age, gender)),
            ('Tuberculosis', self.predict_tb(symptoms, age, gender)),
            ('HIV/AIDS', self.predict_hiv(symptoms, age, gender)),
            ('Pneumonia', self.predict_pneumonia(symptoms, age, gender)),
            ('Urinary Tract Infection', self.predict_uti(symptoms, age, gender)),
            ('Hepatitis A', self.predict_hepatitis_a(symptoms, age, gender)),
            ('Meningitis', self.predict_meningitis(symptoms, age, gender)),
            ('Anemia', self.predict_anemia(symptoms, age, gender))
        ]

        # Format results
        for condition, prediction in predictions:
            results.append({
                'condition': condition,
                'confidence': prediction['confidence'],
                'evidence': prediction['evidence']
            })

        # Sort by confidence
        results.sort(key=lambda x: x['confidence'], reverse=True)

        return results


# Main Application
class SmartDoctorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SMART DOCTOR - AI-Assisted Diagnosis System")
        self.root.geometry("1400x900")
        
        # Configure modern styling
        self.setup_styles()

        # Initialize database and ML engine
        self.db = Database()
        self.diagnosis_engine = DiagnosisEngine()

        # Current user state
        self.current_user = None
        self.current_patient = None
        self.current_visit = None

        # Navigation history
        self.navigation_history = []
        
        # Color scheme matching web interface
        self.colors = {
            'primary': '#0d6efd',
            'secondary': '#6c757d',
            'success': '#198754',
            'danger': '#dc3545',
            'warning': '#ffc107',
            'info': '#0dcaf0',
            'light': '#f8f9fa',
            'dark': '#212529',
            'white': '#ffffff',
            'bg_gradient_start': '#667eea',
            'bg_gradient_end': '#764ba2'
        }

        # Available symptoms - comprehensive list for Kenya/Nyanza region
        self.available_symptoms = sorted([
            'Abdominal pain', 'Anxiety', 'Back pain', 'Blood in stool', 'Blood in urine',
            'Bloody diarrhea', 'Blue lips or fingernails', 'Bone pain', 'Chest pain',
            'Chest pressure', 'Chest tightness', 'Chills', 'Cold hands/feet', 'Constipation',
            'Confusion', 'Cough', 'Craving non-food items', 'Dark urine', 'Decreased appetite',
            'Dehydration', 'Diarrhea', 'Dizziness', 'Drowsiness', 'Dry cough', 'Dry mouth',
            'Dysentery', 'Enlarged liver', 'Enlarged spleen', 'Exercise intolerance', 'Fatigue',
            'Fever', 'Headache', 'Hemoptysis', 'Hearing loss', 'Hoarseness', 'Itching',
            'Irregular heartbeat', 'Joint pain', 'Leg cramps', 'Light-colored stools',
            'Loss of appetite', 'Low blood pressure', 'Lymph node enlargement', 'Muscle aches',
            'Muscle pain', 'Nausea', 'Night sweats', 'Numbness', 'Oral thrush', 'Pale skin',
            'Painful urination', 'Persistent sores', 'Rapid breathing', 'Rapid heart rate',
            'Rash', 'Redness', 'Rose spots', 'Sensitivity to light', 'Shortness of breath',
            'Skin changes', 'Skin rash', 'Skin turgor', 'Sore throat', 'Spots on skin',
            'Stiff neck', 'Sunken eyes', 'Sputum production', 'Sweating', 'Swelling',
            'Swollen lymph nodes', 'Tenesmus', 'Thirst', 'Throat irritation', 'Tingling',
            'Trouble sleeping due to coughing', 'Urgency to defecate', 'Urgency to urinate',
            'Vomiting', 'Watery diarrhea', 'Weakness', 'Weight loss', 'Wheezing',
            'Whistling sound when exhaling', 'Yellow eyes', 'Yellow skin', 'Brittle nails',
            'Hair loss', 'Strong odor urine', 'Cloudy urine', 'Frequent urination'
        ])

        # Comprehensive lab tests with normal ranges
        self.lab_tests = {
            'Complete Blood Count (CBC)': {
                'components': ['WBC', 'RBC', 'Hemoglobin', 'Hematocrit', 'Platelets', 'MCV', 'MCH', 'MCHC'],
                'units': ['×10³/µL', '×10⁶/µL', 'g/dL', '%', '×10³/µL', 'fL', 'pg', 'g/dL'],
                'normal_ranges': {
                    'WBC': '4.5-11.0 ×10³/µL',
                    'RBC': '4.5-5.5 ×10⁶/µL',
                    'Hemoglobin': '13.5-17.5 g/dL (men), 12.0-15.5 g/dL (women)',
                    'Hematocrit': '41%-50% (men), 36%-44% (women)',
                    'Platelets': '150-450 ×10³/µL',
                    'MCV': '80-100 fL',
                    'MCH': '27-33 pg',
                    'MCHC': '32-36 g/dL'
                }
            },
            'Malaria Tests': {
                'components': ['Malaria Rapid Test', 'Malaria Microscopy', 'Malaria Parasite Count', 'G6PD Level'],
                'units': ['Positive/Negative', 'Positive/Negative', 'parasites/µL', 'U/g Hb'],
                'normal_ranges': {
                    'Malaria Rapid Test': 'Negative',
                    'Malaria Microscopy': 'Negative',
                    'Malaria Parasite Count': '0 parasites/µL',
                    'G6PD Level': '10-15.5 U/g Hb'
                }
            },
            'Typhoid Tests': {
                'components': ['Widal Test', 'Typhidot', 'Blood Culture', 'Stool Culture'],
                'units': ['Titer', 'Positive/Negative', 'Positive/Negative', 'Positive/Negative'],
                'normal_ranges': {
                    'Widal Test': '<1:80',
                    'Typhidot': 'Negative',
                    'Blood Culture': 'Negative',
                    'Stool Culture': 'Negative'
                }
            },
            'Liver Function Tests (LFT)': {
                'components': ['ALT', 'AST', 'Alkaline Phosphatase', 'Bilirubin', 'Albumin', 'Total Protein', 'GGT'],
                'units': ['U/L', 'U/L', 'U/L', 'mg/dL', 'g/dL', 'g/dL', 'U/L'],
                'normal_ranges': {
                    'ALT': '7-55 U/L',
                    'AST': '8-48 U/L',
                    'Alkaline Phosphatase': '45-115 U/L',
                    'Bilirubin': '0.1-1.2 mg/dL',
                    'Albumin': '3.5-5.5 g/dL',
                    'Total Protein': '6.0-8.5 g/dL',
                    'GGT': '9-48 U/L'
                }
            },
            'Kidney Function Tests': {
                'components': ['Creatinine', 'BUN', 'GFR', 'Uric Acid', 'Electrolytes'],
                'units': ['mg/dL', 'mg/dL', 'mL/min/1.73m²', 'mg/dL', 'mmol/L'],
                'normal_ranges': {
                    'Creatinine': '0.6-1.3 mg/dL (men), 0.5-1.1 mg/dL (women)',
                    'BUN': '7-20 mg/dL',
                    'GFR': '>90 mL/min/1.73m²',
                    'Uric Acid': '3.4-7.0 mg/dL (men), 2.4-6.0 mg/dL (women)'
                }
            },
            'HIV Tests': {
                'components': ['HIV Rapid Test', 'ELISA', 'Western Blot', 'PCR Viral Load', 'CD4 Count'],
                'units': ['Reactive/Non-reactive', 'Reactive/Non-reactive', 'Positive/Negative', 'copies/mL',
                          'cells/µL'],
                'normal_ranges': {
                    'HIV Rapid Test': 'Non-reactive',
                    'ELISA': 'Non-reactive',
                    'Western Blot': 'Negative',
                    'PCR Viral Load': 'Not detected',
                    'CD4 Count': '500-1500 cells/µL'
                }
            },
            'Urinalysis': {
                'components': ['Urine Dipstick', 'Urine Microscopy', 'Urine Culture', 'Urine PCR'],
                'units': ['Color/Clarity', 'cells/HPF', 'CFU/mL', 'Positive/Negative'],
                'normal_ranges': {
                    'Urine Dipstick': 'Yellow/Clear',
                    'Urine Microscopy': '<5 WBC/HPF, <5 RBC/HPF',
                    'Urine Culture': '<100,000 CFU/mL',
                    'Urine PCR': 'Negative'
                }
            },
            'Stool Tests': {
                'components': ['Stool Culture', 'Stool Ova/Cyst', 'Stool Occult Blood', 'Rotavirus Antigen'],
                'units': ['Positive/Negative', 'Positive/Negative', 'Positive/Negative', 'Positive/Negative'],
                'normal_ranges': {
                    'Stool Culture': 'Negative',
                    'Stool Ova/Cyst': 'Negative',
                    'Stool Occult Blood': 'Negative',
                    'Rotavirus Antigen': 'Negative'
                }
            },
            'Cholera Tests': {
                'components': ['Stool Culture', 'Rapid Cholera Test', 'PCR for Vibrio', 'Serology'],
                'units': ['Positive/Negative', 'Positive/Negative', 'Positive/Negative', 'Titer'],
                'normal_ranges': {
                    'Stool Culture': 'Negative',
                    'Rapid Cholera Test': 'Negative',
                    'PCR for Vibrio': 'Negative',
                    'Serology': '<1:40'
                }
            },
            'Schistosomiasis Tests': {
                'components': ['Urine Filtration', 'Kato-Katz', 'ELISA for Antibodies', 'PCR'],
                'units': ['eggs/10mL', 'eggs/g stool', 'Positive/Negative', 'Positive/Negative'],
                'normal_ranges': {
                    'Urine Filtration': '0 eggs/10mL',
                    'Kato-Katz': '0 eggs/g stool',
                    'ELISA for Antibodies': 'Negative',
                    'PCR': 'Negative'
                }
            },
            'TB Tests': {
                'components': ['GeneXpert MTB/RIF', 'AFB Smear', 'TB Culture', 'Mantoux Test', 'IGRA'],
                'units': ['Detected/Not detected', 'Positive/Negative', 'Positive/Negative', 'mm', 'Positive/Negative'],
                'normal_ranges': {
                    'GeneXpert MTB/RIF': 'Not detected',
                    'AFB Smear': 'Negative',
                    'TB Culture': 'Negative',
                    'Mantoux Test': '<10mm',
                    'IGRA': 'Negative'
                }
            }
        }

        # Common result options
        self.result_options = [
            'Normal', 'High', 'Low', 'Positive', 'Negative', 'Elevated', 'Decreased',
            'Borderline', 'Abnormal', 'Trace', 'Moderate', 'Severe', 'Detected',
            'Not Detected', 'Reactive', 'Non-reactive', 'Scanty', 'Numerous'
        ]

        # Show login screen
        self.show_login()
    
    def setup_styles(self):
        """Configure modern ttk styles matching web interface"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TFrame', background=self.colors['light'])
        style.configure('TLabel', background=self.colors['light'], foreground=self.colors['dark'])
        style.configure('TLabelframe', background=self.colors['white'], foreground=self.colors['dark'])
        style.configure('TLabelframe.Label', background=self.colors['white'], foreground=self.colors['dark'], font=('Arial', 11, 'bold'))
        
        # Primary button style (matching web blue button)
        style.configure('Primary.TButton', 
                       background=self.colors['primary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Arial', 10, 'bold'),
                       padding=(15, 8))
        style.map('Primary.TButton',
                 background=[('active', '#0b5ed7'), ('pressed', '#0a58ca')])
        
        # Success button style (green)
        style.configure('Success.TButton',
                       background=self.colors['success'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Arial', 10, 'bold'),
                       padding=(15, 8))
        style.map('Success.TButton',
                 background=[('active', '#157347'), ('pressed', '#146c43')])
        
        # Secondary button style (gray)
        style.configure('Secondary.TButton',
                       background=self.colors['secondary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Arial', 10),
                       padding=(12, 6))
        style.map('Secondary.TButton',
                 background=[('active', '#5c636a'), ('pressed', '#565e64')])
        
        # Danger button style (red)
        style.configure('Danger.TButton',
                       background=self.colors['danger'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       font=('Arial', 10),
                       padding=(12, 6))
        
        # Header style
        style.configure('Header.TLabel',
                       background=self.colors['primary'],
                       foreground='white',
                       font=('Arial', 16, 'bold'),
                       padding=15)
        
        # Card style
        style.configure('Card.TFrame',
                       background=self.colors['white'],
                       relief='flat',
                       borderwidth=1)
        
        # Entry style
        style.configure('TEntry',
                       fieldbackground='white',
                       borderwidth=2,
                       relief='solid',
                       padding=8)
        
        # Combobox style
        style.configure('TCombobox',
                       fieldbackground='white',
                       borderwidth=2,
                       padding=8)

    def navigate_to(self, page_func, *args, **kwargs):
        """Navigate to a new page and add to history"""
        self.navigation_history.append((page_func, args, kwargs))
        page_func(*args, **kwargs)

    def go_back(self):
        """Go back to previous page"""
        if len(self.navigation_history) > 1:
            # Remove current page from history
            self.navigation_history.pop()
            # Get previous page
            prev_page_func, prev_args, prev_kwargs = self.navigation_history[-1]
            prev_page_func(*prev_args, **prev_kwargs)
        else:
            # If no history, go to dashboard
            self.navigation_history = []
            self.show_dashboard()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_window()
        self.navigation_history = []
        
        # Set background color
        self.root.configure(bg=self.colors['light'])

        # Center frame
        center_frame = tk.Frame(self.root, bg=self.colors['light'])
        center_frame.place(relx=0.5, rely=0.5, anchor='center')

        # Card frame with shadow effect
        card_frame = tk.Frame(center_frame, bg=self.colors['white'], relief='raised', borderwidth=2)
        card_frame.pack(padx=40, pady=40)

        # Gradient header (simulated with colored frame)
        header_frame = tk.Frame(card_frame, bg=self.colors['bg_gradient_start'], height=180)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)

        # Icon and title in header
        icon_label = tk.Label(header_frame, text="🏥", font=('Arial', 48), 
                             bg=self.colors['bg_gradient_start'], fg='white')
        icon_label.pack(pady=(20, 5))
        
        title_label = tk.Label(header_frame, text="SMART DOCTOR", 
                              font=('Arial', 28, 'bold'),
                              bg=self.colors['bg_gradient_start'], fg='white')
        title_label.pack(pady=5)
        
        subtitle_label = tk.Label(header_frame, text="AI-Assisted Diagnosis System",
                                 font=('Arial', 12),
                                 bg=self.colors['bg_gradient_start'], fg='white')
        subtitle_label.pack(pady=2)
        
        region_label = tk.Label(header_frame, text="Nyanza Region, Kenya",
                               font=('Arial', 10),
                               bg=self.colors['bg_gradient_start'], fg='white')
        region_label.pack(pady=2)

        # Form frame
        form_frame = tk.Frame(card_frame, bg=self.colors['white'], padx=40, pady=30)
        form_frame.pack(fill='both', expand=True)

        # Username
        username_label = tk.Label(form_frame, text="Username", font=('Arial', 11, 'bold'),
                                  bg=self.colors['white'], fg=self.colors['dark'], anchor='w')
        username_label.pack(fill='x', pady=(10, 5))
        
        self.username_entry = tk.Entry(form_frame, font=('Arial', 11), 
                                       relief='solid', borderwidth=2, width=35)
        self.username_entry.pack(fill='x', ipady=8, pady=(0, 15))

        # Password
        password_label = tk.Label(form_frame, text="Password", font=('Arial', 11, 'bold'),
                                 bg=self.colors['white'], fg=self.colors['dark'], anchor='w')
        password_label.pack(fill='x', pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame, show="●", font=('Arial', 11),
                                       relief='solid', borderwidth=2, width=35)
        self.password_entry.pack(fill='x', ipady=8, pady=(0, 20))
        
        # Bind Enter key to login
        self.password_entry.bind('<Return>', lambda e: self.login())

        # Login button with gradient-like color
        login_button = tk.Button(form_frame, text="🔐 Login to System",
                                command=self.login,
                                font=('Arial', 12, 'bold'),
                                bg=self.colors['bg_gradient_start'],
                                fg='white',
                                relief='flat',
                                cursor='hand2',
                                activebackground=self.colors['bg_gradient_end'],
                                activeforeground='white',
                                borderwidth=0,
                                pady=12)
        login_button.pack(fill='x', pady=(0, 20))

        # Demo credentials info box
        demo_frame = tk.Frame(form_frame, bg='#e7f3ff', relief='solid', borderwidth=1)
        demo_frame.pack(fill='x', pady=(10, 0))
        
        demo_title = tk.Label(demo_frame, text="Demo Credentials:", 
                             font=('Arial', 10, 'bold'),
                             bg='#e7f3ff', fg=self.colors['dark'])
        demo_title.pack(anchor='w', padx=15, pady=(10, 5))
        
        demo_user = tk.Label(demo_frame, text="Username: admin",
                            font=('Arial', 9),
                            bg='#e7f3ff', fg=self.colors['dark'])
        demo_user.pack(anchor='w', padx=15, pady=2)
        
        demo_pass = tk.Label(demo_frame, text="Password: password",
                            font=('Arial', 9),
                            bg='#e7f3ff', fg=self.colors['dark'])
        demo_pass.pack(anchor='w', padx=15, pady=(2, 10))

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password")
            return

        # Check credentials
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        self.db.cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ? AND is_active = 1",
            (username, password_hash)
        )
        user = self.db.cursor.fetchone()

        if user:
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'full_name': user[3],
                'role': user[4]
            }

            # Update last login
            self.db.cursor.execute(
                "UPDATE users SET last_login = ? WHERE id = ?",
                (datetime.now(), user[0])
            )
            self.db.conn.commit()

            messagebox.showinfo("Success", f"Welcome, {user[3]}!")
            self.navigate_to(self.show_dashboard)
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def show_dashboard(self):
        self.clear_window()

        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))

        title_label = ttk.Label(header_frame, text="SMART DOCTOR Dashboard", font=('Arial', 20, 'bold'))
        title_label.pack(side='left')

        user_label = ttk.Label(header_frame, text=f"Logged in as: {self.current_user['full_name']}")
        user_label.pack(side='right')

        # Navigation buttons
        nav_frame = ttk.Frame(main_container)
        nav_frame.pack(fill='x', pady=10)

        ttk.Button(nav_frame, text="Dashboard", command=lambda: self.navigate_to(self.show_dashboard)).pack(side='left',
                                                                                                            padx=5)
        ttk.Button(nav_frame, text="Patients", command=lambda: self.navigate_to(self.show_patients)).pack(side='left',
                                                                                                          padx=5)
        ttk.Button(nav_frame, text="New Patient", command=lambda: self.navigate_to(self.show_new_patient)).pack(
            side='left', padx=5)
        ttk.Button(nav_frame, text="Reports", command=lambda: self.navigate_to(self.show_reports)).pack(side='left',
                                                                                                        padx=5)
        ttk.Button(nav_frame, text="Logout", command=self.logout).pack(side='right', padx=5)

        # Statistics
        stats_frame = ttk.LabelFrame(main_container, text="System Statistics", padding="20")
        stats_frame.pack(fill='both', expand=True)

        # Get stats
        self.db.cursor.execute("SELECT COUNT(*) FROM patients")
        total_patients = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM visits WHERE date(visit_date) = date('now')")
        today_visits = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM visits WHERE visit_date >= date('now', '-7 days')")
        weekly_visits = self.db.cursor.fetchone()[0]

        self.db.cursor.execute("SELECT COUNT(*) FROM diagnoses WHERE confirmed = 0")
        pending_diagnoses = self.db.cursor.fetchone()[0]

        # Display stats
        stats_text = f"""
        Total Patients: {total_patients}
        Today's Visits: {today_visits}
        Weekly Visits: {weekly_visits}
        Pending Diagnoses: {pending_diagnoses}

        Regional Focus: Nyanza Province, Kenya
        Common Diseases: Malaria, Typhoid, Cholera, Dysentery, Schistosomiasis
        """

        stats_label = ttk.Label(stats_frame, text=stats_text, font=('Arial', 14))
        stats_label.pack(pady=20)

        # Recent activity
        activity_frame = ttk.LabelFrame(main_container, text="Recent Activity", padding="20")
        activity_frame.pack(fill='both', expand=True)

        # Get recent visits
        self.db.cursor.execute('''
                               SELECT v.id, p.first_name, p.last_name, v.visit_date, v.chief_complaint
                               FROM visits v
                                        JOIN patients p ON v.patient_id = p.id
                               ORDER BY v.visit_date DESC LIMIT 5
                               ''')
        recent_visits = self.db.cursor.fetchall()

        if recent_visits:
            # Create treeview with scrollbar for recent visits
            tree_frame = ttk.Frame(activity_frame)
            tree_frame.pack(fill='both', expand=True)

            columns = ('Visit ID', 'Patient', 'Date', 'Chief Complaint')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=5)

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)

            for visit in recent_visits:
                tree.insert('', 'end', values=(
                    visit[0],
                    f"{visit[1]} {visit[2]}",
                    visit[3],
                    visit[4][:30] + "..." if visit[4] and len(visit[4]) > 30 else visit[4]
                ))

            # Scrollbar for recent visits
            visits_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=visits_scrollbar.set)

            tree.pack(side='left', fill='both', expand=True)
            visits_scrollbar.pack(side='right', fill='y')

            # Double click to view visit
            def on_double_click(event):
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    visit_id = item['values'][0]
                    self.navigate_to(self.show_visit_detail, visit_id)

            tree.bind('<Double-1>', on_double_click)
        else:
            ttk.Label(activity_frame, text="No recent visits to display").pack(pady=20)

    def show_patients(self):
        self.clear_window()

        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))

        title_label = ttk.Label(header_frame, text="Patients", font=('Arial', 20, 'bold'))
        title_label.pack(side='left')

        button_frame = ttk.Frame(header_frame)
        button_frame.pack(side='right')

        ttk.Button(button_frame, text="New Patient", command=lambda: self.navigate_to(self.show_new_patient)).pack(
            side='left', padx=5)
        ttk.Button(button_frame, text="Back", command=self.go_back).pack(side='left', padx=5)

        # Search frame
        search_frame = ttk.Frame(main_container)
        search_frame.pack(fill='x', pady=10)

        ttk.Label(search_frame, text="Search:").pack(side='left', padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side='left', padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_patients).pack(side='left', padx=5)

        # Patients list with scrollbar
        list_frame = ttk.Frame(main_container)
        list_frame.pack(fill='both', expand=True)

        # Create treeview
        columns = ('ID', 'Patient Number', 'Name', 'Gender', 'Phone', 'Created')
        self.patients_tree = ttk.Treeview(list_frame, columns=columns, show='headings')

        for col in columns:
            self.patients_tree.heading(col, text=col)
            self.patients_tree.column(col, width=120)

        # Scrollbar for patients tree
        patients_scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.patients_tree.yview)
        self.patients_tree.configure(yscrollcommand=patients_scrollbar.set)

        self.patients_tree.pack(side='left', fill='both', expand=True)
        patients_scrollbar.pack(side='right', fill='y')

        # Load patients
        self.load_patients()

        # Double click to view patient
        def on_double_click(event):
            selection = self.patients_tree.selection()
            if selection:
                item = self.patients_tree.item(selection[0])
                patient_id = item['values'][0]
                self.navigate_to(self.show_patient_detail, patient_id)

        self.patients_tree.bind('<Double-1>', on_double_click)

    def load_patients(self, search_term=""):
        # Clear existing items
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)

        # Query patients
        if search_term:
            self.db.cursor.execute('''
                                   SELECT id, patient_number, first_name, last_name, gender, phone, created_at
                                   FROM patients
                                   WHERE first_name LIKE ?
                                      OR last_name LIKE ?
                                      OR patient_number LIKE ?
                                   ORDER BY created_at DESC
                                   ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
        else:
            self.db.cursor.execute('''
                                   SELECT id, patient_number, first_name, last_name, gender, phone, created_at
                                   FROM patients
                                   ORDER BY created_at DESC
                                   ''')

        patients = self.db.cursor.fetchall()

        for patient in patients:
            self.patients_tree.insert('', 'end', values=(
                patient[0],
                patient[1],
                f"{patient[2]} {patient[3]}",
                patient[4],
                patient[5] or '',
                patient[6]
            ))

    def search_patients(self):
        search_term = self.search_entry.get()
        self.load_patients(search_term)

    def show_new_patient(self):
        self.clear_window()

        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))

        title_label = ttk.Label(header_frame, text="New Patient", font=('Arial', 20, 'bold'))
        title_label.pack(side='left')

        ttk.Button(header_frame, text="Back", command=self.go_back).pack(side='right')

        # Form frame with scrollbar
        form_canvas = tk.Canvas(main_container)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=form_canvas.yview)
        scrollable_frame = ttk.Frame(form_canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: form_canvas.configure(scrollregion=form_canvas.bbox("all"))
        )

        form_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        form_canvas.configure(yscrollcommand=scrollbar.set)

        # Personal Information
        personal_frame = ttk.LabelFrame(scrollable_frame, text="Personal Information", padding="20")
        personal_frame.pack(fill='x', pady=10)

        # First Name
        ttk.Label(personal_frame, text="First Name:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.first_name_entry = ttk.Entry(personal_frame, width=30)
        self.first_name_entry.grid(row=0, column=1, padx=5, pady=5)

        # Last Name
        ttk.Label(personal_frame, text="Last Name:").grid(row=0, column=2, sticky='e', padx=5, pady=5)
        self.last_name_entry = ttk.Entry(personal_frame, width=30)
        self.last_name_entry.grid(row=0, column=3, padx=5, pady=5)

        # Date of Birth
        ttk.Label(personal_frame, text="Date of Birth (YYYY-MM-DD):").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.dob_entry = ttk.Entry(personal_frame, width=30)
        self.dob_entry.grid(row=1, column=1, padx=5, pady=5)

        # Gender
        ttk.Label(personal_frame, text="Gender:").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        self.gender_var = tk.StringVar()
        gender_combo = ttk.Combobox(personal_frame, textvariable=self.gender_var, width=28)
        gender_combo['values'] = ('Male', 'Female', 'Other')
        gender_combo.grid(row=1, column=3, padx=5, pady=5)

        # Contact Information
        contact_frame = ttk.LabelFrame(scrollable_frame, text="Contact Information", padding="20")
        contact_frame.pack(fill='x', pady=10)

        # Phone
        ttk.Label(contact_frame, text="Phone:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.phone_entry = ttk.Entry(contact_frame, width=30)
        self.phone_entry.grid(row=0, column=1, padx=5, pady=5)

        # Email
        ttk.Label(contact_frame, text="Email:").grid(row=0, column=2, sticky='e', padx=5, pady=5)
        self.email_entry = ttk.Entry(contact_frame, width=30)
        self.email_entry.grid(row=0, column=3, padx=5, pady=5)

        # Address
        ttk.Label(contact_frame, text="Address:").grid(row=1, column=0, sticky='ne', padx=5, pady=5)
        self.address_text = tk.Text(contact_frame, width=30, height=3)
        self.address_text.grid(row=1, column=1, padx=5, pady=5)

        # Emergency Contact
        ttk.Label(contact_frame, text="Emergency Contact:").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        self.emergency_entry = ttk.Entry(contact_frame, width=30)
        self.emergency_entry.grid(row=1, column=3, padx=5, pady=5)

        # Buttons
        button_frame = ttk.Frame(scrollable_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Save Patient", command=self.save_patient).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.go_back).pack(side='left', padx=5)

        form_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def save_patient(self):
        # Validate required fields
        if not self.first_name_entry.get() or not self.last_name_entry.get():
            messagebox.showerror("Error", "First name and last name are required")
            return

        if not self.dob_entry.get():
            messagebox.showerror("Error", "Date of birth is required")
            return

        if not self.gender_var.get():
            messagebox.showerror("Error", "Gender is required")
            return

        try:
            # Validate date format
            datetime.strptime(self.dob_entry.get(), '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
            return

        # Generate patient number
        patient_number = f"PT-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"

        # Save to database
        self.db.cursor.execute('''
                               INSERT INTO patients (patient_number, first_name, last_name, date_of_birth, gender,
                                                     phone, email, address, emergency_contact)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                               ''', (
            patient_number,
            self.first_name_entry.get(),
            self.last_name_entry.get(),
            self.dob_entry.get(),
            self.gender_var.get(),
            self.phone_entry.get(),
            self.email_entry.get(),
            self.address_text.get('1.0', 'end').strip(),
            self.emergency_entry.get()
        ))

        self.db.conn.commit()

        messagebox.showinfo("Success", "Patient saved successfully!")
        self.go_back()

    def show_patient_detail(self, patient_id):
        # Get patient details
        self.db.cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
        patient = self.db.cursor.fetchone()

        if not patient:
            messagebox.showerror("Error", "Patient not found")
            return

        self.current_patient = {
            'id': patient[0],
            'patient_number': patient[1],
            'first_name': patient[2],
            'last_name': patient[3],
            'date_of_birth': patient[4],
            'gender': patient[5],
            'phone': patient[6],
            'email': patient[7],
            'address': patient[8],
            'emergency_contact': patient[9]
        }

        self.clear_window()

        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))

        title_label = ttk.Label(header_frame, text="Patient Details", font=('Arial', 20, 'bold'))
        title_label.pack(side='left')

        button_frame = ttk.Frame(header_frame)
        button_frame.pack(side='right')

        ttk.Button(button_frame, text="New Visit", command=self.new_visit).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Add Vitals", command=self.add_vitals).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Back", command=self.go_back).pack(side='left', padx=5)

        # Create notebook for tabs
        notebook = ttk.Notebook(main_container)
        notebook.pack(fill='both', expand=True, pady=10)

        # Patient Information Tab
        info_tab = ttk.Frame(notebook)
        notebook.add(info_tab, text="Patient Information")

        info_frame = ttk.LabelFrame(info_tab, text="Patient Information", padding="20")
        info_frame.pack(fill='x', pady=10)

        info_text = f"""
        Patient Number: {self.current_patient['patient_number']}
        Name: {self.current_patient['first_name']} {self.current_patient['last_name']}
        Date of Birth: {self.current_patient['date_of_birth']}
        Gender: {self.current_patient['gender']}
        Phone: {self.current_patient['phone'] or 'N/A'}
        Email: {self.current_patient['email'] or 'N/A'}
        Address: {self.current_patient['address'] or 'N/A'}
        Emergency Contact: {self.current_patient['emergency_contact'] or 'N/A'}
        """

        info_label = ttk.Label(info_frame, text=info_text, font=('Arial', 11))
        info_label.pack()

        # Vitals Tab
        vitals_tab = ttk.Frame(notebook)
        notebook.add(vitals_tab, text="Patient Vitals")

        # Vitals list with scrollbar
        vitals_frame = ttk.LabelFrame(vitals_tab, text="Vitals History", padding="20")
        vitals_frame.pack(fill='both', expand=True)

        # Create treeview for vitals with scrollbar
        vitals_tree_frame = ttk.Frame(vitals_frame)
        vitals_tree_frame.pack(fill='both', expand=True)

        columns = ('Date', 'Height', 'Weight', 'BMI', 'BP', 'HR', 'RR', 'Temp', 'SpO2', 'Glucose', 'Notes')
        self.vitals_tree = ttk.Treeview(vitals_tree_frame, columns=columns, show='headings', height=10)

        # Set column headings and widths
        self.vitals_tree.heading('Date', text='Date')
        self.vitals_tree.heading('Height', text='Height (cm)')
        self.vitals_tree.heading('Weight', text='Weight (kg)')
        self.vitals_tree.heading('BMI', text='BMI')
        self.vitals_tree.heading('BP', text='BP (mmHg)')
        self.vitals_tree.heading('HR', text='HR (bpm)')
        self.vitals_tree.heading('RR', text='RR (bpm)')
        self.vitals_tree.heading('Temp', text='Temp (°C)')
        self.vitals_tree.heading('SpO2', text='SpO2 (%)')
        self.vitals_tree.heading('Glucose', text='Glucose (mg/dL)')
        self.vitals_tree.heading('Notes', text='Notes')

        self.vitals_tree.column('Date', width=120)
        self.vitals_tree.column('Height', width=80)
        self.vitals_tree.column('Weight', width=80)
        self.vitals_tree.column('BMI', width=60)
        self.vitals_tree.column('BP', width=80)
        self.vitals_tree.column('HR', width=60)
        self.vitals_tree.column('RR', width=60)
        self.vitals_tree.column('Temp', width=70)
        self.vitals_tree.column('SpO2', width=70)
        self.vitals_tree.column('Glucose', width=90)
        self.vitals_tree.column('Notes', width=150)

        # Scrollbar for vitals
        vitals_scrollbar = ttk.Scrollbar(vitals_tree_frame, orient='vertical', command=self.vitals_tree.yview)
        self.vitals_tree.configure(yscrollcommand=vitals_scrollbar.set)

        self.vitals_tree.pack(side='left', fill='both', expand=True)
        vitals_scrollbar.pack(side='right', fill='y')

        # Load existing vitals
        self.load_patient_vitals()

        # Add vitals button
        add_vitals_button = ttk.Button(vitals_tab, text="Record New Vitals", command=self.add_vitals)
        add_vitals_button.pack(pady=10)

        # Visits History Tab
        visits_tab = ttk.Frame(notebook)
        notebook.add(visits_tab, text="Visit History")

        # Get visits
        self.db.cursor.execute('''
                               SELECT id, visit_date, chief_complaint, notes
                               FROM visits
                               WHERE patient_id = ?
                               ORDER BY visit_date DESC
                               ''', (patient_id,))

        visits = self.db.cursor.fetchall()

        if visits:
            # Create treeview with scrollbar
            visits_tree_frame = ttk.Frame(visits_tab)
            visits_tree_frame.pack(fill='both', expand=True)

            columns = ('Visit ID', 'Date', 'Chief Complaint', 'Notes')
            visits_tree = ttk.Treeview(visits_tree_frame, columns=columns, show='headings', height=8)

            for col in columns:
                visits_tree.heading(col, text=col)
                visits_tree.column(col, width=150)

            for visit in visits:
                visits_tree.insert('', 'end', values=(
                    visit[0],
                    visit[1],
                    visit[2][:30] + "..." if visit[2] and len(visit[2]) > 30 else visit[2],
                    visit[3][:30] + "..." if visit[3] and len(visit[3]) > 30 else visit[3]
                ))

            # Scrollbar for visits
            visits_scrollbar = ttk.Scrollbar(visits_tree_frame, orient='vertical', command=visits_tree.yview)
            visits_tree.configure(yscrollcommand=visits_scrollbar.set)

            visits_tree.pack(side='left', fill='both', expand=True)
            visits_scrollbar.pack(side='right', fill='y')

            # Double click to view visit
            def on_double_click(event):
                selection = visits_tree.selection()
                if selection:
                    item = visits_tree.item(selection[0])
                    visit_id = item['values'][0]
                    self.navigate_to(self.show_visit_detail, visit_id)

            visits_tree.bind('<Double-1>', on_double_click)
        else:
            ttk.Label(visits_tab, text="No visits recorded").pack(pady=20)

    def load_patient_vitals(self):
        # Clear existing items
        for item in self.vitals_tree.get_children():
            self.vitals_tree.delete(item)

        # Get vitals for this patient
        self.db.cursor.execute('''
                               SELECT recorded_date,
                                      height,
                                      weight,
                                      bmi,
                                      blood_pressure_systolic,
                                      blood_pressure_diastolic,
                                      heart_rate,
                                      respiratory_rate,
                                      temperature,
                                      oxygen_saturation,
                                      blood_glucose,
                                      notes
                               FROM patient_vitals
                               WHERE patient_id = ?
                               ORDER BY recorded_date DESC
                               ''', (self.current_patient['id'],))

        vitals = self.db.cursor.fetchall()

        for vital in vitals:
            bp = f"{vital[4]}/{vital[5]}" if vital[4] and vital[5] else ""
            self.vitals_tree.insert('', 'end', values=(
                vital[0][:10],  # Date
                f"{vital[1]:.1f}" if vital[1] else "",  # Height
                f"{vital[2]:.1f}" if vital[2] else "",  # Weight
                f"{vital[3]:.1f}" if vital[3] else "",  # BMI
                bp,  # Blood Pressure
                f"{vital[6]}" if vital[6] else "",  # Heart Rate
                f"{vital[7]}" if vital[7] else "",  # Respiratory Rate
                f"{vital[8]:.1f}" if vital[8] else "",  # Temperature
                f"{vital[9]:.1f}" if vital[9] else "",  # Oxygen Saturation
                f"{vital[10]:.1f}" if vital[10] else "",  # Blood Glucose
                vital[11][:50] if vital[11] else ""  # Notes
            ))

    def add_vitals(self):
        # Create vitals entry window
        vitals_window = tk.Toplevel(self.root)
        vitals_window.title("Record Patient Vitals")
        vitals_window.geometry("500x600")

        # Main frame with scrollbar
        main_canvas = tk.Canvas(vitals_window)
        main_scrollbar = ttk.Scrollbar(vitals_window, orient="vertical", command=main_canvas.yview)
        main_frame = ttk.Frame(main_canvas)

        main_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=main_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=main_scrollbar.set)

        # Title
        title_label = ttk.Label(main_frame, text="Record Patient Vitals", font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)

        # Vitals inputs
        ttk.Label(main_frame, text="Height (cm):").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        height_entry = ttk.Entry(main_frame, width=15)
        height_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(main_frame, text="Weight (kg):").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        weight_entry = ttk.Entry(main_frame, width=15)
        weight_entry.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(main_frame, text="Blood Pressure (mmHg):").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        bp_frame = ttk.Frame(main_frame)
        bp_frame.grid(row=2, column=1, padx=5, pady=5)

        systolic_entry = ttk.Entry(bp_frame, width=8)
        systolic_entry.pack(side='left', padx=2)
        ttk.Label(bp_frame, text="/").pack(side='left')
        diastolic_entry = ttk.Entry(bp_frame, width=8)
        diastolic_entry.pack(side='left', padx=2)

        ttk.Label(main_frame, text="Heart Rate (bpm):").grid(row=2, column=2, sticky='e', padx=5, pady=5)
        hr_entry = ttk.Entry(main_frame, width=15)
        hr_entry.grid(row=2, column=3, padx=5, pady=5)

        ttk.Label(main_frame, text="Respiratory Rate (bpm):").grid(row=3, column=0, sticky='e', padx=5, pady=5)
        rr_entry = ttk.Entry(main_frame, width=15)
        rr_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(main_frame, text="Temperature (°C):").grid(row=3, column=2, sticky='e', padx=5, pady=5)
        temp_entry = ttk.Entry(main_frame, width=15)
        temp_entry.grid(row=3, column=3, padx=5, pady=5)

        ttk.Label(main_frame, text="Oxygen Saturation (%):").grid(row=4, column=0, sticky='e', padx=5, pady=5)
        o2_entry = ttk.Entry(main_frame, width=15)
        o2_entry.grid(row=4, column=1, padx=5, pady=5)

        ttk.Label(main_frame, text="Blood Glucose (mg/dL):").grid(row=4, column=2, sticky='e', padx=5, pady=5)
        glucose_entry = ttk.Entry(main_frame, width=15)
        glucose_entry.grid(row=4, column=3, padx=5, pady=5)

        ttk.Label(main_frame, text="Notes:").grid(row=5, column=0, sticky='ne', padx=5, pady=5)
        notes_text = tk.Text(main_frame, width=50, height=4)
        notes_text.grid(row=5, column=1, columnspan=3, padx=5, pady=5)

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=4, pady=20)

        def save_vitals():
            try:
                # Get values
                height = float(height_entry.get()) if height_entry.get() else None
                weight = float(weight_entry.get()) if weight_entry.get() else None
                systolic = int(systolic_entry.get()) if systolic_entry.get() else None
                diastolic = int(diastolic_entry.get()) if diastolic_entry.get() else None
                heart_rate = int(hr_entry.get()) if hr_entry.get() else None
                resp_rate = int(rr_entry.get()) if rr_entry.get() else None
                temperature = float(temp_entry.get()) if temp_entry.get() else None
                oxygen_sat = float(o2_entry.get()) if o2_entry.get() else None
                blood_glucose = float(glucose_entry.get()) if glucose_entry.get() else None
                notes = notes_text.get('1.0', 'end').strip()

                # Calculate BMI if height and weight available
                bmi = None
                if height and weight:
                    height_m = height / 100
                    bmi = weight / (height_m ** 2)

                # Save to database
                self.db.cursor.execute('''
                                       INSERT INTO patient_vitals
                                       (patient_id, height, weight, bmi, blood_pressure_systolic,
                                        blood_pressure_diastolic,
                                        heart_rate, respiratory_rate, temperature, oxygen_saturation, blood_glucose,
                                        notes, recorded_by)
                                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                       ''', (
                    self.current_patient['id'], height, weight, bmi, systolic, diastolic,
                    heart_rate, resp_rate, temperature, oxygen_sat, blood_glucose, notes,
                    self.current_user['id']
                ))

                self.db.conn.commit()
                messagebox.showinfo("Success", "Vitals recorded successfully!")
                vitals_window.destroy()

                # Reload vitals list
                self.load_patient_vitals()

            except ValueError as e:
                messagebox.showerror("Error", f"Invalid input: {str(e)}")

        def cancel_vitals():
            vitals_window.destroy()

        ttk.Button(button_frame, text="Save", command=save_vitals).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Cancel", command=cancel_vitals).pack(side='left', padx=10)

        main_canvas.pack(side="left", fill="both", expand=True)
        main_scrollbar.pack(side="right", fill="y")

    def new_visit(self):
        if not self.current_patient:
            messagebox.showerror("Error", "No patient selected")
            return

        # Create new visit
        self.db.cursor.execute('''
                               INSERT INTO visits (patient_id, user_id, chief_complaint, notes)
                               VALUES (?, ?, ?, ?)
                               ''', (
            self.current_patient['id'],
            self.current_user['id'],
            "New visit",
            ""
        ))

        self.db.conn.commit()

        # Get visit ID
        visit_id = self.db.cursor.lastrowid
        self.navigate_to(self.show_visit_detail, visit_id)

    def show_visit_detail(self, visit_id):
        # Get visit details
        self.db.cursor.execute('''
                               SELECT v.id,
                                      v.patient_id,
                                      v.user_id,
                                      v.visit_date,
                                      v.chief_complaint,
                                      v.notes,
                                      p.first_name,
                                      p.last_name,
                                      p.date_of_birth,
                                      p.gender
                               FROM visits v
                                        JOIN patients p ON v.patient_id = p.id
                               WHERE v.id = ?
                               ''', (visit_id,))

        visit_data = self.db.cursor.fetchone()

        if not visit_data:
            messagebox.showerror("Error", "Visit not found")
            return

        self.current_visit = {
            'id': visit_data[0],
            'patient_id': visit_data[1],
            'user_id': visit_data[2],
            'visit_date': visit_data[3],
            'chief_complaint': visit_data[4],
            'notes': visit_data[5],
            'patient_name': f"{visit_data[6]} {visit_data[7]}",
            'date_of_birth': visit_data[8],
            'gender': visit_data[9]
        }

        self.clear_window()

        # Main container with scrollbar
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))

        title_label = ttk.Label(header_frame, text="Visit Details", font=('Arial', 20, 'bold'))
        title_label.pack(side='left')

        button_frame = ttk.Frame(header_frame)
        button_frame.pack(side='right')

        ttk.Button(button_frame, text="Analyze Symptoms", command=self.analyze_symptoms).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Back", command=self.go_back).pack(side='left', padx=5)

        # Visit Information
        info_frame = ttk.LabelFrame(main_container, text="Visit Information", padding="20")
        info_frame.pack(fill='x', pady=10)

        ttk.Label(info_frame, text=f"Patient: {self.current_visit['patient_name']}").pack(anchor='w')
        ttk.Label(info_frame, text=f"Visit Date: {self.current_visit['visit_date']}").pack(anchor='w')

        # Chief Complaint
        ttk.Label(info_frame, text="Chief Complaint:").pack(anchor='w', pady=(10, 0))
        self.chief_complaint_entry = ttk.Entry(info_frame, width=80)
        self.chief_complaint_entry.pack(fill='x', pady=5)
        self.chief_complaint_entry.insert(0, self.current_visit['chief_complaint'] or "")

        # Notes
        ttk.Label(info_frame, text="Notes:").pack(anchor='w', pady=(10, 0))
        self.notes_text = tk.Text(info_frame, width=80, height=5)
        self.notes_text.pack(fill='x', pady=5)
        self.notes_text.insert('1.0', self.current_visit['notes'] or "")

        # Create notebook for tabs
        notebook = ttk.Notebook(main_container)
        notebook.pack(fill='both', expand=True, pady=10)

        # Symptoms Tab
        symptoms_tab = ttk.Frame(notebook)
        notebook.add(symptoms_tab, text="Symptoms")

        # Add symptom controls
        add_frame = ttk.Frame(symptoms_tab)
        add_frame.pack(fill='x', pady=10)

        ttk.Label(add_frame, text="Symptom:").pack(side='left', padx=5)
        self.symptom_var = tk.StringVar()
        self.symptom_entry = ttk.Entry(add_frame, textvariable=self.symptom_var, width=40)
        self.symptom_entry.pack(side='left', padx=5)

        # Create listbox with scrollbar for symptom suggestions
        symptom_list_frame = ttk.Frame(add_frame)
        symptom_list_frame.pack(side='left', padx=5)

        self.symptom_listbox = tk.Listbox(symptom_list_frame, height=6, width=40)
        symptom_scrollbar = ttk.Scrollbar(symptom_list_frame, orient='vertical', command=self.symptom_listbox.yview)
        self.symptom_listbox.configure(yscrollcommand=symptom_scrollbar.set)

        self.symptom_listbox.insert(0, *self.available_symptoms)
        self.symptom_listbox.pack(side='left', fill='both', expand=True)
        symptom_scrollbar.pack(side='right', fill='y')

        # Bind listbox selection to entry
        def on_symptom_select(event):
            selection = self.symptom_listbox.curselection()
            if selection:
                self.symptom_var.set(self.symptom_listbox.get(selection[0]))

        self.symptom_listbox.bind('<<ListboxSelect>>', on_symptom_select)

        # Filter listbox as user types
        def filter_symptoms(event=None):
            search_term = self.symptom_var.get().lower()
            self.symptom_listbox.delete(0, tk.END)

            if search_term:
                filtered_symptoms = [s for s in self.available_symptoms if search_term in s.lower()]
                for symptom in filtered_symptoms:
                    self.symptom_listbox.insert(tk.END, symptom)
            else:
                self.symptom_listbox.insert(0, *self.available_symptoms)

        self.symptom_entry.bind('<KeyRelease>', filter_symptoms)

        ttk.Label(add_frame, text="Severity (1-10):").pack(side='left', padx=5)
        self.severity_var = tk.StringVar()
        severity_spinbox = ttk.Spinbox(add_frame, from_=1, to=10, textvariable=self.severity_var, width=5)
        severity_spinbox.pack(side='left', padx=5)

        ttk.Label(add_frame, text="Duration:").pack(side='left', padx=5)
        self.duration_value_var = tk.StringVar()
        duration_spinbox = ttk.Spinbox(add_frame, from_=1, to=999, textvariable=self.duration_value_var, width=5)
        duration_spinbox.pack(side='left', padx=2)

        self.duration_unit_var = tk.StringVar()
        unit_combo = ttk.Combobox(add_frame, textvariable=self.duration_unit_var, width=10)
        unit_combo['values'] = ('Days', 'Weeks', 'Months', 'Years')
        unit_combo.pack(side='left', padx=2)
        unit_combo.set('Days')

        ttk.Button(add_frame, text="Add Symptom", command=self.add_symptom).pack(side='left', padx=10)

        # Symptoms list with scrollbar
        symptoms_tree_frame = ttk.Frame(symptoms_tab)
        symptoms_tree_frame.pack(fill='both', expand=True, pady=10)

        self.symptoms_tree = ttk.Treeview(symptoms_tree_frame, columns=('ID', 'Symptom', 'Severity', 'Duration'),
                                          show='headings',
                                          height=8)
        self.symptoms_tree.heading('ID', text='ID')
        self.symptoms_tree.heading('Symptom', text='Symptom')
        self.symptoms_tree.heading('Severity', text='Severity')
        self.symptoms_tree.heading('Duration', text='Duration')
        self.symptoms_tree.column('ID', width=50)
        self.symptoms_tree.column('Symptom', width=250)
        self.symptoms_tree.column('Severity', width=80)
        self.symptoms_tree.column('Duration', width=100)

        # Scrollbar for symptoms tree
        symptoms_scrollbar = ttk.Scrollbar(symptoms_tree_frame, orient='vertical', command=self.symptoms_tree.yview)
        self.symptoms_tree.configure(yscrollcommand=symptoms_scrollbar.set)

        self.symptoms_tree.pack(side='left', fill='both', expand=True)
        symptoms_scrollbar.pack(side='right', fill='y')

        # Delete symptom button
        delete_symptom_button = ttk.Button(symptoms_tab, text="Delete Selected Symptom", command=self.delete_symptom)
        delete_symptom_button.pack(pady=5)

        # Load existing symptoms
        self.load_visit_symptoms()

        # Lab Results Tab
        lab_tab = ttk.Frame(notebook)
        notebook.add(lab_tab, text="Lab Results")

        # Lab test selection
        lab_select_frame = ttk.Frame(lab_tab)
        lab_select_frame.pack(fill='x', pady=10)

        # First row
        ttk.Label(lab_select_frame, text="Test Category:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.lab_category_var = tk.StringVar()
        self.lab_category_combo = ttk.Combobox(lab_select_frame, textvariable=self.lab_category_var, width=25)
        self.lab_category_combo['values'] = list(self.lab_tests.keys())
        self.lab_category_combo.grid(row=0, column=1, padx=5, pady=5)
        self.lab_category_combo.bind('<<ComboboxSelected>>', self.on_lab_category_selected)

        ttk.Label(lab_select_frame, text="Test Name:").grid(row=0, column=2, sticky='e', padx=5, pady=5)
        self.test_name_var = tk.StringVar()
        self.test_name_combo = ttk.Combobox(lab_select_frame, textvariable=self.test_name_var, width=25)
        self.test_name_combo.grid(row=0, column=3, padx=5, pady=5)

        # Second row
        ttk.Label(lab_select_frame, text="Result:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.result_var = tk.StringVar()
        self.result_combo = ttk.Combobox(lab_select_frame, textvariable=self.result_var, width=25)
        self.result_combo['values'] = self.result_options
        self.result_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(lab_select_frame, text="Unit:").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        self.unit_var = tk.StringVar()
        self.unit_combo = ttk.Combobox(lab_select_frame, textvariable=self.unit_var, width=25)
        self.unit_combo.grid(row=1, column=3, padx=5, pady=5)

        # Third row
        ttk.Label(lab_select_frame, text="Normal Range:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.normal_range_var = tk.StringVar()
        self.normal_range_entry = ttk.Entry(lab_select_frame, textvariable=self.normal_range_var, width=25)
        self.normal_range_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(lab_select_frame, text="Add Result", command=self.add_lab_result).grid(row=2, column=2, columnspan=2,
                                                                                          padx=5, pady=5)

        # Lab results list with scrollbar
        lab_tree_frame = ttk.Frame(lab_tab)
        lab_tree_frame.pack(fill='both', expand=True, pady=10)

        self.lab_tree = ttk.Treeview(lab_tree_frame,
                                     columns=('ID', 'Category', 'Test', 'Result', 'Unit', 'Normal Range', 'Date'),
                                     show='headings', height=8)
        self.lab_tree.heading('ID', text='ID')
        self.lab_tree.heading('Category', text='Category')
        self.lab_tree.heading('Test', text='Test Name')
        self.lab_tree.heading('Result', text='Result')
        self.lab_tree.heading('Unit', text='Unit')
        self.lab_tree.heading('Normal Range', text='Normal Range')
        self.lab_tree.heading('Date', text='Test Date')
        self.lab_tree.column('ID', width=50)
        self.lab_tree.column('Category', width=120)
        self.lab_tree.column('Test', width=150)
        self.lab_tree.column('Result', width=100)
        self.lab_tree.column('Unit', width=80)
        self.lab_tree.column('Normal Range', width=120)
        self.lab_tree.column('Date', width=120)

        # Scrollbar for lab results
        lab_scrollbar = ttk.Scrollbar(lab_tree_frame, orient='vertical', command=self.lab_tree.yview)
        self.lab_tree.configure(yscrollcommand=lab_scrollbar.set)

        self.lab_tree.pack(side='left', fill='both', expand=True)
        lab_scrollbar.pack(side='right', fill='y')

        # Delete lab result button
        delete_lab_button = ttk.Button(lab_tab, text="Delete Selected Result", command=self.delete_lab_result)
        delete_lab_button.pack(pady=5)

        # Load existing lab results
        self.load_lab_results()

        # Diagnoses Tab
        diagnoses_tab = ttk.Frame(notebook)
        notebook.add(diagnoses_tab, text="AI Diagnosis Results")

        # Diagnoses tree with scrollbar
        diagnoses_tree_frame = ttk.Frame(diagnoses_tab)
        diagnoses_tree_frame.pack(fill='both', expand=True, pady=10)

        self.diagnoses_tree = ttk.Treeview(diagnoses_tree_frame, columns=('ID', 'Condition', 'Confidence', 'Status'),
                                           show='headings', height=8)
        self.diagnoses_tree.heading('ID', text='ID')
        self.diagnoses_tree.heading('Condition', text='Condition')
        self.diagnoses_tree.heading('Confidence', text='Confidence')
        self.diagnoses_tree.heading('Status', text='Status')
        self.diagnoses_tree.column('ID', width=50)
        self.diagnoses_tree.column('Condition', width=200)
        self.diagnoses_tree.column('Confidence', width=100)
        self.diagnoses_tree.column('Status', width=100)

        # Scrollbar for diagnoses
        diagnoses_scrollbar = ttk.Scrollbar(diagnoses_tree_frame, orient='vertical', command=self.diagnoses_tree.yview)
        self.diagnoses_tree.configure(yscrollcommand=diagnoses_scrollbar.set)

        self.diagnoses_tree.pack(side='left', fill='both', expand=True)
        diagnoses_scrollbar.pack(side='right', fill='y')

        # Delete diagnosis button
        delete_diagnosis_button = ttk.Button(diagnoses_tab, text="Delete Selected Diagnosis",
                                             command=self.delete_diagnosis)
        delete_diagnosis_button.pack(pady=5)

        # Load existing diagnoses
        self.load_visit_diagnoses()

        # Buttons
        button_frame = ttk.Frame(main_container)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Save Visit", command=self.save_visit).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Back", command=self.go_back).pack(side='left', padx=5)

    def on_lab_category_selected(self, event):
        """Update test list and units based on selected category"""
        category = self.lab_category_var.get()
        if category in self.lab_tests:
            test_info = self.lab_tests[category]

            # Update test names
            self.test_name_combo['values'] = test_info['components']
            self.test_name_var.set('')

            # Update units
            self.unit_combo['values'] = test_info['units']
            self.unit_var.set('')

    def load_visit_symptoms(self):
        # Clear existing items
        for item in self.symptoms_tree.get_children():
            self.symptoms_tree.delete(item)

        # Get symptoms for this visit
        self.db.cursor.execute('''
                               SELECT id, name, severity, duration_value, duration_unit
                               FROM symptoms
                               WHERE visit_id = ?
                               ''', (self.current_visit['id'],))

        symptoms = self.db.cursor.fetchall()

        for symptom in symptoms:
            duration = f"{symptom[3]} {symptom[4]}" if symptom[3] and symptom[4] else ""
            self.symptoms_tree.insert('', 'end', values=(symptom[0], symptom[1], symptom[2], duration))

    def load_lab_results(self):
        # Clear existing items
        for item in self.lab_tree.get_children():
            self.lab_tree.delete(item)

        # Get lab results for this visit
        self.db.cursor.execute('''
                               SELECT id, test_category, test_name, result_value, unit, normal_range, test_date
                               FROM lab_results
                               WHERE visit_id = ?
                               ORDER BY test_date DESC
                               ''', (self.current_visit['id'],))

        results = self.db.cursor.fetchall()

        for result in results:
            self.lab_tree.insert('', 'end', values=result)

    def load_visit_diagnoses(self):
        # Clear existing items
        for item in self.diagnoses_tree.get_children():
            self.diagnoses_tree.delete(item)

        # Get diagnoses for this visit
        self.db.cursor.execute('''
                               SELECT id, condition, confidence, confirmed
                               FROM diagnoses
                               WHERE visit_id = ?
                               ORDER BY confidence DESC
                               ''', (self.current_visit['id'],))

        diagnoses = self.db.cursor.fetchall()

        for diagnosis in diagnoses:
            status = "Confirmed" if diagnosis[3] else "Pending"
            self.diagnoses_tree.insert('', 'end', values=(
                diagnosis[0],
                diagnosis[1],
                f"{diagnosis[2]:.1f}%",
                status
            ))

    def add_symptom(self):
        symptom = self.symptom_var.get()
        severity = self.severity_var.get()
        duration_value = self.duration_value_var.get()
        duration_unit = self.duration_unit_var.get()

        if not symptom:
            messagebox.showerror("Error", "Please select a symptom")
            return

        if not severity:
            messagebox.showerror("Error", "Please enter severity (1-10)")
            return

        if not duration_value:
            messagebox.showerror("Error", "Please enter duration value")
            return

        # Save to database
        self.db.cursor.execute('''
                               INSERT INTO symptoms (visit_id, name, severity, duration_value, duration_unit)
                               VALUES (?, ?, ?, ?, ?)
                               ''', (
            self.current_visit['id'],
            symptom,
            int(severity),
            int(duration_value),
            duration_unit
        ))

        self.db.conn.commit()

        # Clear form
        self.symptom_var.set("")
        self.severity_var.set("")
        self.duration_value_var.set("")
        self.duration_unit_var.set("Days")

        # Reload symptoms
        self.load_visit_symptoms()

    def delete_symptom(self):
        selection = self.symptoms_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a symptom to delete")
            return

        item = self.symptoms_tree.item(selection[0])
        symptom_id = item['values'][0]
        symptom_name = item['values'][1]

        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the symptom '{symptom_name}'?"):
            # Delete from database
            self.db.cursor.execute("DELETE FROM symptoms WHERE id = ?", (symptom_id,))
            self.db.conn.commit()

            # Reload symptoms
            self.load_visit_symptoms()
            messagebox.showinfo("Success", "Symptom deleted successfully")

    def add_lab_result(self):
        test_category = self.lab_category_var.get()
        test_name = self.test_name_var.get()
        result_value = self.result_var.get()
        unit = self.unit_var.get()
        normal_range = self.normal_range_var.get()

        if not test_name:
            messagebox.showerror("Error", "Please enter test name")
            return

        if not result_value:
            messagebox.showerror("Error", "Please enter result value")
            return

        # Save to database
        self.db.cursor.execute('''
                               INSERT INTO lab_results (visit_id, test_category, test_name, result_value, unit, normal_range)
                               VALUES (?, ?, ?, ?, ?, ?)
                               ''', (
            self.current_visit['id'],
            test_category,
            test_name,
            result_value,
            unit,
            normal_range
        ))

        self.db.conn.commit()

        # Clear form
        self.lab_category_var.set("")
        self.test_name_var.set("")
        self.result_var.set("")
        self.unit_var.set("")
        self.normal_range_var.set("")

        # Reload lab results
        self.load_lab_results()

    def delete_lab_result(self):
        selection = self.lab_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a lab result to delete")
            return

        item = self.lab_tree.item(selection[0])
        lab_id = item['values'][0]
        test_name = item['values'][2]

        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the lab result '{test_name}'?"):
            # Delete from database
            self.db.cursor.execute("DELETE FROM lab_results WHERE id = ?", (lab_id,))
            self.db.conn.commit()

            # Reload lab results
            self.load_lab_results()
            messagebox.showinfo("Success", "Lab result deleted successfully")

    def delete_diagnosis(self):
        selection = self.diagnoses_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a diagnosis to delete")
            return

        item = self.diagnoses_tree.item(selection[0])
        diagnosis_id = item['values'][0]
        condition = item['values'][1]

        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the diagnosis '{condition}'?"):
            # Delete from database
            self.db.cursor.execute("DELETE FROM diagnoses WHERE id = ?", (diagnosis_id,))
            self.db.conn.commit()

            # Reload diagnoses
            self.load_visit_diagnoses()
            messagebox.showinfo("Success", "Diagnosis deleted successfully")

    def analyze_symptoms(self):
        # Get symptoms for this visit
        self.db.cursor.execute('''
                               SELECT name
                               FROM symptoms
                               WHERE visit_id = ?
                               ''', (self.current_visit['id'],))

        symptoms_data = self.db.cursor.fetchall()

        if not symptoms_data:
            messagebox.showerror("Error", "No symptoms recorded for this visit")
            return

        symptoms = [s[0] for s in symptoms_data]

        # Calculate age
        dob = datetime.strptime(self.current_visit['date_of_birth'], '%Y-%m-%d')
        age = datetime.now().year - dob.year

        # Get AI diagnosis
        results = self.diagnosis_engine.analyze_symptoms(symptoms, age, self.current_visit['gender'])

        # Clear existing diagnoses
        self.db.cursor.execute("DELETE FROM diagnoses WHERE visit_id = ?", (self.current_visit['id'],))

        # Save new diagnoses
        for result in results:
            self.db.cursor.execute('''
                                   INSERT INTO diagnoses (visit_id, condition, confidence, evidence)
                                   VALUES (?, ?, ?, ?)
                                   ''', (
                self.current_visit['id'],
                result['condition'],
                result['confidence'],
                result['evidence']
            ))

        self.db.conn.commit()

        # Reload diagnoses
        self.load_visit_diagnoses()

        # Show detailed results
        self.show_diagnosis_results(results)

    def show_diagnosis_results(self, results):
        # Create new window for results with scrollbar
        results_window = tk.Toplevel(self.root)
        results_window.title("AI Diagnosis Results - Kenya/Nyanza Region")
        results_window.geometry("900x700")

        # Main canvas with scrollbar
        main_canvas = tk.Canvas(results_window)
        main_scrollbar = ttk.Scrollbar(results_window, orient="vertical", command=main_canvas.yview)
        main_frame = ttk.Frame(main_canvas)

        main_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=main_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=main_scrollbar.set)

        # Title
        title_label = ttk.Label(main_frame, text="AI Diagnosis Analysis", font=('Arial', 16, 'bold'))
        title_label.pack(pady=20)

        # Regional information
        info_label = ttk.Label(main_frame,
                               text="Analysis optimized for Kenya/Nyanza region with enhanced accuracy (85-95%)",
                               font=('Arial', 11, 'italic'))
        info_label.pack(pady=5)

        # Results
        for i, result in enumerate(results, 1):
            # Main condition frame
            condition_frame = ttk.LabelFrame(main_frame, text=f"{i}. {result['condition']}", padding="10")
            condition_frame.pack(fill='x', padx=20, pady=10)

            # Confidence with color coding
            confidence = result['confidence']
            if confidence >= 70:
                confidence_color = 'green'
                confidence_text = "High Probability"
            elif confidence >= 50:
                confidence_color = 'orange'
                confidence_text = "Moderate Probability"
            else:
                confidence_color = 'red'
                confidence_text = "Low Probability"

            confidence_label = ttk.Label(condition_frame,
                                         text=f"Confidence: {confidence:.1f}% ({confidence_text})",
                                         font=('Arial', 12, 'bold'))
            confidence_label.pack(anchor='w')

            # Evidence
            evidence_label = ttk.Label(condition_frame, text=f"Evidence: {result['evidence']}", wraplength=800)
            evidence_label.pack(anchor='w', pady=5)

            # Add prescription and advice if confidence > 50%
            if confidence > 40:
                # Get prescription and advice
                prescription_info = self.diagnosis_engine.get_prescription_advice(result['condition'])

                # Create notebook for prescription details
                prescription_notebook = ttk.Notebook(condition_frame)
                prescription_notebook.pack(fill='x', pady=10)

                # Prescription tab
                prescription_tab = ttk.Frame(prescription_notebook)
                prescription_notebook.add(prescription_tab, text="Prescription")

                prescription_text = tk.Text(prescription_tab, height=8, width=80, wrap='word')
                prescription_text.pack(fill='both', expand=True, padx=5, pady=5)
                prescription_text.insert('1.0', prescription_info['prescription'])
                prescription_text.config(state='disabled')

                # Advice tab
                advice_tab = ttk.Frame(prescription_notebook)
                prescription_notebook.add(advice_tab, text="Patient Advice")

                advice_text = tk.Text(advice_tab, height=8, width=80, wrap='word')
                advice_text.pack(fill='both', expand=True, padx=5, pady=5)
                advice_text.insert('1.0', prescription_info['advice'])
                advice_text.config(state='disabled')

                # Prevention tab
                prevention_tab = ttk.Frame(prescription_notebook)
                prescription_notebook.add(prevention_tab, text="Prevention")

                prevention_text = tk.Text(prevention_tab, height=8, width=80, wrap='word')
                prevention_text.pack(fill='both', expand=True, padx=5, pady=5)
                prevention_text.insert('1.0', prescription_info['prevention'])
                prevention_text.config(state='disabled')

                # Save prescription button
                save_button = ttk.Button(condition_frame,
                                         text="Save Prescription to Visit Record",
                                         command=lambda r=result, p=prescription_info: self.save_prescription_to_visit(
                                             r, p))
                save_button.pack(pady=5)

        # Disclaimer
        disclaimer_frame = ttk.Frame(main_frame)
        disclaimer_frame.pack(pady=20)

        disclaimer_text = """Disclaimer: This AI-assisted diagnosis is for clinical decision support only.
    Always confirm with laboratory tests and clinical examination.
    The system is optimized for diseases common in Kenya/Nyanza region.
    Prescriptions should be reviewed by a qualified healthcare professional before dispensing."""

        disclaimer_label = ttk.Label(disclaimer_frame, text=disclaimer_text,
                                     font=('Arial', 9), foreground='gray', wraplength=800)
        disclaimer_label.pack()

        # Close button
        ttk.Button(main_frame, text="Close", command=results_window.destroy).pack(pady=10)

        main_canvas.pack(side="left", fill="both", expand=True)
        main_scrollbar.pack(side="right", fill="y")

    def save_prescription_to_visit(self, result, prescription_info):
        """Save prescription and advice to the visit record"""
        # Save to database
        self.db.cursor.execute('''
                               INSERT INTO visit_prescriptions (visit_id, condition, prescription, advice, prevention)
                               VALUES (?, ?, ?, ?, ?)
                               ''', (
            self.current_visit['id'],
            result['condition'],
            prescription_info['prescription'],
            prescription_info['advice'],
            prescription_info['prevention']
        ))

        self.db.conn.commit()
        messagebox.showinfo("Success", f"Prescription for {result['condition']} saved to visit record!")

    def save_visit(self):
        # Update visit
        self.db.cursor.execute('''
                               UPDATE visits
                               SET chief_complaint = ?,
                                   notes           = ?
                               WHERE id = ?
                               ''', (
            self.chief_complaint_entry.get(),
            self.notes_text.get('1.0', 'end').strip(),
            self.current_visit['id']
        ))

        self.db.conn.commit()

        messagebox.showinfo("Success", "Visit saved successfully!")

    def show_reports(self):
        self.clear_window()

        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 20))

        title_label = ttk.Label(header_frame, text="Reports ", font=('Arial', 20, 'bold'))
        title_label.pack(side='left')

        ttk.Button(header_frame, text="Back", command=self.go_back).pack(side='right')

        # Report options
        options_frame = ttk.LabelFrame(main_container, text="Report Options", padding="20")
        options_frame.pack(fill='x', pady=10)

        ttk.Button(options_frame, text="Patient Summary Report", command=self.patient_summary_report).pack(fill='x',
                                                                                                           pady=5)
        ttk.Button(options_frame, text="Disease Statistics ",
                   command=self.disease_statistics_report).pack(fill='x',
                                                                pady=5)
        ttk.Button(options_frame, text="Seasonal Disease Patterns", command=self.seasonal_report).pack(fill='x', pady=5)
        ttk.Button(options_frame, text="Visit History Report", command=self.visit_history_report).pack(fill='x', pady=5)

        # Report display with scrollbar
        report_frame = ttk.Frame(main_container)
        report_frame.pack(fill='both', expand=True, pady=10)

        self.report_text = tk.Text(report_frame, width=80, height=20)
        report_scrollbar = ttk.Scrollbar(report_frame, orient='vertical', command=self.report_text.yview)
        self.report_text.configure(yscrollcommand=report_scrollbar.set)

        self.report_text.pack(side='left', fill='both', expand=True)
        report_scrollbar.pack(side='right', fill='y')

    def patient_summary_report(self):
        self.db.cursor.execute('''
                               SELECT COUNT(*)                                           as total,
                                      SUM(CASE WHEN gender = 'Male' THEN 1 ELSE 0 END)   as male,
                                      SUM(CASE WHEN gender = 'Female' THEN 1 ELSE 0 END) as female
                               FROM patients
                               ''')

        stats = self.db.cursor.fetchone()

        report = f"""
PATIENT SUMMARY REPORT - KENYA/NYANZA REGION
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Total Patients: {stats[0]}
Male Patients: {stats[1]}
Female Patients: {stats[2]}

Recent Patients (Last 10):
"""

        self.db.cursor.execute('''
                               SELECT patient_number, first_name, last_name, created_at
                               FROM patients
                               ORDER BY created_at DESC LIMIT 10
                               ''')

        recent = self.db.cursor.fetchall()

        for patient in recent:
            report += f"\n{patient[0]} - {patient[1]} {patient[2]} - {patient[3]}"

        self.report_text.delete('1.0', 'end')
        self.report_text.insert('1.0', report)

    def disease_statistics_report(self):
        self.db.cursor.execute('''
                               SELECT condition, COUNT(*) as count, AVG(confidence) as avg_confidence
                               FROM diagnoses
                               GROUP BY condition
                               ORDER BY count DESC
                               ''')

        stats = self.db.cursor.fetchall()

        report = f"""
DISEASE STATISTICS REPORT - KENYA/NYANZA REGION
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Regional Disease Prevalence:
"""

        for stat in stats:
            report += f"\n{stat[0]}: {stat[1]} cases (Avg Confidence: {stat[2]:.1f}%)"

        report += f"""

Top Regional Diseases:
1. Malaria - Very high prevalence in Nyanza region
2. Typhoid Fever - High prevalence, waterborne
3. Schistosomiasis - High near Lake Victoria
4. Cholera - Outbreaks during rainy seasons
5. Dysentery - Common bacterial infection
6. HIV/AIDS - Moderate prevalence
7. Tuberculosis - Ongoing public health challenge
8. Pneumonia - Common respiratory infection
9. Urinary Tract Infections - Higher in females
10. Hepatitis A - Waterborne transmission
"""

        self.report_text.delete('1.0', 'end')
        self.report_text.insert('1.0', report)

    def seasonal_report(self):
        month = datetime.now().month
        season = self.get_season(month)

        report = f"""
SEASONAL DISEASE PATTERNS - KENYA/NYANZA REGION
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Current Season: {season}

Seasonal Disease Patterns:

Long Rains (March-May):
- Malaria: High transmission
- Cholera: Increased risk due to flooding
- Typhoid: Water contamination risk
- Dysentery: Peak season

Dry Season (June-October):
- Respiratory infections: Increased
- Malaria: Moderate transmission
- Diarrheal diseases: Lower but present

Short Rains (November-December):
- Malaria: Second peak
- Cholera: Risk increases
- Typhoid: Waterborne risk

Hot Dry Period (January-February):
- Meningitis: Increased risk
- Dehydration-related conditions
- Heat-related illnesses

Recommendations:
- Strengthen malaria prevention during rainy seasons
- Ensure water safety during flood periods
- Monitor for cholera outbreaks
- Maintain vaccination programs
"""

        self.report_text.delete('1.0', 'end')
        self.report_text.insert('1.0', report)

    def get_season(self, month):
        if month in [3, 4, 5]:
            return "Long Rains (High Malaria Season)"
        elif month in [6, 7, 8, 9, 10]:
            return "Dry Season"
        elif month in [11, 12]:
            return "Short Rains"
        else:
            return "Hot Dry Period"

    def visit_history_report(self):
        self.db.cursor.execute('''
                               SELECT v.visit_date, p.first_name, p.last_name, v.chief_complaint
                               FROM visits v
                                        JOIN patients p ON v.patient_id = p.id
                               ORDER BY v.visit_date DESC LIMIT 20
                               ''')

        visits = self.db.cursor.fetchall()

        report = f"""
VISIT HISTORY REPORT - KENYA/NYANZA REGION
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Recent Visits:
"""

        for visit in visits:
            report += f"\n{visit[0]} - {visit[1]} {visit[2]} - {visit[3][:50]}"

        self.report_text.delete('1.0', 'end')
        self.report_text.insert('1.0', report)

    def logout(self):
        self.current_user = None
        self.current_patient = None
        self.current_visit = None
        self.navigation_history = []
        self.show_login()


# Main execution
if __name__ == "__main__":
    root = tk.Tk()
    app = SmartDoctorApp(root)
    root.mainloop()