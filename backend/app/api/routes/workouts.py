from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
from datetime import datetime
from bson import ObjectId
import cv2
import numpy as np

from app.api.routes.auth import get_current_user
from app.database.mongodb import get_database
#from app.services.workout_detector import WorkoutDetector
from app.models.user import WorkoutSession

router = APIRouter()
#workout_detector = WorkoutDetector()

@router.post("/detect")
async def detect_workout(
    exercise_type: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Process uploaded video/image for workout detection"""
    try:
        # Read file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Process frame
        processed_frame, workout_data = workout_detector.process_frame(frame, exercise_type)
        
        return {
            "success": True,
            "data": workout_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/session/start")
async def start_workout_session(
    exercise_type: str,
    current_user: dict = Depends(get_current_user)
):
    """Start a new workout session"""
    workout_detector.reset_counter()
    
    return {
        "message": "Workout session started",
        "exercise_type": exercise_type,
        "user_id": str(current_user["_id"])
    }

@router.post("/session/end")
async def end_workout_session(
    exercise_type: str,
    duration: int,
    sets: int,
    current_user: dict = Depends(get_current_user)
):
    """End workout session and save data"""
    db = await get_database()
    
    # Calculate calories burned (rough estimate)
    calories_per_rep = {
        "push-up": 0.5,
        "squat": 0.6,
        "bicep-curl": 0.3
    }
    
    calories = workout_detector.counter * calories_per_rep.get(exercise_type, 0.5)
    
    # Create workout session
    session = {
        "user_id": str(current_user["_id"]),
        "exercise_type": exercise_type,
        "duration": duration,
        "reps": workout_detector.counter,
        "sets": sets,
        "calories_burned": round(calories, 2),
        "performance_score": 85.0,  # Can be calculated based on form
        "form_feedback": ["Good form maintained", "Consistent pace"],
        "created_at": datetime.utcnow()
    }
    
    result = await db.workout_sessions.insert_one(session)
    
    return {
        "message": "Workout session saved",
        "session_id": str(result.inserted_id),
        "reps": workout_detector.counter,
        "calories_burned": round(calories, 2)
    }

@router.get("/sessions")
async def get_workout_sessions(
    limit: int = 10,
    current_user: dict = Depends(get_current_user)
):
    """Get user's workout sessions"""
    db = await get_database()
    
    sessions = await db.workout_sessions.find(
        {"user_id": str(current_user["_id"])}
    ).sort("created_at", -1).limit(limit).to_list(length=limit)
    
    # Convert ObjectId to string
    for session in sessions:
        session["_id"] = str(session["_id"])
    
    return {"sessions": sessions}

@router.get("/stats")
async def get_workout_stats(current_user: dict = Depends(get_current_user)):
    """Get workout statistics"""
    db = await get_database()
    
    sessions = await db.workout_sessions.find(
        {"user_id": str(current_user["_id"])}
    ).to_list(length=None)
    
    total_workouts = len(sessions)
    total_reps = sum(s.get("reps", 0) for s in sessions)
    total_calories = sum(s.get("calories_burned", 0) for s in sessions)
    avg_performance = sum(s.get("performance_score", 0) for s in sessions) / total_workouts if total_workouts > 0 else 0
    
    # Exercise breakdown
    exercise_breakdown = {}
    for session in sessions:
        ex_type = session.get("exercise_type", "unknown")
        if ex_type not in exercise_breakdown:
            exercise_breakdown[ex_type] = {"count": 0, "reps": 0}
        exercise_breakdown[ex_type]["count"] += 1
        exercise_breakdown[ex_type]["reps"] += session.get("reps", 0)
    
    return {
        "total_workouts": total_workouts,
        "total_reps": total_reps,
        "total_calories_burned": round(total_calories, 2),
        "average_performance_score": round(avg_performance, 2),
        "exercise_breakdown": exercise_breakdown
    }

@router.get("/recommended")
async def get_recommended_workouts(current_user: dict = Depends(get_current_user)):
    """Get recommended workout plan"""
    fitness_goal = current_user.get("fitness_goal", "maintain")
    
    workout_plans = {
        "lose_weight": {
            "plan_name": "Weight Loss Program",
            "exercises": [
                {"name": "Jump Squats", "sets": 3, "reps": 15, "rest": 60},
                {"name": "Burpees", "sets": 3, "reps": 10, "rest": 60},
                {"name": "Mountain Climbers", "sets": 3, "reps": 20, "rest": 45},
                {"name": "High Knees", "sets": 3, "reps": 30, "rest": 45}
            ],
            "frequency": "5 days a week",
            "duration": "30-45 minutes"
        },
        "gain_muscle": {
            "plan_name": "Muscle Building Program",
            "exercises": [
                {"name": "Push-ups", "sets": 4, "reps": 12, "rest": 90},
                {"name": "Pull-ups", "sets": 4, "reps": 8, "rest": 90},
                {"name": "Squats", "sets": 4, "reps": 15, "rest": 90},
                {"name": "Dips", "sets": 4, "reps": 10, "rest": 90}
            ],
            "frequency": "4-5 days a week",
            "duration": "45-60 minutes"
        },
        "maintain": {
            "plan_name": "Maintenance Program",
            "exercises": [
                {"name": "Push-ups", "sets": 3, "reps": 12, "rest": 60},
                {"name": "Squats", "sets": 3, "reps": 15, "rest": 60},
                {"name": "Plank", "sets": 3, "reps": "30-60 sec", "rest": 60},
                {"name": "Lunges", "sets": 3, "reps": 12, "rest": 60}
            ],
            "frequency": "3-4 days a week",
            "duration": "30-45 minutes"
        }
    }
    
    return workout_plans.get(fitness_goal, workout_plans["maintain"])