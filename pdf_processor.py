import fitz

def extract_pdf_text(file_path):
    """
    Extract text from a PDF file.
    Returns:
        full_text : str
        page_count : int
        word_count : int
    """

    doc = fitz.open(file_path)

    text = ""

    for page in doc:
        text += page.get_text()

    page_count = len(doc)
    word_count = len(text.split())

    return text, page_count, word_count