# ScanMyPlate API Backend

A production-ready FastAPI backend for the ScanMyPlate mobile app, featuring AI-powered food photo analysis, barcode lookup, and nutritional reporting.

## Tech Stack
- **FastAPI**: Main web framework
- **PostgreSQL**: Primary database with SQLAlchemy ORM
- **Alembic**: Database migrations
- **Google Gemini 1.5 Flash**: For image-to-nutrition analysis
- **Open Food Facts API**: For barcode identification
- **USDA FoodData Central API**: For comprehensive food data
- **ReportLab**: For PDF report generation

## Setup Instructions

### 1. Requirements
Ensure you have Python 3.9+ and PostgreSQL installed.

### 2. Environment Configuration
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Fill in your `SECRET_KEY`, `OPENAI_API_KEY`, and `USDA_API_KEY`.

### 3. Installation
Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Database Setup
Initialize the database and run migrations:
```bash
# Ensure PostgreSQL is running and you've created the 'scanmyplate' db
alembic init alembic
# In alembic/env.py, set target_metadata to Base.metadata from models
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 5. Running the Application
Start the development server:
```bash
uvicorn main:app --reload
```
Access the API documentation at: [http://localhost:8000/docs](http://localhost:8000/docs)

## API Endpoints Summary

### Auth
- `POST /auth/register`: Create a new user
- `POST /auth/login`: Authenticate and receive JWT
- `GET /auth/me`: Get current user profile

### Food
- `POST /food/analyze-photo`: Identify food and nutrition from image
- `GET /food/barcode/{code}`: Lookup barcode in Open Food Facts
- `GET /food/search`: Search USDA database

### Meals
- `POST /meals/log`: Log a consumed meal
- `GET /meals/today`: Get logs for current day

### Reports
- `GET /reports/daily`: Today's nutrition summary
- `GET /reports/export/pdf`: Download PDF report
