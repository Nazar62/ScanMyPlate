from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
from core.dependencies import get_current_user
from core.database import get_db
from models.food_item import FoodItem
from services.ai_service import AIService
from services.barcode_service import BarcodeService
from services.nutrition_service import NutritionService
from schemas.food_schema import AIPhotoAnalysisResponse, FoodItemResponse, FoodItemCreate

router = APIRouter()

@router.post("/", response_model=FoodItemResponse)
def create_food(
    food_in: FoodItemCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    new_food = FoodItem(**food_in.model_dump())
    db.add(new_food)
    db.commit()
    db.refresh(new_food)
    return new_food

@router.post("/analyze-photo", response_model=AIPhotoAnalysisResponse)
async def analyze_photo(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user)
):
    contents = await file.read()
    try:
        return await AIService.analyze_food_image(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Analysis failed: {str(e)}")

@router.post("/identify-photo")
async def identify_photo(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user)
):
    """Take a food photo, identify the dish name via Gemini, then look it up on USDA."""
    contents = await file.read()
    try:
        food_name = await AIService.identify_food_name(contents)
        usda_results = NutritionService.search_usda_food(food_name)
        return {
            "identified_name": food_name,
            "usda_results": [r.model_dump() for r in usda_results]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Identification failed: {str(e)}")


@router.get("/barcode/{code}", response_model=FoodItemCreate)
def lookup_barcode(code: str, current_user = Depends(get_current_user)):
    product = BarcodeService.lookup_barcode(code)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.get("/search", response_model=List[FoodItemCreate])
def search_food(query: str, current_user = Depends(get_current_user)):
    return NutritionService.search_usda_food(query)
