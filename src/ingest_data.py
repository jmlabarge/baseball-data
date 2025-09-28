import pandas as pd
import psycopg2
from pybaseball import statcast, playerid_lookup
import os

# Database connection details from your docker-compose.yml
DB_NAME = os.getenv('POSTGRES_DB', 'baseball_db')
DB_USER = os.getenv('POSTGRES_USER', 'user')
DB_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'password')
DB_HOST = 'postgres-db' # This is the service name from docker-compose.yml
DB_PORT = '5432'

def get_statcast_data(start_date, end_date):
    """Fetches Statcast data for a given date range."""
    print(f"Fetching Statcast data from {start_date} to {end_date}...")
    try:
        data = statcast(start_dt=start_date, end_dt=end_date)
        print("Data fetched successfully!")
        return data
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

def store_data_in_postgres(df, table_name):
    """Loads a pandas DataFrame into a PostgreSQL table."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        print("Connected to PostgreSQL database.")
        
        # Use a cursor to execute SQL commands
        cursor = conn.cursor()
        
        # Write the DataFrame to the database
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        
        conn.commit()
        print(f"Data successfully loaded into '{table_name}' table.")
    except Exception as e:
        print(f"Error connecting to or loading data into PostgreSQL: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()
            print("PostgreSQL connection closed.")

if __name__ == '__main__':
    # You can specify the date range you want to pull data for
    data = get_statcast_data('2024-09-01', '2024-09-30') 
    
    if data is not None:
        store_data_in_postgres(data, 'raw_statcast_data')