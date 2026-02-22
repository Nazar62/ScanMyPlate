"""Input validators for user onboarding and data entry."""


def validate_age(text: str) -> int | None:
    try:
        age = int(text.strip())
        if 2 <= age <= 120:
            return age
    except ValueError:
        pass
    return None


def validate_height(text: str) -> float | None:
    try:
        h = float(text.strip())
        if 50 <= h <= 250:
            return h
    except ValueError:
        pass
    return None


def validate_weight(text: str) -> float | None:
    try:
        w = float(text.strip())
        if 10 <= w <= 400:
            return w
    except ValueError:
        pass
    return None


VALID_GENDERS = ["male", "female", "other"]
VALID_GOALS = ["lose weight", "lose weight fast", "maintain", "gain muscle", "gain weight"]
VALID_ACTIVITY = ["sedentary", "lightly active", "active", "very active", "extra active"]
