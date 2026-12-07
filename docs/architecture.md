```mermaid
flowchart TD
    A["User"] --> B["Streamlit UI<br/>Message input"]
    B --> C["Python Application<br/>app.py"]
    C --> D["Build Structured D3 Request"]
    D --> E["AMD Token Lab REST API<br/>POST /systemone"]
    E --> F["AMD D3 Decision Model"]

    F --> G["Suspiciousness Assessment"]
    F --> H["Scam Category Assessment"]
    F --> I["Severity Assessment"]

    G --> J["Structured API Response"]
    H --> J
    I --> J

    J --> K["Python Response Interpreter"]
    K --> L["Classification Thresholds<br/>0.4 / 0.6"]
    L --> M["Streamlit Results"]

    M --> N["Classification<br/>Suspicious / Legitimate / Uncertain"]
    M --> O["Category Probability Distribution"]
    M --> P["Severity Assessment"]
    M --> Q["Raw API Response<br/>Debugging"]
```
