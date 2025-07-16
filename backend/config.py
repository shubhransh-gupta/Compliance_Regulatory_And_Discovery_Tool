"""
Configuration settings for the application
"""
import os
from dotenv import load_dotenv

# Load environment variables from config folder
load_dotenv('config/.env')

class Config:
    # Database settings
    DATABASE_PATH = 'database/regulatory_monitor.db'
    
    # OpenAI settings
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = 'gpt-3.5-turbo'
    OPENAI_MAX_TOKENS = 500
    OPENAI_TEMPERATURE = 0.3
    MAX_CONTENT_LENGTH = 3000
    MIN_CONTENT_LENGTH = 50
    
    # Google Gemini settings (Free Alternative)
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    GEMINI_MODEL = 'gemini-1.5-flash'  # Updated model name
    USE_GEMINI_FALLBACK = True  # Use Gemini when OpenAI fails
    
    # Scraping settings
    REQUEST_TIMEOUT = 30
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    
    # Background service settings
    UPDATE_INTERVAL_HOURS = 6
    UPDATE_INTERVAL_SECONDS = UPDATE_INTERVAL_HOURS * 3600
    
    # Pagination settings
    CIRCULARS_PER_PAGE = 10
    
    # Flask settings
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 8080
    
    # RBI scraping settings
    RBI_START_ID = 12900
    RBI_END_ID = 12800
    RBI_FALLBACK_ID = 12878
    
    # Content limits
    MAX_CONTENT_LENGTH = 4000  # For OpenAI processing
    MIN_CONTENT_LENGTH = 50    # Minimum content to process
