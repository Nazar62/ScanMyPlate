"""
Gemini AI Service — ALL Gemini API calls live here.
Uses the new google-genai SDK (replaces deprecated google-generativeai).
Knowledge base is loaded once at startup and trimmed for prompt size.
"""
import json
import logging
import os
from google import genai
from google.genai import types
from core.config import settings

logger = logging.getLogger(__name__)

# Configure client
_client = genai.Client(api_key=settings.GEMINI_API_KEY)

# Knowledge base — loaded once, trimmed
_knowledge_base: str = ""
MAX_KB_CHARS = 4000  # Keep knowledge base portion manageable


def load_knowledge_base() -> str:
    """Load all .txt files from knowledge_base/ folder at startup."""
    global _knowledge_base
    kb_dir = settings.KNOWLEDGE_BASE_DIR
    texts = []
    if os.path.isdir(kb_dir):
        for filename in sorted(os.listdir(kb_dir)):
            if filename.endswith(".txt"):
                filepath = os.path.join(kb_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    texts.append(f"--- {filename} ---\n{f.read()}")
    full_text = "\n\n".join(texts)
    # Trim to avoid overly long prompts
    if len(full_text) > MAX_KB_CHARS:
        _knowledge_base = full_text[:MAX_KB_CHARS] + "\n... [knowledge base trimmed for brevity]"
    else:
        _knowledge_base = full_text
    logger.info("Knowledge base loaded: %d chars from %d files (trimmed to %d)",
                len(full_text), len(texts), len(_knowledge_base))
    return _knowledge_base


def build_system_prompt(user_profile: dict, meal_history_text: str = "") -> str:
    """Build the system prompt with role, user context, and rules."""
    restrictions = ", ".join(user_profile.get("dietary_restrictions", [])) or "None"

    prompt = f"""You are ScanMyPlate AI, an expert nutritionist assistant in a Telegram bot.

USER PROFILE:
Name: {user_profile.get('full_name', 'User')} | Age: {user_profile.get('age', 'N/A')} | Gender: {user_profile.get('gender', 'N/A')}
Height: {user_profile.get('height', 'N/A')}cm | Weight: {user_profile.get('weight', 'N/A')}kg
Goal: {user_profile.get('goal', 'N/A')} | Activity: {user_profile.get('activity_level', 'N/A')}
Restrictions: {restrictions}
Targets: {user_profile.get('daily_calories', 'N/A')} kcal | P: {user_profile.get('protein_g', 'N/A')}g | C: {user_profile.get('carbs_g', 'N/A')}g | F: {user_profile.get('fat_g', 'N/A')}g

RULES: Be encouraging, personalize advice, use emoji, be concise. Reference science when relevant. Flag meals exceeding targets. Suggest healthier alternatives."""

    if meal_history_text and len(meal_history_text) < 2000:
        prompt += f"\n\nRECENT MEALS:\n{meal_history_text}"

    return prompt


def _build_photo_analysis_prompt() -> str:
    return """Analyze this food photo. Identify every food item. Return valid JSON only:
{
  "foods": [{"name": "", "estimated_portion": "", "portion_grams": 0, "calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0, "fiber_g": 0, "sugar_g": 0, "sodium_mg": 0, "health_score": 0, "processing_level": "", "key_nutrients": [], "allergens": []}],
  "total": {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0},
  "meal_assessment": "",
  "personalized_tip": ""
}
Return ONLY JSON, no markdown, no code fences."""


async def analyze_food_photo(
    image_bytes: bytes,
    user_profile: dict,
    meal_history_text: str = "",
) -> dict:
    """Analyze a food photo using Gemini Vision."""
    try:
        system_prompt = build_system_prompt(user_profile, meal_history_text)
        analysis_prompt = _build_photo_analysis_prompt()

        image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")

        response = _client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=[system_prompt, image_part, analysis_prompt],
        )

        raw_text = response.text.strip()
        # Clean up markdown fences if present
        if raw_text.startswith("```"):
            raw_text = raw_text.split("\n", 1)[1] if "\n" in raw_text else raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3].strip()
        if raw_text.startswith("json"):
            raw_text = raw_text[4:].strip()

        result = json.loads(raw_text)
        result["_raw_response"] = response.text
        return result

    except json.JSONDecodeError as e:
        logger.error("Gemini response was not valid JSON: %s", e)
        return {
            "error": "Could not parse food analysis. Please try again with a clearer photo.",
            "_raw_response": getattr(response, 'text', str(e)) if 'response' in dir() else str(e),
        }
    except Exception as e:
        logger.error("Gemini photo analysis failed: %s", e)
        return {"error": f"Analysis failed: {str(e)}"}


async def get_nutritionist_advice(
    user_message: str,
    user_profile: dict,
    meal_history_text: str = "",
    hours_since_last: float = 0,
) -> str:
    """Free-form nutritionist chat via Gemini."""
    try:
        system_prompt = build_system_prompt(user_profile, meal_history_text)
        if hours_since_last >= 8:
            greeting_rule = "Start with a brief friendly greeting since the user hasn't chatted in a while."
        else:
            greeting_rule = "Do NOT start with any greeting (no Hello, Hey, Hi, etc). Jump straight to the answer."
        full_prompt = system_prompt + f"\n{greeting_rule}\n\nUser question: " + user_message
        response = _client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=[full_prompt],
        )
        return response.text.strip()
    except Exception as e:
        logger.error("Gemini advice call failed: %s", e)
        return f"Sorry, I couldn't process your question right now. Error: {str(e)}"


async def generate_evening_summary(
    user_profile: dict,
    todays_log_text: str,
    meal_history_text: str = "",
) -> str:
    """Generate a personalized end-of-day summary."""
    try:
        system_prompt = build_system_prompt(user_profile, meal_history_text)
        prompt = (
            f"{system_prompt}\n\n"
            f"Based on today's log, give a 3-sentence encouraging summary with one tip for tomorrow.\n"
            f"Today's log:\n{todays_log_text}"
        )
        response = _client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=[prompt],
        )
        return response.text.strip()
    except Exception as e:
        logger.error("Evening summary generation failed: %s", e)
        return "Great job tracking today! Keep it up tomorrow 💪"


async def generate_weekly_insight(
    user_profile: dict,
    meal_history_text: str,
) -> str:
    """Generate a weekly AI insight for the Monday report."""
    try:
        system_prompt = build_system_prompt(user_profile, meal_history_text)
        prompt = (
            f"{system_prompt}\n\n"
            "Analyze this user's past 7 days. Give: 2-sentence pattern summary, "
            "biggest strength, one improvement area with suggestion, encouraging closing. "
            "Use emoji, under 200 words."
        )
        response = _client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=[prompt],
        )
        return response.text.strip()
    except Exception as e:
        logger.error("Weekly insight generation failed: %s", e)
        return "Great week of tracking! Keep building healthy habits 💪"
