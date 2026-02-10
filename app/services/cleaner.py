import re

def clean_text(text: str) -> str:
    '''
    Normalizes the text by removing extra Whitspaces and special artifacts.
    '''
    # replacing new line characters and tabs with spaces
    text = text.replace("\n"," ").replace("\r"," ")
    
    # replace 2 or more spaces with 1 space for consistency
    text = re.sub('\s+', ' ', text)

    # trim leading and trailing spaces and return the text
    return text.strip()