# Internship Finder Agent

An AI agent that finds internships for a job role (for example "AI Engineer") and saves them in one Excel file. Each row has the company, location, work mode, paid or unpaid, stipend, last date to apply, and the link.

This is a learning project, built step by step. It is a work in progress.

## What it does

- Searches internships by job role (designation).
- Gets the data from the JSearch API. It does not scrape any website.
- Saves API answers in a cache, so the same search does not use API requests again for 6 hours.
- Checks every result: the title must say internship, the title must match the role, jobs with a past apply date are dropped, and duplicates are removed.
- Finds work mode, stipend, and apply date in the posting text with rules. Every fact must have proof (a phrase from the text). If there is no proof, the cell says `Not mentioned`. The agent never guesses.
- Saves its progress after every step (checkpoints). If a run fails, you can resume it without searching again.
- Keeps one master Excel file. A new run adds new jobs and updates old ones. It never makes duplicates.

## How it works

```mermaid
flowchart LR
    A[search] --> B{any jobs?}
    B -- yes --> C[enrich]
    C --> D[screen]
    D --> E[dedupe]
    E --> F[save to Excel]
    B -- no --> G([end])
```

| Step | What it does |
|---|---|
| search | Calls the JSearch API (up to 2 pages) and uses the cache |
| enrich | Turns raw jobs into clean rows. Fills work mode, stipend, and apply date from the text, and checks each fact |
| screen | Drops rows that are not internships, do not match the role, or have a past apply date |
| dedupe | Removes duplicate jobs (same company and same role name) |
| save | Adds or updates rows in the Excel file. The link is the key |

## Tech stack

Python 3.11+, LangGraph, LangChain (Ollama connector), Pydantic, httpx, tenacity, diskcache, openpyxl, SQLite (checkpoints).

## Setup (Windows PowerShell)

```powershell
git clone https://github.com/<your-username>/internship-agent.git
cd internship-agent
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
copy .env.example .env
```

Get a free JSearch API key:

1. Log in to rapidapi.com and open the JSearch API.
2. Subscribe to the Basic (free) plan. It has 200 requests per month.
3. In the Endpoints tab, copy the value of the `X-RapidAPI-Key` header.
4. Put it in your `.env` file as `INTERN_RAPIDAPI_KEY`.

Never commit the `.env` file. It is in `.gitignore`.

Optional: the local model is set up but not used in the main pipeline yet. To test it:

```powershell
ollama pull qwen2.5:1.5b-instruct
python scripts/check_ollama.py
```

## Configuration

All settings are in `.env` and start with `INTERN_`.

| Setting | Meaning | Default |
|---|---|---|
| `INTERN_RAPIDAPI_KEY` | Your JSearch API key (required) | empty |
| `INTERN_MAX_PAGES` | Pages per search. Each page uses 1 API request | 2 |
| `INTERN_CACHE_TTL_SECONDS` | How long a saved API answer is reused | 21600 (6 hours) |
| `INTERN_OUTPUT_FILENAME` | Name of the Excel file inside the `data` folder | internships.xlsx |
| `INTERN_LLM_MODEL` | Ollama model name | qwen2.5:1.5b-instruct |
| `INTERN_LOG_LEVEL` | Log detail | INFO |

## Usage

Run a search:

```powershell
python scripts/run_graph.py "AI Engineer"
```

The result is saved in `data\internships.xlsx`. Close the file in Excel before you run the agent. If the file is open, the agent stops with a clear message and does not create a second file.

Resume a run that stopped (use the `thread_id` printed at the top of that run):

```powershell
python scripts/run_graph.py "AI Engineer" run-20261219-192511
```

The resumed run continues from the last saved step and does not search again.

## Excel columns

Title, Company, Location, Work Mode, Paid, Stipend, Last Date to Apply, Posted Date, Source, Link, First Seen, Searched Role.

## Project structure

```
internship-agent/
├── pyproject.toml
├── .env.example
├── .gitignore
├── scripts/
│   └── run_graph.py
├── src/internship_agent/
│   ├── config.py
│   ├── logging_setup.py
│   ├── schemas.py
│   ├── state.py
│   ├── cache.py
│   ├── normalize.py
│   ├── guardrails.py
│   ├── excel_store.py
│   ├── graph.py
│   ├── llm.py
│   ├── prompts.py
│   ├── tools/
│   │   └── jsearch.py
│   └── nodes/
│       ├── search.py
│       ├── enrich.py
│       ├── rules.py
│       ├── screen.py
│       ├── dedupe.py
│       ├── save.py
│       └── extract.py
└── tests/
```

| File | Its job |
|---|---|
| `config.py` | Reads all settings from `.env` |
| `schemas.py` | The shape of one internship row |
| `cache.py` | Saves API answers on disk |
| `tools/jsearch.py` | Talks to the JSearch API |
| `normalize.py` | Turns one raw job into a clean row |
| `nodes/rules.py` | Finds work mode, stipend, and apply date in the text |
| `guardrails.py` | Checks that every fact has proof in the posting text |
| `graph.py` | Connects all steps and the checkpoints |
| `excel_store.py` | Reads and writes the Excel file |
| `nodes/extract.py`, `llm.py`, `prompts.py` | Local LLM extraction. Built, but not in the pipeline yet |

## Design choices

- Rules first, guardrails always. Rules never invent facts. The guardrails drop any fact without proof. A wrong cell is worse than an empty cell.
- Cache and page limit. The free plan has only 200 requests per month.
- Checkpoints. A failed run can continue from the last finished step.
- The link is the key in the Excel file. This is why runs never make duplicate rows.

## Known limits

- Most postings do not show an apply deadline, so `Last Date to Apply` is often `Not mentioned`.
- The role match is strict on purpose. Titles like "Developer" do not match "Engineer".
- The rules do not cover every way people write stipend and work mode.
- The free plan allows 200 API requests per month.

## Roadmap

- [x] Search, cache, checks, dedupe, Excel output, checkpoints
- [ ] Memory: saved preferences and a "not interested" list
- [ ] LLM step only for the missing fields
- [ ] Tests and evaluation set
- [ ] API request counter (stop before the monthly limit)
- [ ] More job sources
- [ ] Google Sheets output