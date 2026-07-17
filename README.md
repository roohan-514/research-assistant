# Personal Research Assistant

An autonomous AI agent that scours the web, reads academic papers, synthesizes findings into reports, and proactively updates you on topics you care about.

## Features

- **Topic Monitoring** - Subscribe to any research topic and get daily/weekly digests
- **Paper Discovery** - Searches arXiv, Semantic Scholar, PubMed, Google Scholar
- **Web Scraping** - Crawls blogs, news sites, and technical articles
- **Intelligent Synthesis** - LLM-powered summarization and cross-referencing
- **Report Generation** - Markdown/PDF reports with citations
- **Autonomous Updates** - Scheduled runs with Slack/Email/Discord notifications
- **Knowledge Base** - Stores findings in a vector DB for querying

## Architecture

```
research-assistant/
├── agent/              # Core agent orchestration
│   ├── orchestrator.py # Main agent loop (LangGraph)
│   ├── planner.py      # Research planning & query generation
│   └── scheduler.py    # Cron-based scheduling
├── sources/            # Data source connectors
│   ├── arxiv.py        # arXiv API client
│   ├── semantic_scholar.py
│   ├── web_scraper.py  # BeautifulSoup/Trafilatura
│   └── rss.py          # RSS feed reader
├── processing/         # NLP & synthesis pipeline
│   ├── summarizer.py   # LLM-based summarization
│   ├── synthesizer.py  # Cross-source synthesis
│   └── extractor.py    # Key info extraction
├── storage/            # Persistence layer
│   ├── vector_store.py # Chroma/Pinecone for embeddings
│   └── sqlite_store.py # SQLite for metadata
├── output/             # Report generation
│   ├── report_gen.py   # Markdown/PDF report builder
│   └── templates/      # Report templates
├── notifications/      # Delivery channels
│   ├── email.py
│   ├── slack.py
│   └── discord.py
├── config/             # Configuration
│   ├── settings.py
│   └── topics.yaml     # User's research topics
├── app.py              # Streamlit dashboard
├── requirements.txt
└── Dockerfile
```

## Quick Start

```bash
# Clone and install
git clone https://github.com/roohan-514/research-assistant.git
cd research-assistant
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Configure
cp config/topics.yaml.example config/topics.yaml
# Edit topics.yaml with your research interests

# Set API keys
export OPENAI_API_KEY=sk-...
export SCHOLAR_API_KEY=...

# Run
python agent/orchestrator.py --topics config/topics.yaml --output ./reports

# Or launch dashboard
streamlit run app.py
```

## Example Topics Config

```yaml
topics:
  - name: "LLM Alignment"
    keywords: ["RLHF", "constitutional AI", "preference optimization"]
    sources: ["arxiv", "semantic_scholar", "twitter"]
    schedule: "daily"
    depth: "deep"

  - name: "Multi-Agent Systems"
    keywords: ["multi-agent", "agent cooperation", "tool use"]
    sources: ["arxiv", "blog"]
    schedule: "weekly"
    depth: "medium"
```

## Tech Stack

- **LangGraph** - Agent orchestration
- **OpenAI/Anthropic** - LLM for synthesis
- **ChromaDB** - Vector storage
- **Streamlit** - Dashboard UI
- **APScheduler** - Task scheduling
- **Trafilatura** - Web scraping
- **arXiv API / Semantic Scholar** - Paper sources

## License

MIT
