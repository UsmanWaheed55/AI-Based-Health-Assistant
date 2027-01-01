"""Gemini AI fallback service for unmatched symptoms."""

import json
import logging
import re
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for calling Gemini AI as a fallback when DB has no matches."""

    def __init__(self, api_key: str | None, model: str = "gemini-2.0-flash-exp"):
        """Initialize Gemini service.

        Args:
            api_key: Gemini API key (None if not configured)
            model: Gemini model name
        """
        self.api_key = api_key
        self.model = model
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self.timeout = 10.0  # 10 second timeout

    def is_available(self) -> bool:
        """Check if Gemini service is available (API key configured)."""
        return self.api_key is not None and len(self.api_key.strip()) > 0

    async def analyze_symptoms_fallback(self, symptoms: list[str]) -> dict[str, Any] | None:
        """Use Gemini AI to analyze symptoms when database has no matches.

        Args:
            symptoms: List of symptom names reported by user

        Returns:
            Dictionary with analyzed conditions, or None if analysis fails
        """
        if not self.is_available():
            logger.warning("Gemini API key not configured, skipping AI fallback")
            return None

        try:
            prompt = self._build_medical_triage_prompt(symptoms)
            response_text = await self._call_gemini_api(prompt)

            if not response_text:
                return None

            # Parse JSON response (handle markdown code fences)
            parsed_data = self._parse_json_response(response_text)
            return parsed_data

        except Exception as e:
            logger.error(f"Gemini AI fallback failed: {e}", exc_info=True)
            return None

    def _build_medical_triage_prompt(self, symptoms: list[str]) -> str:
        """Build a strict JSON prompt for medical triage.

        Args:
            symptoms: List of symptom names

        Returns:
            Formatted prompt string
        """
        symptoms_str = ", ".join(symptoms)

        return f"""You are a medical triage assistant. A patient reports these symptoms: {symptoms_str}

Analyze these symptoms and provide a medical assessment in STRICT JSON format (no markdown, no explanations, just valid JSON).

Return EXACTLY this structure:
{{
  "conditions": [
    {{
      "condition_name": "Title Case Condition Name",
      "common_name": "Common Name",
      "confidence_score": 0.85,
      "severity": "moderate",
      "matched_symptoms": ["symptom1", "symptom2"],
      "recommended_specialist": "Specialist Name",
      "is_emergency": false,
      "triage_level": 2,
      "recommendations": [
        {{
          "type": "SELF_CARE",
          "title": "Rest and Hydration",
          "content": "Get adequate rest and drink plenty of fluids"
        }},
        {{
          "type": "MEDICATION",
          "title": "OTC Pain Relief",
          "content": "Consider acetaminophen for fever/pain"
        }}
      ]
    }}
  ]
}}

Rules:
- condition_name: Title Case (e.g., "Common Cold", "Acute Bronchitis")
- severity: "low", "moderate", "high", or "critical"
- confidence_score: 0.0 to 1.0 (realistic medical assessment)
- triage_level: 1 (self-care), 2 (routine doctor), 3 (urgent care), or 4 (emergency)
- is_emergency: true only for life-threatening conditions
- matched_symptoms: symptoms from the input that match this condition
- recommendations: 2-4 practical recommendations with types: SELF_CARE, MEDICATION, DOCTOR_VISIT, LIFESTYLE
- Return 1-3 most likely conditions, ranked by confidence
- Be medically conservative (don't overestimate severity)
- Include medical disclaimer emphasis

Output ONLY valid JSON, no other text."""

    async def _call_gemini_api(self, prompt: str) -> str | None:
        """Call Gemini REST API with timeout handling.

        Args:
            prompt: The prompt to send to Gemini

        Returns:
            Response text, or None if request fails
        """
        if not self.api_key:
            return None

        url = f"{self.base_url}/{self.model}:generateContent"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.3,  # Lower temperature for medical consistency
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 2048,
            },
        }

        # Use header-based authentication (Google AI Studio's new AQ. Authorization keys)
        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()

                data = response.json()

                # Extract text from Gemini response structure
                if "candidates" in data and len(data["candidates"]) > 0:
                    candidate = data["candidates"][0]
                    if "content" in candidate and "parts" in candidate["content"]:
                        parts = candidate["content"]["parts"]
                        if len(parts) > 0 and "text" in parts[0]:
                            text_value = parts[0]["text"]
                            return str(text_value) if text_value is not None else None

                logger.warning("Gemini API returned unexpected structure")
                return None

        except httpx.TimeoutException:
            logger.error(f"Gemini API timeout after {self.timeout}s")
            return None
        except httpx.HTTPStatusError as e:
            # Log the full response body for debugging (without API key)
            status_code = e.response.status_code
            response_body = e.response.text
            logger.error(f"Gemini API HTTP {status_code} error. Response body: {response_body}")
            return None
        except httpx.HTTPError as e:
            # Generic HTTP error (connection, etc.)
            logger.error(f"Gemini API HTTP error: {e}")
            return None
        except Exception as e:
            logger.error(f"Gemini API request failed: {e}")
            return None

    def _parse_json_response(self, response_text: str) -> dict[str, Any] | None:
        """Parse JSON response, handling markdown code fences.

        Args:
            response_text: Raw response text from Gemini

        Returns:
            Parsed dictionary, or None if parsing fails
        """
        try:
            # Strip markdown code fences if present
            cleaned = response_text.strip()

            # Remove ```json and ``` fences
            if cleaned.startswith("```"):
                # Find the actual JSON content
                match = re.search(r"```(?:json)?\s*\n(.*?)\n```", cleaned, re.DOTALL)
                if match:
                    cleaned = match.group(1)
                else:
                    # Try removing first and last lines
                    lines = cleaned.split("\n")
                    if len(lines) >= 3:
                        cleaned = "\n".join(lines[1:-1])

            # Parse JSON
            data = json.loads(cleaned)

            # Validate structure
            if "conditions" not in data or not isinstance(data["conditions"], list):
                logger.warning("Gemini response missing 'conditions' array")
                return None

            # Ensure return type is correct
            return dict(data) if isinstance(data, dict) else None

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini JSON response: {e}")
            logger.debug(f"Raw response: {response_text}")
            return None
        except Exception as e:
            logger.error(f"Error processing Gemini response: {e}")
            return None
