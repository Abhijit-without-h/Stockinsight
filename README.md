# StockInsight - AI Stock Analysis

Natural language stock queries with AI-powered insights and interactive charts.

## Features

- 💬 Chat interface for natural language stock queries
- 📊 Interactive charts (Candlestick, Line, Volume)
- 🤖 AI-powered analysis with real-time insights
- 📈 Historical data from yfinance
- 🐘 PostgreSQL database

## Quick Start

### 1. Configure Environment

Create `.env` file:
```
DB_HOST=localhost
DB_USER=your_username
DB_PASSWORD=
DB_NAME=stockinsight

```

### 2. Setup Database

```bash
./venv/bin/python setup_db.py
```

### 3. Fetch Stock Data

```bash
./venv/bin/python fetcher.py
```

### 4. Run App

```bash
./venv/bin/streamlit run streamlit_app.py
```

## Usage

1. Click "Fetch Stock Data" in sidebar
2. Ask questions like:
   - "How has AAPL performed in the last 30 days?"
   - "Show TSLA performance last week"
   - "GOOGL analysis last 3 months"
3. View AI insights and interactive charts

## Available Stocks

Pre-loaded: AAPL, GOOGL, TSLA

Add more:
```bash
./venv/bin/python -c "from fetcher import fetch_and_store; fetch_and_store('MSFT')"
```

## Project Structure

```
├── streamlit_app.py      # Main UI
├── graph_utils.py        # Chart generation
├── fetcher.py            # Data fetching
├── query_processor.py    # AI processing
├── config.py             # Configuration
└── setup_db.py          # Database setup
```

## Tech Stack

- Python 3.13
- PostgreSQL
- Streamlit
- Plotly
- yfinance
- Google AI

## Troubleshooting

**PostgreSQL not running:**
```bash
brew services start postgresql@14
```

**Module errors:**
```bash
./venv/bin/pip install -r requirements.txt
```

**API key missing:**
- Add API key to `.env` file
- Restart the application
