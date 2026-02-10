import os
from app.services.pipeline import run_ingestion

# Extensions we support
SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.md', '.xlsx', '.csv', '.xls'}

def ingest_directory(root_path: str):
    """
    Recursively scans a directory and ingests all supported files.
    """
    print(f"Scanning directory: {root_path}")
    
    stats = {"success": 0, "skipped": 0, "errors": 0}
    
    # os.walk yields a 3-tuple (current_folder, subfolders, files)
    for current_root, dirs, files in os.walk(root_path):
        for file in files:
            # Check extension
            ext = os.path.splitext(file)[1].lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue
                
            # Construct full path on disk
            full_disk_path = os.path.join(current_root, file)
            
            # Construct relative path for DB (e.g., "subfolder/file.pdf")
            # This makes the path readable and independent of your laptop's specific user folder
            relative_path = os.path.relpath(full_disk_path, root_path)
            
            print(f"\nProcessing: {relative_path}")
            
            try:
                # Read the file bytes
                with open(full_disk_path, "rb") as f:
                    content = f.read()
                
                # Run the pipeline
                result = run_ingestion(relative_path, content)
                
                if result['status'] == 'success':
                    stats['success'] += 1
                else:
                    stats['skipped'] += 1
                    
            except Exception as e:
                print(f"Error processing {relative_path}: {e}")
                stats['errors'] += 1

    return stats