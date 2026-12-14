# Banking Multi-Agent Support System

A capstone project demonstrating an AI-assisted banking customer support workflow using **Streamlit, LangGraph, Groq and SQLite**.

The application classifies incoming customer messages into three categories and routes each request to a specialised handler:

1. **Positive Feedback** — generates a concise, personalised thank-you response using Groq.
2. **Negative Feedback** — creates a unique six-digit support ticket with an initial `Unresolved` status.
3. **Query** — extracts a six-digit ticket number, looks up its current status in SQLite and generates a status response.

The application also includes ticket browsing, agent testing, a routing evaluation dashboard and persistent execution logs.

## Architecture

```text
Customer
   |
   v
Streamlit UI
   |
   v
LangGraph StateGraph
   |
   v
Classifier Agent
   |
   +---------------------+----------------------+
   |                     |                      |
   v                     v                      v
Positive Feedback    Negative Feedback        Query Handler
Handler              Handler                  Agent
   |                     |                      |
   v                     v                      v
Groq response        Create ticket in         Extract ticket ID
                      SQLite                   and query SQLite
   |                     |                      |
   +---------------------+----------------------+
                         |
                         v
                 Response to Streamlit

SQLite:
- support_tickets
- agent_logs
```

## Repository structure

```text
banking-multi-agent-support-system/
├── app.py
├── src/
│   └── banking_support/
│       ├── __init__.py
│       ├── agents.py
│       ├── config.py
│       ├── database.py
│       ├── llm.py
│       └── workflow.py
├── tests/
│   ├── test_agents.py
│   └── test_database.py
├── data/                 # created at runtime; ignored by Git
├── .env.example
├── .gitignore
├── pyproject.toml
└── requirements.txt
```

## Requirements

- Python 3.10 or newer
- A Groq API key for LLM-generated positive-feedback and ticket-status responses
- Internet access when calling the Groq API

The deterministic classifier and negative-feedback ticket creation do not require an LLM call.

## Local setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/banking-multi-agent-support-system.git
cd banking-multi-agent-support-system
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Groq

Copy `.env.example` to `.env` and add your API key. Do not commit `.env`.

PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

The application loads `.env` automatically using `python-dotenv`. Alternatively, set the environment variable in your terminal before starting Streamlit.

PowerShell example:

```powershell
$env:GROQ_API_KEY="your_actual_key"
```

macOS / Linux:

```bash
export GROQ_API_KEY="your_actual_key"
```

### 5. Run the application

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Application pages

| Page | Purpose |
|---|---|
| Customer Support | Enter a customer message and invoke the multi-agent workflow |
| Ticket Database | View tickets stored in SQLite |
| Agent Testing | Exercise positive, negative and query scenarios |
| Evaluation Dashboard | Run labelled classifier tests and view routing accuracy |
| System Logs | Inspect execution history, prompt traces and ticket actions |

## Run tests

```bash
pytest -q
```

The tests cover deterministic message classification, ticket-number extraction and SQLite ticket persistence. They do not call Groq.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | Not set | Groq API key |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Model used by the Groq API |
| `BANKING_DB_PATH` | `data/banking_support.db` | Optional SQLite database path |
| `BANKING_DATA_DIR` | `data/` | Optional local data directory |

## Notes and limitations

- This is a capstone / portfolio demonstration, not a production banking platform.
- Use synthetic customer details only. Do not upload real customer information or credentials.
- The classifier is rule-based and can misclassify ambiguous or novel wording.
- The evaluation dashboard measures the included labelled examples; its accuracy is not a general performance guarantee.
- Ticket creation and database status are deterministic. LLM-generated text is not authoritative for ticket state.
- The application does not integrate with a real bank ticketing system, customer identity provider or core banking platform.
- Before any real deployment, add authentication, authorisation, PII protection, audit and retention controls, rate limiting, monitoring, security review, human escalation and formal compliance approval.

## Security

- Never commit `.env`, API keys, database files or real customer records.
- Rotate a key immediately if it is accidentally committed.
- The included `.gitignore` excludes common local secrets, databases and generated files.

## License

Add a license file if you intend to publish this repository for reuse. Choose a license that matches your institution or capstone requirements.
