"""Gemini calls that must return JSON matching a pydantic schema."""
import os

DEFAULT_MODEL = "gemini-3.8-flash"


class LlmUnavailable(Exception):
    pass


def available():
    return bool(os.getenv("GEMINI_API_KEY"))


def generate_json(prompt, schema):
    if not available():
        raise LlmUnavailable("Set the GEMINI_API_KEY environment variable and restart the AI service.")
    from google import genai
    from google.genai import types

    try:
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", DEFAULT_MODEL),
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json", response_schema=schema, temperature=0.6),
        )
        return schema.model_validate_json(response.text).model_dump()
    except Exception as error:  # rate limit, bad key, network, malformed output
        raise LlmUnavailable(f"Gemini request failed: {error}") from error
