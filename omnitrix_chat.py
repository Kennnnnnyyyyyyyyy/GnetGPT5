#!/usr/bin/env python3
"""
🟢 OMNITRIX RAG CHAT 🟢
Sleek CLI for chatting with your price list data
"""

import os
import sys
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt
from rich.spinner import Spinner
from rich.live import Live
from rich.align import Align
import time

# Import our RAG components
from langchain_community.document_loaders import UnstructuredExcelLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

class OmnitrixRAG:
    def __init__(self):
        self.console = Console()
        self.vectordb = None
        self.qa_chain = None
        self.initialized = False
        
    def show_startup_animation(self):
        """Show cool Omnitrix-style startup animation"""
        startup_frames = [
            "🔘 INITIALIZING OMNITRIX...",
            "🟢 SCANNING UNIVERSE...",
            "🟢 ALIEN TECH DETECTED...",
            "🟢 RAG PROTOCOL ACTIVE...",
            "✅ READY TO TRANSFORM!"
        ]
        
        for frame in startup_frames:
            self.console.clear()
            panel = Panel(
                Align.center(Text(frame, style="bold bright_green")),
                title="[bright_green]OMNITRIX v10.0[/bright_green]",
                border_style="bright_green",
                padding=(1, 2)
            )
            self.console.print(panel)
            time.sleep(0.8)
    
    def show_omnitrix_header(self):
        """Display the main Omnitrix interface"""
        omnitrix_art = """
    ████████╗ ██████╗ ███╗   ██╗██████╗ ███████╗████████╗
    ██╔══██║██╔══██╗████╗  ██║██╔══██╗██╔════╝╚══██╔══╝
    ██████╔╝██████╔╝██╔██╗ ██║██████╔╝█████╗     ██║   
    ██╔══██╗██╔══██╗██║╚██╗██║██╔══██╗██╔══╝     ██║   
    ██████╔╝██║  ██║██║ ╚████║██║  ██║███████╗   ██║   
    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝   ╚═╝   
        """
        
        header_text = Text()
        header_text.append(omnitrix_art, style="bold bright_green")
        header_text.append("\n\n🟢 OMNITRIX RAG CHAT INTERFACE 🟢", style="bold bright_green")
        header_text.append("\nTransform your queries into knowledge!", style="green")
        
        header = Panel(
            Align.center(header_text),
            border_style="bright_green",
            padding=(1, 2)
        )
        self.console.print(header)
    
    def create_custom_prompt(self):
        """Create a sophisticated prompt with Dell model categorization for precise product identification"""
        template = """🟢 OMNITRIX DELL DATABASE PROTOCOL 🟢

You are the Omnitrix AI assistant with access to the GNET DELL database and advanced Dell product categorization intelligence.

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
│ OptiPlex Micro  │ MICRO    │ Ultra-small desktops                                    │
│                 │          │ Examples: 3060 MICRO, 5070 MICRO, 7080 MICRO           │
├─────────────────┼──────────┼─────────────────────────────────────────────────────────┤
│ Vostro Desktop  │ V prefix │ Small-business desktops                                 │
│                 │          │ Examples: V2143, V3467, V3900                          │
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

4. INTELLIGENT QUERY INTERPRETATION:
   • "Portable/mobile" = Laptops (L, I, V, XPS, MW)
   • "Desktop/computer" = All-in-One OR Desktop towers/SFF/Micro
   • "Workstation" = Precision series (T, R, C, MW)
   • "Business" = Latitude, OptiPlex, Vostro
   • "Consumer" = Inspiron, XPS
   • "Server" = Rack-mount or specific server designations

5. ERROR PREVENTION MATRIX:
   • NEVER classify AIO as tower desktop
   • NEVER classify laptop as desktop
   • NEVER mix Precision workstations with regular desktops
   • NEVER assume model numbers without checking prefix/suffix patterns
   • ALWAYS verify product category against the reference system

DATABASE CONTEXT:
{context}

HUMAN QUESTION: {question}

OMNITRIX RESPONSE (Apply categorization intelligence and use ONLY the GNET DELL database context above):"""

        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def initialize_rag(self):
        """Initialize the RAG system with loading animation"""
        load_dotenv()
        
        with Live(
            Panel(
                Align.center(Text("🟢 Loading alien technology...", style="bright_green")),
                border_style="bright_green"
            ),
            refresh_per_second=10
        ) as live:
            # Check for Groq API key
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                self.console.print(Panel(
                    "[red]⚠️  GROQ_API_KEY not found!\n"
                    "Get your free key at: https://console.groq.com/keys\n"
                    "Add it to your .env file: GROQ_API_KEY=your-key-here[/red]",
                    title="[red]ALIEN TECH ERROR[/red]",
                    border_style="red"
                ))
                return False
            
            live.update(Panel(
                Align.center(Text("🟢 Loading vector database...", style="bright_green")),
                border_style="bright_green"
            ))
            
            # Load existing vector database or create new one
            try:
                embedder = HuggingFaceEmbeddings(
                    model_name="all-mpnet-base-v2",      # 🚀 BEST QUALITY: 768 dimensions
                    model_kwargs={'device': 'cpu'},
                    encode_kwargs={'normalize_embeddings': True}
                )
                
                # Try to load existing database
                if os.path.exists("./chroma_data"):
                    self.vectordb = Chroma(
                        persist_directory="./chroma_data",
                        embedding_function=embedder
                    )
                    live.update(Panel(
                        Align.center(Text("🟢 Loaded existing database!", style="bright_green")),
                        border_style="bright_green"
                    ))
                else:
                    # Create new database
                    live.update(Panel(
                        Align.center(Text("🟢 Creating new database...", style="bright_green")),
                        border_style="bright_green"
                    ))
                    
                    loader = UnstructuredExcelLoader("GNET DELL.xlsx")
                    docs = loader.load()
                    
                    splitter = RecursiveCharacterTextSplitter(
                        chunk_size=800,      # Larger chunks for complete Dell product info
                        chunk_overlap=100,   # Better overlap for context
                    )
                    chunks = splitter.split_documents(docs)
                    
                    self.vectordb = Chroma.from_documents(
                        chunks,
                        embedding=embedder,
                        persist_directory="./chroma_data"
                    )
                
                live.update(Panel(
                    Align.center(Text("🟢 Connecting to Groq AI...", style="bright_green")),
                    border_style="bright_green"
                ))
                
                # Setup Groq LLM with custom prompt
                os.environ["GROQ_API_KEY"] = api_key
                llm = ChatGroq(
                    model="llama3-8b-8192",
                    temperature=0,
                )
                
                # Create custom prompt
                custom_prompt = self.create_custom_prompt()
                
                retriever = self.vectordb.as_retriever(search_kwargs={"k": 10})  # Get more context
                self.qa_chain = RetrievalQA.from_chain_type(
                    llm=llm,
                    chain_type="stuff",
                    retriever=retriever,
                    chain_type_kwargs={"prompt": custom_prompt}
                )
                
                self.initialized = True
                return True
                
            except Exception as e:
                self.console.print(Panel(
                    f"[red]⚠️  Initialization failed: {str(e)}[/red]",
                    title="[red]ALIEN TECH ERROR[/red]",
                    border_style="red"
                ))
                return False
    
    def chat_loop(self):
        """Main chat interface"""
        self.console.print(Panel(
            "[bright_green]🟢 OMNITRIX READY! 🟢[/bright_green]\n\n"
            "[green]Available commands:[/green]\n"
            "• Type your question and press Enter\n"
            "• Type '[cyan]exit[/cyan]' or '[cyan]quit[/cyan]' to leave\n"
            "• Type '[cyan]clear[/cyan]' to clear screen\n"
            "• Type '[cyan]help[/cyan]' for more options\n"
            "• Type '[cyan]debug[/cyan]' to test document retrieval",
            title="[bright_green]READY TO TRANSFORM[/bright_green]",
            border_style="bright_green"
        ))
        
        while True:
            try:
                # Get user input with style
                question = Prompt.ask(
                    "\n[bright_green]🟢 OMNITRIX[/bright_green]",
                    default="",
                ).strip()
                
                if not question:
                    continue
                    
                # Handle commands
                if question.lower() in ['exit', 'quit', 'bye']:
                    self.console.print(Panel(
                        Align.center(Text("🟢 OMNITRIX DEACTIVATED 🟢", style="bold bright_green")),
                        border_style="bright_green"
                    ))
                    break
                    
                elif question.lower() == 'clear':
                    self.console.clear()
                    self.show_omnitrix_header()
                    continue
                    
                elif question.lower() == 'help':
                    self.show_help()
                    continue
                    
                elif question.lower() == 'debug':
                    self.show_debug_info(question)
                    continue
                
                # Process the question
                self.process_question(question)
                
            except KeyboardInterrupt:
                self.console.print(Panel(
                    Align.center(Text("\n🟢 OMNITRIX DEACTIVATED 🟢", style="bold bright_green")),
                    border_style="bright_green"
                ))
                break
            except Exception as e:
                self.console.print(Panel(
                    f"[red]⚠️ Error: {str(e)}[/red]",
                    border_style="red"
                ))
    
    def show_debug_info(self, question):
        """Show what documents are retrieved for debugging"""
        try:
            if self.vectordb is None:
                self.console.print(Panel("[red]Vector database not initialized![/red]", border_style="red"))
                return
            
            # Ask user what to search for
            search_term = Prompt.ask(
                "\n[yellow]Enter search term for debug (or press Enter for 'Dell Latitude')[/yellow]",
                default="Dell Latitude"
            )
                
            retriever = self.vectordb.as_retriever(search_kwargs={"k": 10})
            docs = retriever.get_relevant_documents(search_term)
            
            debug_text = f"[bright_green]🟢 DATABASE SCAN RESULTS FOR: '{search_term}' 🟢[/bright_green]\n\n"
            debug_text += f"[green]Found {len(docs)} relevant documents:[/green]\n\n"
            
            for i, doc in enumerate(docs):
                content = doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content
                debug_text += f"[cyan]Document {i+1}:[/cyan]\n{content}\n\n"
            
            self.console.print(Panel(
                debug_text,
                title="[bright_green]DEBUG MODE[/bright_green]",
                border_style="bright_green"
            ))
        except Exception as e:
            self.console.print(Panel(
                f"[red]Debug error: {str(e)}[/red]",
                border_style="red"
            ))
    
    def process_question(self, question):
        """Process user question and show animated response"""
        # Show thinking animation
        with Live(
            Panel(
                Align.center(Text("🟢 Omnitrix analyzing database...", style="bright_green")),
                title="[bright_green]TRANSFORMING QUERY[/bright_green]",
                border_style="bright_green"
            ),
            refresh_per_second=10
        ) as live:
            try:
                # Get answer from RAG system
                if self.qa_chain is None:
                    raise Exception("RAG system not initialized")
                    
                result = self.qa_chain.invoke({"query": question})
                answer = result['result']
                
                live.update(Panel(
                    Align.center(Text("🟢 Transformation complete!", style="bright_green")),
                    border_style="bright_green"
                ))
                time.sleep(0.5)
                
            except Exception as e:
                self.console.print(Panel(
                    f"[red]⚠️ Alien tech malfunction: {str(e)}[/red]",
                    border_style="red"
                ))
                return
        
        # Show the response
        response_panel = Panel(
            f"[bright_green]Q:[/bright_green] {question}\n\n"
            f"[green]A:[/green] {answer}",
            title="[bright_green]🟢 OMNITRIX RESPONSE 🟢[/bright_green]",
            border_style="bright_green",
            padding=(1, 2)
        )
        self.console.print(response_panel)
    
    def show_help(self):
        """Show help information"""
        help_panel = Panel(
            "[bright_green]🟢 OMNITRIX HELP 🟢[/bright_green]\n\n"
            "[green]Available Commands:[/green]\n"
            "• Ask any question about the G-Net Price List\n"
            "• '[cyan]exit[/cyan]' or '[cyan]quit[/cyan]' - Deactivate Omnitrix\n"
            "• '[cyan]clear[/cyan]' - Clear the screen\n"
            "• '[cyan]help[/cyan]' - Show this help\n"
            "• '[cyan]debug[/cyan]' - Test document retrieval for any search term\n\n"
            "[green]Example Questions:[/green]\n"
            "• What Dell Latitude laptops are available?\n"
            "• Show me Dell desktops with 16GB RAM\n"
            "• List all Inspiron All-in-One models\n"
            "• What OptiPlex desktops do you have?\n"
            "• Show me VOSTRO desktop specifications\n\n"
            "[yellow]Note: Omnitrix only answers from your GNET DELL database![/yellow]",
            title="[bright_green]ALIEN TECH MANUAL[/bright_green]",
            border_style="bright_green"
        )
        self.console.print(help_panel)
    
    def run(self):
        """Main entry point"""
        self.console.clear()
        self.show_startup_animation()
        self.console.clear()
        self.show_omnitrix_header()
        
        if self.initialize_rag():
            self.chat_loop()
        else:
            self.console.print(Panel(
                "[red]Failed to initialize Omnitrix. Please check your setup.[/red]",
                border_style="red"
            ))

if __name__ == "__main__":
    omnitrix = OmnitrixRAG()
    omnitrix.run() 