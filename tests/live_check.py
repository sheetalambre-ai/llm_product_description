"""Live test: runs 5 product categories against the real Gemini API and checks the output.

Usage (needs GEMINI_API_KEY in .env):
    python tests/live_check.py
"""

import os
import sys

# Allow "from utils..." when run from the project root or from tests/.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from utils.gemini_service import (  # noqa: E402
    GeminiServiceError,
    ProductInput,
    generate_product_copy,
    is_description_length_ok,
    validate_inputs,
)

TEST_CASES = [
    {
        "category": "Kitchen",
        "product_name": "Chef's Pro Cast Iron Skillet",
        "features": "12-inch pre-seasoned cast iron\nOven safe\nWorks on induction and gas stoves",
        "target_audience": "Home cooks who love weekend baking",
    },
    {
        "category": "Fitness",
        "product_name": "FlexFit Yoga Mat",
        "features": "Non-slip textured surface\nLightweight, 2 kg\nComes with a carry strap",
        "target_audience": "Beginner yoga practitioners",
    },
    {
        "category": "Electronics",
        "product_name": "SoundWave Wireless Earbuds",
        "features": "Bluetooth 5.3\nUp to 8 hours of playback\nIPX5 water resistance\nCharging case included",
        "target_audience": "University students on a budget",
    },
    {
        "category": "Fashion",
        "product_name": "Urban Canvas Backpack",
        "features": "Water-resistant canvas\nLaptop sleeve fits 15-inch laptops\nPadded shoulder straps",
        "target_audience": "Professionals commuting to the city",
    },
    {
        "category": "Baby & Kids",
        "product_name": "Little Sprout Snack Cups",
        "features": "Spill-proof silicone lid\nBPA-free materials\nDishwasher safe",
        "target_audience": "Parents of toddlers",
    },
]


def run():
    passed_all = True
    for case in TEST_CASES:
        print(f"\n=== {case['category']}: {case['product_name']} ===")

        if validate_inputs(case["product_name"], case["features"], case["target_audience"]):
            print("  FAIL: test input is invalid")
            passed_all = False
            continue

        try:
            copy = generate_product_copy(
                ProductInput(case["product_name"], case["features"], case["target_audience"])
            )
        except GeminiServiceError as exc:
            print(f"  FAIL: API error -> {exc}")
            passed_all = False
            continue

        checks = {
            "Title generated": bool(copy.title),
            "Exactly 3 benefits": len(copy.benefits) == 3,
            "Description ~60 words (45-75)": is_description_length_ok(copy),
            "Audience mentioned in copy": any(
                word.lower() in f"{copy.title} {' '.join(copy.benefits)} {copy.description}".lower()
                for word in case["target_audience"].split()
                if len(word) > 4
            ),
        }
        for name, ok in checks.items():
            print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
            passed_all &= ok

        print(f"  Title: {copy.title}")
        print(f"  Words in description: {copy.description_word_count}")

    print("\nRESULT:", "ALL CHECKS PASSED" if passed_all else "SOME CHECKS FAILED")
    return 0 if passed_all else 1


if __name__ == "__main__":
    sys.exit(run())
