from typing import Dict, Any, List
import re
import logging

logger = logging.getLogger(__name__)


class NLPService:
    """Service for Natural Language Processing of medical texts"""
    
    def __init__(self):
        self.medical_terms = {
            "normal": ["normal", "within normal limits", "unremarkable", "no abnormality", "negative"],
            "abnormal": ["abnormal", "elevated", "decreased", "positive", "detected", "present"],
            "critical": ["critical", "urgent", "immediate", "severe", "emergency"]
        }
        
        self.report_patterns = {
            "lab_value": r'(\w+(?:\s+\w+)?)\s*[:=]\s*(\d+\.?\d*)\s*(\w+/?\w*)?',
            "finding": r'(?:finding|impression|conclusion|diagnosis)[:.]?\s*(.+?)(?:\.|$)',
            "recommendation": r'(?:recommend|suggest|advise)[:.]?\s*(.+?)(?:\.|$)'
        }
    
    def analyze_medical_report(self, report_text: str, report_type: str = "general") -> Dict[str, Any]:
        """Analyze medical report text and extract findings"""
        
        findings = []
        abnormal_values = []
        recommendations = []
        
        # Clean and normalize text
        text = report_text.strip()
        text_lower = text.lower()
        
        # Extract lab values
        lab_matches = re.findall(self.report_patterns["lab_value"], text, re.IGNORECASE)
        for match in lab_matches:
            test_name, value, unit = match
            finding = self._interpret_lab_value(test_name.strip(), float(value), unit.strip() if unit else "")
            findings.append(finding)
            if finding["significance"] != "normal":
                abnormal_values.append({
                    "test": test_name,
                    "value": value,
                    "unit": unit,
                    "status": finding["significance"]
                })
        
        # Extract textual findings
        finding_matches = re.findall(self.report_patterns["finding"], text, re.IGNORECASE)
        for match in finding_matches:
            finding_text = match.strip()
            significance = self._determine_significance(finding_text)
            findings.append({
                "text": finding_text,
                "category": "clinical_finding",
                "significance": significance,
                "interpretation": f"Clinical finding: {finding_text}"
            })
        
        # Extract recommendations
        rec_matches = re.findall(self.report_patterns["recommendation"], text, re.IGNORECASE)
        recommendations.extend([r.strip() for r in rec_matches])
        
        # Add default recommendations based on findings
        if abnormal_values:
            recommendations.append("Follow up with your healthcare provider regarding abnormal values")
        
        # Generate summary
        summary = self._generate_summary(findings, abnormal_values)
        
        # Determine urgency
        urgency = "low"
        if any(f["significance"] == "critical" for f in findings):
            urgency = "urgent"
        elif any(f["significance"] == "abnormal" for f in findings):
            urgency = "moderate"
        
        return {
            "summary": summary,
            "findings": findings,
            "abnormal_values": abnormal_values,
            "recommendations": recommendations if recommendations else ["Continue routine monitoring"],
            "follow_up_needed": len(abnormal_values) > 0,
            "urgency": urgency
        }
    
    def extract_medical_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract medical entities from text"""
        entities = {
            "symptoms": [],
            "diagnoses": [],
            "medications": [],
            "procedures": [],
            "body_parts": []
        }
        
        # Common medical terms (simplified - use NER model in production)
        symptom_keywords = ["pain", "ache", "fever", "cough", "fatigue", "nausea", "dizziness"]
        medication_keywords = ["mg", "tablet", "capsule", "dose", "prescribed"]
        
        text_lower = text.lower()
        words = text_lower.split()
        
        for i, word in enumerate(words):
            if any(sk in word for sk in symptom_keywords):
                # Get context (previous word + current)
                start = max(0, i - 1)
                context = " ".join(words[start:i + 1])
                entities["symptoms"].append(context)
            
            if any(mk in word for mk in medication_keywords):
                start = max(0, i - 2)
                end = min(len(words), i + 2)
                context = " ".join(words[start:end])
                entities["medications"].append(context)
        
        return entities
    
    def summarize_text(self, text: str, max_sentences: int = 3) -> str:
        """Summarize medical text"""
        sentences = text.split('.')
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) <= max_sentences:
            return text
        
        # Score sentences by importance (simplified)
        important_keywords = ["diagnosis", "finding", "conclusion", "recommend", "important", "significant"]
        scored = []
        
        for sentence in sentences:
            score = sum(1 for kw in important_keywords if kw in sentence.lower())
            scored.append((sentence, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        top_sentences = [s[0] for s in scored[:max_sentences]]
        
        return ". ".join(top_sentences) + "."
    
    def _interpret_lab_value(self, test_name: str, value: float, unit: str) -> Dict[str, Any]:
        """Interpret a lab value"""
        # Reference ranges (simplified)
        reference_ranges = {
            "glucose": (70, 100),
            "hemoglobin": (12.0, 17.5),
            "wbc": (4500, 11000),
            "cholesterol": (0, 200),
            "creatinine": (0.7, 1.3)
        }
        
        test_lower = test_name.lower()
        significance = "normal"
        interpretation = f"{test_name}: {value} {unit}"
        ref_range = None
        
        for ref_name, (low, high) in reference_ranges.items():
            if ref_name in test_lower:
                ref_range = f"{low}-{high}"
                if value < low:
                    significance = "abnormal"
                    interpretation = f"{test_name} is below normal range ({ref_range})"
                elif value > high:
                    significance = "abnormal"
                    interpretation = f"{test_name} is above normal range ({ref_range})"
                else:
                    interpretation = f"{test_name} is within normal range ({ref_range})"
                break
        
        return {
            "text": f"{test_name}: {value} {unit}",
            "category": "lab_value",
            "significance": significance,
            "value": str(value),
            "reference_range": ref_range,
            "interpretation": interpretation
        }
    
    def _determine_significance(self, text: str) -> str:
        """Determine significance of a finding"""
        text_lower = text.lower()
        
        for term in self.medical_terms["critical"]:
            if term in text_lower:
                return "critical"
        
        for term in self.medical_terms["abnormal"]:
            if term in text_lower:
                return "abnormal"
        
        for term in self.medical_terms["normal"]:
            if term in text_lower:
                return "normal"
        
        return "undetermined"
    
    def _generate_summary(self, findings: List[Dict], abnormal_values: List[Dict]) -> str:
        """Generate summary from findings"""
        
        total = len(findings)
        abnormal_count = len(abnormal_values)
        
        if total == 0:
            return "No specific findings identified in the report."
        
        if abnormal_count == 0:
            return f"Report analysis complete. All {total} findings are within normal limits."
        
        return f"Report analysis identified {total} findings, of which {abnormal_count} require attention. Please review the detailed findings below."
