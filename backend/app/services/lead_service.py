from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
import re

from app.ai.client import AIClient
from app.email.service import EmailService


class LeadAutomationService:
    def __init__(self) -> None:
        self.ai_client = AIClient()
        self.email_service = EmailService()

    @staticmethod
    def _extract_budget_amount(budget_text: str) -> int:
        raw = (budget_text or "").lower().strip()
        if not raw:
            return 0
        cleaned = raw.replace(",", "").replace(" ", "")
        numbers = [int(x) for x in re.findall(r"\d+", cleaned)]
        return max(numbers) if numbers else 0

    @staticmethod
    def _score_from_budget(budget_text: str) -> str | None:
        amount = LeadAutomationService._extract_budget_amount(budget_text)
        if amount <= 0:
            return None
        if 1000 <= amount <= 2500:
            return "Low"
        if 2501 <= amount <= 4000:
            return "Medium"
        if amount > 4000:
            return "High"
        return "Low"

    @staticmethod
    def _build_subject(lead_payload: dict, score: str) -> str:
        first_name = (lead_payload.get("first_name") or "Traveler").strip()
        destination = (lead_payload.get("place_or_hotel") or lead_payload.get("country") or "your destination").strip()
        return f"{first_name}, your {destination} luxury travel request ({score} priority)"

    @staticmethod
    def _signature() -> str:
        return "Kind regards,\nLuxury Travel Concierge Team"

    @staticmethod
    def _infer_budget_tier(budget_text: str) -> str:
        raw = (budget_text or "").lower().strip()
        if not raw:
            return "unknown"

        if any(token in raw for token in ["luxury", "premium", "high-end", "ultra", "no limit"]):
            return "premium"
        if any(token in raw for token in ["low", "cheap", "economy", "budget", "under"]):
            return "entry"

        numbers = [int(x) for x in re.findall(r"\d+", raw)]
        amount = max(numbers) if numbers else 0
        if amount >= 12000:
            return "premium"
        if amount >= 5000:
            return "comfort"
        if amount > 0:
            return "entry"
        return "unknown"

    def _fallback_email_by_score(self, lead_payload: dict, score: str) -> str:
        title = (lead_payload.get("title") or "").strip()
        last_name = (lead_payload.get("last_name") or "").strip()
        destination = (lead_payload.get("place_or_hotel") or lead_payload.get("country") or "your destination").strip()
        period = (lead_payload.get("travel_month_year") or "your travel period").strip()
        budget = (lead_payload.get("budget") or "your budget").strip()

        if score == "High":
            return (
                f"Dear {title} {last_name},\n\n"
                f"Thank you for your request for {destination} in {period}. Based on your priorities and budget ({budget}), "
                "we are preparing a fully bespoke proposal with premium stays, private experiences, and concierge-led planning.\n\n"
                "To secure preferred availability and finalize your itinerary quickly, we recommend a short priority planning call.\n\n"
                f"{self._signature()}"
            )

        if score == "Low":
            return (
                f"Dear {title} {last_name},\n\n"
                f"Thank you for your interest in {destination}. We would be happy to prepare options aligned with your budget ({budget}) and travel goals.\n\n"
                "Could you confirm your top priority for this trip (hotel level, activities, or flexibility on dates) so we can tailor the right proposal?\n\n"
                f"{self._signature()}"
            )

        return (
            f"Dear {title} {last_name},\n\n"
            f"Thank you for your inquiry for {destination} in {period}. We are preparing curated recommendations aligned with your budget ({budget}) and preferences.\n\n"
            "We will follow up shortly with the best options and practical next steps to finalize your trip.\n\n"
            f"{self._signature()}"
        )

    def _enforce_priority_tone(self, score: str, content: str) -> str:
        if score == "High" and "priority planning call" not in content.lower():
            if self._signature() in content:
                return content.replace(
                    self._signature(),
                    "To accelerate planning, we can schedule a priority planning call at your convenience.\n\n"
                    f"{self._signature()}",
                )
        if score == "Low" and "could you confirm" not in content.lower():
            if self._signature() in content:
                return content.replace(
                    self._signature(),
                    "Could you confirm one key preference so we can refine the proposal quickly?\n\n"
                    f"{self._signature()}",
                )
        return content

    def _personalize_email_body(self, lead_payload: dict, generated_email: str) -> str:
        title = (lead_payload.get("title") or "").strip()
        last_name = (lead_payload.get("last_name") or "").strip()
        greeting = f"Dear {title} {last_name},".replace("  ", " ").strip()
        destination = (lead_payload.get("place_or_hotel") or "").strip()
        country = (lead_payload.get("country") or "").strip()
        period = (lead_payload.get("travel_month_year") or "").strip()

        content = (generated_email or "").strip()
        if not content:
            content = (
                f"{greeting}\n\n"
                "Thank you for your luxury travel inquiry. We are preparing a tailored proposal for you.\n\n"
                "A dedicated travel specialist will contact you shortly to confirm your preferences and next steps.\n\n"
                f"{self._signature()}"
            )

        if not content.lower().startswith("dear "):
            content = f"{greeting}\n\n{content}"

        lower_content = content.lower()
        has_destination_context = (
            (destination and destination.lower() in lower_content)
            or (country and country.lower() in lower_content)
            or (period and period.lower() in lower_content)
        )

        if not has_destination_context:
            context_line = (
                f"We noted your interest in {destination}, {country} for {period}, "
                "and we will tailor options around your preferences."
            ).replace(" ,", ",").replace(", for ,", ",")
            if self._signature() in content:
                content = content.replace(self._signature(), f"{context_line}\n\n{self._signature()}")
            else:
                content = f"{content}\n\n{context_line}\n\n{self._signature()}"
        elif self._signature() not in content:
            content = f"{content}\n\n{self._signature()}"

        return content

    def process(self, lead_payload: dict) -> tuple[str, str, str]:
        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                score = executor.submit(self.ai_client.score_lead, lead_payload).result(timeout=10)
        except FuturesTimeoutError:
            score = "Medium"

        # Business rule override from budget ranges:
        # Low: 1000-2500, Medium: 2501-4000, High: >4000
        budget_score = self._score_from_budget(lead_payload.get("budget", ""))
        if budget_score:
            score = budget_score

        enriched_payload = dict(lead_payload)
        enriched_payload["budget_tier"] = self._infer_budget_tier(lead_payload.get("budget", ""))
        enriched_payload["priority_score"] = score

        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                generated_email = executor.submit(
                    self.ai_client.generate_email, enriched_payload, score
                ).result(timeout=12)
        except FuturesTimeoutError:
            generated_email = self._fallback_email_by_score(lead_payload, score)

        final_email = self._personalize_email_body(lead_payload, generated_email)
        final_email = self._enforce_priority_tone(score, final_email)
        subject = self._build_subject(lead_payload, score)

        sent = self.email_service.send_email(
            to_email=lead_payload["email"],
            subject=subject,
            body=final_email,
        )
        status = "contacted" if sent else "email_failed"
        return score, final_email, status

