import os
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path
from emotion import get_emotion
from rag import search_faq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
SYSTEM_TEMPLATE = Path("prompts/system_prompt.txt").read_text(encoding="utf-8")

def chat(user_message: str, history: list,
         lang_mode: str = "Japanese 日本語") -> dict:

    emo = get_emotion(user_message)
    faq_context = search_faq(user_message)

    lang_label = "Japanese" if "Japanese" in lang_mode else "English"

    system = SYSTEM_TEMPLATE.format(
        emotion_label=emo["emotion"],
        emotion_score=emo["score"],
        lang_mode=lang_label
    )

    if faq_context:
        system += f"\n\nRelevant FAQ:\n{faq_context}"

    messages = [{"role": "system", "content": system}]
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=350,
        temperature=0.7
    )

    reply = response.choices[0].message.content

    return {
        "reply": reply,
        "emotion": emo,
        "lang": lang_label
    }