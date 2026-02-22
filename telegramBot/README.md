# 🥗 ScanMyPlate Telegram Bot

AI-powered nutrition tracking bot built with Python, Google Gemini, and python-telegram-bot.

## Features

- 📷 **Food Photo Analysis** — Send a food photo and get instant AI-powered nutrition breakdown
- 🤖 **AI Nutritionist** — Ask any nutrition question with `/ask`
- 📊 **Daily/Weekly Reports** — Charts, progress bars, and AI insights
- 📄 **PDF Export** — Download detailed daily reports
- 🔢 **Barcode Scanning** — Look up packaged foods via Open Food Facts
- 🔍 **USDA Search** — Search the USDA food database
- 💧 **Water Tracking** — Quick-log water intake
- ⚖️ **Weight Tracking** — Log weight and see BMI trends
- ⏰ **Smart Reminders** — Morning, lunch, and evening summaries
- 📚 **Science-Based** — Targets calculated using peer-reviewed formulas

## Setup

### 1. Get API Keys

**Telegram Bot Token:**
1. Open [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow the prompts
3. Copy the bot token

**Gemini API Key:**
1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Click "Create API Key"
3. Copy the key

**USDA API Key (optional):**
1. Go to [USDA FoodData Central](https://fdc.nal.usda.gov/api-key-signup.html)
2. Sign up for a free API key

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Set Up Database

```bash
# Create a PostgreSQL database
createdb scanmyplate_bot

# Update DATABASE_URL in .env
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Add Research Papers (Optional)

Place your nutrition research papers in `knowledge_base/nutrition_research.txt`:

```
Title: Your Paper Title
Authors: Author1, Author2
Year: 2024
Key Findings:
- Finding 1
- Finding 2
```

The bot will automatically load these into the AI's context.

### 6. Run the Bot

```bash
python main.py
```

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Set up your profile |
| `/help` | Show all commands |
| 📷 Send Photo | AI food analysis |
| `/ask [question]` | Ask the AI nutritionist |
| `/log [food]` | Manual food search (USDA) |
| `/barcode [code]` | Barcode product lookup |
| `/water` | Log water intake |
| `/weight [kg]` | Log weight |
| `/report` | Generate reports (daily/weekly/PDF) |
| `/profile` | View your profile |
| `/editprofile [field] [value]` | Edit profile field |
| `/setgoal [goal]` | Change health goal |
| `/setactivity [level]` | Change activity level |
| `/settings` | View settings |
| `/timezone [offset]` | Set timezone |
| `/restrictions [list]` | Update dietary restrictions |
| `/resetprofile` | Reset and start over |

## Health Goals

- `lose weight` — TDEE - 500 kcal
- `lose weight fast` — TDEE - 750 kcal
- `maintain` — TDEE
- `gain muscle` — TDEE + 300 kcal
- `gain weight` — TDEE + 500 kcal

## Activity Levels

- `sedentary` — Desk job, little exercise (×1.2)
- `lightly active` — Light exercise 1-3 days/week (×1.375)
- `active` — Moderate exercise 3-5 days/week (×1.55)
- `very active` — Hard exercise 6-7 days/week (×1.725)
- `extra active` — Athlete, physical job (×1.9)

## Scientific References

- Mifflin-St Jeor BMR Formula (Mifflin et al., 1990)
- Ainsworth Activity Compendium (2011)
- ISSN Protein Position Stand (Jäger et al., 2017)
- ACSM Macronutrient Guidelines (2016)
- NIH Dietary Reference Intakes (IOM, 2005)
- AHA Fiber Recommendations (2019)
- WHO BMI Classification
- CDC BMI-for-Age Growth Charts
- Devine Ideal Body Weight Formula

## Architecture

```
telegramBot/
├── main.py                    # Entry point + scheduled jobs
├── core/                      # Config, database, validators
├── data/                      # Weight + calorie lookup tables
├── knowledge_base/            # Science research text files
├── models/                    # SQLAlchemy ORM models
├── services/                  # Gemini, USDA, barcode, reports, PDF
├── handlers/                  # Telegram message handlers
├── keyboards/                 # Reply + inline keyboards
└── utils/                     # Formatters, charts, meal history
```
