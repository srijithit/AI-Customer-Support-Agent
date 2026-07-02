import os
import shutil
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from .models import Document

# Base directory for storing vector DBs
FAISS_DB_DIR = os.getenv("FAISS_DB_DIR", "./faiss_indexes")
os.makedirs(FAISS_DB_DIR, exist_ok=True)

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def process_document(document: Document) -> bool:
    try:
        file_path = document.file_path
        file_extension = os.path.splitext(file_path)[1].lower()

        # Extract text based on file type
        if file_extension == ".pdf":
            loader = PyMuPDFLoader(file_path)
        elif file_extension in [".txt", ".csv", ".md"]:
            loader = TextLoader(file_path, autodetect_encoding=True)
        elif file_extension == ".docx":
            loader = Docx2txtLoader(file_path)
        else:
            print(f"Unsupported file format: {file_extension}")
            return False

        docs = loader.load()

        # Chunk the text
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(docs)

        # Add metadata
        for chunk in chunks:
            chunk.metadata["document_id"] = document.id
            chunk.metadata["owner_id"] = document.owner_id
        
        # Create or update FAISS Index for this owner
        user_index_path = os.path.join(FAISS_DB_DIR, f"user_{document.owner_id}")
        
        if os.path.exists(user_index_path):
            vectorstore = FAISS.load_local(user_index_path, embeddings, allow_dangerous_deserialization=True)
            vectorstore.add_documents(chunks)
            vectorstore.save_local(user_index_path)
        else:
            vectorstore = FAISS.from_documents(chunks, embeddings)
            vectorstore.save_local(user_index_path)

        return True
    except Exception as e:
        print(f"Error processing document: {e}")
        return False
