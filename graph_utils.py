import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from config import Config

engine = create_engine(Config.DB_URL)
Session = sessionmaker(bind=engine)

def get_stock_dataframe(symbol, days_back=365):
    """Get stock data as pandas DataFrame for visualization."""
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days_back)
    
    with Session() as session:
        stmt = text("""
            SELECT date, open, high, low, close, volume
            FROM stocks
            WHERE symbol = :symbol AND date BETWEEN :start_date AND :end_date
            ORDER BY date ASC
        """)
        result = session.execute(stmt, {'symbol': symbol, 'start_date': start_date, 'end_date': end_date})
        rows = result.fetchall()
        
        if not rows:
            return None
        
        df = pd.DataFrame(rows, columns=['date', 'open', 'high', 'low', 'close', 'volume'])
        return df

def create_candlestick_chart(symbol, days_back=90):
    """Create an interactive candlestick chart."""
    df = get_stock_dataframe(symbol, days_back)
    
    if df is None or df.empty:
        return None
    
    fig = go.Figure(data=[go.Candlestick(
        x=df['date'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name=symbol
    )])
    
    fig.update_layout(
        title=f'{symbol} Stock Price - Last {days_back} Days',
        yaxis_title='Price (USD)',
        xaxis_title='Date',
        template='plotly_dark',
        height=500,
        xaxis_rangeslider_visible=False
    )
    
    return fig

def create_volume_chart(symbol, days_back=90):
    """Create a volume bar chart."""
    df = get_stock_dataframe(symbol, days_back)
    
    if df is None or df.empty:
        return None
    
    colors = ['red' if df['close'].iloc[i] < df['open'].iloc[i] else 'green' 
              for i in range(len(df))]
    
    fig = go.Figure(data=[go.Bar(
        x=df['date'],
        y=df['volume'],
        marker_color=colors,
        name='Volume'
    )])
    
    fig.update_layout(
        title=f'{symbol} Trading Volume - Last {days_back} Days',
        yaxis_title='Volume',
        xaxis_title='Date',
        template='plotly_dark',
        height=300
    )
    
    return fig

def create_line_chart(symbol, days_back=90):
    """Create a simple line chart for closing prices."""
    df = get_stock_dataframe(symbol, days_back)
    
    if df is None or df.empty:
        return None
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['close'],
        mode='lines',
        name='Close Price',
        line=dict(color='#00ff00', width=2)
    ))
    
    ma_7 = df['close'].rolling(window=7).mean()
    ma_30 = df['close'].rolling(window=30).mean()
    
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=ma_7,
        mode='lines',
        name='7-Day MA',
        line=dict(color='orange', width=1, dash='dash')
    ))
    
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=ma_30,
        mode='lines',
        name='30-Day MA',
        line=dict(color='cyan', width=1, dash='dash')
    ))
    
    fig.update_layout(
        title=f'{symbol} Price with Moving Averages',
        yaxis_title='Price (USD)',
        xaxis_title='Date',
        template='plotly_dark',
        height=500,
        hovermode='x unified'
    )
    
    return fig

def get_price_summary(symbol, days_back=30):
    """Get summary statistics for the stock."""
    df = get_stock_dataframe(symbol, days_back)
    
    if df is None or df.empty:
        return None
    
    current_price = df['close'].iloc[-1]
    start_price = df['close'].iloc[0]
    change = current_price - start_price
    change_pct = (change / start_price) * 100
    
    summary = {
        'symbol': symbol,
        'current_price': round(current_price, 2),
        'start_price': round(start_price, 2),
        'change': round(change, 2),
        'change_pct': round(change_pct, 2),
        'high': round(df['high'].max(), 2),
        'low': round(df['low'].min(), 2),
        'avg_volume': int(df['volume'].mean())
    }
    
    return summary
