"""
Vector Store Module for RuleMirror
Handles ChromaDB interactions and document embeddings
"""

import os
from typing import Optional
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load environment variables
load_dotenv()

# Global variable to hold the database instance
_db_instance: Optional[Chroma] = None


def initialize_db() -> Chroma:
    """
    Initialize ChromaDB with Google Generative AI Embeddings.
    
    Returns:
        Chroma: Initialized Chroma vector store instance
        
    Raises:
        ValueError: If required environment variables are missing
    """
    global _db_instance
    
    # Load environment variables
    chroma_db_dir = os.getenv("CHROMA_DB_DIR")
    google_api_key = os.getenv("GOOGLE_API_KEY")
    embedding_model = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")
    
    # Validate required variables
    if not google_api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment variables")
    if not chroma_db_dir:
        raise ValueError("CHROMA_DB_DIR not found in environment variables")
    
    # Create directory if it doesn't exist
    os.makedirs(chroma_db_dir, exist_ok=True)
    
    # Initialize embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model=embedding_model,
        google_api_key=google_api_key
    )
    
    # Initialize Chroma with persistence
    _db_instance = Chroma(
        persist_directory=chroma_db_dir,
        embedding_function=embeddings
    )
    
    return _db_instance


def get_db() -> Chroma:
    """
    Get the initialized database instance.
    Initializes if not already done.
    
    Returns:
        Chroma: The database instance
    """
    global _db_instance
    
    if _db_instance is None:
        _db_instance = initialize_db()
    
    return _db_instance


def add_document_to_db(file_path: str) -> bool:
    """
    Add a document to the vector database.
    
    Steps:
    1. Validate file existence
    2. Load PDF and extract text
    3. Split text into chunks
    4. Embed and store in ChromaDB
    5. Persist to disk
    
    Args:
        file_path: Path to the PDF file to be added
        
    Returns:
        bool: True if successful, False otherwise
        
    Raises:
        FileNotFoundError: If the file doesn't exist
    """
    # Step 1: Validate file existence
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if not file_path.lower().endswith('.pdf'):
        raise ValueError(f"File must be a PDF: {file_path}")
    
    try:
        # Step 2: Load PDF
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        if not documents:
            print(f"Warning: No content extracted from {file_path}")
            return False
        
        # Step 3: Split text into chunks
        chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
        chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len
        )
        
        split_docs = text_splitter.split_documents(documents)
        
        if not split_docs:
            print(f"Warning: No chunks created from {file_path}")
            return False
        
        # Step 4 & 5: Embed, store, and persist
        db = get_db()
        db.add_documents(split_docs)
        db.persist()
        
        print(f"Successfully added {len(split_docs)} chunks from {file_path}")
        return True
        
    except Exception as e:
        print(f"Error adding document {file_path}: {str(e)}")
        return False


def search_similar_documents(query: str, k: int = 3):
    """
    Search for similar documents in the vector store.
    
    Args:
        query: The search query text
        k: Number of results to return (default: 3)
        
    Returns:
        List of Document objects with similar content
    """
    db = get_db()
    results = db.similarity_search(query, k=k)
    return results