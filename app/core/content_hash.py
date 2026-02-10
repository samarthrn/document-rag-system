import hashlib

def generate_content_hash(content: bytes) -> str:
    '''
    Generate a SHA-256 hash for the file content.
    Args:
        content(bytes) : the raw binary content of the file.
    Returns:
        str: the hexadecimal hash string
    '''

    sha256_hash = hashlib.sha256()
    sha256_hash.update(content)
    return sha256_hash.hexdigest()
