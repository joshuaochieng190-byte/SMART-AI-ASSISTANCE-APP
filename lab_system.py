# Laboratory System Module for SMART DOCTOR
# Handles lab test requests, results, and AI-powered analysis

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple

class LabSystem:
    """Laboratory management system with AI-powered test suggestions"""
    
    def __init__(self, db_connection):
        self.conn = db_connection
        self.cursor = self.conn.cursor()
        self.create_lab_tables()
        self.initialize_lab_tests()
    
    def create_lab_tables(self):
        """Create laboratory-related database tables"""
        
        # Lab Tests Master Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS lab_tests_master (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_code TEXT UNIQUE NOT NULL,
                test_name TEXT NOT NULL,
                test_category TEXT NOT NULL,
                description TEXT,
                normal_range TEXT,
                unit TEXT,
                sample_type TEXT,
                turnaround_time INTEGER,
                cost REAL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Lab Test Requests Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS lab_test_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                visit_id INTEGER NOT NULL,
                patient_id INTEGER NOT NULL,
                test_code TEXT NOT NULL,
                requested_by INTEGER NOT NULL,
                request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                priority TEXT DEFAULT 'routine',
                clinical_notes TEXT,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (visit_id) REFERENCES visits(id),
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (requested_by) REFERENCES users(id)
            )
        ''')
        
        # Lab Test Results Table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS lab_test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                test_code TEXT NOT NULL,
                result_value TEXT,
                result_status TEXT,
                interpretation TEXT,
                tested_by INTEGER,
                tested_date TIMESTAMP,
                verified_by INTEGER,
                verified_date TIMESTAMP,
                remarks TEXT,
                FOREIGN KEY (request_id) REFERENCES lab_test_requests(id),
                FOREIGN KEY (tested_by) REFERENCES users(id),
                FOREIGN KEY (verified_by) REFERENCES users(id)
            )
        ''')
        
        self.conn.commit()
    
    def initialize_lab_tests(self):
        """Initialize common laboratory tests for Nyanza region diseases"""
        
        lab_tests = [
            # Hematology Tests
            ('CBC', 'Complete Blood Count', 'Hematology', 'Full blood analysis', 
             'WBC: 4-11 x10^9/L, RBC: 4.5-5.5 x10^12/L, Hgb: 12-16 g/dL', 'cells/μL', 'Whole Blood', 60, 500),
            ('HGB', 'Hemoglobin', 'Hematology', 'Hemoglobin level', 
             'Male: 13.5-17.5 g/dL, Female: 12-15.5 g/dL', 'g/dL', 'Whole Blood', 30, 200),
            ('WBC', 'White Blood Cell Count', 'Hematology', 'WBC count', 
             '4,000-11,000 cells/μL', 'cells/μL', 'Whole Blood', 30, 200),
            ('PLT', 'Platelet Count', 'Hematology', 'Platelet count', 
             '150,000-400,000/μL', '/μL', 'Whole Blood', 30, 200),
            
            # Malaria Tests
            ('BS-MP', 'Blood Smear for Malaria Parasites', 'Parasitology', 'Microscopic examination for malaria', 
             'Negative', 'Parasites/μL', 'Whole Blood', 30, 300),
            ('RDT-MAL', 'Rapid Diagnostic Test - Malaria', 'Parasitology', 'Quick malaria antigen test', 
             'Negative', 'Positive/Negative', 'Whole Blood', 15, 400),
            
            # Typhoid Tests
            ('WIDAL', 'Widal Test', 'Serology', 'Typhoid antibody test', 
             'O antigen <1:80, H antigen <1:80', 'Titer', 'Serum', 120, 600),
            ('TYPH-IGM', 'Typhoid IgM', 'Serology', 'Typhoid IgM antibodies', 
             'Negative', 'Positive/Negative', 'Serum', 60, 800),
            
            # Stool Tests
            ('STOOL-CS', 'Stool Culture & Sensitivity', 'Microbiology', 'Bacterial culture from stool', 
             'No pathogenic organisms', 'CFU/mL', 'Stool', 2880, 1200),
            ('STOOL-MCS', 'Stool Microscopy', 'Parasitology', 'Microscopic stool examination', 
             'No parasites/ova', 'Present/Absent', 'Stool', 60, 400),
            
            # Urine Tests
            ('URINE-CS', 'Urine Culture & Sensitivity', 'Microbiology', 'Bacterial culture from urine', 
             '<10,000 CFU/mL', 'CFU/mL', 'Urine', 2880, 1000),
            ('URINALYSIS', 'Urinalysis', 'Clinical Chemistry', 'Complete urine analysis', 
             'pH: 4.5-8, Protein: Negative, Glucose: Negative', 'Various', 'Urine', 30, 300),
            
            # Liver Function Tests
            ('LFT', 'Liver Function Tests', 'Clinical Chemistry', 'Comprehensive liver panel', 
             'ALT: 7-56 U/L, AST: 10-40 U/L, Bilirubin: 0.1-1.2 mg/dL', 'U/L, mg/dL', 'Serum', 120, 1500),
            ('BILIRUBIN', 'Bilirubin (Total & Direct)', 'Clinical Chemistry', 'Bilirubin levels', 
             'Total: 0.1-1.2 mg/dL, Direct: 0-0.3 mg/dL', 'mg/dL', 'Serum', 60, 500),
            
            # Kidney Function Tests
            ('RFT', 'Renal Function Tests', 'Clinical Chemistry', 'Kidney function panel', 
             'Creatinine: 0.6-1.2 mg/dL, Urea: 7-20 mg/dL', 'mg/dL', 'Serum', 120, 1200),
            ('CREATININE', 'Serum Creatinine', 'Clinical Chemistry', 'Creatinine level', 
             '0.6-1.2 mg/dL', 'mg/dL', 'Serum', 60, 400),
            
            # HIV/AIDS Tests
            ('HIV-RAPID', 'HIV Rapid Test', 'Serology', 'Quick HIV screening', 
             'Non-reactive', 'Reactive/Non-reactive', 'Whole Blood', 20, 500),
            ('CD4-COUNT', 'CD4 Count', 'Immunology', 'CD4 T-cell count', 
             '500-1,500 cells/μL', 'cells/μL', 'Whole Blood', 240, 2000),
            
            # TB Tests
            ('SPUTUM-AFB', 'Sputum for AFB', 'Microbiology', 'Acid-fast bacilli test', 
             'Negative', 'Positive/Negative', 'Sputum', 1440, 800),
            ('GENEXPERT', 'GeneXpert MTB/RIF', 'Molecular', 'TB molecular test', 
             'MTB Not Detected', 'Detected/Not Detected', 'Sputum', 120, 3000),
            
            # Blood Chemistry
            ('FBS', 'Fasting Blood Sugar', 'Clinical Chemistry', 'Glucose level (fasting)', 
             '70-100 mg/dL', 'mg/dL', 'Serum', 30, 300),
            ('RBS', 'Random Blood Sugar', 'Clinical Chemistry', 'Glucose level (random)', 
             '<140 mg/dL', 'mg/dL', 'Serum', 30, 300),
            ('ELECTROLYTES', 'Serum Electrolytes', 'Clinical Chemistry', 'Na, K, Cl levels', 
             'Na: 135-145 mEq/L, K: 3.5-5.0 mEq/L', 'mEq/L', 'Serum', 90, 1000),
        ]
        
        for test in lab_tests:
            try:
                self.cursor.execute('''
                    INSERT OR IGNORE INTO lab_tests_master 
                    (test_code, test_name, test_category, description, normal_range, unit, sample_type, turnaround_time, cost)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', test)
            except:
                pass
        
        self.conn.commit()
    
    def suggest_lab_tests(self, symptoms: List[str], patient_age: int, gender: str) -> List[Dict]:
        """AI-powered lab test suggestions based on symptoms"""
        
        suggested_tests = []
        symptom_lower = [s.lower() for s in symptoms]
        
        # Malaria indicators
        if any(s in symptom_lower for s in ['fever', 'chills', 'sweating', 'headache', 'body aches']):
            suggested_tests.extend(['BS-MP', 'RDT-MAL', 'CBC'])
        
        # Typhoid indicators
        if any(s in symptom_lower for s in ['fever', 'abdominal pain', 'constipation', 'rose spots']):
            suggested_tests.extend(['WIDAL', 'TYPH-IGM', 'CBC', 'STOOL-CS'])
        
        # Cholera/Diarrheal diseases
        if any(s in symptom_lower for s in ['diarrhea', 'watery diarrhea', 'dehydration', 'vomiting']):
            suggested_tests.extend(['STOOL-CS', 'STOOL-MCS', 'ELECTROLYTES'])
        
        # Urinary tract infection
        if any(s in symptom_lower for s in ['painful urination', 'frequent urination', 'blood in urine']):
            suggested_tests.extend(['URINALYSIS', 'URINE-CS'])
        
        # Anemia indicators
        if any(s in symptom_lower for s in ['fatigue', 'weakness', 'pale skin', 'dizziness']):
            suggested_tests.extend(['CBC', 'HGB'])
        
        # Liver disease indicators
        if any(s in symptom_lower for s in ['yellow skin', 'yellow eyes', 'dark urine', 'abdominal pain']):
            suggested_tests.extend(['LFT', 'BILIRUBIN'])
        
        # Kidney disease indicators
        if any(s in symptom_lower for s in ['swelling', 'decreased urination', 'blood in urine']):
            suggested_tests.extend(['RFT', 'CREATININE', 'URINALYSIS'])
        
        # TB indicators
        if any(s in symptom_lower for s in ['cough', 'night sweats', 'weight loss', 'hemoptysis']):
            suggested_tests.extend(['SPUTUM-AFB', 'GENEXPERT'])
        
        # HIV/AIDS indicators
        if any(s in symptom_lower for s in ['weight loss', 'night sweats', 'oral thrush', 'swollen lymph nodes']):
            suggested_tests.extend(['HIV-RAPID', 'CD4-COUNT'])
        
        # Remove duplicates and get test details
        unique_tests = list(set(suggested_tests))
        
        test_details = []
        for test_code in unique_tests:
            self.cursor.execute('''
                SELECT test_code, test_name, test_category, description, sample_type, cost, normal_range
                FROM lab_tests_master
                WHERE test_code = ? AND is_active = 1
            ''', (test_code,))
            result = self.cursor.fetchone()
            if result:
                test_details.append({
                    'test_code': result[0],
                    'test_name': result[1],
                    'category': result[2],
                    'description': result[3],
                    'sample_type': result[4],
                    'cost': result[5],
                    'normal_range': result[6],
                    'priority': 'urgent' if test_code in ['RDT-MAL', 'HIV-RAPID'] else 'routine'
                })
        
        return test_details
    
    def analyze_lab_results(self, test_results: Dict[str, str], symptoms: List[str]) -> Dict:
        """AI-powered analysis of lab results to determine disease and prescription"""
        
        diagnosis = {
            'disease': 'Unknown',
            'confidence': 0,
            'prescription': [],
            'recommendations': [],
            'severity': 'mild'
        }
        
        # Malaria diagnosis
        if 'BS-MP' in test_results or 'RDT-MAL' in test_results:
            if 'positive' in str(test_results.get('BS-MP', '')).lower() or \
               'positive' in str(test_results.get('RDT-MAL', '')).lower():
                diagnosis['disease'] = 'Malaria'
                diagnosis['confidence'] = 95
                diagnosis['severity'] = 'moderate'
                diagnosis['prescription'] = [
                    'Artemether-Lumefantrine (AL) 80/480mg - 4 tablets twice daily for 3 days',
                    'Paracetamol 500mg - 2 tablets every 8 hours for fever',
                    'Oral Rehydration Solution (ORS) - As needed'
                ]
                diagnosis['recommendations'] = [
                    'Rest and adequate fluid intake',
                    'Use insecticide-treated bed nets',
                    'Follow-up in 3 days if symptoms persist',
                    'Complete full course of antimalarial medication'
                ]
        
        # Typhoid diagnosis
        if 'WIDAL' in test_results or 'TYPH-IGM' in test_results:
            widal_result = test_results.get('WIDAL', '')
            if 'positive' in str(test_results.get('TYPH-IGM', '')).lower() or \
               ('1:160' in widal_result or '1:320' in widal_result):
                diagnosis['disease'] = 'Typhoid Fever'
                diagnosis['confidence'] = 90
                diagnosis['severity'] = 'moderate'
                diagnosis['prescription'] = [
                    'Ciprofloxacin 500mg - 1 tablet twice daily for 7-10 days',
                    'OR Ceftriaxone 2g IV once daily for 7 days (severe cases)',
                    'Paracetamol 500mg - For fever management',
                    'Multivitamins - Once daily'
                ]
                diagnosis['recommendations'] = [
                    'Drink plenty of clean, boiled water',
                    'Eat easily digestible foods',
                    'Maintain strict hand hygiene',
                    'Isolate patient to prevent spread',
                    'Follow-up weekly until recovery'
                ]
        
        # Anemia diagnosis
        if 'HGB' in test_results or 'CBC' in test_results:
            hgb_value = test_results.get('HGB', '')
            try:
                hgb_num = float(hgb_value.split()[0]) if hgb_value else 15
                if hgb_num < 10:
                    diagnosis['disease'] = 'Severe Anemia'
                    diagnosis['confidence'] = 95
                    diagnosis['severity'] = 'severe'
                    diagnosis['prescription'] = [
                        'Ferrous Sulfate 200mg - 1 tablet three times daily',
                        'Folic Acid 5mg - Once daily',
                        'Vitamin B12 1000mcg - Once daily',
                        'Consider blood transfusion if Hgb < 7 g/dL'
                    ]
                elif hgb_num < 12:
                    diagnosis['disease'] = 'Moderate Anemia'
                    diagnosis['confidence'] = 90
                    diagnosis['severity'] = 'moderate'
                    diagnosis['prescription'] = [
                        'Ferrous Sulfate 200mg - 1 tablet twice daily',
                        'Folic Acid 5mg - Once daily',
                        'Vitamin C 500mg - To enhance iron absorption'
                    ]
                diagnosis['recommendations'] = [
                    'Eat iron-rich foods (red meat, beans, spinach)',
                    'Avoid tea/coffee with meals',
                    'Recheck hemoglobin in 4 weeks',
                    'Investigate underlying cause'
                ]
            except:
                pass
        
        # UTI diagnosis
        if 'URINE-CS' in test_results or 'URINALYSIS' in test_results:
            if 'positive' in str(test_results.get('URINE-CS', '')).lower():
                diagnosis['disease'] = 'Urinary Tract Infection'
                diagnosis['confidence'] = 90
                diagnosis['severity'] = 'mild'
                diagnosis['prescription'] = [
                    'Ciprofloxacin 500mg - 1 tablet twice daily for 5-7 days',
                    'OR Nitrofurantoin 100mg - 1 tablet twice daily for 7 days',
                    'Paracetamol 500mg - For pain relief as needed'
                ]
                diagnosis['recommendations'] = [
                    'Drink plenty of water (2-3 liters daily)',
                    'Urinate frequently, do not hold urine',
                    'Maintain good personal hygiene',
                    'Complete full antibiotic course',
                    'Follow-up if symptoms persist after 3 days'
                ]
        
        # If no specific diagnosis, provide general recommendations
        if diagnosis['disease'] == 'Unknown':
            diagnosis['confidence'] = 30
            diagnosis['recommendations'] = [
                'Further investigation required',
                'Symptomatic treatment as needed',
                'Monitor patient closely',
                'Consider additional diagnostic tests'
            ]
        
        return diagnosis

# Initialize lab system
def init_lab_system(db_connection):
    """Initialize the laboratory system"""
    return LabSystem(db_connection)
