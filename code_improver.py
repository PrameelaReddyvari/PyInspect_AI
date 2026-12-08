
import os
import json
import re
from pathlib import Path

from google import genai
from dotenv import load_dotenv


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


MODEL_NAMES = [
    "gemini-3.1-flash-lite",
    "gemini-3.8-flash"
]


def extract_json(text):
    """
    Extract JSON from Gemini's response.
    Handles responses wrapped in Markdown code fences.
    """

    text = text.strip()

    # Remove Markdown code fences
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


def improve_python_code(source_code):

    if not isinstance(source_code, str) or not source_code.strip():
        return {
            "success": False,
            "message": "Please provide Python code."
        }

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "success": False,
            "message": (
                "Gemini API key is missing. "
                "Please check your .env file."
            )
        }

    prompt = f"""
You are an expert Python code reviewer and programming teacher.

Analyze the submitted Python code and suggest meaningful improvements.

Your tasks:
1. Identify readability and naming improvements.
2. Identify unnecessary or repeated code.
3. Suggest better Python practices.
4. Identify possible errors when they are apparent.
5. Provide a complete improved version of the code.
6. Preserve the original program's intended functionality.
7. Do not invent libraries or dependencies unnecessarily.
8. Do not execute the submitted code.
9. Do not include explanations inside the improved code unless useful.

Return ONLY valid JSON in this exact structure:

{{
    "summary": "Short explanation of the main improvements",
    "suggestions": [
        "First improvement",
        "Second improvement"
    ],
    "improved_code": "Complete improved Python code"
}}

Important:
- improved_code must contain the complete Python program.
- Escape newline characters and quotation marks correctly for JSON.
- If the code has syntax errors, try to correct them.
- Do not claim that the improved code was executed or tested.

SUBMITTED PYTHON CODE:

{source_code}
"""

    try:
        client = genai.Client(api_key=api_key)

        last_error = None

        for model_name in MODEL_NAMES:

            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )

                response_text = getattr(response, "text", None)

                if not response_text:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                result = extract_json(response_text)

                improved_code = result.get("improved_code")
                suggestions = result.get("suggestions", [])
                summary = result.get("summary", "")

                if not isinstance(improved_code, str):
                    raise ValueError(
                        "Improved code was not returned correctly."
                    )

                if not improved_code.strip():
                    raise ValueError(
                        "Gemini returned empty improved code."
                    )

                if not isinstance(suggestions, list):
                    suggestions = []

                return {
                    "success": True,
                    "summary": str(summary),
                    "suggestions": suggestions,
                    "improved_code": improved_code,
                    "model": model_name
                }

            except Exception as error:
                last_error = error

                print(
                    f"Code improvement failed with "
                    f"{model_name}: {error}"
                )

        return {
            "success": False,
            "message": (
                "AI code improvement is temporarily unavailable. "
                "Please try again later. "
                f"Details: {str(last_error)}"
            )
        }

    except Exception as error:
        print("Code improvement error:", repr(error))

        return {
            "success": False,
            "message": (
                "Unable to generate code improvements. "
                f"Details: {str(error)}"
            )
        }
