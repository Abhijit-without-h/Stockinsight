from fetcher import fetch_and_store
from query_processor import process_query

if __name__ == "__main__":
    print("StockInsight MVP Starting...")
    fetch_and_store()  # Background fetch
    
    while True:
        query = input("
Ask about stocks (or 'quit'): ")
        if query.lower() == 'quit':
            break
        print(process_query(query))