
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from typing import List

from app.api.routes.auth import get_current_user
from app.database.mongodb import get_database
from app.services.diet_planner import DietPlanner

router = APIRouter()
diet_planner = DietPlanner()

@router.get("/plan")
async def get_diet_plan(current_user: dict = Depends(get_current_user)):
    """Generate personalized diet plan"""
    
    # Validate user has required data
    required_fields = ["weight", "height", "age", "gender", "activity_level", "fitness_goal"]
    missing_fields = [field for field in required_fields if not current_user.get(field)]
    
    if missing_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required profile information: {', '.join(missing_fields)}"
        )
    
    user_data = {
        "weight": current_user["weight"],
        "height": current_user["height"],
        "age": current_user["age"],
        "gender": current_user["gender"],
        "activity_level": current_user["activity_level"],
        "fitness_goal": current_user["fitness_goal"]
    }
    
    # Generate diet plan
    diet_plan = diet_planner.get_full_diet_plan(user_data)
    
    # Save to database
    db = await get_database()
    plan_doc = {
        "user_id": str(current_user["_id"]),
        "date": datetime.utcnow(),
        "bmr": diet_plan["bmr"],
        "tdee": diet_plan["tdee"],
        "target_calories": diet_plan["target_calories"],
        "target_macros": diet_plan["target_macros"],
        "meals": diet_plan["meal_plan"]["meals"],
        "created_at": datetime.utcnow()
    }
    
    await db.diet_plans.insert_one(plan_doc)
    
    return diet_plan

@router.get("/grocery-list")
async def get_grocery_list(current_user: dict = Depends(get_current_user)):
    """Get grocery list based on diet plan"""
    db = await get_database()
    
    # Get latest diet plan
    diet_plan = await db.diet_plans.find_one(
        {"user_id": str(current_user["_id"])},
        sort=[("created_at", -1)]
    )
    
    if not diet_plan:
        raise HTTPException(status_code=404, detail="No diet plan found. Generate one first.")
    
    # Generate grocery list
    grocery_list = diet_planner.generate_grocery_list({"meals": diet_plan["meals"]})
    
    return {
        "grocery_list": grocery_list,
        "generated_at": datetime.utcnow()
    }

@router.post("/log-meal")
async def log_meal(
    meal_type: str,
    meal_name: str,
    calories: float,
    protein: float,
    carbs: float,
    fats: float,
    current_user: dict = Depends(get_current_user)
):
    """Log a consumed meal"""
    db = await get_database()
    
    meal_log = {
        "user_id": str(current_user["_id"]),
        "date": datetime.utcnow().date().isoformat(),
        "meal_type": meal_type,
        "meal_name": meal_name,
        "calories": calories,
        "protein": protein,
        "carbs": carbs,
        "fats": fats,
        "logged_at": datetime.utcnow()
    }
    
    result = await db.meal_logs.insert_one(meal_log)
    
    return {
        "message": "Meal logged successfully",
        "log_id": str(result.inserted_id)
    }

@router.get("/logs")
async def get_meal_logs(
    days: int = 7,
    current_user: dict = Depends(get_current_user)
):
    """Get meal logs for specified days"""
    db = await get_database()
    
    logs = await db.meal_logs.find(
        {"user_id": str(current_user["_id"])}
    ).sort("logged_at", -1).to_list(length=None)
    
    # Group by date
    logs_by_date = {}
    for log in logs:
        date = log["date"]
        if date not in logs_by_date:
            logs_by_date[date] = {
                "meals": [],
                "totals": {"calories": 0, "protein": 0, "carbs": 0, "fats": 0}
            }
        
        log["_id"] = str(log["_id"])
        logs_by_date[date]["meals"].append(log)
        logs_by_date[date]["totals"]["calories"] += log["calories"]
        logs_by_date[date]["totals"]["protein"] += log["protein"]
        logs_by_date[date]["totals"]["carbs"] += log["carbs"]
        logs_by_date[date]["totals"]["fats"] += log["fats"]
    
    return {"logs": logs_by_date}

@router.get("/progress")
async def get_nutrition_progress(current_user: dict = Depends(get_current_user)):
    """Get nutrition adherence progress"""
    db = await get_database()
    
    # Get target from latest diet plan
    diet_plan = await db.diet_plans.find_one(
        {"user_id": str(current_user["_id"])},
        sort=[("created_at", -1)]
    )
    
    if not diet_plan:
        raise HTTPException(status_code=404, detail="No diet plan found")
    
    # Get today's logs
    today = datetime.utcnow().date().isoformat()
    logs = await db.meal_logs.find({
        "user_id": str(current_user["_id"]),
        "date": today
    }).to_list(length=None)
    
    # Calculate totals
    totals = {"calories": 0, "protein": 0, "carbs": 0, "fats": 0}
    for log in logs:
        totals["calories"] += log["calories"]
        totals["protein"] += log["protein"]
        totals["carbs"] += log["carbs"]
        totals["fats"] += log["fats"]
    
    # Calculate progress percentages
    target_calories = diet_plan["target_calories"]
    target_macros = diet_plan["target_macros"]
    
    progress = {
        "calories": {
            "current": round(totals["calories"], 2),
            "target": target_calories,
            "percentage": round((totals["calories"] / target_calories) * 100, 2) if target_calories > 0 else 0
        },
        "protein": {
            "current": round(totals["protein"], 2),
            "target": target_macros["protein"],
            "percentage": round((totals["protein"] / target_macros["protein"]) * 100, 2) if target_macros["protein"] > 0 else 0
        },
        "carbs": {
            "current": round(totals["carbs"], 2),
            "target": target_macros["carbs"],
            "percentage": round((totals["carbs"] / target_macros["carbs"]) * 100, 2) if target_macros["carbs"] > 0 else 0
        },
        "fats": {
            "current": round(totals["fats"], 2),
            "target": target_macros["fats"],
            "percentage": round((totals["fats"] / target_macros["fats"]) * 100, 2) if target_macros["fats"] > 0 else 0
        }
    }
    
    return {
        "date": today,
        "progress": progress,
        "meals_logged": len(logs)
    }