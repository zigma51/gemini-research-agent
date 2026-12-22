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

**Requirements:** [Git](https://git-scm.com/downloads), Python 3.12 (recommended), 3.11 or 3.13, and a [Gemini API key](https://aistudio.google.com/apikey) for live research. Choose the instructions for your operating system. If your terminal already shows an active environment such as `(venv)`, see [Using an existing virtual environment](#using-an-existing-virtual-environment).

### macOS (Terminal)

**Step 1 — Clone the project and create a virtual environment**

```bash
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
python3 -m venv .venv
```

Check your version with `python3 --version`. Use Python 3.11, 3.12 or 3.13. If `.venv` already exists, skip the creation command.

**Step 2 — Activate the virtual environment**

From the project directory, activate the new or existing `.venv`:

```bash
source .venv/bin/activate
python --version
```

Your terminal prompt should now begin with `(.venv)`.

**Step 3 — Install dependencies and create the configuration file**

```bash
python -m pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
```

**Step 4 — Configure Gemini**

Open `.env` in a text editor and set `GEMINI_API_KEY=your_key_here`. The default model is already set to `gemini-3.5-flash-lite`.

**Step 5 — Start FastAPI**

```bash
python -m uvicorn api:app --port 8000
```

Keep this terminal running.

**Step 6 — Start Streamlit**

Open a second terminal in the same `gemini-research-agent` directory, reactivate the existing environment, and run:

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

### Windows (PowerShell)

Use the PowerShell profile in Windows Terminal, or open PowerShell directly.

**Step 1 — Clone the project and create a virtual environment**

```powershell
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
py -3.12 -m venv .venv
```

If you installed Python 3.11 or 3.13, use `py -3.11 -m venv .venv` or `py -3.13 -m venv .venv` instead. If `.venv` already exists, skip the creation command.

**Step 2 — Activate the virtual environment**

From the project directory, activate the new or existing `.venv`:

```powershell
.\.venv\Scripts\Activate.ps1
python --version
```

Your prompt should begin with `(.venv)`. If PowerShell blocks activation, you may skip activation and replace `python` in the remaining commands with `.\.venv\Scripts\python.exe`. This avoids changing the execution policy.

**Step 3 — Install dependencies and create the configuration file**

```powershell
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

**Step 4 — Configure Gemini**

Open `.env` in a text editor and set `GEMINI_API_KEY=your_key_here`. The default model is already set to `gemini-3.5-flash-lite`.

**Step 5 — Start FastAPI**

```powershell
python -m uvicorn api:app --port 8000
```

Keep this PowerShell window running.

**Step 6 — Start Streamlit**

Open a second PowerShell window in the same `gemini-research-agent` directory, reactivate the existing environment, and run:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

### Windows Terminal (Command Prompt / CMD)

Open Windows Terminal, select the **Command Prompt** profile from the dropdown next to the new-tab button, and follow these steps. You can also use the classic Command Prompt app.

**Step 1 — Clone the project and create a virtual environment**

```bat
git clone https://github.com/zigma51/gemini-research-agent.git
cd gemini-research-agent
py -3.12 -m venv .venv
```

If you installed Python 3.11 or 3.13, replace `py -3.12` with `py -3.11` or `py -3.13`. If `.venv` already exists, skip the creation command.

**Step 2 — Activate the virtual environment**

From the project directory, activate the new or existing `.venv`:

```bat
.venv\Scripts\activate.bat
python --version
```

Your prompt should now begin with `(.venv)`.

**Step 3 — Install dependencies and create the configuration file**

```bat
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
```

**Step 4 — Configure Gemini**

```bat
notepad .env
```

Set `GEMINI_API_KEY=your_key_here` and save the file. The default model is `gemini-3.5-flash-lite`.

**Step 5 — Start FastAPI**

```bat
python -m uvicorn api:app --port 8000
```

Keep this Command Prompt tab running.

**Step 6 — Start Streamlit**

Open a second Command Prompt tab in the same `gemini-research-agent` project directory, reactivate the existing environment, and run:

```bat
.venv\Scripts\activate.bat
python -m streamlit run app.py
```

### Using Python 3.13 on Windows

If `python --version` shows a version like `Python 3.13.7`, use the major and minor version with the Windows launcher:

```bat
py -3.13 -m venv .venv
```

If `py` shows "No suitable Python runtime found", run `py --list` (or `py -0`) to see the detected versions. If `python --version` shows a supported Python version, you can also use `python -m venv .venv` to create the environment with that interpreter. Then continue with the installation commands for your terminal above.

### Using an existing virtual environment

If your prompt already shows `(venv)` or `(.venv)`, and it is your intended project environment, you can reuse it. Skip the environment creation command.

In the project directory, check the active Python version and install the packages:

```bash
python --version
python -m pip install -r requirements.txt
```

Create `.env` only if it does not exist, using the command for your shell in the setup sections above. Then configure your key.

**Terminal 1 — FastAPI**

```bash
python -m uvicorn api:app --port 8000
```

**Terminal 2 — Streamlit**

Open a second terminal in the same project directory, activate the same virtual environment, and run:

```bash
python -m streamlit run app.py
```

If you need to find the original environment, run `python -c "import sys; print(sys.executable)"` in the activated terminal. Both servers must use that same Python interpreter. For a project-local environment named `venv`, for example, use the following activation command in the second terminal:

| Shell | Activate the existing `venv` |
|---|---|
| macOS Terminal | `source venv/bin/activate` |
| Windows PowerShell | `.\venv\Scripts\Activate.ps1` |
| Windows CMD | `venv\Scripts\activate.bat` |

If your folder is named `.venv`, use the activation commands in Step 2 of the setup sections above. If PowerShell blocks activation, run the environment's Python executable directly, as explained in the PowerShell setup section.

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
