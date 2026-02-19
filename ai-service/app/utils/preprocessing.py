from typing import List, Dict, Any, Optional
import numpy as np
import logging

logger = logging.getLogger(__name__)


def normalize_data(data: List[float], min_val: float = 0.0, max_val: float = 1.0) -> List[float]:
    """Normalize data to a given range"""
    if not data:
        return []
    
    arr = np.array(data)
    data_min = arr.min()
    data_max = arr.max()
    
    if data_max - data_min == 0:
        return [min_val] * len(data)
    
    normalized = (arr - data_min) / (data_max - data_min)
    scaled = normalized * (max_val - min_val) + min_val
    
    return scaled.tolist()


def standardize_data(data: List[float]) -> List[float]:
    """Standardize data (z-score normalization)"""
    if not data:
        return []
    
    arr = np.array(data)
    mean = arr.mean()
    std = arr.std()
    
    if std == 0:
        return [0.0] * len(data)
    
    return ((arr - mean) / std).tolist()


def clean_text(text: str) -> str:
    """Clean and normalize text input"""
    if not text:
        return ""
    
    # Remove extra whitespace
    cleaned = " ".join(text.split())
    
    # Remove special characters (keep alphanumeric and basic punctuation)
    import re
    cleaned = re.sub(r'[^\w\s.,;:!?\'-]', '', cleaned)
    
    return cleaned.strip()


def tokenize_symptoms(symptoms: List[str]) -> List[str]:
    """Tokenize and normalize symptom descriptions"""
    normalized = []
    
    for symptom in symptoms:
        # Clean and lowercase
        s = clean_text(symptom).lower()
        
        # Split compound symptoms
        if " and " in s:
            normalized.extend(s.split(" and "))
        elif ", " in s:
            normalized.extend(s.split(", "))
        else:
            normalized.append(s)
    
    # Remove duplicates while preserving order
    seen = set()
    result = []
    for s in normalized:
        s = s.strip()
        if s and s not in seen:
            seen.add(s)
            result.append(s)
    
    return result


def encode_categorical(value: str, categories: List[str]) -> List[int]:
    """One-hot encode a categorical value"""
    encoding = [0] * len(categories)
    
    if value in categories:
        index = categories.index(value)
        encoding[index] = 1
    
    return encoding


def preprocess_patient_data(patient_data: Dict[str, Any]) -> Dict[str, Any]:
    """Preprocess patient data for ML model input"""
    processed = {}
    
    # Age normalization (assume 0-120 range)
    if "age" in patient_data:
        processed["age_normalized"] = patient_data["age"] / 120.0
    
    # Gender encoding
    if "gender" in patient_data:
        gender_map = {"male": 0, "female": 1, "other": 0.5}
        processed["gender_encoded"] = gender_map.get(patient_data["gender"].lower(), 0.5)
    
    # Symptom preprocessing
    if "symptoms" in patient_data:
        processed["symptoms_tokenized"] = tokenize_symptoms(patient_data["symptoms"])
    
    # Vital signs normalization
    vital_ranges = {
        "temperature": (95.0, 105.0),
        "heart_rate": (40, 200),
        "blood_pressure_systolic": (70, 200),
        "blood_pressure_diastolic": (40, 130),
        "respiratory_rate": (8, 40)
    }
    
    for vital, (min_val, max_val) in vital_ranges.items():
        if vital in patient_data:
            value = patient_data[vital]
            processed[f"{vital}_normalized"] = (value - min_val) / (max_val - min_val)
    
    return processed


def validate_input_data(data: Dict[str, Any], required_fields: List[str]) -> Dict[str, Any]:
    """Validate input data and return validation result"""
    missing_fields = []
    invalid_fields = []
    
    for field in required_fields:
        if field not in data:
            missing_fields.append(field)
        elif data[field] is None or data[field] == "":
            invalid_fields.append(field)
    
    return {
        "is_valid": len(missing_fields) == 0 and len(invalid_fields) == 0,
        "missing_fields": missing_fields,
        "invalid_fields": invalid_fields
    }
