from sentence_transformers import SentenceTransformer
from typing import List

class Embedder:
    def __init__(self):
        # We use 'all-MiniLM-L6-v2'. 
        print("Loading the Embedding Model....")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def embed_text(self, text: str) ->List[float]:
        '''
        Converts a single string into a list of floats (vector).
        '''
        # this model returns a numpy array, we convert this to list 
        embedding = self.model.encode(text) 
        return embedding.tolist()

    
