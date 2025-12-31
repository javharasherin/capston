from fastapi import APIRouter, Depends
from app.api.routes.auth import get_current_user
from typing import List

router = APIRouter()

@router.post("/message")
async def send_message(
    message: str,
    current_user: dict = Depends(get_current_user)
):
    # Simple AI response (can be enhanced with OpenAI)
    responses = {
        "motivation": "You're doing great! Keep pushing forward! 💪",
        "workout": "Remember to maintain proper form and stay hydrated!",
        "diet": "Consistency is key! Stick to your meal plan.",
        "default": "I'm here to help you achieve your fitness goals!"
    }
    
    # Simple keyword matching
    message_lower = message.lower()
    if any(word in message_lower for word in ["motivate", "encourage", "tired"]):
        response = responses["motivation"]
    elif any(word in message_lower for word in ["workout", "exercise", "train"]):
        response = responses["workout"]
    elif any(word in message_lower for word in ["diet", "food", "eat"]):
        response = responses["diet"]
    else:
        response = responses["default"]
    
    return {
        "message": message,
        "response": response,
        "timestamp": datetime.utcnow()
    }

@router.get("/tips")
async def get_fitness_tips():
    tips = [
        "Stay hydrated - drink at least 8 glasses of water daily",
        "Get 7-9 hours of sleep for optimal recovery",
        "Warm up before workouts to prevent injuries",
        "Mix cardio and strength training for best results",
        "Track your progress to stay motivated",
        "Rest days are as important as workout days",
        "Focus on compound exercises for efficiency",
        "Maintain a balanced diet with all macros"
    ]
    
    import random
    return {"tip": random.choice(tips)}