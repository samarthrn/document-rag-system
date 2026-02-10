from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List

# Import our backend logic
from app.services.pipeline import run_ingestion
from app.services.query_engine import list_all_files

# Query Agent Imports
from app.services.llm_response import generate_answer, classify_query
from app.services.query_engine import semantic_search, list_all_files, get_directory_stats

# Initialize the App
app = FastAPI(title="RAG Capstone API", version="1.0")

# --- Data Models (Pydantic) ---
# Pydantic validates data. If a user sends a number instead of a string, 
# Pydantic raises an error before your code even runs.

class QueryRequest(BaseModel):
    text: str
    top_k: int = 5

class SourceModel(BaseModel):
    filename: str
    file_path: str
    content_excerpt: str
    score: float

class QueryResponse(BaseModel):
    ai_answer: str
    sources: List[SourceModel]


# --- Endpoints ---

@app.get("/")
def health_check():
    """
    Simple heartbeat to see if server is running.
    """
    return {"status": "ok", "message": "RAG System is Online"}

@app.get("/stats")
def get_stats():
    """
    Returns the number of files and folders in the DB.
    """
    return get_directory_stats()


# 1. The Ingestion Endpoint (Write Path)
@app.post("/ingest")
async def ingest_files(files: List[UploadFile] = File(...)):
    """
    Ingests a list of files (Bulk Upload).
    """
    report = {"success": [], "errors": []}
    
    for file in files:
        try:
            content = await file.read()
            # We pass the filename to run_ingestion
            result = run_ingestion(file.filename, content)
            report["success"].append(f"{file.filename}: {result}")
        except Exception as e:
            report["errors"].append(f"{file.filename}: {str(e)}")
            
    return report


# 2. The Search Endpoint (Read Path)
@app.post("/query", response_model=QueryResponse)
def search_documents(request: QueryRequest):
    
    # 1. Ask the "Brain" what to do
    intent = classify_query(request.text)
    print(f"🤖 Agent decided intent: {intent}")  # Debug print to see it thinking
    
    ai_answer = ""
    sources = []
    
    # 2. Execute the chosen tool
    if intent == "LIST_FILES":
        files = list_all_files()
        file_list = "\n".join([f"- {f}" for f in files])
        ai_answer = f"Here are the files currently stored in your Knowledge Base:\n\n{file_list}"
        
    elif intent == "STATS":
        stats = get_directory_stats()
        ai_answer = f"Database Status:\n- Total Files: {stats['total_files']}\n- Total Folders: {stats['total_folders']}"
        
    elif intent == "CHAT":
        ai_answer = "Hello! I am your AI Knowledge Assistant. Please upload documents or ask me questions about your data."
        
    else: # Default to SEARCH (The RAG Flow)
        # A. Retrieval
        results = semantic_search(request.text, top_k=request.top_k)
        
        # B. Generation
        if not results:
            ai_answer = "I couldn't find any relevant information in the uploaded documents."
        else:
            ai_answer = generate_answer(request.text, results)
        
        # C. Format Sources
        for res in results:
            sources.append(SourceModel(
                filename=res['filename'],
                file_path=res['file_path'],
                content_excerpt=res['content'],
                score=float(res['similarity_score'])
            ))
            
    return QueryResponse(ai_answer=ai_answer, sources=sources)

@app.get("/files")
def get_all_files():
    """
    Returns a list of all filenames currently in the database.
    Used by the UI to show the 'Knowledge Base' state.
    """
    files = list_all_files()
    return {"count": len(files), "files": files}