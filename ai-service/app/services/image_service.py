from typing import Dict, Any, List, Optional
import logging
import io

logger = logging.getLogger(__name__)


class ImageService:
    """Service for medical image analysis"""
    
    def __init__(self):
        self.model_loaded = False
        self.xray_model = None
        
        # Simulated findings database
        self.common_findings = {
            "xray": {
                "chest": [
                    {"finding": "Clear lung fields", "severity": "normal", "description": "No acute pulmonary disease identified"},
                    {"finding": "Normal cardiac silhouette", "severity": "normal", "description": "Heart size within normal limits"},
                    {"finding": "No pleural effusion", "severity": "normal", "description": "No fluid accumulation around the lungs"},
                ],
                "spine": [
                    {"finding": "Normal vertebral alignment", "severity": "normal", "description": "Spine alignment is within normal limits"},
                    {"finding": "Disc spaces preserved", "severity": "normal", "description": "Intervertebral disc heights are maintained"},
                ]
            },
            "ct": {
                "head": [
                    {"finding": "No acute intracranial hemorrhage", "severity": "normal", "description": "No bleeding detected"},
                    {"finding": "No mass effect", "severity": "normal", "description": "No abnormal mass lesion identified"},
                ],
                "abdomen": [
                    {"finding": "Liver normal in size and attenuation", "severity": "normal", "description": "No hepatic abnormality"},
                    {"finding": "No free fluid", "severity": "normal", "description": "No ascites identified"},
                ]
            }
        }
    
    def analyze_medical_image(self, image_data: bytes, image_type: str, 
                              body_region: Optional[str] = None) -> Dict[str, Any]:
        """Analyze a medical image and return findings"""
        
        try:
            # Validate image
            if not self._validate_image(image_data):
                return self._error_response("Invalid image data")
            
            # Get appropriate findings based on image type and region
            findings = self._get_findings(image_type, body_region)
            
            # Calculate overall assessment
            has_abnormalities = any(f["severity"] != "normal" for f in findings)
            overall_confidence = 0.85 if findings else 0.5
            
            # Generate recommendations
            recommendations = self._generate_recommendations(findings, has_abnormalities)
            
            # Determine if follow-up is needed
            requires_follow_up = has_abnormalities or any(f["severity"] == "indeterminate" for f in findings)
            
            assessment = self._generate_assessment(image_type, body_region, findings, has_abnormalities)
            
            return {
                "findings": findings,
                "assessment": assessment,
                "has_abnormalities": has_abnormalities,
                "recommendations": recommendations,
                "overall_confidence": overall_confidence,
                "requires_follow_up": requires_follow_up
            }
            
        except Exception as e:
            logger.error(f"Image analysis error: {str(e)}")
            return self._error_response(str(e))
    
    def _validate_image(self, image_data: bytes) -> bool:
        """Validate image data"""
        if not image_data or len(image_data) < 100:
            return False
        
        # Check for common image headers
        headers = {
            b'\xff\xd8\xff': 'jpeg',
            b'\x89PNG': 'png',
            b'DICM': 'dicom'
        }
        
        for header in headers:
            if image_data[:len(header)] == header or header in image_data[:132]:
                return True
        
        # Allow any data for demo purposes
        return True
    
    def _get_findings(self, image_type: str, body_region: Optional[str]) -> List[Dict[str, Any]]:
        """Get findings based on image type and body region"""
        
        image_type = image_type.lower()
        body_region = body_region.lower() if body_region else "general"
        
        # Get type-specific findings
        type_findings = self.common_findings.get(image_type, {})
        region_findings = type_findings.get(body_region, [])
        
        if not region_findings:
            # Return generic findings
            region_findings = [
                {
                    "finding": "Image quality adequate for interpretation",
                    "severity": "normal",
                    "description": "Technical quality is sufficient for analysis"
                },
                {
                    "finding": "No obvious abnormalities detected",
                    "severity": "normal",
                    "description": "Preliminary analysis shows no significant findings"
                }
            ]
        
        # Add confidence and location to findings
        enhanced_findings = []
        for f in region_findings:
            enhanced_findings.append({
                "finding": f["finding"],
                "location": body_region or "not specified",
                "confidence": 0.85,
                "severity": f["severity"],
                "description": f["description"]
            })
        
        return enhanced_findings
    
    def _generate_recommendations(self, findings: List[Dict], has_abnormalities: bool) -> List[str]:
        """Generate recommendations based on findings"""
        recommendations = []
        
        if has_abnormalities:
            recommendations.append("Clinical correlation recommended")
            recommendations.append("Consider follow-up imaging if clinically indicated")
            recommendations.append("Discuss findings with ordering physician")
        else:
            recommendations.append("No immediate follow-up imaging required")
            recommendations.append("Continue routine screening as appropriate")
        
        recommendations.append("This AI analysis should be verified by a qualified radiologist")
        
        return recommendations
    
    def _generate_assessment(self, image_type: str, body_region: Optional[str],
                            findings: List[Dict], has_abnormalities: bool) -> str:
        """Generate overall assessment"""
        
        region_str = body_region or "unspecified region"
        type_str = image_type.upper()
        
        if has_abnormalities:
            abnormal_findings = [f["finding"] for f in findings if f["severity"] != "normal"]
            return f"{type_str} of {region_str}: Abnormal findings identified - {', '.join(abnormal_findings)}. Clinical correlation and possible follow-up recommended."
        else:
            return f"{type_str} of {region_str}: No significant abnormalities detected. Findings are within normal limits."
    
    def _error_response(self, message: str) -> Dict[str, Any]:
        """Generate error response"""
        return {
            "findings": [],
            "assessment": f"Analysis could not be completed: {message}",
            "has_abnormalities": False,
            "recommendations": ["Please resubmit image or contact support"],
            "overall_confidence": 0.0,
            "requires_follow_up": True
        }
