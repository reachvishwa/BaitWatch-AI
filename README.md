BaitWatch AI

AI-Assisted Scam, Phishing and Suspicious Message Detection
BaitWatch AI is a lightweight Python and Streamlit application that uses AMD’s D3 decision model through AMD Token Lab to assess potentially fraudulent communications.

Users can submit SMS messages, emails and other text-based communications and receive an AI-generated assessment of whether the content appears suspicious, legitimate or uncertain.

The project explores the practical application of AI decision models to everyday cybersecurity and fraud-awareness challenges.

This is an experimental AI portfolio project, not a production fraud detection or cybersecurity service.

1. Project Overview
Scam and phishing communications increasingly use sophisticated language, impersonation techniques and social engineering to persuade people to disclose sensitive information or make fraudulent payments.

BaitWatch AI provides a simple interface for submitting suspicious communications and obtaining an AI-assisted risk assessment.

The application uses AMD’s D3 decision model to evaluate submitted content across three dimensions:

Suspiciousness: Estimates whether the message may represent a scam or phishing attempt.
Scam category: Identifies the most likely category of the communication.
Severity: Assesses the potential severity of the fraudulent activity.
The application presents the resulting classifications and probability distributions where provided by the inference API.

## 🎬 Demo Videos

Watch BaitWatch AI analyse different types of messages through these demonstrations:

| Demo | Description |
|---|---|
| [Impersonation Scam](https://github.com/reachvishwa/BaitWatch-AI/blob/main/Demo_Videos/BaitWatch%20AI%20Impersonation.mp4) | Detecting messages that impersonate trusted organisations or individuals. |
| [Legitimate Message](https://github.com/reachvishwa/BaitWatch-AI/blob/main/Demo_Videos/BaitWatch%20AI%20Legitimate%20message.mp4) | Analysing a genuine message. |
| [Uncertain Message](https://github.com/reachvishwa/BaitWatch-AI/blob/main/Demo_Videos/BaitWatch%20AI%20Uncertain.mp4) | Demonstrating how the application handles ambiguous messages. |
| [Lottery Scam](https://github.com/reachvishwa/BaitWatch-AI/blob/main/Demo_Videos/BaitWatch%20AI%20Lottery%20Scam.mp4) | Identifying suspicious lottery and prize-related messages. |

*These demonstrations use the BaitWatch AI interface and illustrate its experimental message-analysis capabilities.*


2. Key Features
Analyse SMS messages, emails and arbitrary text.
Three-way classification: Suspicious, Legitimate or Uncertain.
AI-generated scam category assessment.
Severity assessment: Low, Medium or High.
Display probability distributions returned by the model.
Configurable classification thresholds.
Clear warning messages and responsible-use guidance.
API error handling for authentication failures, rate limits, timeouts and service outages.
Raw API response inspection for development and troubleshooting.

3. Technology Stack
Component

Technology

Programming language

Python

User interface

Streamlit

AI decision model

AMD D3

Inference platform

AMD Token Lab

API communication

REST API

HTTP client

Requests

Configuration

python-dotenv

AMD Token Lab Integration
BaitWatch uses AMD Token Lab to access the D3 decision model.

The application submits a structured inference request containing the message to be assessed and three decision questions:

Is the message potentially suspicious?
Which category best describes the message?
What is the likely severity?
The model returns structured answers and probability distributions, which the application interprets and displays.

Inference endpoint:

POST {TOKENLAB_BASE_URL}/systemone

Model: d3

4. Application Architecture
The application follows a lightweight inference architecture:

The user submits a message through the Streamlit interface.
The Python application constructs a structured D3 inference request.
The request is sent to AMD Token Lab.
D3 evaluates suspiciousness, category and severity.
The application interprets the returned probability distributions.
A classification and risk assessment are presented to the user.
See the architecture diagram in docs/architecture.md.

5. Classification Logic
BaitWatch uses the model’s suspiciousness probability to determine the final classification.

Suspicious probability

Classification

60% or above

Suspicious

40% or below

Legitimate

Between 40% and 60%

Uncertain

These are configurable heuristic thresholds, not statistically calibrated fraud probabilities.

The application also presents the category distribution and the model’s severity assessment.

Scam Categories
The current application evaluates categories including:

Phishing
Financial scam
Delivery scam
Impersonation
Prize or lottery scam
Legitimate
Uncertain

6. Example Application Results
Screenshots of the working application will be included here.

Suspicious Message Assessment
Legitimate Message Assessment
Uncertain Message Assessment

7. Installation and Configuration
Prerequisites
Python 3
An AMD Token Lab account
An active AMD Token Lab API key
Internet connectivity for model inference
Clone the repository
git clone https://github.com/reachvishwa/BaitWatch-AI.git
cd BaitWatch-AI
Create a virtual environment
Windows:

python -m venv .venv
.venv\Scripts\activate
Linux/macOS:

python -m venv .venv
source .venv/bin/activate
Install dependencies
pip install -r requirements.txt
Configure AMD Token Lab
Copy .env.example to .env and configure your API key.

TOKENLAB_API_KEY=your_api_key_here
TOKENLAB_BASE_URL=https://api.tokenlab.amd.com/v1
Never commit your actual .env file or API credentials.

Launch the application
streamlit run app.py

8. Testing and Evaluation
A collection of 15 synthetic messages is provided in test_messages.json.
The dataset contains examples with expected classifications to support initial functional testing.
The messages can be submitted individually through the application and the model’s predictions compared against the expected labels.
Formal model accuracy, precision, recall and probability calibration have not yet been established.

9. Security, Privacy and Responsible Use
API credentials are stored in environment variables.
No API keys are hardcoded in the application.
The application does not maintain a database of submitted messages.
Submitted message content is sent to AMD Token Lab for inference.
Users should not submit real personal, financial or confidential information.
The application does not independently visit, resolve or verify URLs contained in submitted messages.
Model predictions may be incorrect and should not be treated as definitive evidence of fraud.
Always verify suspicious communications through official channels.

10. Known Limitations
Model accuracy has not been formally benchmarked.
The test dataset is small and synthetic.
Classification thresholds are heuristic rather than calibrated.
Probability values depend on the inference API response.
The application relies on external AMD Token Lab availability.
The application is a prototype and is not designed as a production security control.

12. Future Enhancements
Potential future improvements include:
Larger labelled scam and legitimate message evaluation datasets.
Formal model performance evaluation.
Improved explanation of classification results.
Additional adversarial and sophisticated phishing test cases.
Further exploration of AI-assisted security assessment.

12. Project Information
Project: BaitWatch AI
Category: AI Security / Fraud Detection / Decision Intelligence
Developer: reachvishwa
Platform: AMD Token Lab
Model: AMD D3 Decision Model
Application: Python and Streamlit

GitHub repository:

https://github.com/reachvishwa/BaitWatch-AI
