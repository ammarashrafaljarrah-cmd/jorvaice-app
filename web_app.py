import os
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from gtts import gTTS
from pydantic import BaseModel
from faq_data import find_best_answer

app = FastAPI(title="JorVoice PWA")

os.makedirs("static/audio", exist_ok=True)


class QuestionRequest(BaseModel):
    query: str


@app.post("/api/ask")
async def ask_question(req: QuestionRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="السؤال فارغ")

    answer_text = find_best_answer(req.query)

    audio_filename = f"{uuid.uuid4().hex}.mp3"
    audio_path = os.path.join("static", "audio", audio_filename)
    tts = gTTS(text=answer_text, lang="ar")
    tts.save(audio_path)

    return {
        "answer": answer_text,
        "audio_url": f"/static/audio/{audio_filename}",
    }


app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def serve_home():
  from pathlib import Path

  BASE_DIR = Path(__file__).resolve().parent
  return HTMLResponse(
      (BASE_DIR / "static" / "index.html").read_text(encoding="utf-8")
  )
