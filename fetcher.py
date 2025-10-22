import yfinance as yf
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from config import Config

engine = create_engine(Config.DB_URL)
Session = sessionmaker(bind=engine)

def fetch_and_store(symbol=Config.DEFAULT_SYMBOL, period='1y'):
    """Fetch stock data and store in PostgreSQL."""
    ticker = yf.Ticker(symbol)
    data = ticker.history(period=period)
    
    with Session() as session:
        for date, row in data.iterrows():
            stmt = text("""
                INSERT INTO stocks (symbol, date, open, high, low, close, volume)
                VALUES (:symbol, :date, :open, :high, :low, :close, :volume)
                ON CONFLICT (symbol, date) DO UPDATE SET
                open=EXCLUDED.open, high=EXCLUDED.high, low=EXCLUDED.low, 
                close=EXCLUDED.close, volume=EXCLUDED.volume
            """)
            session.execute(stmt, {
                'symbol': symbol,
                'date': date.date(),
                'open': round(float(row['Open']), 2),
                'high': round(float(row['High']), 2),
                'low': round(float(row['Low']), 2),
                'close': round(float(row['Close']), 2),
                'volume': int(row['Volume'])
            })
        session.commit()
        print(f"Stored {len(data)} records for {symbol}.")

if __name__ == "__main__":
    fetch_and_store()