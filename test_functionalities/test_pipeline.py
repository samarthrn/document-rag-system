from app.services.pipeline import run_ingestion

# 1. Create a dummy "file" in memory
# (Simulating a user uploading a text file)
dummy_filename = "project_plan.txt"
dummy_content = b"""
The RAG Capstone Project is designed to demonstrate full-stack Data Engineering skills.
Phase 1 involves Ingestion and Hashing.
Phase 2 involves Database Setup with PGVector.
Phase 3 involves Embeddings and Retrieval.
This project uses Python, Docker, and PostgreSQL.
"""

print(">>> TEST START: Pipeline Execution")

# 2. Run the pipeline
try:
    result = run_ingestion(dummy_filename, dummy_content)
    print("\n>>> RESULT Summary:")
    print(result)
except Exception as e:
    print(f"\n>>> ERROR: {e}")

# 3. Test Idempotency (Run it again!)
print("\n>>> TEST START: Duplicate Check")
result_2 = run_ingestion(dummy_filename, dummy_content)
print(f"Second Run Status: {result_2['status']}") # Should be 'skipped'