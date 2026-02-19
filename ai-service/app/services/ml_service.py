from typing import List, Dict, Any, Optional
import logging
from app.schemas.prediction_schema import PredictionResult, DiseasePredictionOutput, HealthInsightsOutput

logger = logging.getLogger(__name__)


class MLService:
    """Service for machine learning predictions"""
    
    def __init__(self):
        self.models_loaded = False
        self.disease_model = None
        self.symptom_model = None
        
        # Disease knowledge base
        self.disease_database = {
            "common_cold": {
                "symptoms": ["runny nose", "sneezing", "sore throat", "mild cough", "congestion"],
                "severity": "mild",
                "description": "A viral infection of the upper respiratory tract",
                "recommendations": ["Rest", "Stay hydrated", "Over-the-counter cold medications", "Warm fluids"]
            },
            "flu": {
                "symptoms": ["fever", "body aches", "fatigue", "headache", "cough", "chills"],
                "severity": "moderate",
                "description": "Influenza, a contagious respiratory illness",
                "recommendations": ["Rest", "Antiviral medications if caught early", "Stay hydrated", "Monitor symptoms"]
            },
            "migraine": {
                "symptoms": ["severe headache", "nausea", "sensitivity to light", "visual disturbances"],
                "severity": "moderate",
                "description": "A neurological condition causing intense headaches",
                "recommendations": ["Rest in dark room", "Pain medication", "Avoid triggers", "Stay hydrated"]
            },
            "gastroenteritis": {
                "symptoms": ["nausea", "vomiting", "diarrhea", "abdominal pain", "fever"],
                "severity": "moderate",
                "description": "Inflammation of the stomach and intestines",
                "recommendations": ["Stay hydrated", "BRAT diet", "Rest", "Avoid dairy temporarily"]
            },
            "allergic_rhinitis": {
                "symptoms": ["sneezing", "runny nose", "itchy eyes", "congestion"],
                "severity": "mild",
                "description": "Allergic inflammation of the nasal passages",
                "recommendations": ["Antihistamines", "Avoid allergens", "Nasal sprays", "Air purifier"]
            },
            "hypertension": {
                "symptoms": ["headache", "dizziness", "shortness of breath", "nosebleeds"],
                "severity": "moderate",
                "description": "High blood pressure",
                "recommendations": ["Reduce salt intake", "Regular exercise", "Medication as prescribed", "Monitor BP regularly"]
            },
            "diabetes_type2": {
                "symptoms": ["increased thirst", "frequent urination", "fatigue", "blurred vision", "slow healing"],
                "severity": "moderate",
                "description": "A metabolic disorder affecting blood sugar regulation",
                "recommendations": ["Monitor blood sugar", "Balanced diet", "Regular exercise", "Medication as prescribed"]
            },
        }
    
    def predict_disease(self, symptoms: List[str], age: Optional[int] = None, 
                       gender: Optional[str] = None, medical_history: Optional[List[str]] = None) -> DiseasePredictionOutput:
        """Predict possible diseases based on symptoms"""
        
        if not symptoms:
            return DiseasePredictionOutput(
                success=False,
                diseases=[],
                recommendations=["Please provide symptoms for analysis"],
                urgency_level="low"
            )
        
        symptoms_lower = [s.lower() for s in symptoms]
        matches = []
        
        for disease_id, disease_info in self.disease_database.items():
            disease_symptoms = [s.lower() for s in disease_info["symptoms"]]
            matching = sum(1 for s in symptoms_lower if any(ds in s or s in ds for ds in disease_symptoms))
            
            if matching > 0:
                probability = min(matching / len(disease_symptoms) * 100, 95) / 100
                matches.append({
                    "disease_id": disease_id,
                    "probability": probability,
                    "info": disease_info
                })
        
        # Sort by probability
        matches.sort(key=lambda x: x["probability"], reverse=True)
        matches = matches[:5]  # Top 5
        
        diseases = [
            PredictionResult(
                condition=m["disease_id"].replace("_", " ").title(),
                probability=round(m["probability"], 2),
                description=m["info"]["description"],
                severity=m["info"]["severity"]
            )
            for m in matches
        ]
        
        # Collect recommendations
        recommendations = []
        if matches:
            recommendations.extend(matches[0]["info"]["recommendations"])
        recommendations.append("Consult a healthcare provider for accurate diagnosis")
        
        # Determine urgency
        urgency = "low"
        if any(m["info"]["severity"] == "severe" for m in matches):
            urgency = "high"
        elif any(m["info"]["severity"] == "moderate" for m in matches):
            urgency = "medium"
        
        # Specialist referral
        specialist = None
        if matches and matches[0]["info"]["severity"] in ["moderate", "severe"]:
            specialist = self._get_specialist_for_disease(matches[0]["disease_id"])
        
        return DiseasePredictionOutput(
            success=True,
            diseases=diseases,
            recommendations=recommendations,
            urgency_level=urgency,
            specialist_referral=specialist
        )
    
    def analyze_symptoms(self, symptoms: List[str], patient_age: Optional[int] = None,
                        patient_gender: Optional[str] = None) -> Dict[str, Any]:
        """Analyze symptoms and return conditions with recommendations"""
        
        prediction = self.predict_disease(symptoms, patient_age, patient_gender)
        
        conditions = [
            {
                "name": d.condition,
                "probability": d.probability,
                "severity": d.severity,
                "description": d.description
            }
            for d in prediction.diseases
        ]
        
        specialist = None
        if conditions and conditions[0]["severity"] in ["moderate", "severe"]:
            specialist = "General Practitioner"
        
        return {
            "conditions": conditions,
            "recommendations": prediction.recommendations,
            "specialist": specialist
        }
    
    def symptom_check(self, symptoms: List[str], body_part: Optional[str] = None,
                     onset: Optional[str] = None) -> Dict[str, Any]:
        """Interactive symptom checker"""
        
        analysis = self.analyze_symptoms(symptoms)
        
        # Determine triage level
        triage = "schedule-appointment"
        if analysis["conditions"]:
            top_severity = analysis["conditions"][0]["severity"]
            if top_severity == "severe":
                triage = "urgent-care"
            elif top_severity == "mild":
                triage = "self-care"
        
        return {
            "assessment": f"Based on your symptoms, here are the most likely conditions.",
            "confidence": analysis["conditions"][0]["probability"] if analysis["conditions"] else 0.5,
            "conditions": analysis["conditions"],
            "triage_level": triage,
            "next_steps": self._get_next_steps(triage)
        }
    
    def generate_health_insights(self, patient_id: int, health_data: Dict[str, Any],
                                time_range: str = "30d") -> HealthInsightsOutput:
        """Generate personalized health insights"""
        
        risk_factors = []
        recommendations = []
        alerts = []
        
        # Analyze health data
        if "blood_pressure" in health_data:
            bp = health_data["blood_pressure"]
            if bp.get("systolic", 0) > 140 or bp.get("diastolic", 0) > 90:
                risk_factors.append({
                    "factor": "High Blood Pressure",
                    "level": "moderate",
                    "description": "Your blood pressure readings indicate hypertension"
                })
                recommendations.append("Monitor your blood pressure daily")
                recommendations.append("Reduce sodium intake")
        
        if "glucose" in health_data:
            if health_data["glucose"] > 126:
                risk_factors.append({
                    "factor": "Elevated Blood Sugar",
                    "level": "moderate",
                    "description": "Your fasting glucose is above normal range"
                })
                recommendations.append("Monitor blood sugar levels regularly")
                alerts.append("Schedule a follow-up for diabetes screening")
        
        if "bmi" in health_data:
            bmi = health_data["bmi"]
            if bmi > 30:
                risk_factors.append({
                    "factor": "Obesity",
                    "level": "moderate",
                    "description": "Your BMI indicates obesity"
                })
                recommendations.append("Consider a structured weight loss program")
        
        # Default recommendations
        if not recommendations:
            recommendations = [
                "Maintain a balanced diet",
                "Exercise regularly (150 minutes per week)",
                "Get adequate sleep (7-9 hours)",
                "Stay hydrated"
            ]
        
        return HealthInsightsOutput(
            success=True,
            risk_factors=risk_factors,
            trends={"period": time_range, "data_points": len(health_data)},
            recommendations=recommendations,
            alerts=alerts if alerts else None
        )
    
    def get_models_status(self) -> Dict[str, Any]:
        """Get status of ML models"""
        return {
            "disease_model": "loaded" if self.disease_model else "using rule-based fallback",
            "symptom_model": "loaded" if self.symptom_model else "using rule-based fallback",
            "knowledge_base": f"{len(self.disease_database)} conditions loaded"
        }
    
    def _get_specialist_for_disease(self, disease_id: str) -> str:
        """Get recommended specialist for a disease"""
        specialist_mapping = {
            "migraine": "Neurologist",
            "hypertension": "Cardiologist",
            "diabetes_type2": "Endocrinologist",
            "gastroenteritis": "Gastroenterologist",
            "allergic_rhinitis": "Allergist/Immunologist"
        }
        return specialist_mapping.get(disease_id, "General Practitioner")
    
    def _get_next_steps(self, triage_level: str) -> List[str]:
        """Get next steps based on triage level"""
        steps = {
            "self-care": [
                "Monitor your symptoms at home",
                "Rest and stay hydrated",
                "Use over-the-counter medications as appropriate",
                "Seek medical attention if symptoms worsen"
            ],
            "schedule-appointment": [
                "Schedule an appointment with your doctor within the next few days",
                "Keep track of your symptoms",
                "Note any changes or new symptoms"
            ],
            "urgent-care": [
                "Visit an urgent care clinic or your doctor today",
                "If symptoms worsen, consider emergency services",
                "Do not delay seeking care"
            ],
            "emergency": [
                "Call 911 or go to the emergency room immediately",
                "Do not drive yourself if experiencing severe symptoms",
                "Stay calm and follow emergency responder instructions"
            ]
        }
        return steps.get(triage_level, steps["schedule-appointment"])
