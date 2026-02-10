from app.core.content_hash import generate_content_hash
from app.services.cleaner import clean_text

test_content = b"this is a test content."
hash1 = generate_content_hash(test_content)

test_content2 = b"this is a test content"
hash2 = generate_content_hash(test_content2)
print(hash1)
print()
print(hash2)