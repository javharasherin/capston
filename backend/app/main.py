 
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from contextlib import asynccontextmanager

from app.api.routes import auth, users, workouts, diet, habits, chat
from app.core.config import settings
from app.database.mongodb import connect_to_mongo, close_mongo_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    print("✅ Connected to MongoDB")
    yield
    # Shutdown
    await close_mongo_connection()
    print("❌ Closed MongoDB connection")

app = FastAPI(
    title="AI Gym & Fitness Assistant",
    description="AI-powered fitness management system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(workouts.router, prefix="/api/workouts", tags=["Workouts"])
app.include_router(diet.router, prefix="/api/diet", tags=["Diet"])
app.include_router(habits.router, prefix="/api/habits", tags=["Habits"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])

# WebSocket for real-time workout tracking
active_connections: list[WebSocket] = []

@app.websocket("/ws/workout")
async def workout_websocket(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Process pose data and send feedback
            response = {
                "type": "feedback",
                "reps": data.get("reps", 0),
                "form_score": data.get("form_score", 0),
                "feedback": "Keep going! Maintain proper form."
            }
            await websocket.send_json(response)
    except WebSocketDisconnect:
        active_connections.remove(websocket)

@app.get("/")
async def root():
    return {
        "message": "AI Gym & Fitness Assistant API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

