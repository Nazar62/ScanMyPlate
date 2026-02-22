"""Text formatting helpers for Telegram messages."""


def progress_bar(current: float, target: float, width: int = 10) -> str:
    if target <= 0:
        return "░" * width
    ratio = min(current / target, 1.0)
    filled = int(ratio * width)
    return "█" * filled + "░" * (width - filled)


def format_number(n: float) -> str:
    if n >= 1000:
        return f"{n:,.0f}"
    return f"{n:.1f}" if n != int(n) else str(int(n))


def format_daily_summary(totals: dict, targets: dict) -> str:
    cal = totals.get("calories", 0)
    cal_target = targets.get("daily_calories", 2000)
    prot = totals.get("protein_g", 0)
    prot_target = targets.get("protein_g", 100)
    carbs = totals.get("carbs_g", 0)
    carbs_target = targets.get("carbs_g", 200)
    fat = totals.get("fat_g", 0)
    fat_target = targets.get("fat_g", 65)

    cal_pct = round(cal / max(cal_target, 1) * 100)
    prot_pct = round(prot / max(prot_target, 1) * 100)
    carbs_pct = round(carbs / max(carbs_target, 1) * 100)
    fat_pct = round(fat / max(fat_target, 1) * 100)

    return f"""📊 <b>Today's Progress</b>

🔥 Calories: {format_number(cal)} / {cal_target} kcal ({cal_pct}%)
{progress_bar(cal, cal_target)}

🥩 Protein: {format_number(prot)}g / {prot_target}g ({prot_pct}%)
{progress_bar(prot, prot_target)}

🌾 Carbs: {format_number(carbs)}g / {carbs_target}g ({carbs_pct}%)
{progress_bar(carbs, carbs_target)}

🧈 Fat: {format_number(fat)}g / {fat_target}g ({fat_pct}%)
{progress_bar(fat, fat_target)}"""


def format_food_analysis(analysis: dict) -> str:
    """Format Gemini food analysis result for Telegram."""
    if "error" in analysis:
        return f"❌ {analysis['error']}"

    foods = analysis.get("foods", [])
    total = analysis.get("total", {})
    assessment = analysis.get("meal_assessment", "")
    tip = analysis.get("personalized_tip", "")

    lines = ["🍽 <b>Food Analysis</b>\n"]
    for i, food in enumerate(foods, 1):
        score = food.get("health_score", 0)
        score_emoji = "🟢" if score >= 7 else "🟡" if score >= 4 else "🔴"
        lines.append(
            f"{i}. <b>{food['name']}</b> ({food.get('estimated_portion', '')})\n"
            f"   {food.get('calories', 0)} kcal | P: {food.get('protein_g', 0)}g "
            f"| C: {food.get('carbs_g', 0)}g | F: {food.get('fat_g', 0)}g\n"
            f"   {score_emoji} Health: {score}/10 | {food.get('processing_level', '')}"
        )

    lines.append(f"\n📊 <b>Total:</b> {total.get('calories', 0)} kcal | "
                 f"P: {total.get('protein_g', 0)}g | C: {total.get('carbs_g', 0)}g | "
                 f"F: {total.get('fat_g', 0)}g")

    if assessment:
        lines.append(f"\n💡 {assessment}")
    if tip:
        lines.append(f"\n🎯 {tip}")

    return "\n".join(lines)
