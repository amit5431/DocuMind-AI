from google import genai
from src.config.settings import Settings

client = genai.Client(api_key=Settings.GEMINI_API_KEY)

print("Configured model:", repr(Settings.GEMINI_MODEL))

for model in client.models.list():
    if model.supported_actions and "generateContent" in model.supported_actions:
        print(model.name)