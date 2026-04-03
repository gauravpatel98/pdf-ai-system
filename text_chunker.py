from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_text_into_chunks(text):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1600,
        chunk_overlap=200
    )

    chunks = splitter.split_text(text)

    return chunks