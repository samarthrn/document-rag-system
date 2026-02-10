from app.services.batch_ingestion import ingest_directory
import os

# Run Ingestion
stats = ingest_directory("company_knowledge_base")

print("\n--- Final Stats ---")
print(stats)