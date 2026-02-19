from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class PredictionInput(BaseModel):
    prediction_type: str = Field(..., description="Type of prediction to perform")
    symptoms: Optional[List[str]] = Field(default=None, description="List of symptoms")
    patient_data: Optional[Dict[str, Any]] = Field(default=None, description="Patient information")
    additional_info: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")


class PredictionResult(BaseModel):
    condition: str
    probability: float
    description: Optional[str] = None
    severity: Optional[str] = None


class PredictionOutput(BaseModel):
    success: bool = True
    prediction_type: str
    prediction: Optional[str] = None
    confidence: Optional[float] = None
    predictions: Optional[List[PredictionResult]] = None
    recommendations: Optional[List[str]] = None
    severity: Optional[str] = None
    possible_conditions: Optional[List[str]] = None
    analysis_details: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


class DiseasePredictionInput(BaseModel):
    symptoms: List[str] = Field(..., min_length=1, description="List of symptoms")
    age: Optional[int] = Field(default=None, ge=0, le=150)
    gender: Optional[str] = None
    medical_history: Optional[List[str]] = None


class DiseasePredictionOutput(BaseModel):
    success: bool = True
    diseases: List[PredictionResult]
    recommendations: List[str]
    urgency_level: str = Field(..., description="low, medium, high, critical")
    specialist_referral: Optional[str] = None


class HealthInsightsInput(BaseModel):
    patient_id: int
    health_data: Dict[str, Any]
    time_range: Optional[str] = "30d"


class HealthInsightsOutput(BaseModel):
    success: bool = True
    risk_factors: List[Dict[str, Any]]
    trends: Dict[str, Any]
    recommendations: List[str]
    alerts: Optional[List[str]] = None
