import google.generativeai as genai

import os
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

for model in genai.list_models():
    if "generateContent" in model.supported_generation_methods:
        print(model.name)