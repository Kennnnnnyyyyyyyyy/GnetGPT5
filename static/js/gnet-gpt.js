/**
 * G-Net GPT Web Interface
 * JavaScript functionality for the Vista Glass chat interface
 */

class GNetGPT {
    constructor() {
        this.initialized = false;
        this.isTyping = false;
        this.sessionId = null;
        
        // DOM Elements
        this.elements = {
            welcomePanel: document.getElementById('welcomePanel'),
            chatMessages: document.getElementById('chatMessages'),
            messagesContainer: document.getElementById('messagesContainer'),
            inputSection: document.getElementById('inputSection'),
            messageInput: document.getElementById('messageInput'),
            sendButton: document.getElementById('sendButton'),
            initButton: document.getElementById('initButton'),
            loadingIndicator: document.getElementById('loadingIndicator'),
            statusIndicator: document.getElementById('statusIndicator'),
            statusText: document.querySelector('.status-text'),
            statusDot: document.querySelector('.status-dot'),
            charCount: document.getElementById('charCount'),
            errorModal: document.getElementById('errorModal'),
            errorMessage: document.getElementById('errorMessage'),
            closeErrorModal: document.getElementById('closeErrorModal')
        };
        
        this.initializeEventListeners();
        this.checkSystemStatus();
    }
    
    initializeEventListeners() {
        // Initialize button
        this.elements.initButton.addEventListener('click', () => this.initializeSystem());
        
        // Message input
        this.elements.messageInput.addEventListener('input', (e) => this.handleInputChange(e));
        this.elements.messageInput.addEventListener('keypress', (e) => this.handleKeyPress(e));
        
        // Send button
        this.elements.sendButton.addEventListener('click', () => this.sendMessage());
        
        // Suggestion chips
        document.querySelectorAll('.chip').forEach(chip => {
            chip.addEventListener('click', (e) => this.handleChipClick(e));
        });
        
        // Error modal
        this.elements.closeErrorModal.addEventListener('click', () => this.hideErrorModal());
        this.elements.errorModal.addEventListener('click', (e) => {
            if (e.target === this.elements.errorModal) {
                this.hideErrorModal();
            }
        });
        
        // Escape key to close modal
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideErrorModal();
            }
        });
    }
    
    async checkSystemStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            
            if (data.initialized) {
                this.updateStatus('connected', 'G-Net GPT Ready');
                this.showChatInterface();
            } else if (data.database_exists && data.excel_file_exists) {
                this.updateStatus('initializing', 'Ready to Initialize');
            } else {
                this.updateStatus('error', 'Database or Excel file missing');
            }
        } catch (error) {
            console.error('Status check failed:', error);
            this.updateStatus('error', 'Connection Error');
        }
    }
    
    updateStatus(status, message) {
        this.elements.statusText.textContent = message;
        this.elements.statusDot.className = `status-dot ${status}`;
    }
    
    async initializeSystem() {
        this.elements.initButton.disabled = true;
        this.elements.initButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Initializing...';
        this.updateStatus('initializing', 'Initializing G-Net GPT...');
        
        try {
            const response = await fetch('/api/init', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.initialized = true;
                this.updateStatus('connected', 'G-Net GPT Ready');
                this.showChatInterface();
                this.showWelcomeMessage();
            } else {
                this.updateStatus('error', 'Initialization Failed');
                this.showErrorModal('Initialization Failed', data.message);
                this.elements.initButton.disabled = false;
                this.elements.initButton.innerHTML = '<i class="fas fa-power-off"></i> Initialize G-Net GPT';
            }
        } catch (error) {
            console.error('Initialization failed:', error);
            this.updateStatus('error', 'Initialization Failed');
            this.showErrorModal('Connection Error', 'Failed to connect to G-Net GPT server. Please check your connection and try again.');
            this.elements.initButton.disabled = false;
            this.elements.initButton.innerHTML = '<i class="fas fa-power-off"></i> Initialize G-Net GPT';
        }
    }
    
    showChatInterface() {
        // Fade out welcome panel
        this.elements.welcomePanel.style.opacity = '0';
        this.elements.welcomePanel.style.transform = 'translateY(-20px)';
        
        setTimeout(() => {
            this.elements.welcomePanel.style.display = 'none';
            this.elements.chatMessages.style.display = 'flex';
            this.elements.inputSection.style.display = 'block';
            
            // Fade in chat interface
            this.elements.chatMessages.style.opacity = '0';
            this.elements.inputSection.style.opacity = '0';
            
            setTimeout(() => {
                this.elements.chatMessages.style.opacity = '1';
                this.elements.inputSection.style.opacity = '1';
                this.elements.messageInput.focus();
            }, 100);
        }, 300);
    }
    
    showWelcomeMessage() {
        const welcomeText = `🟢 G-Net GPT is now online! I'm your intelligent Dell product database assistant with advanced categorization capabilities.

I can help you find:
• **Laptops**: Latitude, Inspiron, Vostro, XPS, Mobile Workstations
• **Desktops**: OptiPlex Tower, SFF, MT, Micro, Vostro Desktop  
• **All-in-One**: Inspiron AIO, OptiPlex AIO
• **Workstations**: Precision Tower, Rack, Modular

Ask me about specifications, pricing, or any Dell product information!`;
        
        this.addMessage('ai', welcomeText);
    }
    
    handleInputChange(e) {
        const length = e.target.value.length;
        this.elements.charCount.textContent = length;
        
        // Update send button state
        this.elements.sendButton.disabled = length === 0 || this.isTyping;
        
        // Color coding for character count
        if (length > 450) {
            this.elements.charCount.style.color = '#ff6b6b';
        } else if (length > 400) {
            this.elements.charCount.style.color = '#ffd93d';
        } else {
            this.elements.charCount.style.color = 'rgba(255, 255, 255, 0.6)';
        }
    }
    
    handleKeyPress(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (!this.elements.sendButton.disabled) {
                this.sendMessage();
            }
        }
    }
    
    handleChipClick(e) {
        const query = e.target.getAttribute('data-query');
        if (query && !this.isTyping) {
            this.elements.messageInput.value = query;
            this.elements.charCount.textContent = query.length;
            this.elements.sendButton.disabled = false;
            this.elements.messageInput.focus();
        }
    }
    
    async sendMessage() {
        const message = this.elements.messageInput.value.trim();
        if (!message || this.isTyping) return;
        
        // Add user message
        this.addMessage('user', message);
        
        // Clear input
        this.elements.messageInput.value = '';
        this.elements.charCount.textContent = '0';
        this.elements.sendButton.disabled = true;
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const data = await response.json();
            
            // Hide typing indicator
            this.hideTypingIndicator();
            
            // Add AI response with typing effect
            this.addMessage('ai', data.response, true);
            
            // Store session ID
            if (data.session_id) {
                this.sessionId = data.session_id;
            }
            
        } catch (error) {
            console.error('Send message failed:', error);
            this.hideTypingIndicator();
            
            let errorMessage = 'Sorry, I encountered an error processing your request. Please try again.';
            if (error.message.includes('500')) {
                errorMessage = 'G-Net GPT is not properly initialized. Please refresh the page and try again.';
            } else if (error.message.includes('400')) {
                errorMessage = 'Invalid message format. Please check your input and try again.';
            }
            
            this.addMessage('ai', errorMessage);
        }
    }
    
    showTypingIndicator() {
        this.isTyping = true;
        this.elements.loadingIndicator.style.display = 'block';
        this.elements.loadingIndicator.scrollIntoView({ behavior: 'smooth', block: 'end' });
    }
    
    hideTypingIndicator() {
        this.isTyping = false;
        this.elements.loadingIndicator.style.display = 'none';
        this.elements.sendButton.disabled = this.elements.messageInput.value.trim().length === 0;
    }
    
    addMessage(type, content, animated = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        
        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = 'message-bubble';
        
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = new Date().toLocaleTimeString();
        
        if (animated && type === 'ai') {
            // Typing animation for AI messages
            bubbleDiv.innerHTML = '';
            messageDiv.appendChild(bubbleDiv);
            messageDiv.appendChild(timeDiv);
            this.elements.messagesContainer.appendChild(messageDiv);
            
            this.typeMessage(bubbleDiv, content, true);
        } else {
            // Instant display - format content if it's an AI message
            if (type === 'ai') {
                bubbleDiv.innerHTML = this.formatResponse(content);
            } else {
                bubbleDiv.textContent = content;
            }
            messageDiv.appendChild(bubbleDiv);
            messageDiv.appendChild(timeDiv);
            this.elements.messagesContainer.appendChild(messageDiv);
        }
        
        // Scroll to bottom
        setTimeout(() => {
            this.elements.messagesContainer.scrollTop = this.elements.messagesContainer.scrollHeight;
        }, 100);
    }
    
    typeMessage(element, text, isHTML = false, speed = 30) {
        if (isHTML) {
            // For HTML content, format first then display instantly to avoid breaking HTML
            element.innerHTML = this.formatResponse(text);
            this.elements.messagesContainer.scrollTop = this.elements.messagesContainer.scrollHeight;
        } else {
            // Original typing animation for plain text
            let index = 0;
            
            const typeChar = () => {
                if (index < text.length) {
                    element.textContent += text.charAt(index);
                    index++;
                    
                    // Auto-scroll during typing
                    this.elements.messagesContainer.scrollTop = this.elements.messagesContainer.scrollHeight;
                    
                    setTimeout(typeChar, speed);
                }
            };
            
            typeChar();
        }
    }
    
    showErrorModal(title, message) {
        this.elements.errorMessage.textContent = message;
        this.elements.errorModal.querySelector('h3').textContent = title;
        this.elements.errorModal.style.display = 'flex';
        
        // Animation
        setTimeout(() => {
            this.elements.errorModal.style.opacity = '1';
        }, 10);
    }
    
    hideErrorModal() {
        this.elements.errorModal.style.opacity = '0';
        setTimeout(() => {
            this.elements.errorModal.style.display = 'none';
        }, 300);
    }
    
    // Utility method to format responses
    formatResponse(text) {
        // Convert markdown tables to HTML tables
        let formattedText = text;
        
        // Handle markdown tables
        const tableRegex = /\|(.+?)\|\n\|[-:\s\|]+\|\n((?:\|.+\|\n?)+)/g;
        formattedText = formattedText.replace(tableRegex, (match, headers, rows) => {
            const headerCells = headers.split('|').map(cell => cell.trim()).filter(cell => cell);
            const headerRow = headerCells.map(cell => `<th>${cell}</th>`).join('');
            
            const rowLines = rows.trim().split('\n');
            const bodyRows = rowLines.map(row => {
                const cells = row.split('|').map(cell => cell.trim()).filter(cell => cell);
                return '<tr>' + cells.map(cell => `<td>${cell}</td>`).join('') + '</tr>';
            }).join('');
            
            return `<table class="response-table">
                <thead><tr>${headerRow}</tr></thead>
                <tbody>${bodyRows}</tbody>
            </table>`;
        });
        
        // Convert bullet points to proper HTML lists
        formattedText = formattedText.replace(/^\s*•\s(.+)$/gm, '<li>$1</li>');
        formattedText = formattedText.replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>');
        
        // Convert markdown formatting
        formattedText = formattedText
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
        
        return formattedText;
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const gnetGPT = new GNetGPT();
    
    // Add some visual flair
    console.log('%c🟢 G-Net GPT Web Interface Loaded', 
                'color: #4a90e2; font-size: 16px; font-weight: bold;');
    console.log('%cWindows Vista Glass Theme Active', 
                'color: #7bb3f0; font-size: 12px;');
}); 