from fastapi import APIRouter, HTTPException
from app.schemas.symptom_schema import (
    SymptomInput, SymptomOutput, SymptomAnalysis,
    SymptomCheckerInput, SymptomCheckerOutput
)
from app.services.ml_service import MLService

router = APIRouter()
ml_service = MLService()


# Common symptom categories
SYMPTOM_CATEGORIES = {
    "headache": {"category": "neurological", "body_system": "nervous system"},
    "fever": {"category": "systemic", "body_system": "immune system"},
    "cough": {"category": "respiratory", "body_system": "respiratory system"},
    "fatigue": {"category": "systemic", "body_system": "multiple systems"},
    "nausea": {"category": "gastrointestinal", "body_system": "digestive system"},
    "chest pain": {"category": "cardiovascular", "body_system": "cardiovascular system"},
    "shortness of breath": {"category": "respiratory", "body_system": "respiratory system"},
    "dizziness": {"category": "neurological", "body_system": "nervous system"},
    "abdominal pain": {"category": "gastrointestinal", "body_system": "digestive system"},
    "joint pain": {"category": "musculoskeletal", "body_system": "musculoskeletal system"},
}


@router.post("/analyze", response_model=SymptomOutput)
async def analyze_symptoms(input_data: SymptomInput):
    """Analyze symptoms and provide possible conditions"""
    try:
        analyzed_symptoms = []
        for symptom in input_data.symptoms:
            symptom_lower = symptom.lower()
            category_info = SYMPTOM_CATEGORIES.get(
                symptom_lower, 
                {"category": "general", "body_system": "unknown"}
            )
            
            analyzed_symptoms.append(SymptomAnalysis(
                symptom=symptom,
                category=category_info["category"],
                body_system=category_info["body_system"],
                severity_indicator=input_data.severity or "moderate",
                related_conditions=_get_related_conditions(symptom_lower)
            ))
        
        # Get predictions from ML service
        predictions = ml_service.analyze_symptoms(
            symptoms=input_data.symptoms,
            patient_age=input_data.patient_age,
            patient_gender=input_data.patient_gender
        )
        
        urgency = _determine_urgency(input_data.symptoms, input_data.severity)
        
        return SymptomOutput(
            success=True,
            analyzed_symptoms=analyzed_symptoms,
            possible_conditions=predictions["conditions"],
            urgency_level=urgency,
            recommendations=predictions["recommendations"],
            follow_up_questions=_generate_follow_up_questions(input_data.symptoms),
            warning_signs=_check_warning_signs(input_data.symptoms),
            specialist_recommendation=predictions.get("specialist")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/check", response_model=SymptomCheckerOutput)
async def symptom_checker(input_data: SymptomCheckerInput):
    """Interactive symptom checker"""
    try:
        all_symptoms = [input_data.primary_symptom]
        if input_data.additional_symptoms:
            all_symptoms.extend(input_data.additional_symptoms)
        
        result = ml_service.symptom_check(
            symptoms=all_symptoms,
            body_part=input_data.body_part,
            onset=input_data.onset
        )
        
        return SymptomCheckerOutput(
            success=True,
            assessment=result["assessment"],
            confidence_score=result["confidence"],
            matched_conditions=result["conditions"],
            triage_level=result["triage_level"],
            next_steps=result["next_steps"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _get_related_conditions(symptom: str) -> list:
    """Get conditions related to a symptom"""
    conditions_map = {
        "headache": ["Migraine", "Tension headache", "Sinusitis", "Dehydration"],
        "fever": ["Viral infection", "Bacterial infection", "Flu", "COVID-19"],
        "cough": ["Common cold", "Bronchitis", "Asthma", "Pneumonia"],
        "fatigue": ["Anemia", "Thyroid disorder", "Depression", "Sleep disorder"],
        "chest pain": ["Angina", "GERD", "Muscle strain", "Anxiety"],
    }
    return conditions_map.get(symptom, ["Requires further evaluation"])


def _determine_urgency(symptoms: list, severity: str = None) -> str:
    """Determine urgency level based on symptoms"""
    emergency_symptoms = ["chest pain", "difficulty breathing", "severe bleeding", 
                         "loss of consciousness", "stroke symptoms"]
    high_urgency = ["high fever", "severe pain", "persistent vomiting"]
    
    for symptom in symptoms:
        if any(es in symptom.lower() for es in emergency_symptoms):
            return "emergency"
        if any(hs in symptom.lower() for hs in high_urgency):
            return "high"
    
    if severity == "severe":
        return "high"
    elif severity == "moderate":
        return "medium"
    return "low"


def _generate_follow_up_questions(symptoms: list) -> list:
    """Generate relevant follow-up questions"""
    questions = [
        "When did these symptoms first appear?",
        "Have you experienced these symptoms before?",
        "Are you currently taking any medications?",
        "Do you have any known allergies?",
    ]
    
    if any("pain" in s.lower() for s in symptoms):
        questions.append("On a scale of 1-10, how would you rate your pain?")
    
    if any("fever" in s.lower() for s in symptoms):
        questions.append("What is your current temperature?")
    
    return questions


def _check_warning_signs(symptoms: list) -> list:
    """Check for warning signs that need immediate attention"""
    warnings = []
    
    warning_combinations = {
        "chest pain": "Chest pain may indicate a heart condition. Seek immediate medical attention if severe.",
        "shortness of breath": "Difficulty breathing requires prompt medical evaluation.",
        "severe headache": "Sudden severe headache could indicate a serious condition.",
    }
    
    for symptom in symptoms:
        for warning, message in warning_combinations.items():
            if warning in symptom.lower():
                warnings.append(message)
    
    return warnings
