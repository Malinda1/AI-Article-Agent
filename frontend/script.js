class RAGSystem {
    constructor() {
        this.baseURL = 'http://localhost:8000/api/v1'; // Fixed: Added API prefix
        this.isArticleUploaded = false;
        this.config = window.CONFIG || {}; // Access config properly
        this.init();
    }

    init() {
        this.bindEvents();
        this.checkSystemStatus();
        this.setupAutoResize();
    }

    bindEvents() {
        // Upload button
        document.getElementById('uploadBtn').addEventListener('click', () => {
            this.uploadArticle();
        });

        // Ask button
        document.getElementById('askBtn').addEventListener('click', () => {
            this.askQuestion();
        });

        // Clear data button
        document.getElementById('clearDataBtn').addEventListener('click', () => {
            this.clearData();
        });

        // Enter key for question input
        document.getElementById('questionInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                if (!document.getElementById('askBtn').disabled) {
                    this.askQuestion();
                }
            }
        });

        // Enter key for URL input
        document.getElementById('articleUrl').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.uploadArticle();
            }
        });
    }

    setupAutoResize() {
        const textarea = document.getElementById('questionInput');
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        });
    }

    showLoading(message = 'Processing...') {
        const overlay = document.getElementById('loadingOverlay');
        const text = document.getElementById('loadingText');
        text.textContent = message;
        overlay.style.display = 'flex';
    }

    hideLoading() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }

    updateStatus(type, message) {
        const statusContainer = document.getElementById('uploadStatus');
        statusContainer.innerHTML = `
            <div class="status-message ${type}">
                <i class="fas ${type === 'success' ? 'fa-check-circle' : type === 'error' ? 'fa-exclamation-circle' : 'fa-spinner fa-spin'}"></i>
                ${message}
            </div>
        `;
    }

    updateSystemStatus(isOnline, message = '') {
        const statusDot = document.getElementById('statusDot');
        const statusText = document.getElementById('statusText');
        
        if (isOnline) {
            statusDot.className = 'status-dot online';
            statusText.textContent = 'System Online';
        } else {
            statusDot.className = 'status-dot offline';
            statusText.textContent = message || 'System Offline';
        }
    }

    async checkSystemStatus() {
        try {
            const endpoint = this.config.utils?.getEndpoint('status') || `${this.baseURL}/status`;
            console.log('Checking status at:', endpoint); // Debug log
            
            const response = await fetch(endpoint, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            console.log('Status response:', data); // Debug log
            
            if (response.ok && data.status === 'online') {
                this.updateSystemStatus(true);
                this.updateSystemInfo(data);
            } else {
                const errorMsg = this.config.utils?.getErrorMessage('server_error') || data.message || 'System Error';
                this.updateSystemStatus(false, errorMsg);
                // Clear model info on error
                this.clearSystemInfo();
            }
        } catch (error) {
            console.error('Status check failed:', error);
            const errorMsg = this.config.utils?.getErrorMessage('connection_failed') || 'Connection Failed';
            this.updateSystemStatus(false, errorMsg);
            // Clear model info on connection error
            this.clearSystemInfo();
        }
    }

    updateSystemInfo(data) {
        const modelInfo = document.getElementById('modelInfo');
        const vectorCount = document.getElementById('vectorCount');

        console.log('Updating system info with:', data); // Debug log

        // Update model info
        if (data.models && data.models.llm_model) {
            modelInfo.textContent = data.models.llm_model;
        } else {
            modelInfo.textContent = 'Not Available';
        }

        // Update vector count
        if (data.index_stats && typeof data.index_stats.total_vector_count !== 'undefined') {
            vectorCount.textContent = data.index_stats.total_vector_count.toString();
        } else {
            vectorCount.textContent = '0';
        }
    }

    clearSystemInfo() {
        const modelInfo = document.getElementById('modelInfo');
        const vectorCount = document.getElementById('vectorCount');
        
        modelInfo.textContent = 'Connection Failed';
        vectorCount.textContent = '0';
    }

    async uploadArticle() {
        const urlInput = document.getElementById('articleUrl');
        const url = urlInput.value.trim();

        if (!url) {
            this.updateStatus('error', 'Please enter a valid URL');
            return;
        }

        // Basic URL validation
        try {
            new URL(url);
        } catch {
            this.updateStatus('error', 'Please enter a valid URL format');
            return;
        }

        this.showLoading('Scraping and processing article...');
        this.updateStatus('loading', 'Processing article, please wait...');

        try {
            const response = await fetch(`${this.baseURL}/upload-article`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const data = await response.json();

            if (response.ok && data.status === 'success') {
                this.handleUploadSuccess(data);
                this.isArticleUploaded = true;
                document.getElementById('askBtn').disabled = false;
                this.clearChat();
                this.addWelcomeMessage();
            } else {
                this.updateStatus('error', data.message || 'Upload failed');
            }
        } catch (error) {
            console.error('Upload failed:', error);
            this.updateStatus('error', 'Network error. Please check your connection and server.');
        } finally {
            this.hideLoading();
        }
    }

    handleUploadSuccess(data) {
        this.updateStatus('success', data.message);
        
        // Show article summary if available
        if (data.details) {
            const summarySection = document.getElementById('articleSummary');
            const summaryContent = document.getElementById('summaryContent');
            const articleStats = document.getElementById('articleStats');

            if (data.details.summary) {
                summaryContent.textContent = data.details.summary;
            }

            // Show statistics
            articleStats.innerHTML = `
                <div class="stat-item">
                    <span class="stat-label">Total Chunks</span>
                    <span class="stat-value">${data.details.total_chunks || 0}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Processed</span>
                    <span class="stat-value">${data.details.successful_chunks || 0}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Stored</span>
                    <span class="stat-value">${data.details.embeddings_stored || 0}</span>
                </div>
            `;

            summarySection.style.display = 'block';
        }

        // Update system status after successful upload
        this.checkSystemStatus();
    }

    clearChat() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = '';
    }

    addWelcomeMessage() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = `
            <div class="welcome-message">
                <div class="message-content">
                    <i class="fas fa-check-circle"></i>
                    <p>Article successfully processed!</p>
                    <p>You can now ask questions about the article content.</p>
                </div>
            </div>
        `;
    }

    async askQuestion() {
        const questionInput = document.getElementById('questionInput');
        const question = questionInput.value.trim();

        if (!question) {
            return;
        }

        if (!this.isArticleUploaded) {
            this.addMessage('error', 'Please upload an article first before asking questions.');
            return;
        }

        // Add user message
        this.addMessage('user', question);
        questionInput.value = '';
        questionInput.style.height = 'auto';

        // Show loading
        const loadingId = this.addMessage('ai', 'Thinking...', null, true);

        try {
            const response = await fetch(`${this.baseURL}/ask-question`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question })
            });

            const data = await response.json();

            // Remove loading message
            this.removeMessage(loadingId);

            if (response.ok && data.status === 'success') {
                this.addMessage('ai', data.answer, data.sources);
            } else {
                this.addMessage('ai', data.message || 'Sorry, I couldn\'t process your question.');
            }
        } catch (error) {
            console.error('Question failed:', error);
            this.removeMessage(loadingId);
            this.addMessage('ai', 'Network error. Please check your connection.');
        }
    }

    // Enhanced message formatting function
    formatMessageContent(content) {
        // Handle markdown-style formatting
        let formattedContent = content
            // Convert **text** to bold
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            // Convert *text* to italic
            .replace(/(?<!\*)\*(?!\*)([^*]+)\*(?!\*)/g, '<em>$1</em>')
            // Convert --- to horizontal rules
            .replace(/^---+$/gm, '<hr class="content-divider">')
            // Convert line breaks to <br> but preserve paragraph structure
            .replace(/\n\n+/g, '</p><p>')
            .replace(/\n/g, '<br>')
            // Handle mathematical expressions in brackets
            .replace(/\\\[([\s\S]*?)\\\]/g, '<div class="math-expression">$1</div>')
            // Handle inline math expressions
            .replace(/\\\(([\s\S]*?)\\\)/g, '<span class="math-inline">$1</span>')
            // Clean up context references like 【Context 1】
            .replace(/【Context \d+】/g, '<span class="context-ref">📄</span>')
            // Handle numbered lists
            .replace(/^(\d+\.\s)/gm, '<span class="list-number">$1</span>')
            // Handle bullet points
            .replace(/^[-•]\s/gm, '<span class="bullet-point">•</span> ');

        // Wrap in paragraphs if not already wrapped
        if (!formattedContent.includes('<p>') && !formattedContent.includes('<div>')) {
            formattedContent = '<p>' + formattedContent + '</p>';
        }

        // Clean up empty paragraphs
        formattedContent = formattedContent.replace(/<p><\/p>/g, '');
        formattedContent = formattedContent.replace(/<p>\s*<\/p>/g, '');

        return formattedContent;
    }

    addMessage(type, content, sources = null, isLoading = false) {
        const chatMessages = document.getElementById('chatMessages');
        const messageId = 'msg_' + Date.now() + Math.random().toString(36).substr(2, 9);
        
        // Format the content for better readability
        let formattedContent = content;
        if (type === 'ai' && !isLoading) {
            formattedContent = this.formatMessageContent(content);
        } else if (!isLoading) {
            // Escape HTML for user messages to prevent XSS
            formattedContent = this.escapeHtml(content);
        }

        let sourcesHtml = '';
        if (sources && sources.length > 0) {
            sourcesHtml = `
                <div class="message-sources">
                    <div class="sources-header">
                        <i class="fas fa-book-open"></i>
                        <strong>Sources Referenced:</strong>
                    </div>
                    <div class="sources-list">
                        ${sources.map((source, index) => `
                            <div class="source-item">
                                <div class="source-header">
                                    <span class="source-number">${index + 1}</span>
                                    <span class="source-relevance">${(source.relevance_score * 100).toFixed(0)}% match</span>
                                </div>
                                <div class="source-preview">"${this.truncateText(source.text_preview, 150)}"</div>
                                <div class="source-url">
                                    <i class="fas fa-link"></i>
                                    <span>${this.truncateText(source.source_url, 60)}</span>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        const messageHtml = `
            <div class="message ${type}" id="${messageId}">
                <div class="message-content">
                    ${isLoading ? '<i class="fas fa-spinner fa-spin"></i> ' : ''}
                    <div class="message-text">${formattedContent}</div>
                    ${sourcesHtml}
                </div>
            </div>
        `;

        chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        return messageId;
    }

    removeMessage(messageId) {
        const message = document.getElementById(messageId);
        if (message) {
            message.remove();
        }
    }

    async clearData() {
        if (!confirm('Are you sure you want to clear all data? This action cannot be undone.')) {
            return;
        }

        this.showLoading('Clearing data...');

        try {
            const response = await fetch(`${this.baseURL}/clear-data`, {
                method: 'DELETE'
            });

            const data = await response.json();

            if (response.ok && data.status === 'success') {
                this.updateStatus('success', 'All data cleared successfully');
                this.isArticleUploaded = false;
                document.getElementById('askBtn').disabled = true;
                document.getElementById('articleUrl').value = '';
                document.getElementById('articleSummary').style.display = 'none';
                this.clearChat();
                this.addInitialWelcomeMessage();
                this.checkSystemStatus();
            } else {
                this.updateStatus('error', data.message || 'Failed to clear data');
            }
        } catch (error) {
            console.error('Clear data failed:', error);
            this.updateStatus('error', 'Network error. Please check your connection.');
        } finally {
            this.hideLoading();
        }
    }

    addInitialWelcomeMessage() {
        const chatMessages = document.getElementById('chatMessages');
        chatMessages.innerHTML = `
            <div class="welcome-message">
                <div class="message-content">
                    <i class="fas fa-lightbulb"></i>
                    <p>Welcome to the AI RAG System!</p>
                    <p>Upload an article using the form on the left, then ask any questions about it here.</p>
                </div>
            </div>
        `;
    }

    // Utility method to format time
    formatTime(date) {
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    // Method to handle connection errors gracefully
    handleConnectionError(error) {
        console.error('Connection error:', error);
        this.updateSystemStatus(false, 'Connection Failed');
        this.updateStatus('error', 'Unable to connect to the server. Please check if the server is running.');
    }

    // Method to validate URL format
    isValidURL(string) {
        try {
            const url = new URL(string);
            return url.protocol === 'http:' || url.protocol === 'https:';
        } catch (_) {
            return false;
        }
    }

    // Method to truncate text for display
    truncateText(text, maxLength = 200) {
        if (text.length <= maxLength) return text;
        return text.substr(0, maxLength) + '...';
    }

    // Method to escape HTML to prevent XSS
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Method to periodically check system status
    startStatusMonitoring() {
        // Check immediately
        this.checkSystemStatus();
        
        // Then check every 30 seconds
        setInterval(() => {
            this.checkSystemStatus();
        }, 30000);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const ragSystem = new RAGSystem();
    
    // Start periodic status monitoring
    ragSystem.startStatusMonitoring();
    
    // Add some UI enhancements
    addUIEnhancements();
});

// Additional UI enhancements
function addUIEnhancements() {
    // Add smooth scrolling for chat
    const chatMessages = document.getElementById('chatMessages');
    
    // Auto-scroll to bottom when new messages are added
    const observer = new MutationObserver(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });
    
    observer.observe(chatMessages, { childList: true });
    
    // Add focus effects for inputs
    const inputs = document.querySelectorAll('.transparent-input');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.style.transform = 'translateY(-1px)';
            this.parentElement.style.transition = 'transform 0.2s ease';
        });
        
        input.addEventListener('blur', function() {
            this.parentElement.style.transform = 'translateY(0)';
        });
    });
    
    // Add ripple effect to buttons
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;
            
            ripple.style.cssText = `
                position: absolute;
                width: ${size}px;
                height: ${size}px;
                left: ${x}px;
                top: ${y}px;
                background: rgba(255, 255, 255, 0.3);
                border-radius: 50%;
                transform: scale(0);
                animation: ripple 0.6s linear;
                pointer-events: none;
            `;
            
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
}

// Add CSS for ripple animation and enhanced message formatting
const style = document.createElement('style');
style.textContent = `
    @keyframes ripple {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }

    /* Enhanced message formatting styles */
    .message-text {
        line-height: 1.6;
    }

    .message-text p {
        margin-bottom: 1em;
    }

    .message-text p:last-child {
        margin-bottom: 0;
    }

    .content-divider {
        border: none;
        border-top: 1px solid rgba(255, 255, 255, 0.2);
        margin: 1em 0;
    }

    .math-expression {
        background: rgba(0, 212, 255, 0.1);
        padding: 0.8em;
        margin: 0.5em 0;
        border-radius: 6px;
        border-left: 3px solid #00d4ff;
        font-family: 'Courier New', monospace;
        overflow-x: auto;
    }

    .math-inline {
        background: rgba(0, 212, 255, 0.1);
        padding: 0.2em 0.4em;
        border-radius: 3px;
        font-family: 'Courier New', monospace;
    }

    .context-ref {
        background: rgba(0, 212, 255, 0.2);
        padding: 0.2em 0.4em;
        border-radius: 10px;
        font-size: 0.8em;
        margin: 0 0.2em;
    }

    .list-number {
        color: #00d4ff;
        font-weight: bold;
    }

    .bullet-point {
        color: #00d4ff;
        margin-right: 0.3em;
    }

    /* Enhanced sources styling */
    .message-sources {
        margin-top: 1.5em;
        padding-top: 1em;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
    }

    .sources-header {
        display: flex;
        align-items: center;
        gap: 0.5em;
        margin-bottom: 1em;
        color: #00d4ff;
        font-size: 0.9em;
    }

    .sources-list {
        display: flex;
        flex-direction: column;
        gap: 0.8em;
    }

    .source-item {
        background: rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 1em;
        transition: all 0.3s ease;
    }

    .source-item:hover {
        border-color: rgba(0, 212, 255, 0.3);
        background: rgba(0, 0, 0, 0.4);
    }

    .source-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5em;
    }

    .source-number {
        background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
        color: white;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.8em;
        font-weight: bold;
    }

    .source-relevance {
        background: rgba(0, 255, 136, 0.2);
        color: #00ff88;
        padding: 0.2em 0.6em;
        border-radius: 12px;
        font-size: 0.8em;
        font-weight: 500;
    }

    .source-preview {
        color: #d0d0d0;
        font-style: italic;
        margin-bottom: 0.5em;
        padding: 0.5em;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 4px;
        border-left: 2px solid #00d4ff;
    }

    .source-url {
        display: flex;
        align-items: center;
        gap: 0.5em;
        color: #888;
        font-size: 0.8em;
    }

    .source-url i {
        color: #00d4ff;
    }
`;
document.head.appendChild(style);