import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

def ask_llm(prompt):
    load_dotenv()

    api_key=os.getenv("GEMINI_API_KEY")
    model=os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError("Gemeni Api is not there")
    if not model:
        raise ValueError("Model not found")
    
    client=genai.Client(api_key=api_key)
    
    if not prompt:
        raise ValueError("There is no Prompt, give it")
    
    try:
        for attempts in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )
                
                return response.text

            except errors.APIError as e:

                if e.code not in (429,503):
                    raise
                if attempts==2:
                    raise
                time.sleep(2**attempts)
    finally:
        client.close()


