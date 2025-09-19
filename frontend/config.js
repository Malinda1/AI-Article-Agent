// Configuration file for RAG System Frontend
const CONFIG = {
    // Server Configuration
    API_BASE_URL: 'http://localhost:8000/api/v1', // Change this to your FastAPI server URL with API prefix
    
    // Alternative if you remove API prefix from main.py:
    // API_BASE_URL: 'http://localhost:8000',
    
    // UI Configuration
    THEME: {
        PRIMARY_COLOR: '#00d4ff',
        SECONDARY_COLOR: '#0099cc',
        SUCCESS_COLOR: '#00ff88',
        ERROR_COLOR: '#ff4444',
        WARNING_COLOR: '#ffaa00',
        INFO_COLOR: '#4da6ff',
        BACKGROUND_GRADIENT: 'linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 100%)',
        PANEL_BACKGROUND: 'rgba(25, 25, 25, 0.6)',
        INPUT_BACKGROUND: 'rgba(255, 255, 255, 0.05)',
        BORDER_COLOR: 'rgba(255, 255, 255, 0.1)'
    },
    
    // Chat Configuration
    MAX_MESSAGE_LENGTH: 1000,
    AUTO_SCROLL_DELAY: 100,
    TYPING_INDICATOR_DELAY: 500,
    MAX_CHAT_HISTORY: 50, // Maximum number of messages to keep in chat
    MESSAGE_ANIMATION_DURATION: 300,
    
    // Upload Configuration
    MAX_URL_LENGTH: 2048,
    SUPPORTED_PROTOCOLS: ['http:', 'https:'],
    ALLOWED_DOMAINS: [], // Empty array means all domains are allowed
    URL_VALIDATION_TIMEOUT: 5000,
    
    // Status Check Configuration
    STATUS_CHECK_INTERVAL: 30000, // 30 seconds
    CONNECTION_TIMEOUT: 10000, // 10 seconds
    MAX_RETRY_ATTEMPTS: 3,
    RETRY_DELAY: 2000, // 2 seconds between retries
    
    // Animation Configuration
    ANIMATION_DURATION: 300,
    LOADING_SPINNER_SIZE: '3rem',
    BUTTON_HOVER_SCALE: 1.02,
    RIPPLE_DURATION: 600,
    
    // Text Processing
    PREVIEW_TEXT_LENGTH: 200,
    MAX_SOURCES_DISPLAY: 5,
    SUMMARY_MAX_LENGTH: 500,
    TRUNCATE_SUFFIX: '...',
    
    // API Endpoints
    ENDPOINTS: {
        UPLOAD: '/upload-article',
        ASK: '/ask-question',
        STATUS: '/status',
        CLEAR: '/clear-data'
    },
    
    // Request Configuration
    REQUEST_TIMEOUT: 60000, // 60 seconds for uploads
    QUESTION_TIMEOUT: 30000, // 30 seconds for questions
    
    // UI Text and Messages
    MESSAGES: {
        // Error Messages
        ERRORS: {
            NETWORK_ERROR: 'Network error. Please check your connection and server.',
            INVALID_URL: 'Please enter a valid URL format',
            NO_ARTICLE: 'Please upload an article first before asking questions.',
            EMPTY_QUESTION: 'Please enter a question',
            EMPTY_URL: 'Please enter a valid URL',
            SERVER_ERROR: 'Server error. Please try again later.',
            UPLOAD_FAILED: 'Article upload failed. Please try again.',
            QUESTION_FAILED: 'Failed to process your question. Please try again.',
            CONNECTION_FAILED: 'Unable to connect to the server. Please check if the server is running.',
            TIMEOUT_ERROR: 'Request timed out. Please try again.',
            UNSUPPORTED_URL: 'This URL format is not supported.',
            RATE_LIMIT: 'Too many requests. Please wait a moment and try again.'
        },
        
        // Success Messages
        SUCCESS: {
            UPLOAD_COMPLETE: 'Article uploaded and processed successfully',
            DATA_CLEARED: 'All data cleared successfully',
            QUESTION_PROCESSED: 'Question processed successfully',
            CONNECTION_RESTORED: 'Connection restored'
        },
        
        // Loading Messages
        LOADING: {
            UPLOADING: 'Scraping and processing article...',
            PROCESSING_QUESTION: 'Processing your question...',
            CLEARING_DATA: 'Clearing all data...',
            CHECKING_STATUS: 'Checking system status...',
            CONNECTING: 'Connecting to server...',
            GENERATING_EMBEDDINGS: 'Generating embeddings...',
            THINKING: 'Thinking...'
        },
        
        // Status Messages
        STATUS: {
            ONLINE: 'System Online',
            OFFLINE: 'System Offline',
            CONNECTING: 'Connecting...',
            ERROR: 'System Error'
        },
        
        // Welcome Messages
        WELCOME: {
            INITIAL: 'Welcome to the AI RAG System! Upload an article using the form on the left, then ask any questions about it here.',
            ARTICLE_READY: 'Article successfully processed! You can now ask questions about the article content.',
            CLEARED: 'Data cleared. Upload a new article to get started.'
        }
    },
    
    // Feature Flags
    FEATURES: {
        AUTO_SCROLL: true,
        RIPPLE_EFFECTS: true,
        STATUS_MONITORING: true,
        MESSAGE_TIMESTAMPS: false,
        DARK_MODE_TOGGLE: false,
        EXPORT_CHAT: false,
        VOICE_INPUT: false,
        DYNAMIC_THEMING: false
    },
    
    // Debug Configuration
    DEBUG: {
        ENABLED: true, // Set to false for production
        LOG_API_CALLS: true,
        LOG_UI_EVENTS: false,
        SHOW_PERFORMANCE_METRICS: false
    },
    
    // LocalStorage Keys (if needed in future)
    STORAGE_KEYS: {
        THEME_PREFERENCE: 'rag_theme_preference',
        CHAT_HISTORY: 'rag_chat_history',
        USER_SETTINGS: 'rag_user_settings'
    },
    
    // UI Element Selectors (for easy reference)
    SELECTORS: {
        UPLOAD_BTN: '#uploadBtn',
        ASK_BTN: '#askBtn',
        CLEAR_BTN: '#clearDataBtn',
        ARTICLE_URL: '#articleUrl',
        QUESTION_INPUT: '#questionInput',
        CHAT_MESSAGES: '#chatMessages',
        UPLOAD_STATUS: '#uploadStatus',
        LOADING_OVERLAY: '#loadingOverlay',
        STATUS_DOT: '#statusDot',
        STATUS_TEXT: '#statusText',
        ARTICLE_SUMMARY: '#articleSummary',
        SYSTEM_INFO: '#systemInfo'
    },
    
    // Validation Rules
    VALIDATION: {
        URL_REGEX: /^https?:\/\/([\da-z\.-]+)\.([a-z\.]{2,6})([\/\w \.-]*)*\/?$/,
        MIN_QUESTION_LENGTH: 3,
        MAX_QUESTION_LENGTH: 1000,
        ALLOWED_FILE_EXTENSIONS: ['.html', '.htm', '.php', '.asp', '.jsp'], // For URL validation
    }
};

// Export configuration for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CONFIG;
}

// Make CONFIG globally available
window.CONFIG = CONFIG;

// Debug logging function
window.debugLog = function(message, data = null) {
    if (CONFIG.DEBUG.ENABLED) {
        console.log(`[RAG System Debug] ${message}`, data || '');
    }
};

// Performance monitoring (if enabled)
if (CONFIG.DEBUG.SHOW_PERFORMANCE_METRICS) {
    window.performanceMonitor = {
        start: (label) => performance.mark(`${label}-start`),
        end: (label) => {
            performance.mark(`${label}-end`);
            performance.measure(label, `${label}-start`, `${label}-end`);
            const measure = performance.getEntriesByName(label)[0];
            console.log(`[Performance] ${label}: ${measure.duration.toFixed(2)}ms`);
        }
    };
}

// Utility functions for configuration
CONFIG.utils = {
    // Get API endpoint URL
    getEndpoint: (endpoint) => {
        const endpointKey = endpoint.toUpperCase();
        if (CONFIG.ENDPOINTS[endpointKey]) {
            return CONFIG.API_BASE_URL + CONFIG.ENDPOINTS[endpointKey];
        }
        return CONFIG.API_BASE_URL + '/' + endpoint;
    },
    
    // Validate URL
    isValidUrl: (url) => {
        try {
            const urlObj = new URL(url);
            return CONFIG.VALIDATION.URL_REGEX.test(url) && 
                   CONFIG.SUPPORTED_PROTOCOLS.includes(urlObj.protocol);
        } catch {
            return false;
        }
    },
    
    // Get theme color
    getThemeColor: (colorName) => {
        const colorKey = colorName.toUpperCase() + '_COLOR';
        return CONFIG.THEME[colorKey] || CONFIG.THEME.PRIMARY_COLOR;
    },
    
    // Format error message
    getErrorMessage: (errorType, customMessage = null) => {
        if (customMessage) return customMessage;
        
        const errorKey = errorType.toUpperCase();
        return CONFIG.MESSAGES.ERRORS[errorKey] || CONFIG.MESSAGES.ERRORS.SERVER_ERROR;
    },
    
    // Get success message
    getSuccessMessage: (successType, customMessage = null) => {
        if (customMessage) return customMessage;
        
        const successKey = successType.toUpperCase();
        return CONFIG.MESSAGES.SUCCESS[successKey] || 'Operation completed successfully';
    },
    
    // Get loading message
    getLoadingMessage: (loadingType, customMessage = null) => {
        if (customMessage) return customMessage;
        
        const loadingKey = loadingType.toUpperCase();
        return CONFIG.MESSAGES.LOADING[loadingKey] || 'Processing...';
    }
};

// Initialize configuration on load
document.addEventListener('DOMContentLoaded', () => {
    debugLog('Configuration loaded', CONFIG);
    
    // Apply theme colors to CSS custom properties if needed
    if (CONFIG.FEATURES.DYNAMIC_THEMING) {
        const root = document.documentElement;
        Object.entries(CONFIG.THEME).forEach(([key, value]) => {
            root.style.setProperty(`--${key.toLowerCase().replace('_', '-')}`, value);
        });
    }
    
    debugLog('Configuration initialized successfully');
});