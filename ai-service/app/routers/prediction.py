from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from app.schemas.prediction_schema import (
    PredictionInput, PredictionOutput, PredictionResult,
    DiseasePredictionInput, DiseasePredictionOutput,
    HealthInsightsInput, HealthInsightsOutput
)
from app.services.ml_service import MLService

router = APIRouter()
ml_service = MLService()


@router.post("/disease", response_model=DiseasePredictionOutput)
async def predict_disease(input_data: DiseasePredictionInput):
    """Predict possible diseases based on symptoms"""
    try:
        result = ml_service.predict_disease(
            symptoms=input_data.symptoms,
            age=input_data.age,
            gender=input_data.gender,
            medical_history=input_data.medical_history
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/general", response_model=PredictionOutput)
async def general_prediction(input_data: PredictionInput):
    """General prediction endpoint for various prediction types"""
    try:
        if input_data.prediction_type == "disease_prediction":
            result = ml_service.predict_disease(
                symptoms=input_data.symptoms or [],
                age=input_data.patient_data.get("age") if input_data.patient_data else None,
                gender=input_data.patient_data.get("gender") if input_data.patient_data else None
            )
            return PredictionOutput(
                success=True,
                prediction_type=input_data.prediction_type,
                predictions=[
                    PredictionResult(
                        condition=d.condition,
                        probability=d.probability,
                        description=d.description,
                        severity=d.severity
                    ) for d in result.diseases
                ],
                recommendations=result.recommendations,
                severity=result.urgency_level
            )
        else:
            return PredictionOutput(
                success=False,
                prediction_type=input_data.prediction_type,
                error_message=f"Unknown prediction type: {input_data.prediction_type}"
            )
    except Exception as e:
        return PredictionOutput(
            success=False,
            prediction_type=input_data.prediction_type,
            error_message=str(e)
        )


@router.post("/insights", response_model=HealthInsightsOutput)
async def get_health_insights(input_data: HealthInsightsInput):
    """Get personalized health insights based on patient data"""
    try:
        result = ml_service.generate_health_insights(
            patient_id=input_data.patient_id,
            health_data=input_data.health_data,
            time_range=input_data.time_range
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/status")
async def get_models_status():
    """Check status of loaded ML models"""
    return ml_service.get_models_status()
