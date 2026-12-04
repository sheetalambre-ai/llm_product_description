"""Gemini API integration for the Product Description Writer.

This module contains everything that talks to Google Gemini:
  * input validation,
  * the prompt,
  * the API call (with friendly error messages),
  * parsing and checking the model's JSON output.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load variables from a .env file in the project folder (if it exists).
load_dotenv()

DEFAULT_MODEL = "gemini-2.5-flash"
BENEFIT_COUNT = 3
TARGET_WORDS = 60
MIN_WORDS, MAX_WORDS = 45, 75  # "approximately 60 words" accepted range

MAX_NAME_LENGTH = 100
MAX_AUDIENCE_LENGTH = 150
MAX_FEATURES = 15
MAX_FEATURE_LENGTH = 200
MIN_FEATURES = 2


class GeminiServiceError(Exception):
    """Raised for any problem generating content. The message is safe to show users."""


@dataclass
class ProductInput:
    product_name: str
    features: str
    target_audience: str


@dataclass
class ProductCopy:
    title: str
    benefits: list[str]
    description: str

    @property
    def description_word_count(self) -> int:
        return count_words(self.description)


def count_words(text: str) -> int:
    return len(text.split())


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------
def parse_features(features: str) -> list[str]:
    """Split the feature text box into one feature per line (ignoring bullet marks)."""
    items = []
    for line in (features or "").splitlines():
        cleaned = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", line).strip()
        if cleaned:
            items.append(cleaned)
    return items


def validate_inputs(product_name: str, features: str, target_audience: str) -> list[str]:
    """Return a list of human-readable problems. An empty list means the input is valid."""
    errors: list[str] = []

    name = (product_name or "").strip()
    if not name:
        errors.append("Please enter a product name.")
    elif len(name) > MAX_NAME_LENGTH:
        errors.append(f"Product name must be {MAX_NAME_LENGTH} characters or fewer.")

    items = parse_features(features)
    if not items:
        errors.append("Please enter the product features (one per line).")
    elif len(items) < MIN_FEATURES:
        errors.append(f"Please enter at least {MIN_FEATURES} features so the copy has something to work with.")
    elif len(items) > MAX_FEATURES:
        errors.append(f"Please enter no more than {MAX_FEATURES} features.")
    elif any(len(item) > MAX_FEATURE_LENGTH for item in items):
        errors.append(f"Each feature must be {MAX_FEATURE_LENGTH} characters or fewer.")

    audience = (target_audience or "").strip()
    if not audience:
        errors.append("Please enter the target audience (for example: busy parents).")
    elif len(audience) > MAX_AUDIENCE_LENGTH:
        errors.append(f"Target audience must be {MAX_AUDIENCE_LENGTH} characters or fewer.")

    return errors


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------
PROMPT_TEMPLATE = """You are an experienced e-commerce copywriter.
Write persuasive, natural marketing copy for the product described below.

PRODUCT NAME: {product_name}
PRODUCT FEATURES (the ONLY facts you may use):
{features}
TARGET AUDIENCE: {target_audience}

RULES:
1. TITLE: One attractive product title, under 12 words, that includes the product name.
2. BENEFITS: Exactly {benefit_count} benefit-focused bullet points. Each is one short sentence that
   explains what the customer gains, is tied to one of the listed features, and speaks to the target audience.
3. DESCRIPTION: One product description of about {target_words} words (between 50 and 70 words).
   Persuasive but natural. No exaggerated hype, no false urgency.
4. Do NOT invent specifications, materials, sizes, dimensions, certifications, awards, warranties,
   prices, discounts or any feature that is not in the list above.
5. Tailor the tone, examples and wording to the target audience.
6. Do not use emojis, hashtags or markdown formatting inside the text.

OUTPUT FORMAT:
Return ONLY a valid JSON object with exactly these keys and no other text:
{{"title": "<title>", "benefits": ["<benefit 1>", "<benefit 2>", "<benefit 3>"], "description": "<description>"}}
"""


def build_prompt(product: ProductInput) -> str:
    feature_lines = "\n".join(f"- {item}" for item in parse_features(product.features))
    return PROMPT_TEMPLATE.format(
        product_name=product.product_name.strip(),
        features=feature_lines,
        target_audience=product.target_audience.strip(),
        benefit_count=BENEFIT_COUNT,
        target_words=TARGET_WORDS,
    )


# ---------------------------------------------------------------------------
# Output parsing and checking
# ---------------------------------------------------------------------------
def parse_model_output(raw_text: str | None) -> ProductCopy:
    """Turn the model's JSON text into a ProductCopy. Raises ValueError if it is unusable."""
    if not raw_text or not raw_text.strip():
        raise ValueError("The model returned an empty response.")

    text = raw_text.strip()
    # Some responses wrap JSON in a ```json ... ``` fence; remove it if present.
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE)

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"The model response was not valid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("The model response was not a JSON object.")

    title = data.get("title")
    benefits = data.get("benefits")
    description = data.get("description")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("The title is missing.")
    if not isinstance(benefits, list) or len(benefits) != BENEFIT_COUNT:
        raise ValueError(f"Expected exactly {BENEFIT_COUNT} benefits.")
    if not all(isinstance(b, str) and b.strip() for b in benefits):
        raise ValueError("Every benefit must be a non-empty sentence.")
    if not isinstance(description, str) or not description.strip():
        raise ValueError("The description is missing.")

    return ProductCopy(
        title=title.strip(),
        benefits=[b.strip() for b in benefits],
        description=description.strip(),
    )


def is_description_length_ok(copy: ProductCopy) -> bool:
    return MIN_WORDS <= copy.description_word_count <= MAX_WORDS


# ---------------------------------------------------------------------------
# API call
# ---------------------------------------------------------------------------
def get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key == "your_gemini_api_key_here":
        raise GeminiServiceError(
            "Gemini API key not found. Create a .env file with GEMINI_API_KEY=your_key "
            "(see .env.example) and restart the app."
        )
    return key


def get_model_name() -> str:
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def _friendly_api_error(exc: Exception) -> str:
    message = str(exc)
    upper = message.upper()
    if "API_KEY_INVALID" in upper or "API KEY NOT VALID" in upper or "PERMISSION_DENIED" in upper:
        return "Your Gemini API key was rejected. Check GEMINI_API_KEY in your .env file."
    if "RESOURCE_EXHAUSTED" in upper or "429" in message:
        return "Gemini usage limit reached for now. Wait a minute and try again."
    if "NOT_FOUND" in upper or "404" in message:
        return (
            f"The Gemini model '{get_model_name()}' is not available for your key. "
            "Set GEMINI_MODEL in .env to another Flash model, for example gemini-2.5-flash."
        )
    if "UNAVAILABLE" in upper or "503" in message or "DEADLINE" in upper or "TIMEOUT" in upper:
        return "The Gemini service is busy or unreachable right now. Please try again shortly."
    return "Something went wrong while contacting Gemini. Please try again."


def generate_product_copy(product: ProductInput) -> ProductCopy:
    """Call Gemini and return validated copy. Retries once if the output format is wrong."""
    api_key = get_api_key()
    client = genai.Client(api_key=api_key)
    prompt = build_prompt(product)

    last_problem = ""
    for _attempt in range(2):
        try:
            response = client.models.generate_content(
                model=get_model_name(),
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.8,
                    response_mime_type="application/json",
                ),
            )
        except Exception as exc:  # network, quota, bad key, bad model, etc.
            raise GeminiServiceError(_friendly_api_error(exc)) from exc

        try:
            return parse_model_output(response.text)
        except ValueError as exc:
            last_problem = str(exc)

    raise GeminiServiceError(
        f"The AI returned an unexpected format ({last_problem}). Please click Generate again."
    )
