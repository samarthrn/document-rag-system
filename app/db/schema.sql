-- 1. Enable the Vector Extension
-- This allows Postgres to understand mathematical vectors.
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. Create the Documents Table
-- Stores metadata about the file.
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    file_path TEXT NOT NULL, 
    filename VARCHAR(255) NOT NULL,
    content_hash VARCHAR(64) UNIQUE NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Create the Chunks Table
-- Stores the text segments and their embeddings.
CREATE TABLE IF NOT EXISTS document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    -- We use a vector with 384 dimensions (Standard for 'all-MiniLM-L6-v2' model)
    embedding vector(384)
);

-- 4. Create an Index for Faster Search
-- HNSW Index for fast Cosine Similarity searches
CREATE INDEX IF NOT EXISTS embedding_idx 
ON document_chunks 
USING hnsw (embedding vector_cosine_ops);