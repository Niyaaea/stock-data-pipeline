import os
import requests
import psycopg2
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class StockDataFetcher:
    def __init__(self):
        self.api_key = os.getenv('STOCK_API_KEY')
        self.symbol = os.getenv('STOCK_SYMBOL', 'IBM')
        self.db_config = {
            'host': os.getenv('POSTGRES_HOST', 'localhost'),
            'port': os.getenv('POSTGRES_PORT', '5432'),
            'database': os.getenv('POSTGRES_DB', 'stock_data'),
            'user': os.getenv('POSTGRES_USER', 'dagster'),
            'password': os.getenv('POSTGRES_PASSWORD', 'dagster_password')
        }
        
    def fetch_stock_data(self):
        """Fetch stock data from Alpha Vantage API"""
        try:
            url = f'https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={self.symbol}&interval=5min&apikey={self.api_key}'
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API errors
            if "Error Message" in data:
                raise Exception(f"API Error: {data['Error Message']}")
            
            if "Note" in data:
                raise Exception(f"API Rate Limit: {data['Note']}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch stock data: {str(e)}")
    
    def parse_stock_data(self, data):
        """Parse JSON response and extract relevant data"""
        try:
            if "Time Series (5min)" not in data:
                raise Exception("No time series data found in response")
            
            time_series = data["Time Series (5min)"]
            parsed_records = []
            
            for timestamp, values in time_series.items():
                record = {
                    'symbol': self.symbol,
                    'timestamp': datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S'),
                    'open_price': float(values.get('1. open', 0)),
                    'high_price': float(values.get('2. high', 0)),
                    'low_price': float(values.get('3. low', 0)),
                    'close_price': float(values.get('4. close', 0)),
                    'volume': int(values.get('5. volume', 0))
                }
                parsed_records.append(record)
            
            return parsed_records
            
        except (KeyError, ValueError) as e:
            raise Exception(f"Failed to parse stock data: {str(e)}")
    
    def create_table_if_not_exists(self, conn):
        """Create the stock_prices table if it doesn't exist"""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS stock_prices (
            id SERIAL PRIMARY KEY,
            symbol VARCHAR(10) NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            open_price DECIMAL(10, 2),
            high_price DECIMAL(10, 2),
            low_price DECIMAL(10, 2),
            close_price DECIMAL(10, 2),
            volume BIGINT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, timestamp)
        );
        """
        
        with conn.cursor() as cur:
            cur.execute(create_table_query)
        conn.commit()
    
    def update_database(self, records):
        """Update PostgreSQL database with parsed records"""
        if not records:
            raise Exception("No records to insert")
        
        conn = None
        try:
            conn = psycopg2.connect(**self.db_config)
            
            # Create table if it doesn't exist
            self.create_table_if_not_exists(conn)
            
            insert_query = """
            INSERT INTO stock_prices (symbol, timestamp, open_price, high_price, low_price, close_price, volume)
            VALUES (%(symbol)s, %(timestamp)s, %(open_price)s, %(high_price)s, %(low_price)s, %(close_price)s, %(volume)s)
            ON CONFLICT (symbol, timestamp) DO UPDATE SET
                open_price = EXCLUDED.open_price,
                high_price = EXCLUDED.high_price,
                low_price = EXCLUDED.low_price,
                close_price = EXCLUDED.close_price,
                volume = EXCLUDED.volume;
            """
            
            with conn.cursor() as cur:
                cur.executemany(insert_query, records)
            
            conn.commit()
            return len(records)
            
        except psycopg2.Error as e:
            if conn:
                conn.rollback()
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            if conn:
                conn.close()
    
    def run(self):
        """Main execution method"""
        try:
            print(f"Fetching stock data for {self.symbol}...")
            raw_data = self.fetch_stock_data()
            
            print("Parsing stock data...")
            parsed_records = self.parse_stock_data(raw_data)
            
            print(f"Updating database with {len(parsed_records)} records...")
            records_inserted = self.update_database(parsed_records)
            
            print(f"Successfully processed {records_inserted} records")
            return {"status": "success", "records_processed": records_inserted}
            
        except Exception as e:
            print(f"Error: {str(e)}")
            return {"status": "failed", "error": str(e)}