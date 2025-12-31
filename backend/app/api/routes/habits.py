from fastapi import APIRouter, Depends
from datetime import datetime, timedelta
from app.api.routes.auth import get_current_user
from app.database.mongodb import get_database

router = APIRouter()

@router.post("/log")
async def log_habit(
    workout_completed: bool,
    diet_followed: bool,
    water_intake: int,
    sleep_hours: float,
    mood: str,
    current_user: dict = Depends(get_current_user)
):
    db = await get_database()
    
    habit_log = {
        "user_id": str(current_user["_id"]),
        "date": datetime.utcnow().date().isoformat(),
        "workout_completed": workout_completed,
        "diet_followed": diet_followed,
        "water_intake": water_intake,
        "sleep_hours": sleep_hours,
        "mood": mood,
        "created_at": datetime.utcnow()
    }
    
    result = await db.habit_logs.insert_one(habit_log)
    
    return {
        "message": "Habit logged successfully",
        "log_id": str(result.inserted_id)
    }

@router.get("/streak")
async def get_streak(current_user: dict = Depends(get_current_user)):
    db = await get_database()
    
    logs = await db.habit_logs.find(
        {"user_id": str(current_user["_id"])}
    ).sort("date", -1).to_list(length=None)
    
    streak = 0
    for log in logs:
        if log["workout_completed"]:
            streak += 1
        else:
            break
    
    return {
        "current_streak": streak,
        "total_logs": len(logs)
    }