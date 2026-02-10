import streamlit as st
import requests

# Point to running FastAPI server
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="RAG Knowledge Base", page_icon="🤖")

st.title("🤖 Enterprise Knowledge Base")

# --- Sidebar: Upload ---
with st.sidebar:
    st.header("Upload Documents")
    
  
    uploaded_files = st.file_uploader(
        "Choose files (Select multiple)", 
        type=['pdf', 'txt', 'docx', 'md', 'csv', 'xlsx'], 
        accept_multiple_files=True
    )
    
    if uploaded_files:
        if st.button(f"Ingest {len(uploaded_files)} Files"):
            
            with st.spinner(f"Uploading {len(uploaded_files)} files..."):
                # We need to format the files for the API 'multipart/form-data'
                # The API expects a list of tuples: ('files', (filename, file_obj, content_type))
                files_payload = []
                for file in uploaded_files:
                    # Reset pointer to start of file (crucial for Streamlit)
                    file.seek(0)
                    files_payload.append(
                        ("files", (file.name, file, file.type))
                    )
                
                try:
                    # Send all files in one POST request
                    response = requests.post(f"{API_URL}/ingest", files=files_payload)
                    
                    if response.status_code == 200:
                        st.success("Batch Ingestion Complete!")
                        # Optional: Show details
                        data = response.json()
                        st.write(f"✅ Success: {len(data['success'])}")
                        if data['errors']:
                            st.error(f"❌ Errors: {len(data['errors'])}")
                            with st.expander("View Errors"):
                                st.write(data['errors'])
                    else:
                        st.error(f"Server Error: {response.text}")
                        
                except Exception as e:
                    st.error(f"Connection Failed: {e}")
    
    st.markdown("---")
    st.header("📂 Knowledge Base")
    
    # Refresh Button (Optional, but good for UX)
    if st.button("Refresh File List"):
        st.rerun()

    # Fetch and Display Files
    try:
        response = requests.get(f"{API_URL}/files")
        if response.status_code == 200:
            data = response.json()
            file_count = data['count']
            files = data['files']
            
            st.write(f"**Total Documents:** {file_count}")
            
            # Use an expander to avoid cluttering the sidebar if there are many files
            with st.expander("View File Names", expanded=True):
                if file_count == 0:
                    st.caption("No files uploaded yet.")
                else:
                    for f in files:
                        # Add a tiny icon for visual flair
                        if f.endswith('.pdf'): icon = "Fn"
                        elif f.endswith('.csv'): icon = "📊"
                        else: icon = "📄"
                        st.text(f"{icon} {f}")
        else:
            st.error("Could not fetch file list.")
            
    except Exception as e:
        st.error(f"API Offline: {e}")

# --- Main Area: Chat ---
st.header("Ask a Question")

query = st.text_input("What do you want to know?")

if st.button("Search") and query:
    with st.spinner("Thinking..."):
        # Call the API
        payload = {"text": query, "top_k": 10}
        try:
            response = requests.post(f"{API_URL}/query", json=payload)
            response.raise_for_status()
            data = response.json()
            
            # 1. Show AI Answer
            st.markdown("### 💡 AI Answer")
            st.write(data['ai_answer'])
            
            # 2. Show Sources
            st.markdown("---")
            st.markdown("#### 📚 Reference Documents")
            for source in data['sources']:
                with st.expander(f"Source: {source['filename']} (Score: {source['score']:.2f})"):
                    st.write(source['content_excerpt'])
                    
        except Exception as e:
            st.error(f"Connection Error: {e}")