from typing import List, Dict, Any, Optional
import re
import logging

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """Extract features from various medical data types"""
    
    def __init__(self):
        self.symptom_features = self._load_symptom_features()
        self.body_systems = self._load_body_systems()
    
    def _load_symptom_features(self) -> Dict[str, Dict[str, Any]]:
        """Load symptom feature mappings"""
        return {
            "headache": {"system": "neurological", "severity_weight": 0.3, "urgency": 0.2},
            "fever": {"system": "general", "severity_weight": 0.4, "urgency": 0.4},
            "cough": {"system": "respiratory", "severity_weight": 0.3, "urgency": 0.2},
            "chest pain": {"system": "cardiovascular", "severity_weight": 0.8, "urgency": 0.9},
            "shortness of breath": {"system": "respiratory", "severity_weight": 0.7, "urgency": 0.8},
            "nausea": {"system": "gastrointestinal", "severity_weight": 0.3, "urgency": 0.2},
            "vomiting": {"system": "gastrointestinal", "severity_weight": 0.4, "urgency": 0.3},
            "dizziness": {"system": "neurological", "severity_weight": 0.5, "urgency": 0.4},
            "fatigue": {"system": "general", "severity_weight": 0.3, "urgency": 0.1},
            "abdominal pain": {"system": "gastrointestinal", "severity_weight": 0.5, "urgency": 0.5}
        }
    
    def _load_body_systems(self) -> List[str]:
        """Load body system categories"""
        return [
            "neurological",
            "cardiovascular",
            "respiratory",
            "gastrointestinal",
            "musculoskeletal",
            "dermatological",
            "endocrine",
            "immunological",
            "general"
        ]
    
    def extract_symptom_features(self, symptoms: List[str]) -> Dict[str, Any]:
        """Extract features from symptom list"""
        features = {
            "num_symptoms": len(symptoms),
            "systems_affected": set(),
            "max_severity": 0.0,
            "max_urgency": 0.0,
            "symptom_vector": [],
            "system_counts": {system: 0 for system in self.body_systems}
        }
        
        for symptom in symptoms:
            symptom_lower = symptom.lower()
            
            # Find matching symptom feature
            for known_symptom, feature_data in self.symptom_features.items():
                if known_symptom in symptom_lower or symptom_lower in known_symptom:
                    system = feature_data["system"]
                    features["systems_affected"].add(system)
                    features["system_counts"][system] += 1
                    features["max_severity"] = max(features["max_severity"], feature_data["severity_weight"])
                    features["max_urgency"] = max(features["max_urgency"], feature_data["urgency"])
                    features["symptom_vector"].append(feature_data["severity_weight"])
                    break
            else:
                # Unknown symptom, add default weight
                features["symptom_vector"].append(0.2)
        
        features["systems_affected"] = list(features["systems_affected"])
        features["num_systems"] = len(features["systems_affected"])
        
        return features
    
    def extract_vital_features(self, vitals: Dict[str, float]) -> Dict[str, Any]:
        """Extract features from vital signs"""
        features = {
            "abnormal_vitals": [],
            "vital_urgency": 0.0,
            "overall_status": "normal"
        }
        
        # Normal ranges
        normal_ranges = {
            "temperature": (97.0, 99.5),
            "heart_rate": (60, 100),
            "blood_pressure_systolic": (90, 120),
            "blood_pressure_diastolic": (60, 80),
            "respiratory_rate": (12, 20),
            "oxygen_saturation": (95, 100)
        }
        
        urgency_scores = []
        
        for vital, value in vitals.items():
            if vital in normal_ranges:
                low, high = normal_ranges[vital]
                
                if value < low:
                    deviation = (low - value) / low
                    features["abnormal_vitals"].append({
                        "vital": vital,
                        "value": value,
                        "status": "low",
                        "deviation": deviation
                    })
                    urgency_scores.append(min(deviation * 2, 1.0))
                
                elif value > high:
                    deviation = (value - high) / high
                    features["abnormal_vitals"].append({
                        "vital": vital,
                        "value": value,
                        "status": "high",
                        "deviation": deviation
                    })
                    urgency_scores.append(min(deviation * 2, 1.0))
        
        if urgency_scores:
            features["vital_urgency"] = max(urgency_scores)
            if features["vital_urgency"] > 0.5:
                features["overall_status"] = "critical"
            elif features["vital_urgency"] > 0.2:
                features["overall_status"] = "concerning"
        
        return features
    
    def extract_text_features(self, text: str) -> Dict[str, Any]:
        """Extract features from medical text"""
        features = {
            "word_count": 0,
            "sentence_count": 0,
            "has_negation": False,
            "sentiment_indicators": [],
            "medical_terms": []
        }
        
        if not text:
            return features
        
        # Basic counts
        words = text.split()
        features["word_count"] = len(words)
        features["sentence_count"] = text.count('.') + text.count('!') + text.count('?')
        
        # Check for negation
        negation_words = ["no", "not", "none", "never", "without", "absent"]
        features["has_negation"] = any(neg in text.lower() for neg in negation_words)
        
        # Sentiment indicators
        positive_words = ["normal", "good", "improved", "stable", "resolved"]
        negative_words = ["abnormal", "severe", "worsening", "critical", "urgent"]
        
        text_lower = text.lower()
        for word in positive_words:
            if word in text_lower:
                features["sentiment_indicators"].append(("positive", word))
        
        for word in negative_words:
            if word in text_lower:
                features["sentiment_indicators"].append(("negative", word))
        
        # Extract medical terms (simplified pattern matching)
        medical_patterns = [
            r'\b\d+\.?\d*\s*(?:mg|ml|mmol|mmHg|bpm|%)\b',
            r'\b(?:diagnosis|prognosis|treatment|medication)\b'
        ]
        
        for pattern in medical_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            features["medical_terms"].extend(matches)
        
        return features
    
    def combine_features(self, symptom_features: Dict, vital_features: Dict, 
                         text_features: Dict) -> Dict[str, Any]:
        """Combine all features into a unified feature set"""
        combined = {
            "symptom": symptom_features,
            "vitals": vital_features,
            "text": text_features,
            "overall_urgency": max(
                symptom_features.get("max_urgency", 0),
                vital_features.get("vital_urgency", 0)
            ),
            "complexity_score": 0.0
        }
        
        # Calculate complexity score
        complexity = 0.0
        complexity += symptom_features.get("num_symptoms", 0) * 0.1
        complexity += symptom_features.get("num_systems", 0) * 0.15
        complexity += len(vital_features.get("abnormal_vitals", [])) * 0.2
        
        combined["complexity_score"] = min(complexity, 1.0)
        
        return combined
