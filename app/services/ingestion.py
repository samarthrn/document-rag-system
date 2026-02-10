from pathlib import Path
import io
import pandas as pd
from typing import Protocol, Dict, Type
from pypdf import PdfReader
from docx import Document


# the contract 
class FileLoader(Protocol):
    def extract_text(self, file_content: bytes) -> str:
        ...

# contrete implementation For Reading PDFs
class PdfLoader:
    def extract_text(self, file_content: bytes) -> str:
        stream  = io.BytesIO(file_content)
        reader = PdfReader(stream)
        text = []

        for page in reader.pages:
            content = page.extract_text()
            if content:
                text.append(content)
        return "\n".join(text)
    
# Concrete Implementation for DOCX
class DocxLoader:
    def extract_text(self, file_content: bytes) -> str:
        stream = io.BytesIO(file_content)
        doc = Document(stream)
        return "\n".join([para.text for para in doc.paragraphs])
    
# Concrete Implementation for Text/Markdown
class TextLoader:
    def extract_text(self, file_content: bytes) -> str:
        return file_content.decode("utf-8")

# Loader for CSV
class CSVLoader:
    def extract_text(self, file_content: bytes) -> str:
        # Load bytes into a Pandas DataFrame
        df = pd.read_csv(io.BytesIO(file_content))
        
        # Converts each row into string 
        text_output = ''
        for _, row in df.iterrows():
            row_str = ', '.join([f"{col}: {val}" for col, val in row.items()])
            text_output += row_str + "\n"
        
        return text_output
class ExcelLoader:
    def extract_text(self, file_content: bytes) -> str:
        import io
        df = pd.read_excel(io.BytesIO(file_content), engine='openpyxl')
        
        text_output = ""
        for _, row in df.iterrows():
            # Convert row to string representation
            row_str = ", ".join([f"{col}: {val}" for col, val in row.items()])
            text_output += row_str + "\n"
            
        return text_output
    

# Factory 
def get_loader(filename: str) -> FileLoader:
    # get the extension
    ext = Path(filename).suffix.lower()

    loaders : Dict[str, FileLoader] = {
        '.pdf': PdfLoader(),
        '.txt': TextLoader(),
        '.md': TextLoader(),
        '.docx': DocxLoader(),
        '.csv': CSVLoader(),
        '.xlsx': ExcelLoader(),
        '.xls': ExcelLoader(),
    }

    loader = loaders.get(ext)

    if not loader:
        raise ValueError(f"Unsupported file type: {ext}")
    return loader



