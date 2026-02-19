from fastapi import APIRouter, HTTPException
from app.schemas.report_schema import (
    ReportInput, ReportOutput, ReportFinding,
    LabReportInput, LabReportOutput
)
from app.services.nlp_service import NLPService

router = APIRouter()
nlp_service = NLPService()


# Reference ranges for common lab values
LAB_REFERENCE_RANGES = {
    "glucose": {"min": 70, "max": 100, "unit": "mg/dL"},
    "hemoglobin": {"min": 12.0, "max": 17.5, "unit": "g/dL"},
    "wbc": {"min": 4500, "max": 11000, "unit": "/µL"},
    "platelets": {"min": 150000, "max": 400000, "unit": "/µL"},
    "cholesterol_total": {"min": 0, "max": 200, "unit": "mg/dL"},
    "cholesterol_ldl": {"min": 0, "max": 100, "unit": "mg/dL"},
    "cholesterol_hdl": {"min": 40, "max": 60, "unit": "mg/dL"},
    "triglycerides": {"min": 0, "max": 150, "unit": "mg/dL"},
    "creatinine": {"min": 0.7, "max": 1.3, "unit": "mg/dL"},
    "bun": {"min": 7, "max": 20, "unit": "mg/dL"},
    "sodium": {"min": 136, "max": 145, "unit": "mEq/L"},
    "potassium": {"min": 3.5, "max": 5.0, "unit": "mEq/L"},
    "tsh": {"min": 0.4, "max": 4.0, "unit": "mIU/L"},
}


@router.post("/analyze", response_model=ReportOutput)
async def analyze_report(input_data: ReportInput):
    """Analyze medical report text and extract findings"""
    try:
        # Use NLP service to analyze the report
        analysis = nlp_service.analyze_medical_report(
            report_text=input_data.report_text,
            report_type=input_data.report_type
        )
        
        findings = []
        for finding in analysis["findings"]:
            findings.append(ReportFinding(
                finding=finding["text"],
                category=finding["category"],
                significance=finding["significance"],
                value=finding.get("value"),
                reference_range=finding.get("reference_range"),
                interpretation=finding["interpretation"]
            ))
        
        return ReportOutput(
            success=True,
            report_type=input_data.report_type,
            summary=analysis["summary"],
            findings=findings,
            abnormal_values=analysis.get("abnormal_values", []),
            recommendations=analysis["recommendations"],
            follow_up_needed=analysis["follow_up_needed"],
            urgency=analysis["urgency"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/lab", response_model=LabReportOutput)
async def analyze_lab_report(input_data: LabReportInput):
    """Analyze laboratory values and provide interpretation"""
    try:
        interpretations = []
        out_of_range = []
        potential_concerns = []
        
        for test_name, value in input_data.lab_values.items():
            ref = LAB_REFERENCE_RANGES.get(test_name.lower())
            
            if ref:
                status = "normal"
                interpretation = f"{test_name}: {value} {ref['unit']} - Within normal range"
                
                if value < ref["min"]:
                    status = "low"
                    interpretation = f"{test_name}: {value} {ref['unit']} - Below normal range (ref: {ref['min']}-{ref['max']})"
                    out_of_range.append(f"{test_name} is low")
                    potential_concerns.append(_get_low_value_concern(test_name))
                elif value > ref["max"]:
                    status = "high"
                    interpretation = f"{test_name}: {value} {ref['unit']} - Above normal range (ref: {ref['min']}-{ref['max']})"
                    out_of_range.append(f"{test_name} is high")
                    potential_concerns.append(_get_high_value_concern(test_name))
                
                interpretations.append({
                    "test": test_name,
                    "value": value,
                    "unit": ref["unit"],
                    "status": status,
                    "reference_range": f"{ref['min']}-{ref['max']}",
                    "interpretation": interpretation
                })
            else:
                interpretations.append({
                    "test": test_name,
                    "value": value,
                    "status": "unknown",
                    "interpretation": f"{test_name}: {value} - Reference range not available"
                })
        
        lifestyle_recommendations = _generate_lifestyle_recommendations(out_of_range)
        
        return LabReportOutput(
            success=True,
            interpretations=interpretations,
            out_of_range=out_of_range,
            potential_concerns=list(set(potential_concerns)),
            lifestyle_recommendations=lifestyle_recommendations
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _get_low_value_concern(test_name: str) -> str:
    """Get potential concern for low lab values"""
    concerns = {
        "hemoglobin": "Possible anemia - may indicate iron deficiency or other conditions",
        "glucose": "Hypoglycemia - monitor for symptoms like shakiness, confusion",
        "wbc": "Low white blood cell count - may indicate immune system issues",
        "platelets": "Thrombocytopenia - increased bleeding risk",
        "sodium": "Hyponatremia - may cause confusion, nausea",
        "potassium": "Hypokalemia - may affect heart rhythm",
    }
    return concerns.get(test_name.lower(), "Abnormal value requires evaluation")


def _get_high_value_concern(test_name: str) -> str:
    """Get potential concern for high lab values"""
    concerns = {
        "glucose": "Elevated blood sugar - may indicate diabetes or prediabetes",
        "cholesterol_total": "High cholesterol - cardiovascular risk factor",
        "cholesterol_ldl": "High LDL cholesterol - cardiovascular risk factor",
        "triglycerides": "Elevated triglycerides - cardiovascular risk factor",
        "creatinine": "Elevated creatinine - may indicate kidney function issues",
        "wbc": "Elevated white blood cell count - may indicate infection or inflammation",
        "tsh": "Elevated TSH - may indicate hypothyroidism",
    }
    return concerns.get(test_name.lower(), "Abnormal value requires evaluation")


def _generate_lifestyle_recommendations(abnormal_values: list) -> list:
    """Generate lifestyle recommendations based on abnormal values"""
    recommendations = []
    
    if any("cholesterol" in v.lower() or "triglyceride" in v.lower() for v in abnormal_values):
        recommendations.extend([
            "Consider a heart-healthy diet low in saturated fats",
            "Increase physical activity to at least 150 minutes per week",
            "Limit alcohol consumption"
        ])
    
    if any("glucose" in v.lower() for v in abnormal_values):
        recommendations.extend([
            "Monitor carbohydrate intake",
            "Regular exercise can help manage blood sugar levels",
            "Consider consulting with a nutritionist"
        ])
    
    if any("hemoglobin" in v.lower() for v in abnormal_values):
        recommendations.extend([
            "Include iron-rich foods in your diet",
            "Vitamin C can help with iron absorption",
            "Consider iron supplementation after consulting your doctor"
        ])
    
    if not recommendations:
        recommendations.append("Maintain a balanced diet and regular exercise routine")
    
    return recommendations
