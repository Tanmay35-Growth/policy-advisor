"""
Vector Store Manager Module

This file handles all FAISS vector database operations for document embeddings.
It's the core of the semantic search functionality that makes the chatbot intelligent.

Key Concepts:
1. CHUNKING: Breaking documents into small pieces (500 chars) so the AI can process them
2. EMBEDDINGS: Converting text into numbers (vectors) that capture semantic meaning
3. VECTOR SEARCH: Finding similar text by comparing vector distances (like finding similar colors)
4. FAISS: Facebook's library for fast similarity search across millions of vectors

How it works:
- PDF → Text → Chunks → Embeddings → FAISS Index → Similarity Search → Relevant Chunks
"""

import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

# ---------------------------------------------------------------------------
# Embedding model selection
#
# Option A (default): HuggingFace sentence-transformers — FREE, runs locally,
#   no API key needed. Works with both OpenAI and OpenRouter setups.
#   Model: "all-MiniLM-L6-v2" (22 MB, 384-dim vectors, very fast)
#
# Option B: OpenAI embeddings — requires OPENAI_API_KEY, costs ~$0.0001/1K tokens.
#   Uncomment the OpenAIEmbeddings block below and comment out the HuggingFace one.
# ---------------------------------------------------------------------------

def _get_embeddings():
    """
    Return the embedding model to use.

    Priority:
    1. If OPENAI_API_KEY is set → use OpenAI text-embedding-ada-002 (best quality)
    2. Otherwise → use local HuggingFace all-MiniLM-L6-v2 (free, good quality)

    This means the project works with OpenRouter (no OpenAI key) out of the box.
    """
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        # OpenAI embeddings — 1536 dimensions, highest quality
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(openai_api_key=openai_key)
    else:
        # Local HuggingFace embeddings — 384 dimensions, no API key required
        # First run downloads the model (~22 MB) automatically
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Path where FAISS index is persisted to disk
FAISS_INDEX_PATH = "faiss_index"


def load_pdf_and_chunk(file_bytes: bytes, filename: str) -> List[str]:
    """
    Load a PDF file and split it into small text chunks.
    
    WHY CHUNKING? Large documents can't fit into the AI's context window (limited memory).
    By breaking them into 500-character chunks with 50-character overlap, we:
    1. Keep chunks small enough to process quickly
    2. Maintain context between adjacent chunks (overlap prevents cutting mid-sentence)
    3. Allow precise retrieval of only relevant sections
    
    Args:
        file_bytes: Raw PDF file content as bytes
        filename: Original filename (used for temp file)
        
    Returns:
        List of text chunks (strings), each ≤500 characters
        
    Example:
        If PDF contains: "Insurance policy covers health and life. Premium is $100/month..."
        Chunks might be: ["Insurance policy covers health and life. Premium is $100/month..."]
    """
    # Save bytes to temporary file (PyPDFLoader requires a file path)
    temp_path = f"temp_{filename}"
    
    try:
        # Write PDF bytes to temporary file
        with open(temp_path, "wb") as f:
            f.write(file_bytes)
        
        # Load PDF using LangChain's PyPDFLoader
        # This extracts all text from the PDF pages
        loader = PyPDFLoader(temp_path)
        documents = loader.load()
        
        # Split documents into chunks
        # RecursiveCharacterTextSplitter tries to split on natural boundaries (paragraphs, sentences)
        # chunk_size=500: Maximum characters per chunk
        # chunk_overlap=50: Characters shared between adjacent chunks (prevents context loss)
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            length_function=len,
        )
        
        # Split the documents into chunks
        chunks = text_splitter.split_documents(documents)
        
        # Prepend filename + page number to each chunk so the AI knows the source
        text_chunks = []
        for chunk in chunks:
            page_num = chunk.metadata.get("page", 0) + 1
            prefixed = f"[Source: {filename}, Page {page_num}]\n{chunk.page_content}"
            text_chunks.append(prefixed)
        
        return text_chunks
        
    finally:
        # Always clean up temporary file, even if an error occurs
        # This prevents disk space leaks
        if os.path.exists(temp_path):
            os.remove(temp_path)


def store_chunks_in_faiss(chunks: List[str]) -> int:
    """
    Convert text chunks to embeddings and store them in FAISS vector database.
    
    WHAT ARE EMBEDDINGS? Think of embeddings as "coordinates" for text meaning.
    - Similar texts get similar coordinates (close together in vector space)
    - Different texts get different coordinates (far apart)
    - Example: "health insurance" and "medical coverage" would be close together
    
    WHAT DOES FAISS.from_texts() DO INTERNALLY?
    1. Sends each chunk to OpenAI's embedding API
    2. Gets back a 1536-dimensional vector for each chunk
    3. Builds an index structure for fast similarity search
    4. Stores both vectors and original text
    
    Args:
        chunks: List of text strings to embed and store
        
    Returns:
        Number of chunks successfully stored
        
    Example:
        chunks = ["Policy A covers life insurance", "Policy B covers health"]
        store_chunks_in_faiss(chunks)  # Returns 2
        # Now these chunks are searchable by semantic similarity
    """
    # Initialize embedding model (OpenAI if key present, else local HuggingFace)
    embeddings = _get_embeddings()
    
    # Check if an existing FAISS index exists on disk
    if os.path.exists(FAISS_INDEX_PATH):
        # Load the existing index
        # This allows us to add new documents without losing old ones
        existing_index = FAISS.load_local(
            FAISS_INDEX_PATH,
            embeddings,
            allow_dangerous_deserialization=True  # Required for loading pickled data
        )
        
        # Create a new index from the new chunks
        # FAISS.from_texts() calls OpenAI API to generate embeddings
        new_index = FAISS.from_texts(chunks, embeddings)
        
        # Merge the new index into the existing one
        # This combines both old and new documents in the same searchable index
        existing_index.merge_from(new_index)
        
        # Save the merged index back to disk
        # This persists the index so it survives server restarts
        existing_index.save_local(FAISS_INDEX_PATH)
        
    else:
        # No existing index - create a new one
        # FAISS.from_texts() does the heavy lifting:
        # 1. Calls OpenAI API to convert each chunk to a 1536-dim vector
        # 2. Builds a FAISS index structure for fast search
        # 3. Stores both vectors and original text
        index = FAISS.from_texts(chunks, embeddings)
        
        # Save to disk for persistence
        index.save_local(FAISS_INDEX_PATH)
    
    # Return the count of chunks stored
    return len(chunks)


def search_faiss(query: str, k: int = 8) -> List[str]:
    """
    Search FAISS index for the most relevant document chunks.
    
    WHAT IS SIMILARITY SEARCH? It's like asking "which documents are most similar to my question?"
    - Convert query to embedding (vector)
    - Calculate distance between query vector and all document vectors
    - Return the k closest matches (smallest distances = most similar)
    
    WHY K=4? This balances context vs. noise:
    - Too few (k=1): Might miss important information
    - Too many (k=10): Adds irrelevant context, confuses the AI
    - k=4 is a sweet spot for most use cases
    
    Args:
        query: User's question or search text
        k: Number of most relevant chunks to return (default 4)
        
    Returns:
        List of text chunks ordered by relevance (most relevant first)
        Returns empty list if no index exists
        
    Example:
        query = "What's the premium for smokers?"
        results = search_faiss(query, k=4)
        # Returns: ["Premium for smokers: $200/month", "Smoking increases risk...", ...]
    """
    # Check if FAISS index exists
    if not os.path.exists(FAISS_INDEX_PATH):
        # No documents uploaded yet - return empty list
        return []
    
    # Initialize embeddings (must use same model as when creating index)
    embeddings = _get_embeddings()
    
    # Load the FAISS index from disk
    index = FAISS.load_local(
        FAISS_INDEX_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )
    
    # Perform similarity search
    # This converts query to embedding and finds k nearest neighbors
    # Results are automatically sorted by similarity (highest first)
    results = index.similarity_search(query, k=k)
    
    # Extract just the text content from Document objects
    chunks = [doc.page_content for doc in results]
    
    return chunks
