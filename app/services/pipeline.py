from app.core.content_hash import generate_content_hash
from app.services.ingestion import get_loader
from app.services.cleaner import clean_text
from app.services.chunker import TextChunker
from app.services.embedder import Embedder
from app.db.db_client import insert_document, get_connection, get_document_by_hash
from app.core.s3_client import S3Client

# Since always loading AI model is time and resource consuming we load it once 
embedder = Embedder()
# Initializing S3 Client once
s3_client = S3Client()

chunker = TextChunker(chunk_size=500, overlap=50)

def run_ingestion(file_path: str, file_content: bytes):
    """
    Ingests a single file with its path context.
    Args:
        file_path (str): The relative path (e.g. "finance/report.pdf")
        file_content (bytes): The raw file data
    """
    # extract the file name from file_path
    filename = file_path.split("/")[-1]

    print(f"---- Starting Pipeline for file: {file_path} ----")

    # 1. Generate the ID (hash)
    content_hash = generate_content_hash(file_content)

    # 2. Check for Duplication
    existing_doc = get_document_by_hash(content_hash)
    if existing_doc:
        print(f"Duplicate found! Document ID: {existing_doc['id']}")
        return {"status": "skipped", "message": "Document already exists", "id": existing_doc['id']}
    
    # --- NEW STEP: Upload to S3 ---
    # We upload the raw bytes to S3 first.
    # The function returns the S3 URI (e.g., s3://bucket/filename) if successful,
    # or falls back to the original path if S3 is not configured.
    stored_path = s3_client.upload_file(file_content, filename)
    print(f"📂 File storage path determined: {stored_path}")

    # 3. Extract the Text based on File Type
    loader = get_loader(filename)
    raw_text = loader.extract_text(file_content)

    # 4. Clean The Extracted Raw Text
    cleaned_text = clean_text(raw_text)
    if not cleaned_text:
        raise ValueError("File content is empty after cleaning.")
    
    # 5. Save the meta data 
    # CRITICAL CHANGE: We use 'stored_path' (the S3 URL) instead of the local 'file_path'
    doc_id = insert_document(stored_path, filename, content_hash)
    print(f"Document Metadata saved, ID: {doc_id}")

    # 6. Chunking 
    chunks = chunker.split_text(cleaned_text)
    print(f"Generated {len(chunks)} chunks.")

    # 7. Embeddings
    print(" Generating embeddings...")

    chunk_data = []

    # We prepare a list of tuples to insert in bulk later
    # Format: (doc_id, chunk_index, text_content, vector_embedding)
    for i, chunk_text in enumerate(chunks):
        vector = embedder.embed_text(chunk_text)
        chunk_data.append((doc_id, i, chunk_text, vector))

    # 8. Save the chunks to DB 
    save_chunks_to_db(chunk_data)

    print(f"Successfully ingested {len(chunks)} vectors.")
    return {"status": "success", "id": doc_id, "chunks_count": len(chunks)}


def save_chunks_to_db(chunk_data):
    '''
    Helper Function to insert chunks and vectors in DB
    '''
    conn = get_connection()
    
    try:
        cur = conn.cursor()
        # SQL for inserting the Vectors into DB

        query = '''
        INSERT INTO document_chunks (document_id, chunk_index, content, embedding)
        VALUES(%s, %s, %s, %s)
        '''

        # execute the query
        cur.executemany(query, chunk_data)
        conn.commit()

    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()