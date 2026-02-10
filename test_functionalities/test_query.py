from app.services.query_engine import semantic_search, get_directory_stats, list_files_in_folder

print("--- 1. Testing Metadata Stats ---")
stats = get_directory_stats()
print(f"Stats: {stats}")

print("\n--- 2. Testing Folder Contents ---")
files = list_files_in_folder("dummy_data")
print(f"Files in 'dummy_data/': {files}")

print("\n--- 3. Testing Semantic Search ---")
query = "What are the project phases?"
results = semantic_search(query, top_k=2)

for i, res in enumerate(results):
    print(f"\nResult {i+1} (Score: {res['similarity_score']:.4f}):")
    print(f"File: {res['file_path']}")
    print(f"Content: {res['content'][:150]}...")