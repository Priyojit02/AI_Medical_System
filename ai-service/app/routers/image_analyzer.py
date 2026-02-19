from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import base64
from app.services.image_service import ImageService

router = APIRouter()
image_service = ImageService()


class ImageAnalysisInput(BaseModel):
    image_base64: str
    image_type: str = "xray"  # xray, ct, mri, ultrasound
    body_region: Optional[str] = None
    clinical_context: Optional[str] = None


class ImageFinding(BaseModel):
    finding: str
    location: Optional[str] = None
    confidence: float
    severity: str
    description: str


class ImageAnalysisOutput(BaseModel):
    success: bool = True
    image_type: str
    findings: List[ImageFinding]
    overall_assessment: str
    abnormalities_detected: bool
    recommendations: List[str]
    confidence_score: float
    requires_follow_up: bool


@router.post("/analyze", response_model=ImageAnalysisOutput)
async def analyze_image(input_data: ImageAnalysisInput):
    """Analyze medical image (X-ray, CT, MRI, etc.)"""
    try:
        # Decode base64 image
        try:
            image_data = base64.b64decode(input_data.image_base64)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid base64 image data")
        
        # Analyze image using image service
        result = image_service.analyze_medical_image(
            image_data=image_data,
            image_type=input_data.image_type,
            body_region=input_data.body_region
        )
        
        findings = [
            ImageFinding(
                finding=f["finding"],
                location=f.get("location"),
                confidence=f["confidence"],
                severity=f["severity"],
                description=f["description"]
            )
            for f in result["findings"]
        ]
        
        return ImageAnalysisOutput(
            success=True,
            image_type=input_data.image_type,
            findings=findings,
            overall_assessment=result["assessment"],
            abnormalities_detected=result["has_abnormalities"],
            recommendations=result["recommendations"],
            confidence_score=result["overall_confidence"],
            requires_follow_up=result["requires_follow_up"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_and_analyze(
    file: UploadFile = File(...),
    image_type: str = "xray",
    body_region: Optional[str] = None
):
    """Upload and analyze a medical image file"""
    try:
        # Validate file type
        allowed_types = ["image/jpeg", "image/png", "image/dicom"]
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"File type {file.content_type} not supported"
            )
        
        # Read file content
        image_data = await file.read()
        
        # Analyze image
        result = image_service.analyze_medical_image(
            image_data=image_data,
            image_type=image_type,
            body_region=body_region
        )
        
        findings = [
            ImageFinding(
                finding=f["finding"],
                location=f.get("location"),
                confidence=f["confidence"],
                severity=f["severity"],
                description=f["description"]
            )
            for f in result["findings"]
        ]
        
        return ImageAnalysisOutput(
            success=True,
            image_type=image_type,
            findings=findings,
            overall_assessment=result["assessment"],
            abnormalities_detected=result["has_abnormalities"],
            recommendations=result["recommendations"],
            confidence_score=result["overall_confidence"],
            requires_follow_up=result["requires_follow_up"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-types")
async def get_supported_image_types():
    """Get list of supported medical image types"""
    return {
        "image_types": [
            {"type": "xray", "description": "X-Ray images", "body_regions": ["chest", "spine", "limbs", "skull"]},
            {"type": "ct", "description": "CT Scan images", "body_regions": ["head", "chest", "abdomen", "pelvis"]},
            {"type": "mri", "description": "MRI images", "body_regions": ["brain", "spine", "joints", "abdomen"]},
            {"type": "ultrasound", "description": "Ultrasound images", "body_regions": ["abdomen", "pelvic", "cardiac"]},
        ],
        "supported_formats": ["JPEG", "PNG", "DICOM"]
    }
