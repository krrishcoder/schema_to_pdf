# config.py
import os
from sqlalchemy import create_engine, text

# -------------------------------
# STATIC SETTINGS
# -------------------------------

# Gemini API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyApApqmfZOjIgKHhH1e1mi7z7FGBYX3_QE")
GEMINI_MODEL = "gemini-2.5-flash"

# Optional: Project metadata
APP_NAME = "AI-Driven DB RAG & Analytics Assistant"
APP_VERSION = "1.0.0"

engine = None
# -------------------------------
# DYNAMIC DATABASE CONNECTION
# -------------------------------

def get_db_connection(connection_url: str = None):
    """
    Ask user for a PostgreSQL connection URL if not provided,
    test the connection, and return an engine.
    """
    global engine
    
    try:
        if engine is not None:
            # Already connected, reuse existing engine
            print("🔄 Using existing global database connection.")
            return engine
        if not connection_url:
            print("\n🔗 Enter your PostgreSQL connection URL:")
            print("Example: postgresql://username:password@host:5432/dbname?sslmode=require\n")
            connection_url = input("Connection URL: ").strip()

        engine = create_engine(connection_url)
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version();")).fetchone()[0]
            print(f"✅ Connected successfully! PostgreSQL version: {version}")

        return engine

    except Exception as e:
        print("❌ Failed to connect to the database.")
        raise ConnectionError(f"Error details: {e}")
