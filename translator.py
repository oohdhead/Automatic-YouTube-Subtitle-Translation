from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

def translate_to_english(korean_text):
    response = client.chat.completions.create(
        model="gpt-4o-mini",   # 번역은 mini로 충분 + 비용 절감
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a subtitle translator. "
                    "Translate Korean subtitles into natural English. "
                    "Keep it short and subtitle-style. "
                    "Return only the translated text, nothing else."
                )
            },
            {
                "role": "user",
                "content": korean_text
            }
        ],
        max_tokens=200
    )
    return response.choices[0].message.content.strip()