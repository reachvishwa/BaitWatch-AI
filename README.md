# BaitWatch AI

A small Streamlit app that analyses SMS, email and other messages for potential fraud or phishing, using AMD Token Lab's D3 decision model.

**Experimental.** This is a portfolio project. It is not a guaranteed fraud detection service.

## Features
- Paste any message and get a Suspicious / Legitimate / Uncertain classification
- Scam category, probability values (only where the API returns them), and a short explanation
- Clear warning banners and a responsible-use disclaimer
- Friendly error messages for missing keys, bad credentials, API outages and unexpected responses
- Synthetic test dataset in `test_messages.json`

## Technology
- Python 3, Streamlit, requests, python-dotenv
- AMD Token Lab API, model `d3`, endpoint `POST {base_url}/systemone`

## Configuration
1. Sign in to AMD Token Lab and create an API key.
2. Copy `.env.example` to `.env`.
3. Set `TOKENLAB_API_KEY` to your key. Never commit `.env`.

## Installation and running
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Testing
Paste messages from `test_messages.json` into the app. Each entry has an `expected` label, so compare the model's output with it. Record the results yourself. Don't treat the app as accurate until you have tested it.

## Sample screenshots
_Add screenshots here after testing (e.g. `docs/suspicious.png`, `docs/legitimate.png`)._

## Known limitations
- Accuracy has not been formally evaluated. The test set is small and synthetic.
- Probability values are only shown when the API returns them.
- The thresholds (0.6 / 0.4) are heuristic and not calibrated.
- Messages are sent to a third-party API. Avoid pasting real personal or financial data.
- No persistence, authentication or analytics (by design, V1 scope).

## Security and responsible use
- Keep API keys in `.env`. Do not hardcode them or commit them.
- Do not rely on this tool alone to decide whether a message is safe. Verify suspicious requests through official channels.
- Do not use it to build or refine scam messages.

## Build phases
- **Phase 1:** Confirm the request and response schema with the AMD docs. Run one request and inspect the "Raw API response" panel.
- **Phase 2:** Run one synthetic message through the UI and check that it displays correctly.
- **Phase 3:** Run all 15 test messages and compare results against `expected`. Fix parsing issues if the raw response differs from what the code expects.
- **Phase 4:** Add screenshots, then finalise the README.