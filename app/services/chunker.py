from typing import List


class TextChunker:
    """
    Splits long text into smaller, overlapping segments.
    """
    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split_text(self, text: str) -> List[str]:
        """
        Splits text into chunks of size `chunk_size` with `overlap`.
        """
        if not text:
            return []
            
        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + self.chunk_size
            
            # Slice the text
            chunk = text[start:end]
            chunks.append(chunk)
            
            # Move the window forward
            # We move forward by (chunk_size - overlap)
            # This creates the "sliding window" effect
            start += (self.chunk_size - self.overlap)
            
        return chunks