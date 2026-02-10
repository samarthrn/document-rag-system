from app.services.query_engine import semantic_search

def run_semantic_test(query):
    print(f"\n🔍 Query: '{query}'")
    results = semantic_search(query, top_k=1)
    
    if results:
        res = results[0]
        print(f"✅ Found in: {res['file_path']}")
        print(f"   Similarity Score: {res['similarity_score']:.4f}")
        print(f"   Excerpt: {res['content'][:100]}...")
    else:
        print("❌ No results found.")

# Test 1: Concept of "Vacation" (The word 'vacation' isn't in the files, but 'leave' is)
run_semantic_test("How many vacation days do I get?")

# Test 2: Concept of "Money" (The word 'money' isn't in the budget file)
run_semantic_test("What is the R&D funding for next year?")

# Test 3: Concept of "Tools" (Connecting React/Python to the idea of tools)
run_semantic_test("What technologies are we using for the project?")