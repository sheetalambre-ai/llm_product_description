"""Product Description Writer - a Streamlit app powered by Google Gemini."""

import streamlit as st

from utils.gemini_service import (
    TARGET_WORDS,
    GeminiServiceError,
    ProductInput,
    generate_product_copy,
    is_description_length_ok,
    parse_features,
    validate_inputs,
)

st.set_page_config(page_title="Product Description Writer", page_icon="🛍️", layout="centered")

# Keys used by the form widgets. Reset clears these.
INPUT_KEYS = ("product_name", "features", "target_audience")
if "result" not in st.session_state:
    st.session_state.result = None
for key in INPUT_KEYS:
    st.session_state.setdefault(key, "")


def reset_form():
    for key in INPUT_KEYS:
        st.session_state[key] = ""
    st.session_state.result = None


def build_download_text(copy) -> str:
    lines = [copy.title, "", "Key Benefits:"]
    lines += [f"- {benefit}" for benefit in copy.benefits]
    lines += ["", "Description:", copy.description]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🛍️ Product Description Writer")
st.write(
    "Turn a few product features into a polished, persuasive e-commerce listing: "
    "an attractive title, 3 benefit bullets and a short description, written for your target audience."
)

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
with st.form("product_form", border=True):
    st.subheader("Product details")
    st.text_input(
        "Product name *",
        key="product_name",
        placeholder="e.g. Stainless Steel Insulated Water Bottle",
    )
    st.text_area(
        "Product features * (one per line)",
        key="features",
        height=150,
        placeholder="Keeps drinks cold for 24 hours\nLeak-proof lid\nFits most car cup holders\nBPA-free",
    )
    st.text_input(
        "Target audience *",
        key="target_audience",
        placeholder="e.g. Office workers who commute by bike",
    )
    generate_clicked = st.form_submit_button("✨ Generate Description", type="primary", width="stretch")

st.button("🔄 Reset", on_click=reset_form, width="stretch")

# ---------------------------------------------------------------------------
# Generate
# ---------------------------------------------------------------------------
if generate_clicked:
    product_name = st.session_state.product_name
    features = st.session_state.features
    target_audience = st.session_state.target_audience

    errors = validate_inputs(product_name, features, target_audience)
    if errors:
        st.session_state.result = None
        for error in errors:
            st.error(error)
    else:
        product = ProductInput(
            product_name=product_name.strip(),
            features="\n".join(parse_features(features)),
            target_audience=target_audience.strip(),
        )
        try:
            with st.spinner("Writing your product copy with Gemini..."):
                st.session_state.result = generate_product_copy(product)
            st.success("Done! Your product copy is ready below.")
        except GeminiServiceError as exc:
            st.session_state.result = None
            st.error(f"Could not generate the description: {exc}")

# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
copy = st.session_state.result
if copy:
    st.divider()
    st.header("Your product copy")

    with st.container(border=True):
        st.subheader("🏷️ Product title")
        st.code(copy.title, language=None, wrap_lines=True)

    with st.container(border=True):
        st.subheader("⭐ Key benefits")
        st.code("\n".join(f"• {benefit}" for benefit in copy.benefits), language=None, wrap_lines=True)

    with st.container(border=True):
        st.subheader("📝 Product description")
        st.code(copy.description, language=None, wrap_lines=True)
        word_count = copy.description_word_count
        st.caption(f"Word count: {word_count} (target ≈ {TARGET_WORDS})")
        if not is_description_length_ok(copy):
            st.warning("The description length is outside the expected range. You may want to regenerate.")

    st.download_button(
        "⬇️ Download as text",
        data=build_download_text(copy),
        file_name="product_description.txt",
        mime="text/plain",
        width="stretch",
    )
    st.caption("Tip: use the copy icon at the top-right of each box to copy it.")
