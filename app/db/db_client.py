import psycopg2
import os
from dotenv import load_dotenv

# 1. Force load the .env file immediately
load_dotenv()

def get_connection():
    # 2. Get variables inside the function to ensure they are fresh
    host = os.getenv("DB_HOST")
    db_name = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASS")
    port = os.getenv("DB_PORT", "5432")

    # 3. DEBUG PRINT (This will show up in your terminal)
    print(f"🔌 Attempting connection to: {host} (User: {user})")

    try:
        conn = psycopg2.connect(
            host=host,
            database=db_name,
            user=user,
            password=password,
            port=port
        )
        return conn
    except Exception as e:
        print(f"❌ Database Connection Failed: {e}")
        raise e

def insert_document(file_path, filename, content_hash):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO documents (file_path, filename, content_hash) VALUES (%s, %s, %s) RETURNING id;",
            (file_path, filename, content_hash)
        )
        doc_id = cur.fetchone()[0]
        conn.commit()
        return doc_id
    finally:
        conn.close()

def get_document_by_hash(content_hash):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, filename FROM documents WHERE content_hash = %s;", (content_hash,))
        result = cur.fetchone()
        if result:
            return {"id": result[0], "filename": result[1]}
        return None
    finally:
        conn.close()