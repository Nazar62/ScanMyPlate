import json
import google.generativeai as genai
from core.config import settings
from schemas.food_schema import AIPhotoAnalysisResponse, NutritionResponse

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

class AIService:
    @staticmethod
    async def analyze_food_image(image_bytes: bytes) -> AIPhotoAnalysisResponse:
        # Initializing Gemini 1.5 Pro or Flash model
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = (
            "You are a nutrition expert. Analyze this food image and identify "
            "every food item visible. For each item estimate the portion size "
            "and provide: name, estimated_grams, calories, protein_g, carbs_g, "
            "fat_g, fiber_g, sugar_g. "
            "Return the data strictly as valid JSON with a 'foods' key containing an array of items. "
            "Do not include any other text or markdown formatting."
        )

        # Prepare the image parts for Gemini
        image_parts = [
            {
                "mime_type": "image/jpeg",
                "data": image_bytes
            }
        ]

        # Generate response
        response = model.generate_content([prompt, image_parts[0]])
        
        # Clean the response text from potential markdown block indicators
        text_response = response.text.strip()
        if text_response.startswith("```json"):
            text_response = text_response[7:-3].strip()
        elif text_response.startswith("```"):
            text_response = text_response[3:-3].strip()
            
        try:
            data = json.loads(text_response)
            # Validate data with Pydantic
            return AIPhotoAnalysisResponse(**data)
        except json.JSONDecodeError as e:
            # Handle potential JSON parsing errors
            raise ValueError(f"Failed to parse Gemini response as JSON: {text_response}") from e
        except Exception as e:
            raise e

    @staticmethod
    async def identify_food_name(image_bytes: bytes) -> str:
        """Send a food photo to Gemini and get ONLY the dish name back."""
        model = genai.GenerativeModel('gemini-2.5-flash')

        prompt = (
            "You are a food identification expert. Look at this food image and "
            "identify the main dish or food item. Return ONLY the name of the dish "
            "as a single short string (e.g. 'grilled chicken breast', 'caesar salad', "
            "'pepperoni pizza'). Do not include any other text, explanation, "
            "or formatting. Just the food name."
        )

        image_parts = [{
            "mime_type": "image/jpeg",
            "data": image_bytes
        }]

        response = model.generate_content([prompt, image_parts[0]])
        return response.text.strip()
