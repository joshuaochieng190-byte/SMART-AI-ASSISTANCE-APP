# Performance Optimization Module for SMART DOCTOR
# Improves speed and accuracy of the system

import sqlite3
from datetime import datetime

class PerformanceOptimizer:
    """Optimizes database performance and AI accuracy"""
    
    def __init__(self, db_connection):
        self.conn = db_connection
        self.cursor = self.conn.cursor()
    
    def optimize_database(self):
        """Add indexes and optimize database for faster queries"""
        
        print("🚀 Optimizing database performance...")
        
        # Create indexes for frequently queried columns
        indexes = [
            # Patient indexes
            "CREATE INDEX IF NOT EXISTS idx_patients_number ON patients(patient_number)",
            "CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(last_name, first_name)",
            
            # Visit indexes
            "CREATE INDEX IF NOT EXISTS idx_visits_patient ON visits(patient_id)",
            "CREATE INDEX IF NOT EXISTS idx_visits_date ON visits(visit_date)",
            "CREATE INDEX IF NOT EXISTS idx_visits_user ON visits(user_id)",
            
            # Symptoms indexes
            "CREATE INDEX IF NOT EXISTS idx_symptoms_visit ON symptoms(visit_id)",
            "CREATE INDEX IF NOT EXISTS idx_symptoms_name ON symptoms(name)",
            
            # Diagnosis indexes
            "CREATE INDEX IF NOT EXISTS idx_diagnoses_visit ON diagnoses(visit_id)",
            "CREATE INDEX IF NOT EXISTS idx_diagnoses_condition ON diagnoses(condition)",
            "CREATE INDEX IF NOT EXISTS idx_diagnoses_confidence ON diagnoses(confidence)",
            
            # Lab test indexes
            "CREATE INDEX IF NOT EXISTS idx_lab_requests_visit ON lab_test_requests(visit_id)",
            "CREATE INDEX IF NOT EXISTS idx_lab_requests_patient ON lab_test_requests(patient_id)",
            "CREATE INDEX IF NOT EXISTS idx_lab_requests_status ON lab_test_requests(status)",
            "CREATE INDEX IF NOT EXISTS idx_lab_requests_priority ON lab_test_requests(priority)",
            "CREATE INDEX IF NOT EXISTS idx_lab_results_request ON lab_test_results(request_id)",
            
            # Prescription indexes
            "CREATE INDEX IF NOT EXISTS idx_prescriptions_visit ON visit_prescriptions(visit_id)",
        ]
        
        for index_sql in indexes:
            try:
                self.cursor.execute(index_sql)
            except Exception as e:
                print(f"Index creation note: {e}")
        
        # Optimize database
        self.cursor.execute("PRAGMA optimize")
        self.cursor.execute("ANALYZE")
        
        # Set performance pragmas
        self.cursor.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging for better concurrency
        self.cursor.execute("PRAGMA synchronous=NORMAL")  # Faster writes
        self.cursor.execute("PRAGMA cache_size=-64000")  # 64MB cache
        self.cursor.execute("PRAGMA temp_store=MEMORY")  # Store temp tables in memory
        
        self.conn.commit()
        print("✅ Database optimization complete!")
    
    def add_composite_indexes(self):
        """Add composite indexes for complex queries"""
        
        composite_indexes = [
            # For lab test queries with multiple conditions
            "CREATE INDEX IF NOT EXISTS idx_lab_requests_status_priority ON lab_test_requests(status, priority)",
            "CREATE INDEX IF NOT EXISTS idx_lab_requests_patient_status ON lab_test_requests(patient_id, status)",
            
            # For diagnosis queries
            "CREATE INDEX IF NOT EXISTS idx_diagnoses_visit_confidence ON diagnoses(visit_id, confidence)",
            
            # For symptom analysis
            "CREATE INDEX IF NOT EXISTS idx_symptoms_visit_severity ON symptoms(visit_id, severity)",
        ]
        
        for index_sql in composite_indexes:
            try:
                self.cursor.execute(index_sql)
            except:
                pass
        
        self.conn.commit()
    
    def vacuum_database(self):
        """Reclaim unused space and defragment database"""
        print("🧹 Cleaning up database...")
        self.cursor.execute("VACUUM")
        print("✅ Database cleanup complete!")
    
    def get_performance_stats(self):
        """Get database performance statistics"""
        
        stats = {}
        
        # Get database size
        self.cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
        stats['database_size_mb'] = self.cursor.fetchone()[0] / (1024 * 1024)
        
        # Get table counts
        tables = ['patients', 'visits', 'symptoms', 'diagnoses', 'lab_test_requests', 'lab_test_results']
        for table in tables:
            try:
                self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
                stats[f'{table}_count'] = self.cursor.fetchone()[0]
            except:
                stats[f'{table}_count'] = 0
        
        # Get index count
        self.cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='index'")
        stats['index_count'] = self.cursor.fetchone()[0]
        
        return stats


class AccuracyEnhancer:
    """Enhances AI diagnosis accuracy with improved algorithms"""
    
    def __init__(self):
        # Enhanced disease patterns with more specific symptom weights
        self.disease_patterns = {
            'Malaria': {
                'required_symptoms': ['Fever'],
                'primary_symptoms': {
                    'Fever': 10,
                    'Chills': 9,
                    'Sweating': 8,
                    'Headache': 7,
                    'Body aches': 7,
                    'Muscle pain': 7,
                    'Fatigue': 6,
                    'Nausea': 5,
                    'Vomiting': 5
                },
                'secondary_symptoms': {
                    'Weakness': 4,
                    'Loss of appetite': 3,
                    'Dizziness': 3
                },
                'base_confidence': 85,
                'prevalence': 0.35  # 35% prevalence in region
            },
            'Typhoid Fever': {
                'required_symptoms': ['Fever'],
                'primary_symptoms': {
                    'Fever': 10,
                    'Abdominal pain': 9,
                    'Headache': 8,
                    'Constipation': 7,
                    'Fatigue': 7,
                    'Weakness': 6,
                    'Loss of appetite': 6
                },
                'secondary_symptoms': {
                    'Rose spots': 8,
                    'Enlarged spleen': 7,
                    'Diarrhea': 5,
                    'Dry cough': 4
                },
                'base_confidence': 80,
                'prevalence': 0.15
            },
            'Cholera': {
                'required_symptoms': ['Watery diarrhea'],
                'primary_symptoms': {
                    'Watery diarrhea': 10,
                    'Dehydration': 9,
                    'Vomiting': 8,
                    'Rapid heart rate': 7,
                    'Low blood pressure': 7,
                    'Thirst': 6,
                    'Dry mouth': 6
                },
                'secondary_symptoms': {
                    'Sunken eyes': 5,
                    'Leg cramps': 5,
                    'Weakness': 4
                },
                'base_confidence': 90,
                'prevalence': 0.05
            },
            'Anemia': {
                'required_symptoms': ['Fatigue', 'Weakness'],
                'primary_symptoms': {
                    'Fatigue': 10,
                    'Weakness': 10,
                    'Pale skin': 9,
                    'Dizziness': 8,
                    'Shortness of breath': 7,
                    'Headache': 6,
                    'Cold hands/feet': 6
                },
                'secondary_symptoms': {
                    'Rapid heart rate': 5,
                    'Brittle nails': 4,
                    'Craving non-food items': 4
                },
                'base_confidence': 75,
                'prevalence': 0.25
            },
            'Tuberculosis': {
                'required_symptoms': ['Cough'],
                'primary_symptoms': {
                    'Cough': 10,
                    'Weight loss': 9,
                    'Night sweats': 9,
                    'Fever': 8,
                    'Fatigue': 7,
                    'Hemoptysis': 9,
                    'Chest pain': 6
                },
                'secondary_symptoms': {
                    'Loss of appetite': 5,
                    'Weakness': 4,
                    'Sputum production': 6
                },
                'base_confidence': 85,
                'prevalence': 0.10
            },
            'Urinary Tract Infection': {
                'required_symptoms': ['Painful urination'],
                'primary_symptoms': {
                    'Painful urination': 10,
                    'Frequent urination': 9,
                    'Urgency to urinate': 8,
                    'Cloudy urine': 7,
                    'Strong odor urine': 7,
                    'Blood in urine': 8
                },
                'secondary_symptoms': {
                    'Abdominal pain': 5,
                    'Fever': 6,
                    'Back pain': 5
                },
                'base_confidence': 85,
                'prevalence': 0.12
            },
            'Pneumonia': {
                'required_symptoms': ['Cough', 'Fever'],
                'primary_symptoms': {
                    'Cough': 10,
                    'Fever': 10,
                    'Chest pain': 9,
                    'Shortness of breath': 9,
                    'Rapid breathing': 8,
                    'Sputum production': 7
                },
                'secondary_symptoms': {
                    'Fatigue': 5,
                    'Chills': 6,
                    'Sweating': 5
                },
                'base_confidence': 80,
                'prevalence': 0.08
            },
            'Hepatitis': {
                'required_symptoms': ['Yellow skin', 'Yellow eyes'],
                'primary_symptoms': {
                    'Yellow skin': 10,
                    'Yellow eyes': 10,
                    'Dark urine': 9,
                    'Abdominal pain': 8,
                    'Fatigue': 7,
                    'Loss of appetite': 7
                },
                'secondary_symptoms': {
                    'Nausea': 5,
                    'Vomiting': 5,
                    'Fever': 4,
                    'Light-colored stools': 6
                },
                'base_confidence': 85,
                'prevalence': 0.06
            }
        }
    
    def calculate_enhanced_confidence(self, disease, patient_symptoms, age, gender):
        """Calculate confidence with improved algorithm"""
        
        pattern = self.disease_patterns.get(disease)
        if not pattern:
            return 0
        
        # Check required symptoms
        required = pattern.get('required_symptoms', [])
        if not all(req in patient_symptoms for req in required):
            return 0
        
        # Calculate symptom match score
        primary_score = 0
        primary_max = sum(pattern['primary_symptoms'].values())
        
        for symptom, weight in pattern['primary_symptoms'].items():
            if symptom in patient_symptoms:
                primary_score += weight
        
        secondary_score = 0
        secondary_max = sum(pattern['secondary_symptoms'].values())
        
        for symptom, weight in pattern['secondary_symptoms'].items():
            if symptom in patient_symptoms:
                secondary_score += weight
        
        # Calculate match percentage
        primary_match = (primary_score / primary_max) * 100 if primary_max > 0 else 0
        secondary_match = (secondary_score / secondary_max) * 100 if secondary_max > 0 else 0
        
        # Weighted combination (primary symptoms more important)
        symptom_confidence = (primary_match * 0.7) + (secondary_match * 0.3)
        
        # Apply base confidence
        base_conf = pattern['base_confidence']
        confidence = (symptom_confidence * 0.6) + (base_conf * 0.4)
        
        # Adjust for prevalence (Bayesian approach)
        prevalence = pattern['prevalence']
        confidence = confidence * (0.8 + (prevalence * 0.4))
        
        # Age and gender adjustments
        if disease == 'Anemia' and gender == 'Female':
            confidence *= 1.1  # More common in females
        
        if disease == 'Malaria' and age < 5:
            confidence *= 1.15  # Higher risk in children
        
        if disease == 'Tuberculosis' and age > 60:
            confidence *= 1.1  # Higher risk in elderly
        
        # Cap at 95% (never 100% without lab confirmation)
        return min(confidence, 95)
    
    def get_differential_diagnoses(self, symptoms, age, gender, top_n=5):
        """Get ranked differential diagnoses"""
        
        results = []
        
        for disease in self.disease_patterns.keys():
            confidence = self.calculate_enhanced_confidence(disease, symptoms, age, gender)
            if confidence > 20:  # Only include if reasonable confidence
                results.append({
                    'condition': disease,
                    'confidence': round(confidence, 1),
                    'evidence': self._generate_evidence(disease, symptoms)
                })
        
        # Sort by confidence
        results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return results[:top_n]
    
    def _generate_evidence(self, disease, symptoms):
        """Generate evidence string for diagnosis"""
        pattern = self.disease_patterns.get(disease, {})
        primary = pattern.get('primary_symptoms', {})
        
        matched = [s for s in symptoms if s in primary]
        if len(matched) > 3:
            return f"Strong match: {', '.join(matched[:3])} and {len(matched)-3} more symptoms"
        else:
            return f"Symptoms match: {', '.join(matched)}"


def optimize_system(db_connection):
    """Main optimization function"""
    optimizer = PerformanceOptimizer(db_connection)
    
    # Run optimizations
    optimizer.optimize_database()
    optimizer.add_composite_indexes()
    
    # Get stats
    stats = optimizer.get_performance_stats()
    
    print("\n📊 System Statistics:")
    print(f"  Database Size: {stats['database_size_mb']:.2f} MB")
    print(f"  Patients: {stats['patients_count']}")
    print(f"  Visits: {stats['visits_count']}")
    print(f"  Diagnoses: {stats['diagnoses_count']}")
    print(f"  Lab Tests: {stats['lab_test_requests_count']}")
    print(f"  Indexes: {stats['index_count']}")
    
    return optimizer, stats
