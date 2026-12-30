"""All calls to an AI service. Add a provider by adding a class to PROVIDERS."""
from utils.config import setting


class AIError(Exception):
    """A message that is safe to show the user."""


class GeminiProvider:
    def __init__(self):
        key = setting("GEMINI_API_KEY")
        if not key:
            raise AIError("No API key. Add GEMINI_API_KEY to your .env file or the app's secrets, then restart.")
        from google import genai
        from google.genai import types
        retry = types.HttpRetryOptions(attempts=3)
        self.client = genai.Client(api_key=key, http_options=types.HttpOptions(retry_options=retry))
        self.model = setting("GEMINI_MODEL", "gemini-3.5-flash-lite")

    def generate(self, system: str, prompt: str) -> str:
        from google.genai import errors, types
        try:
            response = self.client.models.generate_content(
                model=self.model, contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system))
        except errors.APIError as exc:
            if exc.code == 429:
                raise AIError("The free limit is used up for now. Try again later.") from exc
            raise AIError(f"Gemini returned error {exc.code}. Check your API key and model name, or try again.") from exc
        except Exception as exc:
            raise AIError("Could not reach Gemini. Check your internet connection.") from exc
        if not response.text:
            raise AIError("Gemini returned no text. Try rephrasing.")
        return response.text


PROVIDERS = {"gemini": GeminiProvider}


def get_provider():
    return PROVIDERS[setting("AI_PROVIDER", "gemini")]()
