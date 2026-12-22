# Mini Research Agent

A beginner-friendly AI agent capstone based on Chapter 13 (AI Agents & Agentic Workflows). Ask a question and watch Gemini choose web searches, collect sources, and write a short cited report.

The browser interface is built with **Streamlit**, the backend uses **FastAPI**, and the agent uses **Gemini** and DDGS search. A fixed offline demo works without an API key.

## Open in Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/zigma51/gemini-research-agent/blob/main/Chapter_13_Autonomous_Web_Researcher.ipynb)

Launch the self-contained student notebook directly in Colab. A Gemini API key is needed only for live research.

## How it works

```mermaid
flowchart TD
    A[Streamlit UI] --> B[FastAPI]
    B --> C[Gemini research planner]
    C --> D[Web search tool]
    D -->|Search results| C
    C --> E[Gemini report writer]
    E --> B
    B --> A
```

The agent has one tool and a three-search limit. It remembers search result snippets and passes them to a separate writer call. Source IDs connect the findings to the collected URLs.

## Setup

**Requirements:** Python 3.11 or 3.12, and a Gemini API key for live research.

Clone this repository and open its directory.

```bash
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, use `py -3.12 -m venv .venv`, `.venv\Scripts\Activate.ps1` and `Copy-Item .env.example .env` instead.

Get a key from [Google AI Studio](https://aistudio.google.com/apikey) and edit `.env`:

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

The model can be changed to one available to your Gemini account that supports function calling. Keep `.env` private. You can leave the key blank to run the offline demo.

## Run locally

**Terminal 1 — start FastAPI**

```bash
source .venv/bin/activate
python -m uvicorn api:app --port 8000
```

**Terminal 2 — start Streamlit**

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

Use the Windows activation command above if applicable.

Open **[localhost:8501](http://localhost:8501)** and select Offline demo. For live research, select Live Gemini research and enter your question. The live status panel shows the current stage and search progress (planning, gathering evidence, writing). Explore the Report, Sources and Agent activity tabs, then download the Markdown report.

FastAPI's interactive API documentation is available at [localhost:8000/docs](http://localhost:8000/docs). The API provides `GET /health`, `POST /research` and `POST /research/stream` for progress updates.

## Learn and build

| File | Purpose |
|---|---|
| `researcher.py` | Gemini tool calling, research loop, memory and report writing |
| `api.py` | FastAPI endpoints and configuration |
| `app.py` | Streamlit interface |
| [Chapter_13_Autonomous_Web_Researcher.ipynb](Chapter_13_Autonomous_Web_Researcher.ipynb) | Self-contained, 45–60 minute Colab lesson and exercises |

### Capstone assignment

1. Run the demo and explain one action–observation cycle.
2. Run a live research question of your choice.
3. Check at least two original sources and verify one claim per source.
4. Improve one feature, such as the planner instructions or source deduplication.
5. Submit your code, report and a short explanation of the agent's decisions.

**Suggested grading (20 points):** working agent (8), verified citations (5), meaningful improvement (4), explanation of the loop (3).

This project uses search snippets and students should verify claims against the original pages. Full-page scraping and strict citation validation are optional extensions. Search or Gemini quota limits can affect live results.
