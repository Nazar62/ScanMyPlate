"""
Calorie and macronutrient target calculator.
Based on Mifflin-St Jeor BMR, Ainsworth activity multipliers,
ISSN 2017 protein guidelines, and NIH dietary guidelines.
"""

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "lightly active": 1.375,
    "active": 1.55,
    "very active": 1.725,
    "extra active": 1.9,
}

GOAL_ADJUSTMENTS = {
    "lose weight": -500,
    "lose weight fast": -750,
    "maintain": 0,
    "gain muscle": 300,
    "gain weight": 500,
}

AGE_ADJUSTMENTS = [
    (13, 18, 300),   # teens: add 300 kcal
    (19, 30, 0),     # baseline
    (31, 50, -50),   # slight slowdown
    (51, 70, -100),
    (71, 120, -150),
]

SOURCES = [
    "Mifflin-St Jeor BMR Formula (Mifflin et al., 1990)",
    "Ainsworth et al. Compendium of Physical Activities (2011)",
    "ISSN Position Stand on Protein (Jäger et al., 2017)",
    "ACSM Macronutrient Guidelines (2016)",
    "NIH Dietary Reference Intakes (IOM, 2005)",
    "AHA Fiber Recommendations (2019)",
]


def _mifflin_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    bmr = (10.0 * weight_kg) + (6.25 * height_cm) - (5.0 * age)
    if gender.lower() == "male":
        bmr += 5
    else:
        bmr -= 161
    return bmr


def _age_adjustment(age: int) -> int:
    for lo, hi, adj in AGE_ADJUSTMENTS:
        if lo <= age <= hi:
            return adj
    return 0


def _protein_per_kg(goal: str) -> float:
    goal = goal.lower()
    if "lose" in goal:
        return 1.8  # preserve muscle during deficit
    elif "gain" in goal or "muscle" in goal:
        return 2.0  # lean bulk
    else:
        return 1.0  # maintenance


def calculate_nutrition_targets(user_profile: dict) -> dict:
    """
    Calculate daily nutrition targets for a user.

    Args:
        user_profile: dict with keys: weight, height, age, gender,
                      activity_level, goal

    Returns:
        dict with bmr, tdee, daily_calories, protein_g, carbs_g,
        fat_g, fiber_g, water_ml, formula_used, sources
    """
    weight = float(user_profile.get("weight", 70))
    height = float(user_profile.get("height", 170))
    age = int(user_profile.get("age", 25))
    gender = user_profile.get("gender", "male").lower()
    activity = user_profile.get("activity_level", "active").lower()
    goal = user_profile.get("goal", "maintain").lower()

    # 1. BMR
    bmr = round(_mifflin_bmr(weight, height, age, gender))

    # 2. TDEE
    multiplier = ACTIVITY_MULTIPLIERS.get(activity, 1.55)
    tdee = round(bmr * multiplier)

    # 3. Goal adjustment
    goal_adj = GOAL_ADJUSTMENTS.get(goal, 0)
    age_adj = _age_adjustment(age)
    daily_calories = max(1200, tdee + goal_adj + age_adj)

    # 4. Macros
    protein_per_kg = _protein_per_kg(goal)
    protein_g = round(weight * protein_per_kg)

    # Fat: 25% of calories
    fat_calories = daily_calories * 0.25
    fat_g = round(fat_calories / 9)

    # Carbs: remaining calories
    protein_calories = protein_g * 4
    carb_calories = daily_calories - protein_calories - fat_calories
    carbs_g = max(50, round(carb_calories / 4))

    # 5. Fiber: 14g per 1000 kcal (AHA)
    fiber_g = round(14 * daily_calories / 1000)

    # 6. Water: 35ml per kg bodyweight
    water_ml = round(35 * weight)

    return {
        "bmr": bmr,
        "tdee": tdee,
        "daily_calories": daily_calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g,
        "fiber_g": fiber_g,
        "water_ml": water_ml,
        "formula_used": "Mifflin-St Jeor",
        "activity_multiplier": multiplier,
        "goal_adjustment": goal_adj,
        "sources": SOURCES,
    }
