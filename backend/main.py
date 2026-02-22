from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from routers import auth_router, food_router, meal_router, report_router, chat_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set up CORS
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include Routers
app.include_router(auth_router.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(food_router.router, prefix=f"{settings.API_V1_STR}/food", tags=["food"])
app.include_router(meal_router.router, prefix=f"{settings.API_V1_STR}/meals", tags=["meals"])
app.include_router(report_router.router, prefix=f"{settings.API_V1_STR}/reports", tags=["reports"])
app.include_router(chat_router.router, prefix=f"{settings.API_V1_STR}/chat", tags=["chat"])

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"message": "An unexpected error occurred. Please try again later.", "detail": str(exc)},
    )

@app.get("/")
def root():
    return {"message": "Welcome to ScanMyPlate API", "version": "1.0.0"}
