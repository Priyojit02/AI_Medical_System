from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ReportInput(BaseModel):
    report_text: str = Field(..., min_length=10, description="Medical report text to analyze")
    report_type: Optional[str] = Field(default="general", description="Type of report: lab, imaging, pathology, etc.")
    patient_context: Optional[Dict[str, Any]] = None


class ReportFinding(BaseModel):
    finding: str
    category: str
    significance: str  # normal, abnormal, critical
    value: Optional[str] = None
    reference_range: Optional[str] = None
    interpretation: str


class ReportOutput(BaseModel):
    success: bool = True
    report_type: str
    summary: str
    findings: List[ReportFinding]
    abnormal_values: List[Dict[str, Any]]
    recommendations: List[str]
    follow_up_needed: bool
    urgency: str


class LabReportInput(BaseModel):
    lab_values: Dict[str, float]
    test_type: str
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None


class LabReportOutput(BaseModel):
    success: bool = True
    interpretations: List[Dict[str, Any]]
    out_of_range: List[str]
    potential_concerns: List[str]
    lifestyle_recommendations: List[str]
