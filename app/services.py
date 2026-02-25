import os
import requests
import re

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def clean_text(text):
    """
    Remove markdown, extra newlines and clean formatting
    """
    text = re.sub(r"\*\*", "", text)
    text = re.sub(r"\n+", "\n\n", text)
    return text.strip()


def ask_groq(prompt):

    if not GROQ_API_KEY:
        return "API key not configured."

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {
                "role": "system",
                "content": """
                You are a professional blog writer.
                Write a well-structured, engaging, SEO-friendly blog article.
                Use proper paragraphs.
                Do not use markdown symbols, bullet points, or numbering.
                Make it readable and clean.
                """
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1200
    }

    try:
        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload,
            timeout=20
        )

        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        return clean_text(content)

    except requests.exceptions.Timeout:
        return "Request timed out. Please try again."

    except requests.exceptions.RequestException as e:
        return f"Groq API Error: {str(e)}"

    except Exception as e:
        return f"Unexpected Error: {str(e)}"