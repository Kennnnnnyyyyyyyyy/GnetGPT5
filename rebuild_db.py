#!/usr/bin/env python3
"""
Script to rebuild vector database with improved chunking
"""

import os
import shutil
import time
from dotenv import load_dotenv
from langchain_community.document_loaders import UnstructuredExcelLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

def main():
    load_dotenv()
    
    print("🔄 REBUILDING VECTOR DATABASE...")
    print("=" * 50)
    
    # Force delete existing database
    if os.path.exists("./chroma_data"):
        print("🗑️  Removing old database...")
        try:
            shutil.rmtree("./chroma_data")
            print("✅ Old database removed")
        except Exception as e:
            print(f"⚠️  Warning: Could not remove old database: {e}")
            print("   Continuing anyway...")
    
    # Wait a moment
    time.sleep(1)
    
    # Load Excel file
    print("\n📄 Loading Excel file...")
    loader = UnstructuredExcelLoader("GNET DELL.xlsx")
    docs = loader.load()
    print(f"✅ Loaded {len(docs)} documents")
    
    # Chunking
    print("\n✂️  Splitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,      # Larger chunks for complete Dell product info
        chunk_overlap=100,   # Better overlap for context
    )
    chunks = splitter.split_documents(docs)
    print(f"✅ Created {len(chunks)} chunks")
    
    # Create embeddings
    print("\n🧠 Creating embeddings...")
    embedder = HuggingFaceEmbeddings(
        model_name="all-mpnet-base-v2",      # 🚀 BEST QUALITY: 768 dimensions
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    
    # Create new vector database
    print("\n🏗️  Building new vector database...")
    vectordb = Chroma.from_documents(
        chunks,
        embedding=embedder,
        persist_directory="./chroma_data"
    )
    print("✅ Vector database created!")
    
    # Test search
    print("\n🔍 Testing search for 'Dell Latitude'...")
    retriever = vectordb.as_retriever(search_kwargs={"k": 10})
    docs = retriever.get_relevant_documents("Dell Latitude")
    
    print(f"📊 Found {len(docs)} documents:")
    
    dell_products = []
    for i, doc in enumerate(docs):
        content = doc.page_content.lower()
        if "dell" in content or "latitude" in content or "inspiron" in content or "optiplex" in content or "vostro" in content:
            # Extract products containing Dell brands
            lines = doc.page_content.split()
            for j, word in enumerate(lines):
                if any(brand in word.lower() for brand in ["dell", "latitude", "inspiron", "optiplex", "vostro"]) and j > 0:
                    # Try to extract the product context
                    start = max(0, j-5)
                    end = min(len(lines), j+10)
                    product_context = " ".join(lines[start:end])
                    if product_context not in dell_products and len(product_context) > 20:
                        dell_products.append(product_context)
    
    print(f"\n🎯 Found {len(dell_products)} Dell products:")
    for i, product in enumerate(dell_products[:10]):  # Show first 10
        print(f"{i+1}. {product}")
    if len(dell_products) > 10:
        print(f"... and {len(dell_products) - 10} more Dell products")
    
    print(f"\n🎉 Database rebuild complete!")
    print(f"   - {len(chunks)} chunks created")
    print(f"   - {len(dell_products)} Dell products found")

if __name__ == "__main__":
    main() 