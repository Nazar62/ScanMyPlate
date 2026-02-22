from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_daily_report_access():
    response = client.get("/api/v1/reports/daily")
    assert response.status_code in [200, 403, 401]

def test_pdf_export_access():
    response = client.get("/api/v1/reports/export/pdf")
    assert response.status_code in [200, 403, 401]
