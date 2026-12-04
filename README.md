# Product Description Writer 🛍️

An AI-powered e-commerce copywriting tool built with **Python**, **Streamlit** and the **Google Gemini API**.
Enter a product name, its features and its target audience, and get back an attractive title, 3 benefit-focused bullet points and an approximately 60-word product description.

---

## 1. Project Overview

Product Description Writer is a GenAI mini project. A user fills in a short form; the app sends a carefully engineered prompt to a Gemini Flash model, checks the response, and displays the copy in clearly separated, copy-friendly sections.

## 2. Problem Statement

Small sellers and students often struggle to write listings that are both persuasive and accurate. Writing good copy takes time and skill, and many listings are either dull or full of claims the product does not support. This tool turns a handful of real features into ready-to-use listing copy for a specific audience, and is instructed never to invent specifications, certifications or features.

## 3. Features

- **Simple input form** – product name, features (one per line) and target audience.
- **Input validation** – missing or invalid fields are reported before any API call is made.
- **Engineered prompt** – asks for exactly 3 benefits, a ~60-word description, audience-specific tone, and forbids invented facts.
- **Output checks** – the app verifies the JSON response (title present, exactly 3 benefits, description present) and retries once if the format is wrong.
- **Professional output layout** – separate sections for title, benefits and description, each with a copy button.
- **Word count** – shows the description word count and warns if it falls outside the expected range.
- **Download** – save the whole result as a `.txt` file.
- **Loading indicator and messages** – spinner while generating, clear success and error messages.
- **Reset** – clears the form and the result.
- **Graceful error handling** – friendly messages for a missing or invalid API key, quota limits, an unavailable model, and network problems.

## 4. Technology Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| Frontend | Streamlit |
| AI model | Google Gemini API (`gemini-2.5-flash` by default) via the `google-genai` SDK |
| Config | python-dotenv (`.env` file) |

## 5. Project Structure

```
product-description-writer/
├── app.py                    # Streamlit user interface
├── requirements.txt          # Python dependencies
├── .env.example              # Template for your API key (safe to commit)
├── .gitignore                # Keeps .env, venv/ and caches out of Git
├── README.md
├── utils/
│   └── gemini_service.py     # Validation, prompt, Gemini call, output checks
└── tests/
    ├── test_gemini_service.py  # Offline unit tests (no API key needed)
    └── live_check.py           # Live test across 5 product categories
```

## 6. Installation

Requires **Python 3.10 or newer**.

```bash
# 1. Go to the project folder
cd product-description-writer

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 3. Install the dependencies
pip install -r requirements.txt
```

## 7. API Key Configuration

1. Get a free API key from **Google AI Studio**: <https://aistudio.google.com/app/apikey>
2. Copy the template and add your key:

   ```bash
   # Windows (Command Prompt)
   copy .env.example .env
   # macOS / Linux
   cp .env.example .env
   ```

3. Open `.env` and replace the placeholder:

   ```env
   GEMINI_API_KEY=your_real_key_here
   GEMINI_MODEL=gemini-2.5-flash
   ```

The key is read from `.env` only. It is never hardcoded in the source code, and `.env` is listed in `.gitignore` so it is not uploaded to GitHub.
To use a different Flash model, change `GEMINI_MODEL`.

## 8. Execution Command

```bash
streamlit run app.py
```

Streamlit opens the app at <http://localhost:8501>.

## 9. Running the Tests

```bash
# Offline unit tests (no API key or internet needed)
python -m pytest -q

# Live test: 5 product categories against the real Gemini API (needs .env)
python tests/live_check.py
```

## 10. Sample Input and Output

**Input**

| Field | Value |
|-------|-------|
| Product name | Stainless Steel Insulated Water Bottle |
| Features | Keeps drinks cold for 24 hours<br>Leak-proof lid<br>Fits most car cup holders<br>BPA-free |
| Target audience | Office workers who commute by bike |

**Expected output (format example; exact wording varies on each run)**

> **Title:** Commute Cold: The Leak-Proof Bottle Built for Your Ride
>
> **Key benefits**
> - Keeps your water ice-cold for up to 24 hours, so every hour on the bike stays refreshing.
> - The leak-proof lid protects your laptop bag and gear during the daily commute.
> - Fits most car cup holders, so it travels easily from bike rack to office desk.
>
> **Description:** A cool drink should not depend on the weather or your commute. This stainless steel bottle keeps water cold for a full day, whether you are pedalling to work or working through the afternoon. Its leak-proof lid keeps spills out of your bag, and its BPA-free build means you can drink with confidence. Designed for people who are always on the move, it is the easy everyday companion for the busy cyclist.

## 11. Sample Test Cases

The live test (`tests/live_check.py`) runs these five categories. Each run checks that a title is produced, there are exactly 3 benefits, the description is roughly 60 words (45–75 accepted), and the copy reflects the target audience.

| # | Category | Product | Target audience |
|---|----------|---------|-----------------|
| 1 | Kitchen | Chef's Pro Cast Iron Skillet | Home cooks who love weekend baking |
| 2 | Fitness | FlexFit Yoga Mat | Beginner yoga practitioners |
| 3 | Electronics | SoundWave Wireless Earbuds | University students on a budget |
| 4 | Fashion | Urban Canvas Backpack | Professionals commuting to the city |
| 5 | Baby & Kids | Little Sprout Snack Cups | Parents of toddlers |

Offline test cases (`tests/test_gemini_service.py`) cover missing or whitespace-only inputs, too few or too many features, bullet-prefixed features, malformed or incomplete model output (wrong benefit count, empty title, invalid JSON), markdown-fenced JSON, length checking, and translation of API errors into friendly messages.

## 12. Screenshots

| Input form | Generated output |
|------------|------------------|
| *(add screenshot: `docs/screenshots/form.png`)* | *(add screenshot: `docs/screenshots/output.png`)* |

## 13. Upload to GitHub

```bash
git init
git add .
git status            # confirm .env and venv/ are NOT listed
git commit -m "Initial commit: Product Description Writer"
git branch -M main
git remote add origin https://github.com/<your-username>/product-description-writer.git
git push -u origin main
```

Before pushing, always check `git status`: `.env` must not appear in the list.

## 14. Limitations

- Output quality depends on the model. The app checks the format and length, but a human should still review the copy before publishing.
- Word count is approximate; the app shows a warning if the description is outside 45–75 words.
- The free Gemini tier has rate limits; the app shows a friendly message when they are reached.

## 15. Author

Built as a final-year GenAI mini project.
# llm_product_description
# llm_product_description
# llm_product_description
# llm_product_description
# llm_product_description
