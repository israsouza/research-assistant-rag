import os
from google import genai
from google.genai import types

_DEFAULT_MODEL = "gemini-2.5-flash-lite"

_SYSTEM_PROMPT = (
    "You are a research assistant specialized in academic papers and articles. "
    "Answer questions based solely on the provided context excerpts. "
    "If the context is insufficient to answer, say so clearly. "
    "Always mention which source document(s) support your answer. "
    "Respond in the same language the question was asked."
)


class LLMClient:
    def __init__(self, model: str = _DEFAULT_MODEL):
        self._client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self._model = model

    def answer(self, question: str, context: str) -> str:
        prompt = (
            f"Context excerpts from uploaded documents:\n\n{context}\n\n"
            f"Question: {question}"
        )
        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM_PROMPT,
            ),
        )
        return response.text
