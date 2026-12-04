"""Offline tests: run without an API key or internet access.

Run with:  python -m pytest -q
"""

import json

import pytest

from utils.gemini_service import (
    GeminiServiceError,
    ProductInput,
    build_prompt,
    count_words,
    is_description_length_ok,
    parse_features,
    parse_model_output,
    validate_inputs,
    _friendly_api_error,
)

VALID_JSON = {
    "title": "Chill Bottle Pro: Cold Drinks All Day",
    "benefits": [
        "Keeps your water icy cold for a full day at work.",
        "Leak-proof lid means no spills in your commuter bag.",
        "Slim design fits most car cup holders.",
    ],
    "description": " ".join(["word"] * 60),
}


# ---------- Input validation ----------
def test_valid_input_has_no_errors():
    assert validate_inputs("Water Bottle", "Keeps cold\nLeak-proof", "Office workers") == []


def test_missing_inputs_are_reported():
    errors = validate_inputs("", "", "")
    assert len(errors) == 3
    assert any("product name" in e.lower() for e in errors)
    assert any("features" in e.lower() for e in errors)
    assert any("audience" in e.lower() for e in errors)


def test_whitespace_only_is_treated_as_missing():
    assert "Please enter a product name." in validate_inputs("   ", "a\nb", "x")


def test_single_feature_is_rejected():
    errors = validate_inputs("Lamp", "Bright light", "Students")
    assert any("at least 2 features" in e for e in errors)


def test_bullets_and_blank_lines_are_ignored_when_counting_features():
    assert parse_features("- Waterproof\n\n* Lightweight\n3) Foldable") == [
        "Waterproof",
        "Lightweight",
        "Foldable",
    ]


def test_too_many_features_is_rejected():
    features = "\n".join(f"feature {i}" for i in range(20))
    assert any("no more than" in e for e in validate_inputs("Lamp", features, "Students"))


# ---------- Prompt ----------
def test_prompt_contains_user_inputs_and_rules():
    prompt = build_prompt(
        ProductInput(product_name="Desk Lamp", features="Dimmable\nUSB charging", target_audience="Students")
    )
    assert "Desk Lamp" in prompt
    assert "- Dimmable" in prompt and "- USB charging" in prompt
    assert "Students" in prompt
    assert "Exactly 3" in prompt
    assert "Do NOT invent" in prompt


# ---------- Output parsing ----------
def test_valid_output_is_parsed():
    copy = parse_model_output(json.dumps(VALID_JSON))
    assert copy.title == VALID_JSON["title"]
    assert len(copy.benefits) == 3
    assert copy.description_word_count == 60
    assert is_description_length_ok(copy)


def test_markdown_code_fence_is_accepted():
    fenced = "```json\n" + json.dumps(VALID_JSON) + "\n```"
    assert len(parse_model_output(fenced).benefits) == 3


@pytest.mark.parametrize(
    "bad_payload",
    [
        None,
        "",
        "not json at all",
        json.dumps([1, 2, 3]),
        json.dumps({**VALID_JSON, "benefits": VALID_JSON["benefits"][:2]}),
        json.dumps({**VALID_JSON, "benefits": VALID_JSON["benefits"] + ["extra"]}),
        json.dumps({**VALID_JSON, "title": ""}),
        json.dumps({**VALID_JSON, "description": None}),
        json.dumps({**VALID_JSON, "benefits": ["ok", "", "ok"]}),
    ],
)
def test_bad_model_output_raises_value_error(bad_payload):
    with pytest.raises(ValueError):
        parse_model_output(bad_payload)


def test_description_length_check_flags_too_short_text():
    short = parse_model_output(json.dumps({**VALID_JSON, "description": "Too short."}))
    assert not is_description_length_ok(short)


def test_count_words():
    assert count_words("one two  three\nfour") == 4


# ---------- API error messages ----------
@pytest.mark.parametrize(
    "raw, fragment",
    [
        ("400 API_KEY_INVALID", "key was rejected"),
        ("429 RESOURCE_EXHAUSTED", "usage limit"),
        ("404 NOT_FOUND models/x", "not available"),
        ("503 UNAVAILABLE", "busy or unreachable"),
        ("something else entirely", "Something went wrong"),
    ],
)
def test_api_errors_are_translated(raw, fragment):
    assert fragment in _friendly_api_error(Exception(raw))


def test_missing_api_key_gives_clear_error(monkeypatch):
    from utils import gemini_service

    monkeypatch.setenv("GEMINI_API_KEY", "your_gemini_api_key_here")
    with pytest.raises(GeminiServiceError, match="API key not found"):
        gemini_service.get_api_key()
