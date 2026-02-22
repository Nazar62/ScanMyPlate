from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
from schemas.report_schema import DailyReport

class PDFService:
    @staticmethod
    def generate_nutrition_report(report: DailyReport) -> BytesIO:
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        p.setFont("Helvetica-Bold", 24)
        p.drawString(100, 750, f"Nutrition Report: {report.date}")
        
        p.setFont("Helvetica", 14)
        p.drawString(100, 700, f"Total Calories: {report.totals.calories:.0f} kcal")
        p.drawString(100, 680, f"Protein: {report.totals.protein:.1f}g")
        p.drawString(100, 660, f"Carbs: {report.totals.carbs:.1f}g")
        p.drawString(100, 640, f"Fats: {report.totals.fats:.1f}g")
        
        p.drawString(100, 600, "Meals Consumed:")
        y = 580
        for meal in report.meals:
            p.drawString(120, y, f"- {meal.food_item.name} ({meal.meal_type}): {meal.food_item.calories:.0f} kcal")
            y -= 20
            
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return buffer
