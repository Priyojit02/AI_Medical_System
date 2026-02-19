from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

router = APIRouter()


class DrugInteractionInput(BaseModel):
    medications: List[str]
    new_medication: Optional[str] = None


class DrugInteraction(BaseModel):
    drug1: str
    drug2: str
    interaction_type: str
    severity: str  # mild, moderate, severe, contraindicated
    description: str
    recommendation: str
    evidence_level: str


class DrugInteractionOutput(BaseModel):
    success: bool = True
    total_medications: int
    interactions_found: int
    interactions: List[DrugInteraction]
    safe_to_combine: bool
    overall_risk: str
    recommendations: List[str]


# Drug interaction database (simplified - use a real database in production)
DRUG_INTERACTIONS = {
    ("aspirin", "warfarin"): {
        "interaction_type": "Increased bleeding risk",
        "severity": "severe",
        "description": "Both medications affect blood clotting. Combined use significantly increases risk of bleeding.",
        "recommendation": "Avoid combination or use with close medical supervision. Monitor for signs of bleeding.",
        "evidence_level": "high"
    },
    ("aspirin", "ibuprofen"): {
        "interaction_type": "Reduced aspirin efficacy",
        "severity": "moderate",
        "description": "Ibuprofen may interfere with aspirin's cardioprotective effects when taken together.",
        "recommendation": "Take aspirin at least 30 minutes before ibuprofen or 8 hours after.",
        "evidence_level": "high"
    },
    ("lisinopril", "potassium"): {
        "interaction_type": "Hyperkalemia risk",
        "severity": "moderate",
        "description": "ACE inhibitors like lisinopril can increase potassium levels. Combined with potassium supplements, this may cause dangerous elevation.",
        "recommendation": "Monitor potassium levels regularly. May need to reduce or avoid potassium supplements.",
        "evidence_level": "high"
    },
    ("metformin", "alcohol"): {
        "interaction_type": "Lactic acidosis risk",
        "severity": "moderate",
        "description": "Alcohol can increase the risk of lactic acidosis, a rare but serious side effect of metformin.",
        "recommendation": "Limit alcohol consumption while taking metformin.",
        "evidence_level": "moderate"
    },
    ("simvastatin", "grapefruit"): {
        "interaction_type": "Increased statin levels",
        "severity": "moderate",
        "description": "Grapefruit can increase the concentration of simvastatin in the blood, increasing risk of side effects.",
        "recommendation": "Avoid grapefruit and grapefruit juice while taking simvastatin.",
        "evidence_level": "high"
    },
    ("ssri", "maoi"): {
        "interaction_type": "Serotonin syndrome",
        "severity": "contraindicated",
        "description": "Combination can cause potentially life-threatening serotonin syndrome.",
        "recommendation": "Do not combine. Allow adequate washout period when switching between these medications.",
        "evidence_level": "high"
    },
    ("methotrexate", "nsaid"): {
        "interaction_type": "Increased methotrexate toxicity",
        "severity": "severe",
        "description": "NSAIDs can reduce renal clearance of methotrexate, leading to toxic levels.",
        "recommendation": "Avoid NSAIDs or use with extreme caution under medical supervision.",
        "evidence_level": "high"
    },
}


@router.post("/interactions", response_model=DrugInteractionOutput)
async def check_interactions(input_data: DrugInteractionInput):
    """Check for drug-drug interactions"""
    try:
        medications = [m.lower() for m in input_data.medications]
        if input_data.new_medication:
            medications.append(input_data.new_medication.lower())
        
        interactions = []
        
        # Check all combinations
        for i in range(len(medications)):
            for j in range(i + 1, len(medications)):
                drug1, drug2 = medications[i], medications[j]
                
                # Check both orderings
                interaction = None
                if (drug1, drug2) in DRUG_INTERACTIONS:
                    interaction = DRUG_INTERACTIONS[(drug1, drug2)]
                elif (drug2, drug1) in DRUG_INTERACTIONS:
                    interaction = DRUG_INTERACTIONS[(drug2, drug1)]
                
                # Check for partial matches (drug class interactions)
                if not interaction:
                    interaction = _check_drug_class_interaction(drug1, drug2)
                
                if interaction:
                    interactions.append(DrugInteraction(
                        drug1=drug1.capitalize(),
                        drug2=drug2.capitalize(),
                        interaction_type=interaction["interaction_type"],
                        severity=interaction["severity"],
                        description=interaction["description"],
                        recommendation=interaction["recommendation"],
                        evidence_level=interaction["evidence_level"]
                    ))
        
        # Determine overall risk
        safe_to_combine = True
        overall_risk = "low"
        
        if any(i.severity == "contraindicated" for i in interactions):
            safe_to_combine = False
            overall_risk = "contraindicated"
        elif any(i.severity == "severe" for i in interactions):
            safe_to_combine = False
            overall_risk = "high"
        elif any(i.severity == "moderate" for i in interactions):
            overall_risk = "moderate"
        elif interactions:
            overall_risk = "low"
        
        # Generate recommendations
        recommendations = _generate_recommendations(interactions)
        
        return DrugInteractionOutput(
            success=True,
            total_medications=len(medications),
            interactions_found=len(interactions),
            interactions=interactions,
            safe_to_combine=safe_to_combine,
            overall_risk=overall_risk,
            recommendations=recommendations
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/check/{drug1}/{drug2}")
async def check_two_drugs(drug1: str, drug2: str):
    """Quick check for interaction between two specific drugs"""
    result = await check_interactions(DrugInteractionInput(medications=[drug1, drug2]))
    
    if result.interactions:
        return {
            "has_interaction": True,
            "interaction": result.interactions[0].dict(),
            "safe_to_combine": result.safe_to_combine
        }
    
    return {
        "has_interaction": False,
        "message": f"No known interaction between {drug1} and {drug2}",
        "safe_to_combine": True
    }


def _check_drug_class_interaction(drug1: str, drug2: str) -> Optional[Dict]:
    """Check for interactions based on drug classes"""
    
    # Drug class mappings
    nsaids = ["ibuprofen", "naproxen", "aspirin", "diclofenac", "celecoxib"]
    ssris = ["fluoxetine", "sertraline", "paroxetine", "citalopram", "escitalopram"]
    blood_thinners = ["warfarin", "heparin", "rivaroxaban", "apixaban", "dabigatran"]
    
    # NSAID + Blood thinner
    if (drug1 in nsaids and drug2 in blood_thinners) or (drug2 in nsaids and drug1 in blood_thinners):
        return {
            "interaction_type": "Increased bleeding risk",
            "severity": "moderate",
            "description": "NSAIDs combined with blood thinners increase the risk of bleeding.",
            "recommendation": "Use with caution. Consider alternative pain relief. Monitor for signs of bleeding.",
            "evidence_level": "high"
        }
    
    # Multiple NSAIDs
    if drug1 in nsaids and drug2 in nsaids:
        return {
            "interaction_type": "Increased GI and cardiovascular risk",
            "severity": "moderate",
            "description": "Using multiple NSAIDs increases risk of gastrointestinal bleeding and cardiovascular events.",
            "recommendation": "Avoid combining multiple NSAIDs. Use the lowest effective dose of one NSAID.",
            "evidence_level": "high"
        }
    
    return None


def _generate_recommendations(interactions: List[DrugInteraction]) -> List[str]:
    """Generate general recommendations based on interactions found"""
    recommendations = []
    
    if not interactions:
        recommendations.append("No significant interactions found between your medications.")
        recommendations.append("Always inform your healthcare provider about all medications you're taking.")
        return recommendations
    
    severe_count = sum(1 for i in interactions if i.severity in ["severe", "contraindicated"])
    
    if severe_count > 0:
        recommendations.append("⚠️ IMPORTANT: Severe interactions detected. Consult your healthcare provider immediately.")
    
    recommendations.append("Discuss these interactions with your doctor or pharmacist before taking these medications together.")
    recommendations.append("Never stop or change your medications without medical advice.")
    recommendations.append("Keep a list of all your medications and show it to every healthcare provider you see.")
    
    return recommendations
