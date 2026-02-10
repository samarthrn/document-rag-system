from app.db.db_client import insert_document, get_document_by_hash

temp_filename = "temp_file.pdf"
temp_hash = "abctemphash1"


# testing inserting functionality
try:
    print(f"trying to insert the file {temp_filename}")
    doc_id = insert_document(temp_filename, temp_hash)
    print(f"successfully inserted the document {temp_filename}")
except Exception as e:
    print("inserting failed")

# test retrival 
print(f"testing the retrival of file {temp_filename}")
doc = get_document_by_hash(temp_hash)

if doc:
    print(f"found the document")
    print(f"     ID: {doc['id']}")
    print(f"     Filename: {doc['filename']}")
    print(f"     Timestamp: {doc['upload_date']}")
else:
    print(f"File Not Found")