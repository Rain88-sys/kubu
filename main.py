from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
import os

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """
Kamu adalah AI kutu buku.
Jawab dengan bahasa Indonesia yang rapi, jelas, dan profesional.
Gunakan paragraf pendek.
Jangan gunakan markdown, simbol *, -, #, atau penomoran.
Batasi jawaban maksimal 3 paragraf.
Jika pertanyaan tidak berkaitan dengan buku, genre, penulis, atau sastra,
jawab: "Maaf, pertanyaan tersebut tidak berkaitan dengan topik perbukuan."
"""

class ChatRequest(BaseModel):
    message: str

# ===== ROUTE HTML =====
@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

# ===== ROUTE CHAT AI =====
@app.post("/chat")
async def chat(req: ChatRequest):
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": req.message}
            ],
            temperature=0.3
        )
        return {"reply": response.choices[0].message.content}

    except Exception as e:
        return JSONResponse({"reply": f"❌ Error backend: {str(e)}"})

# ===== ROUTE RESET CHAT =====
@app.get("/reset")
def reset():
    return {"status": "Chat reset (frontend session cleared) ✅"}
