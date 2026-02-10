from dotenv import load_dotenv
import google.generativeai as genai
import os
load_dotenv()
# Configure the API key
# Ideally, get this from os.environ, but for now you can paste it (carefully!)
# or set it in your terminal: export GEMINI_API_KEY="AIza..."
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def generate_answer(query: str, context_chunks: list):
    """
    Constructs a prompt with the retrieved context and asks the LLM.
    """
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY not found. Please set your environment variable."

    # 1. Prepare the context text
    # We join the chunks into one big string
    context_text = "\n\n".join([c['content'] for c in context_chunks])
    
    # 2. Construct the Prompt (The "Prompt Engineering" part)
    prompt = f"""
    You are a helpful AI assistant for a specific set of documents.
    
    USER QUESTION: {query}
    
    Here is the retrieved context from the documents:
    --------------------------------------------------
    {context_text}
    --------------------------------------------------
    
    INSTRUCTIONS:
    1. Answer the user's question in detail using the provided context.
    2. If the context contains multiple relevant points, list them all.
    3. Do not summarize too briefly; capture specific numbers and facts if available.
    """
    
    # 3. Call the Model
    model = genai.GenerativeModel('gemini-2.5-flash')
    response = model.generate_content(prompt)
    
    return response.text

def classify_query(query: str) -> str:
    """
    Decides which tool to use based on the user's question.
    Returns: 'SEARCH', 'LIST_FILES', 'STATS', or 'CHAT'
    """
    if not GEMINI_API_KEY:
        return "SEARCH" # Fallback

    model = genai.GenerativeModel('gemini-pro')
    
    prompt = f"""
    You are a Query Router for a document database system.
    You have access to the following tools:
    
    1. LIST_FILES: Use this if the user asks "what files are stored?", "show me the documents", "list uploaded files".
    2. STATS: Use this if the user asks "how many files?", "count the documents", "system status".
    3. SEARCH: Use this if the user asks a question that requires reading the content of the documents (e.g., "What is the budget?", "Explain the policy", "Who is the manager?").
    4. CHAT: Use this for simple greetings like "Hi", "Hello", "Thanks".

    USER QUERY: "{query}"
    
    INSTRUCTIONS: 
    - Output ONLY the tool name (LIST_FILES, STATS, SEARCH, or CHAT). 
    - Do not output any other text.
    """
    
    try:
        response = model.generate_content(prompt)
        intent = response.text.strip().upper()
        # Safety check: ensure it returned a valid tool
        if intent in ["LIST_FILES", "STATS", "SEARCH", "CHAT"]:
            return intent
        return "SEARCH" # Default to search if unsure
    except Exception:
        return "SEARCH"