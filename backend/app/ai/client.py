import json
from typing import Iterable

from google import genai
from openai import OpenAI

from app.ai.prompts import (
    LEAD_SCORING_SYSTEM_PROMPT,
    LEAD_SCORING_USER_PROMPT,
    EMAIL_GENERATION_SYSTEM_PROMPT,
    EMAIL_GENERATION_USER_PROMPT,
)
from app.config.settings import get_settings


settings = get_settings()


class AIClient:
    def __init__(self) -> None:
        self.provider = settings.llm_provider.lower().strip()
        self._resolved_google_model: str | None = None
        self._discovered_google_models: list[str] = []

        if self.provider == "openai":
            if not settings.openai_api_key or settings.openai_api_key.startswith("your_"):
                raise ValueError("OPENAI_API_KEY is not configured. Set a valid key in backend/.env.")
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = settings.openai_model
        elif self.provider in {"google", "gemini"}:
            if not settings.google_api_key or settings.google_api_key.startswith("your_"):
                raise ValueError("GOOGLE_API_KEY is not configured. Set a valid key in backend/.env.")
            self.client = genai.Client(api_key=settings.google_api_key)
            self.model = settings.google_model
            self._discovered_google_models = self._discover_google_models()
        else:
            raise ValueError("Unsupported LLM_PROVIDER. Use 'openai' or 'google'.")

    @staticmethod
    def _normalize_model_name(name: str) -> str:
        return name.replace("models/", "").strip()

    @staticmethod
    def _model_supports_generation(model_obj: object) -> bool:
        method_fields = [
            getattr(model_obj, "supported_actions", None),
            getattr(model_obj, "supported_methods", None),
            getattr(model_obj, "supported_generation_methods", None),
        ]

        merged: list[str] = []
        for field in method_fields:
            if isinstance(field, Iterable) and not isinstance(field, (str, bytes)):
                merged.extend([str(x) for x in field])

        if not merged:
            return True

        methods = " ".join(merged).lower()
        return "generatecontent" in methods or "generate_content" in methods

    def _discover_google_models(self) -> list[str]:
        discovered: list[str] = []
        try:
            for model_obj in self.client.models.list():
                raw_name = str(getattr(model_obj, "name", "") or "")
                if not raw_name:
                    continue
                name = self._normalize_model_name(raw_name)
                lowered = name.lower()
                if "gemini" not in lowered:
                    continue
                if "embedding" in lowered or "embed" in lowered:
                    continue
                if not self._model_supports_generation(model_obj):
                    continue
                discovered.append(name)
        except Exception:
            return []

        # Keep stable order but remove duplicates.
        unique: list[str] = []
        seen = set()
        for m in discovered:
            if m in seen:
                continue
            seen.add(m)
            unique.append(m)
        return unique

    def _google_model_candidates(self) -> list[str]:
        fallback = [
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash",
            "gemini-1.5-flash-latest",
        ]

        candidates = [self.model] + self._discovered_google_models + fallback

        unique: list[str] = []
        seen = set()
        for model in candidates:
            normalized = self._normalize_model_name(str(model))
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            unique.append(normalized)
        return unique

    def _generate(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        if self.provider == "openai":
            response = self.client.chat.completions.create(
                model=self.model,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return (response.choices[0].message.content or "").strip()

        prompt = f"{system_prompt}\n\n{user_prompt}"

        if self._resolved_google_model:
            response = self.client.models.generate_content(
                model=self._resolved_google_model,
                contents=prompt,
                config={"temperature": temperature},
            )
            return (getattr(response, "text", "") or "").strip()

        model_candidates = self._google_model_candidates()
        last_exc = None

        for model in model_candidates:
            try:
                response = self.client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={"temperature": temperature},
                )
                text = (getattr(response, "text", "") or "").strip()
                if text:
                    self._resolved_google_model = model
                    return text
            except Exception as exc:
                last_exc = exc
                continue

        raise RuntimeError(
            f"Google model generation failed. Tried={model_candidates}. "
            f"Discovered={self._discovered_google_models}. Last error: {last_exc}"
        )

    def score_lead(self, lead_data: dict) -> str:
        payload = json.dumps(lead_data, ensure_ascii=True)
        content = self._generate(
            LEAD_SCORING_SYSTEM_PROMPT,
            LEAD_SCORING_USER_PROMPT.format(lead_payload=payload),
            0,
        )
        content = content.splitlines()[0].strip() if content else ""
        return self._normalize_priority(content)

    def generate_email(self, lead_data: dict, score: str) -> str:
        payload = json.dumps(lead_data, ensure_ascii=True)
        return self._generate(
            EMAIL_GENERATION_SYSTEM_PROMPT,
            EMAIL_GENERATION_USER_PROMPT.format(score=score, lead_payload=payload),
            0.2,
        )
    @staticmethod
    def _normalize_priority(raw_score: str) -> str:
        normalized = (raw_score or "").strip().lower()
        if normalized == "high":
            return "High"
        if normalized == "medium":
            return "Medium"
        if normalized == "low":
            return "Low"
        return "Medium"
