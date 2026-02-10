import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def init_db():
    print("--- ☁️ Initializing AWS RDS Database ---")
    
    # 1. Connect to AWS
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            port=os.getenv("DB_PORT", "5432")
        )
        conn.autocommit = True # Required for creating extensions
        cur = conn.cursor()
        print("✅ Connected to AWS RDS!")
        
        # 2. Enable pgvector
        print("🔧 Enabling 'vector' extension...")
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        print("✅ Extension enabled.")
        
        # 3. Create Tables
        print("🏗️ Creating tables...")
        
        # Documents Table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id SERIAL PRIMARY KEY,
            filename TEXT,
            file_path TEXT,
            content_hash TEXT,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        
        # Chunks Table (With Vector Column)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id SERIAL PRIMARY KEY,
            document_id INTEGER REFERENCES documents(id),
            chunk_index INTEGER,
            content TEXT,
            embedding vector(384)
        );
        """)
        print("✅ Tables created successfully.")
        
        cur.close()
        conn.close()
        print("\n🎉 Database Setup Complete! You are ready to use RDS.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Tip: Check your DB_HOST and Security Group settings.")

if __name__ == "__main__":
    init_db()