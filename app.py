from summarizer import generate_summary, extract_key_points
from rag_engine import generate_answer
from vector_store import create_vector_store, search_chunks
from text_chunker import split_text_into_chunks
from pdf_processor import extract_pdf_text
import streamlit as st
import os

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="AI PDF Information System",
    page_icon="📄",
    layout="wide"
)

# -----------------------------
# HEADER
# -----------------------------

st.title("📄 AI Powered PDF Information Retrieval System")
st.markdown("""
Upload a **PDF document** and the system will extract important information,
generate summaries, and allow intelligent document search.

This system is designed for:

✔ Research papers  
✔ Reports  
✔ Books  
✔ Study material  
""")

# -----------------------------
# SIDEBAR
# -----------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Feature",
    [
        "Upload PDF",
        "Document Summary",
        "Key Points",
        "Ask Questions"
    ]
)

# -----------------------------
# CREATE UPLOAD FOLDER
# -----------------------------

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# -----------------------------
# UPLOAD PAGE
# -----------------------------

if page == "Upload PDF":

    st.header("Upload Your PDF")

    uploaded_files = st.file_uploader(
    "Upload one or more PDFs",
    type=["pdf"],
    accept_multiple_files=True
)

    if uploaded_files:

        paths = []

        for file in uploaded_files:

            save_path = os.path.join(
                UPLOAD_FOLDER,
                file.name
            )

            with open(save_path, "wb") as f:
                f.write(file.getbuffer())

            paths.append(save_path)

        st.session_state["pdf_paths"] = paths

        st.success(f"{len(paths)} PDF files uploaded successfully")

# -----------------------------
# PLACEHOLDER PAGES
# -----------------------------

elif page == "Document Summary":

    st.header("Document Analysis")

    if "pdf_paths" not in st.session_state:

        st.warning("Please upload a PDF first.")

    else:

        texts = []
        total_pages = 0
        total_words = 0

        for path in st.session_state["pdf_paths"]:

            text, pages, words = extract_pdf_text(path)

            texts.append(text)

            total_pages += pages
            total_words += words

            full_text = " ".join(texts)
            chunks = split_text_into_chunks(text)

            # Create vector database
            index, embeddings = create_vector_store(chunks)

            # Save to session
            st.session_state["chunks"] = chunks
            st.session_state["vector_index"] = index
            

        st.success("Document processed successfully!")

        # -----------------------------
        # Document Metrics
        # -----------------------------

        st.metric("Pages", total_pages)
        st.metric("Words", total_words)
        st.metric("Text Chunks", len(chunks))


        # -----------------------------
        # Preview Section
        # -----------------------------

        st.subheader("Document Preview")
        preview = text[:1200]

        st.text_area(
            "Extracted Text",
            preview,
            height=250
        )

        # -----------------------------
        # AI SUMMARY SECTION
        # -----------------------------

        st.subheader("AI Generated Summary")

        if st.button("Generate Summary"):

            with st.spinner("Generating summary..."):

                summary = generate_summary(text)

            st.success("Summary Generated")

            st.write(summary)

        # -----------------------------
        # Chunk Preview
        # -----------------------------

        st.subheader("Chunk Preview")

        selected_chunk = st.slider(
            "Select Chunk",
            0,
            len(chunks)-1,
            0
        )

        st.text_area(
            "Chunk Content",
            chunks[selected_chunk],
            height=200
        )

        # Save chunks for future steps
        st.session_state["chunks"] = chunks

# -----------------------------
# ASK QUESTIONS PAGE
# -----------------------------

elif page == "Ask Questions":

    st.header("💬 Chat With Your Knowledge Base")

    if "vector_index" not in st.session_state:

        st.warning("Please upload and process documents first.")

    else:

        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # User input
        prompt = st.chat_input("Ask something about your documents")

        if prompt:

            st.session_state.messages.append(
                {"role": "user", "content": prompt}
            )

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.spinner("Thinking..."):

                chunks = st.session_state["chunks"]
                index = st.session_state["vector_index"]

                results = search_chunks(prompt, chunks, index)

                context = " ".join(results)

                answer = generate_answer(prompt, context)

            with st.chat_message("assistant"):
                st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )


# -----------------------------
# KEY POINT EXTRACTION PAGE
# -----------------------------

elif page == "Key Points":

    st.header("Important Insights")

    if "pdf_paths" not in st.session_state:

        st.warning("Please upload a PDF first.")

    else:

        texts = []

        for path in st.session_state["pdf_paths"]:

            text, pages, words = extract_pdf_text(path)

            texts.append(text)

        full_text = " ".join(texts)

        if st.button("Extract Key Points"):

            with st.spinner("Analyzing document..."):

                points = extract_key_points(full_text)

            st.subheader("Key Insights")

            for p in points:

                st.markdown(f"• {p}")