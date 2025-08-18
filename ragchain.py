# rag_pipeline.py

import os
import pandas as pd
from dotenv import load_dotenv
from langchain_community.document_loaders import UnstructuredExcelLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA

def main():
    # Load environment variables
    load_dotenv()
    
    # Get API key for Groq (free tier available!)
    api_key = os.getenv("GROQ_API_KEY")
    if api_key:
        # Ensure the API key is available to Groq clients
        os.environ["GROQ_API_KEY"] = api_key
        print(f"Groq API key loaded: {api_key[:10]}...{api_key[-4:] if len(api_key) > 14 else 'short key'}")
    else:
        print("Warning: GROQ_API_KEY not found. Will create vector database but LLM Q&A won't work.")
        print("Get your free API key at: https://console.groq.com/keys")

    # Step 1 - Load Excel
    print("Loading Excel file...")
    loader = UnstructuredExcelLoader("GNET DELL.xlsx")
    docs = loader.load()
    print(f"Loaded {len(docs)} documents.")

    # Step 2 - Chunking
    print("Splitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,      # Larger chunks for complete Dell product info
        chunk_overlap=100,   # Better overlap for context
    )
    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks.")

    # Step 3 - Create embeddings using FREE HuggingFace model
    print("Creating embeddings with HuggingFace (free)...")
    embedder = HuggingFaceEmbeddings(
        model_name="all-mpnet-base-v2",  # 🚀 BEST QUALITY: 768 dimensions, excellent semantic understanding
        model_kwargs={'device': 'cpu'},  # Use CPU (more compatible)
        encode_kwargs={'normalize_embeddings': True}  # Normalize for better similarity
    )

    # Step 4 - Build or load Chroma vector DB
    print("Building vector database...")
    vectordb = Chroma.from_documents(
        chunks,
        embedding=embedder,
        persist_directory="./chroma_data"
    )
    vectordb.persist()
    print("Chroma vector store persisted to disk.")

    # Step 5 - RAG Chain with Groq
    if api_key:
        print("Setting up Groq LLM for Q&A...")
        llm = ChatGroq(
            model="llama3-8b-8192",  # Fast Llama 3 model, good for Q&A
            temperature=0,
        )
        retriever = vectordb.as_retriever(search_kwargs={"k": 3})
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever
        )

        # Example queries about the price list
        queries = [
            "What products are available in the price list?",
            "Tell me about any networking equipment", 
            "What are the most expensive items?"
        ]
        
        for query in queries:
            print(f"\nQ: {query}")
            try:
                answer = qa_chain.invoke({"query": query})  # Using invoke instead of deprecated run
                print(f"A: {answer['result']}")
            except Exception as e:
                print(f"Error: {e}")
    else:
        print("No Groq API key found. Vector database created successfully!")
        print("You can now:")
        print("1. Get a free Groq API key at: https://console.groq.com/keys")
        print("2. Add GROQ_API_KEY=your-key-here to your .env file")
        print("3. Or use the vector database with other LLMs")
        
        # Show similarity search example
        retriever = vectordb.as_retriever(search_kwargs={"k": 3})
        sample_query = "networking equipment"
        print(f"\nSample similarity search for '{sample_query}':")
        docs = retriever.get_relevant_documents(sample_query)
        for i, doc in enumerate(docs):
            print(f"{i+1}. {doc.page_content[:200]}...")

if __name__ == "__main__":
    main()
