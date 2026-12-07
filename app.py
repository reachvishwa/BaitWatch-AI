import math
import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_URL = os.getenv(
    "TOKENLAB_BASE_URL",
    "https://api.tokenlab.amd.com/v1",
).rstrip("/")

ENDPOINT = f"{BASE_URL}/systemone"
API_KEY = os.getenv("TOKENLAB_API_KEY", "").strip()
MODEL = "d3"
TIMEOUT = 120

# These are heuristic thresholds, not statistically calibrated thresholds.
SUSPICIOUS_THRESHOLD = 0.6
LEGITIMATE_THRESHOLD = 0.4

CATEGORIES = {
    "Phishing": (
        "fake login pages or links asking the reader to verify, "
        "secure or unlock an account"
    ),
    "Financial scam": (
        "requests for money, bank details, crypto payments "
        "or unrealistic investment returns"
    ),
    "Delivery scam": (
        "fake parcel, courier or customs-fee messages asking "
        "for payment or personal details"
    ),
    "Impersonation": (
        "pretending to be a bank, employer, government body, "
        "or someone the reader knows"
    ),
    "Prize or lottery scam": (
        "claims of winnings, rewards or gifts that require "
        "a fee or personal details"
    ),
    "Legitimate": (
        "a normal, expected message with no request for "
        "sensitive information or urgent action"
    ),
    "Uncertain": (
        "not enough clear signals to pick a category confidently"
    ),
}


# --------------------------------------------------
# Application errors and helpers
# --------------------------------------------------

class AppError(Exception):
    """A user-facing application error."""


def describe(value) -> str:
    """Return a short description of a value for debugging."""
    if isinstance(value, dict):
        return f"object with keys {list(value.keys())[:8]}"
    if isinstance(value, list):
        return f"list of {len(value)} items"
    return f"{type(value).__name__}: {str(value)[:80]}"


# --------------------------------------------------
# Build AMD D3 request
# --------------------------------------------------

def build_payload(message: str) -> dict:
    return {
        "model": MODEL,
        "state": {"message": message},
        "questions": {
            "suspicious": {
                "type": "noul",
                "instructions": (
                    "Is this message potentially a scam "
                    "or phishing attempt?"
                ),
            },
            "category": {
                "type": "choice",
                "instructions": "Which category best describes this message?",
                "criteria": CATEGORIES,
            },
            "severity": {
                "type": "score",
                "instructions": "How likely is this message to be fraudulent?",
                "criteria": ["Low", "Medium", "High"],
            },
        },
    }


# --------------------------------------------------
# Call AMD Token Lab API
# --------------------------------------------------

def call_d3(message: str) -> dict:
    if not API_KEY:
        raise AppError(
            "No API key found. Copy .env.example to .env "
            "and set TOKENLAB_API_KEY."
        )

    try:
        response = requests.post(
            ENDPOINT,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json=build_payload(message),
            timeout=TIMEOUT,
        )
    except requests.Timeout:
        raise AppError(
            "The request to AMD Token Lab timed out. Please try again."
        )
    except requests.RequestException:
        raise AppError(
            "Could not reach AMD Token Lab. Check your internet connection."
        )

    if response.status_code in (401, 403):
        raise AppError(
            "The API key was rejected. "
            "Check TOKENLAB_API_KEY in your .env file."
        )
    if response.status_code == 429:
        raise AppError("Rate limit reached. Wait a moment and try again.")
    if response.status_code >= 500:
        raise AppError(
            f"AMD Token Lab is unavailable right now "
            f"(HTTP {response.status_code})."
        )
    if not response.ok:
        raise AppError(
            f"AMD Token Lab returned an error "
            f"(HTTP {response.status_code})."
        )

    try:
        return response.json()
    except ValueError:
        raise AppError(
            "AMD Token Lab returned a response that was not valid JSON."
        )


# --------------------------------------------------
# Validate and extract probability distributions
# --------------------------------------------------

def get_distribution(data: dict, question_id: str) -> dict[str, float]:
    """Extract and validate probabilities for one answer."""
    answers = data.get("answers", {}) if isinstance(data, dict) else {}
    answer = answers.get(question_id) if isinstance(answers, dict) else None

    if isinstance(answer, dict):
        probabilities = answer.get("probabilities")
        if isinstance(probabilities, dict) and probabilities:
            try:
                distribution = {
                    str(key): float(value)
                    for key, value in probabilities.items()
                }
                if not all(
                    math.isfinite(value) and 0.0 <= value <= 1.0
                    for value in distribution.values()
                ):
                    raise ValueError(
                        "Probability values must be between 0 and 1."
                    )
                return distribution
            except (TypeError, ValueError):
                pass

    raise AppError(
        f"The model's answer for '{question_id}' "
        "was missing or contained invalid probability values. "
        f"Received: {describe(answer)}. "
        "See the raw response below."
    )


# --------------------------------------------------
# Extract YES probability
# --------------------------------------------------

def prob_of_yes(distribution: dict[str, float]) -> float:
    for label, value in distribution.items():
        if label.lower() in ("yes", "true", "1"):
            return value
    raise AppError("Unexpected yes/no answer labels in the model response.")


# --------------------------------------------------
# Interpret D3 response
# --------------------------------------------------

def interpret(data: dict) -> dict:
    suspicious_distribution = get_distribution(data, "suspicious")
    suspicious_probability = prob_of_yes(suspicious_distribution)

    if suspicious_probability >= SUSPICIOUS_THRESHOLD:
        classification = "Suspicious"
    elif suspicious_probability <= LEGITIMATE_THRESHOLD:
        classification = "Legitimate"
    else:
        classification = "Uncertain"

    category_distribution = get_distribution(data, "category")
    top_category = max(
        category_distribution,
        key=category_distribution.get,
    )

    answers = data.get("answers", {})
    if not isinstance(answers, dict):
        raise AppError("The model response did not contain valid answers.")

    severity_answer = answers.get("severity")
    if not isinstance(severity_answer, dict):
        raise AppError(
            "The model response did not contain a valid severity answer."
        )

    legend = severity_answer.get("legend", {})
    if not isinstance(legend, dict):
        legend = {}

    severity_distribution = get_distribution(data, "severity")
    severity_distribution = {
        str(legend.get(key, key)): value
        for key, value in severity_distribution.items()
    }
    top_severity = max(
        severity_distribution,
        key=severity_distribution.get,
    )

    return {
        "classification": classification,
        "suspicious_probability": suspicious_probability,
        "category": top_category,
        "category_probability": category_distribution[top_category],
        "category_distribution": category_distribution,
        "severity": top_severity,
        "raw": data,
    }


# --------------------------------------------------
# Display results in Streamlit
# --------------------------------------------------

def render_results(result: dict) -> None:
    st.subheader("Result")

    if result["classification"] == "Suspicious":
        st.error(
            "⚠️ **Suspicious.** This message shows signs "
            "of fraud or phishing. Do not click links or share details."
        )
    elif result["classification"] == "Legitimate":
        st.success(
            "✅ **Legitimate.** The model found no strong signs of fraud."
        )
    else:
        st.warning(
            "❔ **Uncertain.** The model could not decide. "
            "Verify the sender through an official channel."
        )

    col1, col2, col3 = st.columns(3)
    col1.metric("Classification", result["classification"])
    col2.metric("Scam category", result["category"])
    col3.metric(
        "Suspicious probability",
        f"{result['suspicious_probability']:.0%}",
    )

    st.markdown("**Probability across categories**")
    for label, probability in sorted(
        result["category_distribution"].items(),
        key=lambda item: -item[1],
    ):
        st.progress(
            min(max(probability, 0.0), 1.0),
            text=f"{label}: {probability:.0%}",
        )

    st.markdown(f"**Severity (model's rating):** {result['severity']}")
    with st.expander("Raw API response (for debugging)"):
        st.json(result["raw"])


# --------------------------------------------------
# Main Streamlit application
# --------------------------------------------------

def main() -> None:
    st.set_page_config(
        page_title="BaitWatch AI",
        page_icon="🛡️",
        layout="centered",
    )
    st.title("🛡️ BaitWatch AI")
    st.write(
        "Paste an SMS, email or other message below. "
        "BaitWatch AI uses AMD Token Lab's D3 decision model "
        "to estimate whether it is a potential scam or phishing attempt."
    )

    message = st.text_area(
        "Message to analyse",
        height=220,
        placeholder="Paste the SMS, email or message text here...",
    )

    if st.button("Analyse Message", type="primary"):
        if not message.strip():
            st.warning("Please paste a message before analysing.")
        else:
            data = None
            try:
                with st.spinner("Asking the D3 model..."):
                    data = call_d3(message)
                    result = interpret(data)
            except AppError as error:
                st.error(str(error))
                if data is not None:
                    st.write(f"Response received: {describe(data)}")
                    with st.expander(
                        "Raw API response (send this to the developer)",
                        expanded=True,
                    ):
                        st.json(data)
            else:
                render_results(result)

    st.divider()
    st.caption(
        "Disclaimer: This is an experimental AI assessment, "
        "not a guaranteed fraud detection service. It can be wrong. "
        "Never rely on it alone for financial or security decisions."
    )
    st.caption(
        "Privacy: Message content is sent to AMD Token Lab for model "
        "inference. Avoid submitting sensitive personal or financial "
        "information."
    )


if __name__ == "__main__":
    main()
