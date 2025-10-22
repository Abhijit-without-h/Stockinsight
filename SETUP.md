# Setup Guide

## Prerequisites

- Python 3.10+
- PostgreSQL

## Installation Steps

### 1. Install PostgreSQL

**macOS:**
```bash
brew install postgresql@14
brew services start postgresql@14
```

**Ubuntu/Debian:**
```bash
sudo apt-get install postgresql
sudo systemctl start postgresql
```

### 2. Create Environment File

Create `.env` in project root:

```env
DB_HOST=localhost
DB_USER=your_system_username
DB_PASSWORD=
DB_NAME=stockinsight
GEMINI_API_KEY=your_api_key_here
```

**Note:** For macOS, `DB_USER` is typically your system username. Leave `DB_PASSWORD` empty if no password is set.

### 3. Install Dependencies

```bash
./venv/bin/pip install -r requirements.txt
```

### 4. Initialize Database

```bash
./venv/bin/python setup_db.py
```

### 5. Fetch Initial Data

```bash
./venv/bin/python fetcher.py
```

### 6. Run Application

```bash
./venv/bin/streamlit run streamlit_app.py
```

Application will open at: http://localhost:8501

## Adding More Stocks

```bash
./venv/bin/python -c "from fetcher import fetch_and_store; fetch_and_store('SYMBOL')"
```

Replace `SYMBOL` with stock ticker (e.g., MSFT, AMZN, META)

## Common Issues

### PostgreSQL Connection Failed

**Check if running:**
```bash
brew services list | grep postgres
```

**Start service:**
```bash
brew services start postgresql@14
```

**Test connection:**
```bash
psql -d postgres
```

### API Key Not Found

- Verify `.env` file exists in project root
- Check API key is correctly set
- Restart application after adding key

### Module Not Found

```bash
./venv/bin/pip install -r requirements.txt
```

### Database Already Exists

This is normal - setup script will use existing database and create tables if needed.

## Verification

Test the query processor:
```bash
./venv/bin/python -c "from query_processor import process_query; print(process_query('AAPL last 30 days'))"
```

Should return AI analysis of AAPL stock.
