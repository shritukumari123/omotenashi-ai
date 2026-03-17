import re
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
_client = None

def get_client():
    global _client
    if _client is None:
        _client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return _client

def detect_language(text: str) -> str:
    jp = re.compile(r'[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9fff]')
    return "japanese" if jp.search(text) else "english"

def get_emotion(text: str) -> dict:
    client = get_client()
    lang = detect_language(text)

    prompt = f"""Analyze the emotion in this customer message.
Reply with ONLY one word from this list:
frustrated, confused, neutral

Message: "{text}"

Rules:
- frustrated = angry, upset, complaining, very unhappy
- confused = unsure, asking questions, worried, sad
- neutral = happy, satisfied, polite, calm

Reply with just one word:"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=5,
            temperature=0
        )
        emotion = response.choices[0].message.content.strip().lower()

        # Clean up — keep only valid emotions
        if "frustrat" in emotion:
            emotion = "frustrated"
        elif "confus" in emotion:
            emotion = "confused"
        else:
            emotion = "neutral"

        # Score based on emotion type
        score_map = {
            "frustrated": 0.92,
            "confused": 0.75,
            "neutral": 0.60
        }

        return {
            "emotion": emotion,
            "score": score_map[emotion],
            "raw_label": emotion,
            "language": lang
        }

    except Exception as e:
        print(f"Emotion error: {e}")
        return {
            "emotion": "neutral",
            "score": 0.5,
            "raw_label": "neutral",
            "language": lang
        }