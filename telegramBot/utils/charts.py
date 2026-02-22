"""Chart generation using matplotlib."""
import io
import logging
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)

BRAND_GREEN = "#13EC13"
COLORS = {"protein": "#3B82F6", "carbs": "#FBBF24", "fat": "#F43F5E", "remaining": "#E2E8F0"}


def generate_calorie_donut(consumed: float, target: float) -> bytes:
    """Generate a donut chart for calorie progress."""
    pct = min(consumed / max(target, 1), 1.5)
    remaining = max(target - consumed, 0)

    fig, ax = plt.subplots(1, 1, figsize=(4, 4), dpi=150)
    sizes = [consumed, remaining] if remaining > 0 else [consumed]
    colors = [BRAND_GREEN, "#E2E8F0"] if remaining > 0 else [BRAND_GREEN]

    wedges, _ = ax.pie(sizes, colors=colors, startangle=90, wedgeprops={"width": 0.35})
    ax.text(0, 0.05, f"{int(consumed)}", ha="center", va="center", fontsize=28, fontweight="bold")
    ax.text(0, -0.15, f"/ {int(target)} kcal", ha="center", va="center", fontsize=11, color="#64748B")
    ax.set_aspect("equal")
    plt.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def generate_macro_bars(totals: dict, targets: dict) -> bytes:
    """Generate a horizontal bar chart comparing macros vs goals."""
    labels = ["Protein", "Carbs", "Fat"]
    consumed = [totals.get("protein_g", 0), totals.get("carbs_g", 0), totals.get("fat_g", 0)]
    goals = [targets.get("protein_g", 100), targets.get("carbs_g", 200), targets.get("fat_g", 65)]
    bar_colors = [COLORS["protein"], COLORS["carbs"], COLORS["fat"]]

    fig, ax = plt.subplots(figsize=(5, 2.5), dpi=150)
    y_pos = range(len(labels))

    ax.barh(y_pos, goals, height=0.4, color="#E2E8F0", label="Target")
    ax.barh(y_pos, consumed, height=0.4, color=bar_colors, label="Consumed")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontweight="bold")
    ax.set_xlabel("Grams")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for i, (c, g) in enumerate(zip(consumed, goals)):
        ax.text(max(c, g) + 2, i, f"{c:.0f}/{g}g", va="center", fontsize=9)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def generate_weekly_chart(weekly_data: list) -> bytes:
    """Generate a week line/bar chart for calories."""
    dates = [d["date"][-5:] for d in weekly_data]  # MM-DD
    cals = [d.get("calories", 0) for d in weekly_data]

    fig, ax = plt.subplots(figsize=(6, 3), dpi=150)
    ax.bar(dates, cals, color=BRAND_GREEN, alpha=0.8, width=0.6)
    ax.set_ylabel("Calories")
    ax.set_title("Weekly Calorie Intake", fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=45)
    plt.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()
