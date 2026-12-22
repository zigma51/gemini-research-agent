# Mini Research Agent

A beginner-friendly AI agent capstone based on Chapter 13 (AI Agents & Agentic Workflows). Ask a question and watch Gemini choose web searches, evaluate evidence, adapt its searches, and write a short cited report.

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
    C --> E[Evidence reviewer]
    E -->|Evidence gap| F[Targeted follow-up search]
    F --> E
    E -->|Ready or budget reached| G[Gemini report writer]
    G --> B
    B --> A
```

The planner can make up to two searches. A separate evidence reviewer checks relevance and coverage and can request one additional focused search, then reviews the results again. The writer uses the collected snippets and the review to prepare a brief. Source IDs connect findings to the collected URLs. The total budget is three searches.

## 1. Set up and run locally

**Requirements:** [Git](https://git-scm.com/downloads), Python 3.12 (recommended) or 3.11, and a [Gemini API key](https://aistudio.google.com/apikey) for live research. Choose the instructions for your operating system.

### macOS (Terminal)

**Step 1 — Install the project**

Open Terminal and run:

```bash
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Use a Python 3.11 or 3.12 installation for the `python3` command.

**Step 2 — Configure Gemini**

Open `.env` in a text editor and set `GEMINI_API_KEY=your_key_here`. The default model is already set to `gemini-3.5-flash-lite`.

**Step 3 — Start FastAPI**

From the project directory, run:

```bash
.venv/bin/python -m uvicorn api:app --port 8000
```

Keep this terminal running.

**Step 4 — Start Streamlit**

Open a second terminal in the same `gemini-research-agent` directory and run:

```bash
.venv/bin/python -m streamlit run app.py
```

### Windows (PowerShell)

Use the PowerShell profile in Windows Terminal, or open PowerShell directly.

**Step 1 — Install the project**

Open PowerShell and run:

```powershell
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If you installed Python 3.11, use `py -3.11 -m venv .venv` instead. These commands use the virtual environment directly, so no PowerShell activation or execution-policy changes are needed.

**Step 2 — Configure Gemini**

Open `.env` in a text editor and set `GEMINI_API_KEY=your_key_here`. The default model is already set to `gemini-3.5-flash-lite`.

**Step 3 — Start FastAPI**

From the project directory, run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --port 8000
```

Keep this PowerShell window running.

**Step 4 — Start Streamlit**

Open a second PowerShell window in the same `gemini-research-agent` directory and run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Windows Terminal (Command Prompt / CMD)

Open Windows Terminal, select the **Command Prompt** profile from the dropdown next to the new-tab button, and follow these steps. You can also use the classic Command Prompt app.

**Step 1 — Install the project**

```bat
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

If you installed Python 3.11, replace `py -3.12` with `py -3.11`.

**Step 2 — Configure Gemini**

```bat
notepad .env
```

Set `GEMINI_API_KEY=your_key_here` and save the file. The default model is `gemini-3.5-flash-lite`.

**Step 3 — Start FastAPI**

```bat
.venv\Scripts\python.exe -m uvicorn api:app --port 8000
```

Keep this Command Prompt tab running.

**Step 4 — Start Streamlit**

Open a second Command Prompt tab in the same `gemini-research-agent` project directory and run:

```bat
.venv\Scripts\python.exe -m streamlit run app.py
```

## 2. Open the app

Keep the API key in your local `.env` file. You can leave it blank to run the offline demo.

Open **[localhost:8501](http://localhost:8501)** and select Offline demo. For live research, select Live Gemini research and enter your question. The live workflow shows Plan, Research, Review and Write. Explore the Report, Sources and Agent decisions tabs to see searches, reviewer decisions and targeted follow-ups, then download the Markdown report.

FastAPI's interactive API documentation is available at [localhost:8000/docs](http://localhost:8000/docs). The API provides `GET /health`, `POST /research` and `POST /research/stream` for progress updates.

## Learn and build

| File | Purpose |
|---|---|
| `researcher.py` | Gemini tool calling, research loop, evidence review and report writing |
| `api.py` | FastAPI endpoints and configuration |
| `app.py` | Streamlit interface |
| [Chapter_13_Autonomous_Web_Researcher.ipynb](Chapter_13_Autonomous_Web_Researcher.ipynb) | Self-contained, 50–65 minute Colab lesson and exercises |

### Capstone assignment

1. Run the demo and explain one action–observation cycle.
2. Run a live research question of your choice.
3. Check at least two original sources and verify one claim per source.
4. Explain the reviewer’s decision and improve one feature, such as the reviewer rubric or source deduplication.
5. Submit your code, report and a short explanation of the agent's decisions.

**Suggested grading (20 points):** working agent (8), verified citations (5), meaningful improvement (4), explanation of the loop (3).

This project uses search snippets and students should verify claims against the original pages. Full-page scraping and claim-level citation validation are optional extensions. Search or Gemini quota limits can affect live results.
