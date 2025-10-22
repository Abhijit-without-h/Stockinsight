import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', os.getenv('USER', 'postgres'))
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'stockinsight')
    
    if DB_PASSWORD:
        DB_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    else:
        DB_URL = f"postgresql://{DB_USER}@{DB_HOST}/{DB_NAME}"
    
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    DEFAULT_SYMBOL = 'AAPL'
    DEFAULT_MODEL = 'gemini-2.5-flash'