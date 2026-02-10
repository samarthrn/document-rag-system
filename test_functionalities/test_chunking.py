from app.services.chunker import TextChunker

long_text = "This is a long sentence that we want to split into smaller pieces to test our logic. " * 10


chunker = TextChunker(chunk_size=500, overlap=50)

chunks  = chunker.split_text(long_text)

print(len(chunks),len(long_text))
