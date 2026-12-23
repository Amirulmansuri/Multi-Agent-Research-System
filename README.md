# 🔎 Multi-Agent Research System

Enter a topic and get a structured research report, reviewed and scored by AI.

**Live demo:** https://multi-agent-research-system-genai.streamlit.app/

## How it works

1. **Search agent** finds information on the web using Tavily.
2. **Reader agent** scrapes a relevant page with BeautifulSoup.
3. **Writer chain** drafts a structured report.
4. **Critic chain** reviews and scores the report.

## Features

- Live progress for each stage
- Report, critic score, search results and scraped content in one place
- Report download

## Tech stack

Python, LangChain, LangGraph, Google Gemini, Tavily, BeautifulSoup, Streamlit

## Project structure

```
├── app.py            # Streamlit UI
├── pipeline.py       # Terminal version of the pipeline
├── agents.py         # Agents and chains
├── tools.py          # Search and scraping tools
├── requirements.txt
└── .streamlit/
    └── config.toml   # Theme
```

## Run locally

```bash
git clone https://github.com/Amirulmansuri/Multi-Agent-Research-System.git
cd Multi-Agent-Research-System
python -m venv .venv
.venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GOOGLE_API_KEY=your-key
TAVILY_API_KEY=your-key
```

Start the app:

```bash
streamlit run app.py
```

## Limitations

AI-generated reports can contain mistakes, so check important facts against the original sources.

## Author

**Amirul**, B.Tech CSE (AI & ML)
[GitHub](https://github.com/Amirulmansuri)
