from typing import Dict, List
import math

class DietPlanner:
    def __init__(self):
        self.activity_multipliers = {
            "sedentary": 1.2,
            "light": 1.375,
            "moderate": 1.55,
            "active": 1.725,
            "very_active": 1.9
        }
        
        self.meal_database = {
            "breakfast": [
                {"name": "Oatmeal with berries", "calories": 300, "protein": 10, "carbs": 54, "fats": 6},
                {"name": "Scrambled eggs with toast", "calories": 350, "protein": 20, "carbs": 30, "fats": 15},
                {"name": "Greek yogurt with granola", "calories": 280, "protein": 15, "carbs": 40, "fats": 8},
                {"name": "Protein smoothie", "calories": 320, "protein": 25, "carbs": 35, "fats": 10},
                {"name": "Avocado toast with eggs", "calories": 400, "protein": 18, "carbs": 35, "fats": 22}
            ],
            "lunch": [
                {"name": "Grilled chicken salad", "calories": 450, "protein": 35, "carbs": 25, "fats": 20},
                {"name": "Quinoa bowl with vegetables", "calories": 420, "protein": 15, "carbs": 60, "fats": 12},
                {"name": "Salmon with brown rice", "calories": 520, "protein": 40, "carbs": 45, "fats": 18},
                {"name": "Turkey sandwich", "calories": 380, "protein": 28, "carbs": 42, "fats": 12},
                {"name": "Vegetable stir-fry with tofu", "calories": 400, "protein": 20, "carbs": 50, "fats": 15}
            ],
            "dinner": [
                {"name": "Grilled fish with vegetables", "calories": 480, "protein": 42, "carbs": 30, "fats": 18},
                {"name": "Chicken breast with sweet potato", "calories": 520, "protein": 45, "carbs": 48, "fats": 14},
                {"name": "Lean beef with broccoli", "calories": 550, "protein": 50, "carbs": 35, "fats": 20},
                {"name": "Lentil curry with rice", "calories": 450, "protein": 18, "carbs": 68, "fats": 10},
                {"name": "Shrimp pasta with vegetables", "calories": 500, "protein": 32, "carbs": 60, "fats": 15}
            ],
            "snacks": [
                {"name": "Almonds (handful)", "calories": 160, "protein": 6, "carbs": 6, "fats": 14},
                {"name": "Protein bar", "calories": 200, "protein": 20, "carbs": 24, "fats": 8},
                {"name": "Apple with peanut butter", "calories": 180, "protein": 4, "carbs": 20, "fats": 8},
                {"name": "Cottage cheese", "calories": 120, "protein": 14, "carbs": 5, "fats": 5},
                {"name": "Banana with almond butter", "calories": 220, "protein": 5, "carbs": 28, "fats": 10}
            ]
        }
    
    def calculate_bmr(self, weight: float, height: float, age: int, gender: str) -> float:
        """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation"""
        if gender.lower() == "male":
            bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
        else:
            bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
        return bmr
    
    def calculate_tdee(self, bmr: float, activity_level: str) -> float:
        """Calculate Total Daily Energy Expenditure"""
        multiplier = self.activity_multipliers.get(activity_level, 1.2)
        return bmr * multiplier
    
    def calculate_target_calories(self, tdee: float, goal: str) -> float:
        """Calculate target calories based on fitness goal"""
        if goal == "lose_weight":
            return tdee - 500  # 500 calorie deficit
        elif goal == "gain_muscle":
            return tdee + 300  # 300 calorie surplus
        else:  # maintain
            return tdee
    
    def calculate_macros(self, calories: float, goal: str) -> Dict:
        """Calculate macronutrient distribution"""
        if goal == "lose_weight":
            # Higher protein, moderate carbs, lower fats
            protein_ratio = 0.35
            carbs_ratio = 0.40
            fats_ratio = 0.25
        elif goal == "gain_muscle":
            # High protein, higher carbs, moderate fats
            protein_ratio = 0.30
            carbs_ratio = 0.45
            fats_ratio = 0.25
        else:  # maintain
            # Balanced macros
            protein_ratio = 0.30
            carbs_ratio = 0.40
            fats_ratio = 0.30
        
        return {
            "protein": round((calories * protein_ratio) / 4, 2),  # 4 cal per gram
            "carbs": round((calories * carbs_ratio) / 4, 2),
            "fats": round((calories * fats_ratio) / 9, 2)  # 9 cal per gram
        }
    
    def generate_meal_plan(self, target_calories: float, target_macros: Dict) -> Dict:
        """Generate a meal plan based on target calories and macros"""
        # Distribute calories across meals
        breakfast_cal = target_calories * 0.25
        lunch_cal = target_calories * 0.35
        dinner_cal = target_calories * 0.30
        snack_cal = target_calories * 0.10
        
        meal_plan = {
            "breakfast": self._select_meal("breakfast", breakfast_cal),
            "lunch": self._select_meal("lunch", lunch_cal),
            "dinner": self._select_meal("dinner", dinner_cal),
            "snack": self._select_meal("snacks", snack_cal)
        }
        
        # Calculate totals
        total_calories = sum(meal["calories"] for meal in meal_plan.values())
        total_protein = sum(meal["protein"] for meal in meal_plan.values())
        total_carbs = sum(meal["carbs"] for meal in meal_plan.values())
        total_fats = sum(meal["fats"] for meal in meal_plan.values())
        
        return {
            "meals": meal_plan,
            "totals": {
                "calories": round(total_calories, 2),
                "protein": round(total_protein, 2),
                "carbs": round(total_carbs, 2),
                "fats": round(total_fats, 2)
            },
            "targets": {
                "calories": target_calories,
                "protein": target_macros["protein"],
                "carbs": target_macros["carbs"],
                "fats": target_macros["fats"]
            }
        }
    
    def _select_meal(self, meal_type: str, target_calories: float) -> Dict:
        """Select the best meal matching target calories"""
        meals = self.meal_database.get(meal_type, [])
        if not meals:
            return {"name": "Custom meal", "calories": target_calories, "protein": 0, "carbs": 0, "fats": 0}
        
        # Find meal closest to target calories
        best_meal = min(meals, key=lambda x: abs(x["calories"] - target_calories))
        return best_meal
    
    def generate_grocery_list(self, meal_plan: Dict) -> List[str]:
        """Generate grocery list from meal plan"""
        ingredients = set()
        
        # Simple ingredient extraction based on meal names
        ingredient_map = {
            "Oatmeal": ["oats", "berries", "milk"],
            "eggs": ["eggs", "bread", "butter"],
            "yogurt": ["greek yogurt", "granola", "honey"],
            "chicken": ["chicken breast", "olive oil", "vegetables"],
            "salmon": ["salmon fillet", "brown rice", "lemon"],
            "quinoa": ["quinoa", "mixed vegetables"],
            "turkey": ["turkey slices", "whole wheat bread", "lettuce"],
            "tofu": ["tofu", "soy sauce", "vegetables"],
            "fish": ["white fish", "vegetables", "herbs"],
            "beef": ["lean beef", "broccoli"],
            "lentil": ["lentils", "curry spices", "rice"],
            "shrimp": ["shrimp", "pasta", "vegetables"],
            "Almonds": ["almonds"],
            "Protein bar": ["protein bars"],
            "Apple": ["apples", "peanut butter"],
            "Cottage cheese": ["cottage cheese"],
            "Banana": ["bananas", "almond butter"]
        }
        
        for meal in meal_plan["meals"].values():
            meal_name = meal["name"]
            for key, items in ingredient_map.items():
                if key.lower() in meal_name.lower():
                    ingredients.update(items)
        
        return sorted(list(ingredients))
    
    def get_full_diet_plan(self, user_data: Dict) -> Dict:
        """Generate complete diet plan for a user"""
        # Calculate BMR and TDEE
        bmr = self.calculate_bmr(
            user_data["weight"],
            user_data["height"],
            user_data["age"],
            user_data["gender"]
        )
        
        tdee = self.calculate_tdee(bmr, user_data["activity_level"])
        
        # Calculate target calories
        target_calories = self.calculate_target_calories(tdee, user_data["fitness_goal"])
        
        # Calculate macros
        target_macros = self.calculate_macros(target_calories, user_data["fitness_goal"])
        
        # Generate meal plan
        meal_plan = self.generate_meal_plan(target_calories, target_macros)
        
        # Generate grocery list
        grocery_list = self.generate_grocery_list(meal_plan)
        
        return {
            "bmr": round(bmr, 2),
            "tdee": round(tdee, 2),
            "target_calories": round(target_calories, 2),
            "target_macros": target_macros,
            "meal_plan": meal_plan,
            "grocery_list": grocery_list,
            "recommendations": self._get_recommendations(user_data["fitness_goal"])
        }
    
    def _get_recommendations(self, goal: str) -> List[str]:
        """Get dietary recommendations based on goal"""
        recommendations = {
            "lose_weight": [
                "Drink at least 8 glasses of water daily",
                "Eat protein with every meal to stay full longer",
                "Avoid sugary drinks and snacks",
                "Practice portion control",
                "Eat slowly and mindfully"
            ],
            "gain_muscle": [
                "Consume protein within 30 minutes after workout",
                "Eat 5-6 smaller meals throughout the day",
                "Stay hydrated with 10+ glasses of water",
                "Don't skip meals, especially breakfast",
                "Include healthy fats in your diet"
            ],
            "maintain": [
                "Maintain balanced meals with all macros",
                "Stay consistent with meal timing",
                "Drink adequate water throughout the day",
                "Include variety in your diet",
                "Listen to your hunger cues"
            ]
        }
        return recommendations.get(goal, recommendations["maintain"])