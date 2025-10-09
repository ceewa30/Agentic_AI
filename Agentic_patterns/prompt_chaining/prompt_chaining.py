import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api)

original_text = "Large language models are powerful AI system trained on vast amounts of text data. They can generate human-like text, translate languages, write different kinds of creative content, and answer your questions in an informative way."

prompt1 = f"summarize the following text in one sentence: {original_text}"

response1 = client.models.generate_content(
    model='gemini-2.0-flash',
    contents=prompt1
)
summary = response1.text.strip()
print("Summary:", summary)

prompt2 = f"Translate the following summary into French, only return the translation, no other text: {summary}"

response2 = client.models.generate_content(
    model='gemini-2.0-flash',
    contents=prompt2
)
translation = response2.text.strip()
print("Translation:", translation)