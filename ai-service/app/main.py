from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.routers import prediction, symptom_analyzer, report_analyzer, image_analyzer, chatbot, drug_interaction
from app.utils.model_loader import load_all_models


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Healthcare AI Service...")
    try:
        load_all_models()
        logger.info("All ML models loaded successfully")
    except Exception as e:
        logger.warning(f"Could not load some models: {e}")
    yield
    # Shutdown
    logger.info("Shutting down Healthcare AI Service...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered healthcare analysis and prediction service",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(prediction.router, prefix="/api/v1/prediction", tags=["Prediction"])
app.include_router(symptom_analyzer.router, prefix="/api/v1/symptom", tags=["Symptom Analysis"])
app.include_router(report_analyzer.router, prefix="/api/v1/report", tags=["Report Analysis"])
app.include_router(image_analyzer.router, prefix="/api/v1/image", tags=["Image Analysis"])
app.include_router(chatbot.router, prefix="/api/v1/chatbot", tags=["Chatbot"])
app.include_router(drug_interaction.router, prefix="/api/v1/drug", tags=["Drug Interaction"])


@app.get("/")
async def root():
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port)
