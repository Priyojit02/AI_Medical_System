from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SymptomInput(BaseModel):
    symptoms: List[str] = Field(..., min_length=1, description="List of symptoms to analyze")
    duration: Optional[str] = Field(default=None, description="How long symptoms have persisted")
    severity: Optional[str] = Field(default=None, description="Severity level: mild, moderate, severe")
    patient_age: Optional[int] = Field(default=None, ge=0, le=150)
    patient_gender: Optional[str] = None
    medical_history: Optional[List[str]] = None
    current_medications: Optional[List[str]] = None


class SymptomAnalysis(BaseModel):
    symptom: str
    category: str
    body_system: str
    severity_indicator: str
    related_conditions: List[str]


class SymptomOutput(BaseModel):
    success: bool = True
    analyzed_symptoms: List[SymptomAnalysis]
    possible_conditions: List[Dict[str, Any]]
    urgency_level: str = Field(..., description="low, medium, high, emergency")
    recommendations: List[str]
    follow_up_questions: Optional[List[str]] = None
    warning_signs: Optional[List[str]] = None
    specialist_recommendation: Optional[str] = None


class SymptomCheckerInput(BaseModel):
    primary_symptom: str
    additional_symptoms: Optional[List[str]] = None
    body_part: Optional[str] = None
    onset: Optional[str] = None  # sudden, gradual
    triggers: Optional[List[str]] = None


class SymptomCheckerOutput(BaseModel):
    success: bool = True
    assessment: str
    confidence_score: float
    matched_conditions: List[Dict[str, Any]]
    triage_level: str  # self-care, schedule-appointment, urgent-care, emergency
    next_steps: List[str]
