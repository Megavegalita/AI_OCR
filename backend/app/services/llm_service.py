"""LLM Service using Ollama."""

import json
import logging
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMService:
    """LLM Service for extracting structured data from OCR text."""

    def __init__(self):
        """Initialize LLM service."""
        self.base_url = settings.ollama_host
        self.model = settings.ollama_model
        self.timeout = settings.ollama_timeout
        self.temperature = settings.ollama_temperature
        self.max_tokens = settings.ollama_max_tokens

    def _build_extraction_prompt(self, ocr_text: str) -> str:
        """Build prompt for invoice data extraction."""
        prompt = f"""You are an expert at extracting structured information from Vietnamese invoices.

Extract the following information from the OCR text below and return ONLY a valid JSON object with these fields:
- invoice_serial: string (e.g., "01GTKT")
- invoice_number: string (e.g., "0001234")
- date: string in YYYY-MM-DD format
- seller_name: string
- seller_tax_id: string (10 digits)
- seller_address: string
- buyer_name: string
- buyer_tax_id: string (10 digits)
- buyer_address: string
- total_amount_pre_tax: integer (amount in VND, smallest unit)
- tax_rate: decimal (e.g., 10.0 for 10%)
- tax_amount: integer (amount in VND, smallest unit)
- total_amount: integer (amount in VND, smallest unit)
- line_items: array of objects with fields: name, unit, quantity, unit_price, amount

If a field is not found, use null. Return ONLY the JSON object, no other text.

OCR Text:
{ocr_text}

JSON:"""
        return prompt

    async def extract_invoice_data(self, ocr_text: str) -> dict[str, Any]:
        """
        Extract structured invoice data from OCR text.

        Args:
            ocr_text: Raw OCR text from invoice image

        Returns:
            Dictionary with extracted invoice data
        """
        if not ocr_text or not ocr_text.strip():
            raise ValueError("OCR text cannot be empty")

        prompt = self._build_extraction_prompt(ocr_text)

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": self.temperature,
                            "num_predict": self.max_tokens,
                        },
                    },
                )
                response.raise_for_status()

                result = response.json()
                response_text = result.get("response", "").strip()

                # Try to extract JSON from response
                json_text = self._extract_json_from_response(response_text)

                # Parse JSON
                extracted_data = json.loads(json_text)

                return extracted_data

        except httpx.TimeoutException:
            logger.error("LLM API timeout")
            raise
        except httpx.HTTPStatusError as e:
            logger.error(f"LLM API error: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            raise
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            raise

    async def extract_invoice_data_with_retry(
        self,
        ocr_text: str,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ) -> dict[str, Any]:
        """
        Extract invoice data with retry logic.

        Args:
            ocr_text: Raw OCR text
            max_retries: Maximum number of retries
            retry_delay: Delay between retries in seconds

        Returns:
            Extracted invoice data
        """
        import asyncio

        last_exception = None

        for attempt in range(max_retries):
            try:
                return await self.extract_invoice_data(ocr_text)
            except Exception as e:
                last_exception = e
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2**attempt)  # Exponential backoff
                    logger.warning(f"LLM extraction attempt {attempt + 1} failed, retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"LLM extraction failed after {max_retries} attempts: {e}")

        raise last_exception or Exception("LLM extraction failed")

    @staticmethod
    def _extract_json_from_response(text: str) -> str:
        """Extract JSON from LLM response text."""
        import re

        # Try to find JSON object in response
        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        if json_match:
            return json_match.group(0)

        # If no JSON found, return empty object
        return "{}"

