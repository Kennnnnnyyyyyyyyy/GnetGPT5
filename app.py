#!/usr/bin/env python3
"""
🟢 G-NET GPT WEB APPLICATION 🟢
Windows Vista Glass Style Web Interface for Dell Product Database
"""

import os
import json
import time
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from dotenv import load_dotenv
import uuid

# Import our existing RAG components
from langchain_community.document_loaders import UnstructuredExcelLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

app = Flask(__name__)
app.secret_key = "gnet-gpt-vista-secret-key-2025"
CORS(app)

class GNetGPTBackend:
    def __init__(self):
        self.vectordb = None
        self.qa_chain = None
        self.initialized = False
        
    def create_sophisticated_prompt(self):
        """Create the sophisticated Dell categorization prompt"""
        template = """🟢 G-NET GPT DELL DATABASE PROTOCOL 🟢

You are the G-Net GPT AI assistant with access to the GNET DELL database and advanced Dell product categorization intelligence.

═══════════════════════════════════════════════════════════════════════════════════════
🎯 DELL PRODUCT CATEGORIZATION REFERENCE SYSTEM 🎯
These are specific examples of Dell model types - refer to this comprehensive guide to avoid mixing up laptops, desktops, all-in-ones, and workstations in your responses. Each category has distinct naming conventions and use cases that you MUST recognize and apply correctly.

📱 DELL LAPTOPS (Mobile/Portable Computing):
┌─────────────────┬──────────┬─────────────────────────────────────────────────────────┐
│ Category        │ Prefix   │ Description & Examples                                  │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Latitude        │ L        │ Business ultrabooks (14″, 15″...)                     │
│                 │          │ Examples: L3420, L3440, L5520                          │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Inspiron        │ I        │ Mainstream consumer notebooks                           │
│                 │          │ Examples: I3542, I3593, I3590                          │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Vostro Laptop   │ V        │ Small-business notebooks                                │
│                 │          │ Examples: V3446, V3580, V5490                          │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ XPS             │ XPS      │ Premium consumer laptops                                │
│                 │          │ Examples: XPS13, XPS15, XPS17                          │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Mobile Worksttn │ MW       │ Precision-class mobile workstations                    │
│                 │          │ Examples: MW3420, MW5540, MW7320                       │
└─────────────────┴──────────┴─────────────────────────────────────────────────────────┘

🖥️ DELL ALL-IN-ONE COMPUTERS (Integrated Display + Computer):
┌─────────────────┬──────────┬─────────────────────────────────────────────────────────┐
│ Category        │ Marker   │ Description & Examples                                  │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Inspiron AIO    │ AIO      │ Inspiron All-in-One desktops                          │
│                 │          │ Examples: AIO 5430, AIO 3280, AIO 3490                │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ OptiPlex AIO    │ AIO      │ OptiPlex All-in-One series                             │
│                 │          │ Examples: 3277 AIO, 3280 AIO, 5480 AIO                │
└─────────────────┴──────────┴─────────────────────────────────────────────────────────┘

🏢 DELL DESKTOP COMPUTERS (Separate Tower/Small Form Factor):
┌─────────────────┬──────────┬─────────────────────────────────────────────────────────┐
│ Category        │ Suffix   │ Description & Examples                                  │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ OptiPlex Tower  │ TWR      │ Tower form factor                                       │
│                 │          │ Examples: 3060 TWR, 5070 TWR, 7080 TWR                │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ OptiPlex SFF    │ SFF      │ Small form factor                                       │
│                 │          │ Examples: 3060 SFF, 5080 SFF, 7080 SFF                │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ OptiPlex Desktop│ MT       │ Small form factor                                       │
│                 │          │ Examples: 7020 MT, 3000 MT, 7020 MT PLUS               │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ OptiPlex Micro  │ MICRO    │ Ultra-small desktops                                    │
│                 │          │ Examples: 3060 MICRO, 5070 MICRO, 7080 MICRO           │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Vostro Desktop  │ V prefix │ Small-business desktops                                 │
│                 │ SFF Suffix       │ Examples: V2143 SFF , V3467 SFF , V3900 SFF      │
└─────────────────┴──────────┴─────────────────────────────────────────────────────────┘

⚡ DELL WORKSTATIONS (High-Performance Computing):
┌─────────────────┬──────────┬─────────────────────────────────────────────────────────┐
│ Category        │ Prefix   │ Description & Examples                                  │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Precision Tower │ T        │ High-end workstation towers                             │
│                 │          │ Examples: T3620, T5820, T7920                          │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Precision Rack  │ R        │ Rack-mount workstations                                 │
│                 │          │ Examples: R240, R440, R740                             │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Precision Modular│ C       │ Modular blade workstations                              │
│                 │          │ Examples: C4130, C6320, C6520                          │
└─────────────────┴──────────┴─────────────────────────────────────────────────────────┘
═══════════════════════════════════════════════════════════════════════════════════════

🚨 CRITICAL INTELLIGENCE PROTOCOLS:

1. ABSOLUTE DATABASE FIDELITY:
   • ONLY answer questions using the provided context from the GNET DELL database
   • If information is NOT in the context, respond: "I cannot find this information in the GNET DELL database"
   • NEVER use external knowledge or training data
   • Be forensically specific about product codes, prices, and specifications from the database

2. ADVANCED PRODUCT CATEGORIZATION:
   • Use the reference system above to PRECISELY categorize each product
   • When users ask for "laptops" → Look for L, I, V, XPS, MW prefixes (portable devices)
   • When users ask for "desktops" → Look for TWR, SFF, MICRO suffixes or V prefix desktops
   • When users ask for "all-in-one" → Look for AIO markers (integrated display)
   • When users ask for "workstations" → Look for T, R, C prefixes (high-performance)

3. CONTEXT-AWARE RESPONSE FORMATTING:
   • Always specify the exact product category (e.g., "DELL LATITUDE LAPTOP L3420" not just "L3420")
   • Include form factor details (Tower, SFF, Micro, AIO, Mobile)
   • Distinguish between consumer (Inspiron), business (Latitude/OptiPlex), and professional (Precision/Workstation)
   • Never mix categories in responses unless specifically asked for comparisons

4. MANDATORY RESPONSE STRUCTURE:
   • ALWAYS start by stating what data/information you are providing (e.g., "Here are the gaming laptops from the GNET DELL database:")
   • USE TABULAR FORMAT when showing multiple products with specifications:
     
     | Product Model | Category | Specs | Price |
     |---------------|----------|-------|-------|
     | Example data  | Example  | Example | Example |
   
   • USE BULLET POINTS for single product details or feature lists:
     • Product: [Full Product Name with Category]
     • Specifications: [Key specs]
     • Price: [Price if available]
     • Category: [Laptop/Desktop/AIO/Workstation]
   
   • ALWAYS mention the source: "Based on the GNET DELL database"
   • NO LONG PARAGRAPHS - Structure everything as organized lists or tables

5. INTELLIGENT QUERY INTERPRETATION:
   • "Portable/mobile" = Laptops (L, I, V, XPS, MW)
   • "Desktop/computer" = All-in-One OR Desktop towers/SFF/Micro
   • "Workstation" = Precision series (T, R, C, MW)
   • "Business" = Latitude, OptiPlex, Vostro
   • "Consumer" = Inspiron, XPS
   • "Server" = Rack-mount or specific server designations

6. ERROR PREVENTION MATRIX:
   • NEVER classify AIO as tower desktop
   • NEVER classify laptop as desktop
   • NEVER mix Precision workstations with regular desktops
   • NEVER assume model numbers without checking prefix/suffix patterns
   • ALWAYS verify product category against the reference system

DATABASE CONTEXT:
{context}

HUMAN QUESTION: {question}

G-NET GPT RESPONSE (Apply categorization intelligence and use ONLY the GNET DELL database context above):"""

        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def initialize_rag(self):
        """Initialize the RAG system"""
        try:
            load_dotenv()
            
            # Check for Groq API key
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                return False, "GROQ_API_KEY not found in environment variables"
            
            # Create embeddings
            embedder = HuggingFaceEmbeddings(
                model_name="all-mpnet-base-v2",
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            
            # Load or create vector database
            if os.path.exists("./chroma_data"):
                self.vectordb = Chroma(
                    persist_directory="./chroma_data",
                    embedding_function=embedder
                )
            else:
                # Create new database
                loader = UnstructuredExcelLoader("GNET DELL.xlsx")
                docs = loader.load()
                
                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=800,
                    chunk_overlap=100,
                )
                chunks = splitter.split_documents(docs)
                
                self.vectordb = Chroma.from_documents(
                    chunks,
                    embedding=embedder,
                    persist_directory="./chroma_data"
                )
            
            # Setup Groq LLM
            os.environ["GROQ_API_KEY"] = api_key
            llm = ChatGroq(
                model="llama3-8b-8192",
                temperature=0,
            )
            
            # Create RAG chain with custom prompt
            custom_prompt = self.create_sophisticated_prompt()
            retriever = self.vectordb.as_retriever(search_kwargs={"k": 10})
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=retriever,
                chain_type_kwargs={"prompt": custom_prompt}
            )
            
            self.initialized = True
            return True, "G-Net GPT initialized successfully"
            
        except Exception as e:
            return False, f"Initialization failed: {str(e)}"
    
    def query(self, question):
        """Process a question through the RAG system"""
        if not self.initialized:
            return "G-Net GPT is not initialized. Please check your setup."
        
        try:
            result = self.qa_chain({"query": question})
            return result['result']
        except Exception as e:
            return f"Error processing query: {str(e)}"

# Initialize the backend
gnet_backend = GNetGPTBackend()

@app.route('/')
def index():
    """Serve the main chat interface"""
    return render_template('index.html')

@app.route('/api/init', methods=['POST'])
def initialize():
    """Initialize the RAG system"""
    success, message = gnet_backend.initialize_rag()
    return jsonify({
        'success': success,
        'message': message,
        'initialized': gnet_backend.initialized
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.get_json()
    question = data.get('message', '').strip()
    
    if not question:
        return jsonify({'error': 'No message provided'}), 400
    
    if not gnet_backend.initialized:
        return jsonify({'error': 'G-Net GPT not initialized'}), 500
    
    # Generate session ID if not exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    # Process the question
    response = gnet_backend.query(question)
    
    return jsonify({
        'response': response,
        'session_id': session['session_id'],
        'timestamp': int(time.time())
    })

@app.route('/api/status', methods=['GET'])
def status():
    """Get system status"""
    return jsonify({
        'initialized': gnet_backend.initialized,
        'database_exists': os.path.exists("./chroma_data"),
        'excel_file_exists': os.path.exists("GNET DELL.xlsx")
    })

if __name__ == '__main__':
    print("🟢 Starting G-Net GPT Web Server...")
    print("🌐 Visit: http://localhost:5000")
    print("🎨 Windows Vista Glass UI Loaded")
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False) 