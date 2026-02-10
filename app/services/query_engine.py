from app.services.embedder import Embedder
from app.db.db_client import get_connection
from psycopg2.extras import DictCursor

# Initialize embedder (re-uses the same model weights)
embedder = Embedder()

def semantic_search(query_text: str, top_k: int = 5):
    """
    1. Converts query to a vector.
    2. Uses pgvector to find the Top-K most similar chunks.
    3. Returns text and metadata (including file_path).
    """
    # 1. Generate the 'Search Vector' for the question
    query_vector = embedder.embed_text(query_text)

    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=DictCursor)
        
        # 2. THE SQL MAGIC: Vector Similarity Search
        # <=> is the pgvector operator for Cosine Distance
        # We order by distance (smaller is more similar)
        # CRITICAL: We use %s::vector to ensure Postgres treats the input as a vector
        sql = """
        SELECT 
            c.content, 
            c.chunk_index, 
            d.filename, 
            d.file_path,
            (1 - (c.embedding <=> %s::vector)) as similarity_score
        FROM document_chunks c
        JOIN documents d ON c.document_id = d.id
        ORDER BY c.embedding <=> %s::vector
        LIMIT %s;
        """
        
        # We pass the vector twice: once for calculation, once for ordering
        cur.execute(sql, (query_vector, query_vector, top_k))
        results = cur.fetchall()
        
        return [dict(r) for r in results]

    finally:
        cur.close()
        conn.close()

def get_directory_stats():
    """
    Answers: How many files/folders do we have?
    """
    conn = get_connection()
    try:
        cur = conn.cursor(cursor_factory=DictCursor)
        
        # SQL to count unique folders and files
        # We parse the file_path to get the 'top-level' folder
        sql = """
        SELECT 
            COUNT(id) as total_files,
            COUNT(DISTINCT split_part(file_path, '/', 1)) as total_folders
        FROM documents;
        """
        cur.execute(sql)
        return dict(cur.fetchone())
    finally:
        cur.close()
        conn.close()

def list_all_files():
    """
    Returns a list of all filenames in the database.
    Used by the Agent to answer "What files do you have?".
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Changed 'upload_date' to 'id' to ensure compatibility if the date column is missing.
        # ID is auto-incrementing, so higher ID = newer file.
        cur.execute("SELECT filename FROM documents ORDER BY id DESC LIMIT 100;")
        results = [r[0] for r in cur.fetchall()]
        return results if results else ["No files found."]
    finally:
        cur.close()
        conn.close()