import re
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from config import Config
import google.generativeai as genai

engine = create_engine(Config.DB_URL)
Session = sessionmaker(bind=engine)

genai.configure(api_key=Config.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

def parse_query(user_query):
    """Parse natural language query to extract symbol and time period."""
    common_words = {'HOW', 'HAS', 'SHOW', 'WHAT', 'WHEN', 'WHERE', 'THE', 'IS', 'ARE', 
                    'WAS', 'WERE', 'BEEN', 'BEING', 'HAVE', 'HAD', 'DO', 'DOES', 'DID',
                    'WILL', 'WOULD', 'COULD', 'SHOULD', 'MAY', 'MIGHT', 'CAN', 'ABOUT',
                    'FOR', 'WITH', 'FROM', 'LAST', 'PAST', 'ANALYSIS', 'PERFORMANCE',
                    'STOCK', 'STOCKS', 'PRICE', 'PRICES', 'DONE', 'DOING', 'PERFORMED',
                    'ME', 'TELL', 'GIVE', 'IN', 'ON', 'AT', 'TO', 'OF', 'AND', 'OR',
                    'HI', 'HELLO', 'THANKS', 'THANK', 'YOU', 'PLEASE', 'GOING', 'GET',
                    'IT', 'THIS', 'THAT', 'THERE', 'HERE', 'NOW', 'THEN', 'WHY', 'WHO',
                    'WHICH', 'MUCH', 'MANY', 'SOME', 'ANY', 'ALL', 'MOST', 'FEW', 'MORE',
                    'LESS', 'MUCH', 'VERY', 'TOO', 'SO', 'JUST', 'ONLY', 'ALSO', 'EVEN'}
    
    known_stocks = ['AAPL', 'GOOGL', 'TSLA', 'MSFT', 'AMZN', 'META', 'NVDA', 'AMD', 'INTC']
    
    words = user_query.upper().split()
    symbol = None
    
    for word in words:
        word_clean = re.sub(r'[^\w]', '', word)
        if word_clean in known_stocks:
            symbol = word_clean
            break
    
    if not symbol:
        for word in words:
            word_clean = re.sub(r'[^\w]', '', word)
            if (word_clean and 
                len(word_clean) >= 2 and len(word_clean) <= 5 and 
                word_clean.isalpha() and 
                word_clean not in common_words):
                symbol = word_clean
                break
    
    if not symbol:
        symbol = Config.DEFAULT_SYMBOL
    
    days_match = re.search(r'last (\d+) (days?|weeks?|months?|years?)', user_query.lower())
    if days_match:
        num = int(days_match.group(1))
        unit = days_match.group(2)[0]
        if unit == 'w': num *= 7
        elif unit == 'm': num *= 30
        elif unit == 'y': num *= 365
        days_back = num
    elif 'week' in user_query.lower():
        days_back = 7
    elif 'month' in user_query.lower():
        days_back = 30
    elif 'year' in user_query.lower():
        days_back = 365
    else:
        days_back = 30
    
    return symbol, days_back

def get_stock_data(symbol, days_back):
    """Query PostgreSQL for recent data."""
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days_back)
    
    with Session() as session:
        stmt = text("""
            SELECT date, open, high, low, close, volume
            FROM stocks
            WHERE symbol = :symbol AND date BETWEEN :start_date AND :end_date
            ORDER BY date DESC
            LIMIT 100
        """)
        result = session.execute(stmt, {'symbol': symbol, 'start_date': start_date, 'end_date': end_date})
        rows = result.fetchall()
        
        if not rows:
            return None, f"No data found for {symbol} in the last {days_back} days. Try: AAPL, GOOGL, or TSLA"
        
        data_text = "Date,Open,High,Low,Close,Volume\n"
        for row in rows:
            data_text += f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]},{row[5]}\n"
        return data_text, None

def query_llm(user_query, data_text, symbol):
    """Send to LLM for summary."""
    prompt = f"""You are a stock analyst. Based on this CSV data for {symbol}:
{data_text}

User query: {user_query}

Provide a concise summary (3-5 sentences) with key insights like trends, highs/lows, and advice. Be engaging and factual."""
    
    response = model.generate_content(prompt)
    return response.text.strip()

def process_query(user_query):
    """Main flow: Parse -> DB -> LLM -> Output."""
    symbol, days_back = parse_query(user_query)
    data_text, error = get_stock_data(symbol, days_back)
    
    if error:
        return error
    
    summary = query_llm(user_query, data_text, symbol)
    return f"**{symbol}** - Last {days_back} days\n\n{summary}"

if __name__ == "__main__":
    query = input("Enter your stock query (e.g., 'How has AAPL done in the last 30 days?'): ")
    print(process_query(query))