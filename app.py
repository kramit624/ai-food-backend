from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from routes.auth import router as auth_router
from routes import chat, conversations, messages
from routes.ingredient_analysis import router as analysis_router
from routes.image_extraction import router as image_router
from routes.transcription import router as transcription_router
from routes.conversations import router as delete_conversation

load_dotenv()

# FastAPI app with metadata
app = FastAPI(
    title="AI Food Ingredient Copilot API",
    description="AI-native consumer health experience for understanding food ingredients",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ALl Routes
app.include_router(auth_router)
app.include_router(analysis_router)
app.include_router(chat.router)
app.include_router(conversations.router)
app.include_router(messages.router)
app.include_router(image_router)
app.include_router(transcription_router)
app.include_router(delete_conversation)


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API Root - Shows available endpoints"""
    return {
        "message": "AI Food Ingredient Copilot API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "auth": {
                "signup": "/auth/signup",
                "login": "/auth/login"
            },
            "analysis": {
                "text": "/api/analyze/text",
                "image": "/api/analyze/image",
                "conversation": "/api/analyze/conversation",
                "health": "/api/analyze/health"
            }
        },
        "hackathon": "AI-Native Consumer Health Experience"
    }

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check if API is running"""
    return {
        "status": "healthy",
        "service": "food-ingredient-api",
        "message": "API is running successfully"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )