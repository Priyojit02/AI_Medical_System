from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
from datetime import datetime

router = APIRouter()


class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None
    patient_id: Optional[int] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    success: bool = True
    session_id: str
    response: str
    suggestions: Optional[List[str]] = None
    requires_action: bool = False
    action_type: Optional[str] = None
    confidence: float


# In-memory session storage (use Redis in production)
chat_sessions: Dict[str, List[Dict]] = {}

# Medical knowledge base for common queries
MEDICAL_RESPONSES = {
    "headache": {
        "response": "I understand you're experiencing headaches. There are several types of headaches including tension headaches, migraines, and cluster headaches. Can you tell me more about your symptoms? For instance: Where is the pain located? How long does it last? Is it accompanied by other symptoms like nausea or sensitivity to light?",
        "suggestions": ["Tell me about the pain location", "How long have you had this headache?", "Any other symptoms?"]
    },
    "fever": {
        "response": "A fever is often a sign that your body is fighting an infection. It's important to monitor your temperature and stay hydrated. If your fever is above 103°F (39.4°C), or has lasted more than 3 days, you should consult a healthcare provider. Are you experiencing any other symptoms along with the fever?",
        "suggestions": ["What is your temperature?", "How long have you had the fever?", "Any other symptoms?"]
    },
    "cold": {
        "response": "Common cold symptoms typically include runny nose, sneezing, sore throat, and mild body aches. Rest, fluids, and over-the-counter medications can help. Symptoms usually resolve within 7-10 days. Would you like some home remedy suggestions?",
        "suggestions": ["What are the best home remedies?", "When should I see a doctor?", "Can you suggest any medications?"]
    },
    "appointment": {
        "response": "I can help you with appointment information. You can book an appointment through our platform by selecting a doctor and choosing an available time slot. Would you like me to guide you through the process?",
        "suggestions": ["Show me available doctors", "How do I book an appointment?", "What specialties are available?"]
    },
}


@router.post("/message", response_model=ChatResponse)
async def chat_message(chat_input: ChatMessage):
    """Process a chat message and return AI response"""
    try:
        # Generate or use existing session ID
        session_id = chat_input.session_id or str(uuid.uuid4())
        
        # Initialize session if new
        if session_id not in chat_sessions:
            chat_sessions[session_id] = []
        
        # Store user message
        chat_sessions[session_id].append({
            "role": "user",
            "content": chat_input.message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Generate response
        response_data = _generate_response(
            chat_input.message, 
            chat_sessions[session_id],
            chat_input.patient_id
        )
        
        # Store assistant response
        chat_sessions[session_id].append({
            "role": "assistant",
            "content": response_data["response"],
            "timestamp": datetime.now().isoformat()
        })
        
        return ChatResponse(
            success=True,
            session_id=session_id,
            response=response_data["response"],
            suggestions=response_data.get("suggestions"),
            requires_action=response_data.get("requires_action", False),
            action_type=response_data.get("action_type"),
            confidence=response_data.get("confidence", 0.85)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "messages": chat_sessions[session_id]
    }


@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear chat session"""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    return {"message": "Session cleared"}


@router.get("/suggestions")
async def get_suggestions():
    """Get common chat suggestions"""
    return {
        "suggestions": [
            "I have a headache",
            "What should I do for a fever?",
            "How do I book an appointment?",
            "I need to see a specialist",
            "What are my upcoming appointments?",
            "Help me understand my lab results"
        ]
    }


def _generate_response(message: str, history: List[Dict], patient_id: Optional[int]) -> Dict:
    """Generate AI response based on message and context"""
    message_lower = message.lower()
    
    # Check for keyword matches
    for keyword, response_data in MEDICAL_RESPONSES.items():
        if keyword in message_lower:
            return {
                "response": response_data["response"],
                "suggestions": response_data["suggestions"],
                "confidence": 0.9
            }
    
    # Check for emergency keywords
    emergency_keywords = ["emergency", "can't breathe", "chest pain", "heart attack", "stroke"]
    if any(kw in message_lower for kw in emergency_keywords):
        return {
            "response": "⚠️ If you're experiencing a medical emergency, please call emergency services (911) immediately or go to the nearest emergency room. Your safety is the priority.",
            "suggestions": ["Find nearest hospital", "Call emergency services"],
            "requires_action": True,
            "action_type": "emergency",
            "confidence": 0.99
        }
    
    # Greeting responses
    greetings = ["hello", "hi", "hey", "good morning", "good afternoon"]
    if any(g in message_lower for g in greetings):
        return {
            "response": "Hello! I'm your Healthcare AI Assistant. I can help you with health questions, symptom checking, appointment booking, and understanding medical information. How can I assist you today?",
            "suggestions": ["Check my symptoms", "Book an appointment", "Ask a health question"],
            "confidence": 0.95
        }
    
    # Default response
    return {
        "response": "I understand you're reaching out about your health. Could you please provide more details about your concern? I can help with symptom checking, general health questions, or guide you to book an appointment with a healthcare provider.",
        "suggestions": ["I have specific symptoms", "I want to book an appointment", "General health question"],
        "confidence": 0.7
    }
