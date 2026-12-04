import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("TOKENLAB_BASE_URL", "https://api.tokenlab.amd.com/v1").rstrip("/")
ENDPOINT = f"{BASE_URL}/systemone"
API_KEY = os.getenv("TOKENLAB_API_KEY", "").strip()
MODEL = "d3"
TIMEOUT = 120

# Decision thresholds on the model's "suspicious" probability (heuristic, not calibrated)
SUSPICIOUS_THRESHOLD = 0.6
LEGITIMATE_THRESHOLD = 0.4

CATEGORIES = {
    "Phishing": "fake login pages or links asking the reader to verify, secure or unlock an account",
    "Financial scam": "requests for money, bank details, crypto payments or unrealistic investment returns",
    "Delivery scam": "fake parcel, courier or customs-fee messages asking for payment or personal details",
    "Impersonation": "pretending to be a bank, employer, government body, or someone the reader knows",
    "Prize or lottery scam": "claims of winnings, rewards or gifts that require a fee or personal details",
    "Legitimate": "a normal, expected message with no request for sensitive information or urgent action",
    "Uncertain": "not enough clear signals to pick a category confidently",
}


class AppError(Exception):
    """A user-facing error. Its message is shown in the UI, never a stack trace."""


def describe(value) -> str:
    """Short description of a value's type and structure, for error messages."""
    if isinstance(value, dict):
        return f"object with keys {list(value.keys())[:8]}"
    if isinstance(value, list):
        return f"list of {len(value)} items"
    return f"{type(value).__name__}: {str(value)[:80]}"


def build_payload(message: str) -> dict:
    return {
        "model": MODEL,
        "state": {"message": message},
        "questions": {
            "suspicious": {
                "type": "noul",
                "instructions": "Is this message potentially a scam or phishing attempt?",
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


def call_d3(message: str) -> dict:
    if not API_KEY:
        raise AppError(
            "No API key found. Copy .env.example to .env and set TOKENLAB_API_KEY."
        )

    try:
        resp = requests.post(
            ENDPOINT,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json=build_payload(message),
            timeout=TIMEOUT,
        )
    except requests.Timeout:
        raise AppError("The request to AMD Token Lab timed out. Please try again.")
    except requests.RequestException:
        raise AppError("Could not reach AMD Token Lab. Check your internet connection.")

    if resp.status_code in (401, 403):
        raise AppError("The API key was rejected. Check TOKENLAB_API_KEY in your .env file.")
    if resp.status_code == 429:
        raise AppError("Rate limit reached. Wait a moment and try again.")
    if resp.status_code >= 500:
        raise AppError(f"AMD Token Lab is unavailable right now (HTTP {resp.status_code}).")
    if not resp.ok:
        raise AppError(f"AMD Token Lab returned an error (HTTP {resp.status_code}).")

    try:
        return resp.json()
    except ValueError:
        raise AppError("AMD Token Lab returned a response that was not valid JSON.")


def get_distribution(data: dict, question_id: str) -> dict[str, float]:
    """Return {answer_label: probability} for one question, from answers[q]['probabilities']."""
    answers = data.get("answers", {}) if isinstance(data, dict) else {}
    answer = answers.get(question_id) if isinstance(answers, dict) else None

    if isinstance(answer, dict) and isinstance(answer.get("probabilities"), dict):
        try:
            return {str(k): float(v) for k, v in answer["probabilities"].items()}
        except (TypeError, ValueError):
            pass

    raise AppError(
        f"The model's answer for '{question_id}' was not in the expected format. "
        f"Received: {describe(answer)}. See the raw response below."
    )


def prob_of_yes(dist: dict[str, float]) -> float:
    for label, value in dist.items():
        if label.lower() in ("yes", "true", "1"):
            return value
    raise AppError("Unexpected yes/no answer labels in the model response.")


def interpret(data: dict) -> dict:
    suspicious_p = prob_of_yes(get_distribution(data, "suspicious"))

    if suspicious_p >= SUSPICIOUS_THRESHOLD:
        classification = "Suspicious"
    elif suspicious_p <= LEGITIMATE_THRESHOLD:
        classification = "Legitimate"
    else:
        classification = "Uncertain"

    category_dist = get_distribution(data, "category")
    top_category = max(category_dist, key=category_dist.get)

    # Severity labels are numeric keys ("0", "1", "2"); map them to the legend
    severity_answer = data["answers"]["severity"]
    legend = severity_answer.get("legend", {})
    severity_dist = {
        legend.get(k, k): v for k, v in get_distribution(data, "severity").items()
    }
    top_severity = max(severity_dist, key=severity_dist.get)

    return {
        "classification": classification,
        "suspicious_probability": suspicious_p,
        "category": top_category,
        "category_probability": category_dist[top_category],
        "category_distribution": category_dist,
        "severity": top_severity,
        "explanation": None,  # D3 does not return an explanation in this response
        "raw": data,
    }


def render_results(result: dict) -> None:
    st.subheader("Result")

    if result["classification"] == "Suspicious":
        st.error("⚠️ **Suspicious.** This message shows signs of fraud or phishing. Do not click links or share details.")
    elif result["classification"] == "Legitimate":
        st.success("✅ **Legitimate.** The model found no strong signs of fraud.")
    else:
        st.warning("❔ **Uncertain.** The model could not decide. Verify the sender through an official channel.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Classification", result["classification"])
    col2.metric("Scam category", result["category"])
    col3.metric("Suspicious probability", f"{result['suspicious_probability']:.0%}")

    st.markdown("**Probability across categories**")
    for label, p in sorted(result["category_distribution"].items(), key=lambda x: -x[1]):
        st.progress(min(max(p, 0.0), 1.0), text=f"{label}: {p:.0%}")

    st.markdown(f"**Severity (model's rating):** {result['severity']}")

    st.markdown("**Explanation**")
    if result["explanation"]:
        st.write(result["explanation"])
    else:
        st.caption("AMD D3 did not return an explanation for this decision.")

    with st.expander("Raw API response (for debugging)"):
        st.json(result["raw"])


def main() -> None:
    st.set_page_config(page_title="BaitWatch AI", page_icon="🛡️")
    st.title("BaitWatch AI")
    st.write(
        "Paste an SMS, email or other message below. BaitWatch AI uses AMD Token Lab's "
        "D3 decision model to estimate whether it is a potential scam or phishing attempt."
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
            except AppError as err:
                st.error(str(err))
                if data is not None:
                    st.write(f"Response received: {describe(data)}")
                    with st.expander("Raw API response (send this to the developer)", expanded=True):
                        st.json(data)
            else:
                render_results(result)

    st.divider()
    st.caption(
        "Disclaimer: This is an experimental AI assessment, not a guaranteed fraud detection "
        "service. It can be wrong. Never rely on it alone for financial or security decisions."
    )


if __name__ == "__main__":
    main()