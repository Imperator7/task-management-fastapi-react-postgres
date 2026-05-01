import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
import os

load_dotenv()

def get_db():
    conn = None

    try:   
        conn = psycopg2.connect(
            os.getenv("DATABASE_URL"),
            cursor_factory=psycopg2.extras.RealDictCursor
        )

        yield conn
    except psycopg2.OperationalError as e:
        print(f"DB connection failed: {e}")
        raise
    finally:
        if conn:
            conn.close()
            print("Database connection disconnected")