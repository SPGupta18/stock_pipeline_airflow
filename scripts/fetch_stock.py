import os
import logging
from typing import Dict, Any, List, Tuple

import requests
import psycopg2
from psycopg2.extras import execute_values

# -----------------------------
# Logging configuration
# -----------------------------
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# -----------------------------
# Constants
# -----------------------------
API_URL = 'https://www.alphavantage.co/query'


# -----------------------------
# Utility Functions
# -----------------------------
def get_env(name: str, default: str = '') -> str:
    """Get environment variable value with a default fallback."""
    val = os.getenv(name, default)
    return val if val else default


# -----------------------------
# Alpha Vantage API
# -----------------------------
def fetch_alpha_vantage_daily(api_key: str, symbol: str) -> Dict[str, Any]:
    """Fetch daily stock prices from Alpha Vantage API."""
    params = {
        'function': 'TIME_SERIES_DAILY',
        'symbol': symbol,
        'apikey': api_key,
    }

    resp = requests.get(API_URL, params=params, timeout=30)
    resp.raise_for_status()

    data = resp.json()
    if 'Time Series (Daily)' not in data:
        msg = data.get('Note') or data.get('Error Message') or 'Unexpected API response'
        raise ValueError(f'Alpha Vantage error: {msg}')

    return data['Time Series (Daily)']


# -----------------------------
# Database Functions
# -----------------------------
def ensure_table(cursor) -> None:
    """Ensure the stock_prices table exists in PostgreSQL."""
    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS stock_prices (
            symbol TEXT NOT NULL,
            date   DATE NOT NULL,
            open   DOUBLE PRECISION,
            high   DOUBLE PRECISION,
            low    DOUBLE PRECISION,
            close  DOUBLE PRECISION,
            volume BIGINT,
            PRIMARY KEY (symbol, date)
        );
        '''
    )


def upsert_prices(cursor, symbol: str, series: Dict[str, Dict[str, str]]) -> int:
    """Insert or update stock price records into PostgreSQL."""
    records: List[Tuple] = []

    for date, values in series.items():
        try:
            records.append((
                symbol,
                date,
                float(values['1. open']),
                float(values['2. high']),
                float(values['3. low']),
                float(values['4. close']),
                int(values['5. volume']),
            ))
        except Exception as parse_err:
            logger.warning('Skipping bad row for %s %s: %s', symbol, date, parse_err)

    if not records:
        return 0

    execute_values(
        cursor,
        '''
        INSERT INTO stock_prices (symbol, date, open, high, low, close, volume) 
        VALUES %s
        ON CONFLICT (symbol, date) DO UPDATE SET
            open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            volume = EXCLUDED.volume;
        ''',
        records
    )

    return len(records)


# -----------------------------
# Main Workflow
# -----------------------------
def fetch_and_store():
    """Fetch stock data from Alpha Vantage and store it in PostgreSQL."""
    # Load environment variables
    api_key = get_env('ALPHA_VANTAGE_API_KEY', 'demo')
    symbol = get_env('STOCK_SYMBOL', 'IBM')
    pg_user = get_env('POSTGRES_USER', 'airflow')
    pg_pwd = get_env('POSTGRES_PASSWORD', 'airflow')
    pg_db = get_env('POSTGRES_DB', 'airflow')
    pg_host = get_env('POSTGRES_HOST', 'postgres')
    pg_port = int(get_env('POSTGRES_PORT', '5432'))

    logger.info('Fetching daily data for symbol=%s', symbol)

    # Fetch data from API
    series = fetch_alpha_vantage_daily(api_key, symbol)

    conn = None
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host=pg_host, 
            database=pg_db, 
            user=pg_user, 
            password=pg_pwd, 
            port=pg_port
        )
        conn.autocommit = False
        cur = conn.cursor()

        # Ensure table exists
        ensure_table(cur)

        # Insert / Update data
        n = upsert_prices(cur, symbol, series)
        conn.commit()

        logger.info('Upserted %d rows for %s', n, symbol)

    except Exception as db_err:
        logger.error('Database error: %s', db_err)
        if conn:
            conn.rollback()
        raise

    finally:
        if conn:
            conn.close()


# Entry Point
if __name__ == '__main__':
    fetch_and_store()
