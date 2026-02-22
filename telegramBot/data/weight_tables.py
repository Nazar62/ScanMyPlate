"""
Healthy weight range lookup based on WHO and CDC growth reference data.
Uses BMI-based calculations for adults and adjusted ranges for teens.
Ideal weight via Devine formula.
"""


def _devine_ideal_weight(height_cm: float, gender: str) -> float:
    """Devine formula for ideal body weight."""
    height_inches = height_cm / 2.54
    inches_over_60 = max(height_inches - 60, 0)
    if gender.lower() == "male":
        return 50.0 + 2.3 * inches_over_60
    else:
        return 45.5 + 2.3 * inches_over_60


def _bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100.0
    return weight_kg / (height_m ** 2)


def _weight_from_bmi(bmi_val: float, height_cm: float) -> float:
    height_m = height_cm / 100.0
    return bmi_val * (height_m ** 2)


def _bmi_category(bmi_val: float) -> str:
    if bmi_val < 18.5:
        return "Underweight"
    elif bmi_val < 25.0:
        return "Normal"
    elif bmi_val < 30.0:
        return "Overweight"
    else:
        return "Obese"


# CDC BMI-for-age percentile approximate median BMI values by age and gender
_TEEN_BMI_MEDIANS = {
    # (age, gender): (p5_bmi, p50_bmi, p85_bmi, p95_bmi)
    (10, "male"): (14.2, 16.6, 19.4, 22.1),
    (11, "male"): (14.6, 17.2, 20.2, 23.2),
    (12, "male"): (15.0, 17.8, 21.0, 24.2),
    (13, "male"): (15.4, 18.5, 21.8, 25.1),
    (14, "male"): (15.9, 19.2, 22.6, 25.9),
    (15, "male"): (16.3, 19.8, 23.3, 26.8),
    (16, "male"): (16.8, 20.3, 23.9, 27.5),
    (17, "male"): (17.3, 20.8, 24.5, 28.2),
    (18, "male"): (17.8, 21.3, 25.0, 28.9),
    (19, "male"): (18.2, 21.8, 25.4, 29.4),
    (10, "female"): (14.0, 16.8, 20.0, 23.0),
    (11, "female"): (14.4, 17.4, 20.8, 24.1),
    (12, "female"): (14.8, 18.0, 21.7, 25.2),
    (13, "female"): (15.3, 18.7, 22.5, 26.2),
    (14, "female"): (15.8, 19.4, 23.3, 27.2),
    (15, "female"): (16.3, 20.0, 23.9, 28.1),
    (16, "female"): (16.7, 20.4, 24.4, 28.9),
    (17, "female"): (17.1, 20.8, 24.7, 29.3),
    (18, "female"): (17.4, 21.1, 25.0, 29.7),
    (19, "female"): (17.7, 21.4, 25.3, 30.0),
}


def get_healthy_weight_range(height_cm: int, age: int, gender: str, current_weight: float = None) -> dict:
    """
    Returns healthy weight range based on WHO/CDC guidelines.

    Args:
        height_cm: Height in centimeters (140-210)
        age: Age in years (10-80)
        gender: 'male' or 'female'
        current_weight: Optional current weight in kg for verdict

    Returns:
        dict with min_kg, max_kg, ideal_kg, bmi ranges, category, verdict
    """
    gender = gender.lower()
    if gender not in ("male", "female"):
        gender = "male"

    height_cm = max(140, min(210, height_cm))
    age = max(10, min(80, age))

    ideal_kg = round(_devine_ideal_weight(height_cm, gender), 1)

    # Teens 10-19: use CDC BMI-for-age percentiles
    if 10 <= age <= 19:
        lookup_gender = gender
        key = (age, lookup_gender)
        if key in _TEEN_BMI_MEDIANS:
            p5, p50, p85, p95 = _TEEN_BMI_MEDIANS[key]
        else:
            p5, p50, p85, p95 = 18.5, 22.0, 25.0, 30.0

        min_kg = round(_weight_from_bmi(p5, height_cm), 1)
        max_kg = round(_weight_from_bmi(p85, height_cm), 1)
        bmi_min = p5
        bmi_max = p85
    else:
        # Adults 20+: WHO BMI ranges
        bmi_min = 18.5
        bmi_max = 24.9
        min_kg = round(_weight_from_bmi(18.5, height_cm), 1)
        max_kg = round(_weight_from_bmi(24.9, height_cm), 1)

    # Build result
    result = {
        "min_kg": min_kg,
        "max_kg": max_kg,
        "ideal_kg": ideal_kg,
        "bmi_min": round(bmi_min, 1),
        "bmi_max": round(bmi_max, 1),
        "category": "Normal",
        "verdict": "",
    }

    if current_weight is not None:
        current_bmi = round(_bmi(current_weight, height_cm), 1)
        result["current_bmi"] = current_bmi
        result["category"] = _bmi_category(current_bmi)

        if current_weight < min_kg:
            status = "below the healthy range"
        elif current_weight > max_kg:
            status = "above the healthy range"
        else:
            status = "within the normal range"

        result["verdict"] = (
            f"Your weight of {current_weight}kg is {status} for a "
            f"{age}-year-old {gender} of {height_cm}cm height. "
            f"Ideal weight for your profile: {ideal_kg}kg"
        )

    return result
