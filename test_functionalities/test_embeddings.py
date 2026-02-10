import time
from app.services.embedder import Embedder

start_time = time.time()

embedder = Embedder()

# Check how much time the model took to load
print(f"Model Loaded in {time.time() - start_time:.2f}s")

# Generate Vectors
text1 = "My CDAC CAPSTONE PROJECT"
vector1 = embedder.embed_text(text1)

text2 = "My CDAC CAPSTONE PROJECT."
vector2 = embedder.embed_text(text2)


print(f"\nText1: '{text1}'")
print(f"Vector Dimensions: {len(vector1)}")
print(f"First 5 values: {vector1[:5]}")
print("-----------------"*2)
print(f"\nText2: '{text2}'")
print(f"Vector Dimensions: {len(vector2)}")
print(f"First 5 values: {vector2[:5]}")

assert len(vector1) == 384, "Vector dimension mismatch! Check DB schema."