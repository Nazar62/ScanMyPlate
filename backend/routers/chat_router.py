from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from core.database import get_db
from core.dependencies import get_current_user
from core.config import settings
import google.generativeai as genai

genai.configure(api_key=settings.GEMINI_API_KEY)

router = APIRouter()


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@router.post("/send", response_model=ChatResponse)
async def send_message(
    chat_msg: ChatMessage,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    model = genai.GenerativeModel("gemini-2.5-flash")

    system_prompt = (
        "You are UranAI, a friendly and knowledgeable nutrition assistant. "
        "You help users with meal planning, calorie counting, dietary advice, "
        "macro tracking, and healthy eating habits. "
        "Keep your answers concise, helpful, and encouraging. "
        "If a user asks something unrelated to nutrition or health, "
        "gently redirect them back to health and nutrition topics. "
        "Use emojis sparingly to keep the tone friendly."
    )

    full_prompt = f"{system_prompt}\n\nUser: {chat_msg.message}\nAssistant:"

    response = model.generate_content(full_prompt)

    return ChatResponse(reply=response.text.strip())
