"""
Utility functions for the application
"""
import re
from datetime import datetime
from dateutil import parser as date_parser

class Utils:
    @staticmethod
    def extract_date_from_text(text):
        """Extract date from text using various patterns"""
        if not text:
            return datetime.now().strftime('%Y-%m-%d')
        
        # Common date patterns
        date_patterns = [
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})',
            r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
            r'(\w+ \d{1,2}, \d{4})',
            r'(\d{1,2} \w+ \d{4})'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    # Try to parse the date
                    parsed_date = date_parser.parse(match.group(1))
                    return parsed_date.strftime('%Y-%m-%d')
                except:
                    continue
        
        # Fallback to current date
        return datetime.now().strftime('%Y-%m-%d')
    
    @staticmethod
    def clean_text(text):
        """Clean and normalize text content"""
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Remove common unwanted patterns
        text = re.sub(r'http[s]?://\S+', '', text)  # Remove URLs
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)  # Remove emails
        
        return text
    
    @staticmethod
    def truncate_text(text, max_length=100, suffix="..."):
        """Truncate text to specified length"""
        if not text or len(text) <= max_length:
            return text
        
        return text[:max_length].rsplit(' ', 1)[0] + suffix
    
    @staticmethod
    def is_valid_url(url):
        """Check if URL is valid"""
        if not url:
            return False
        
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return url_pattern.match(url) is not None
    
    @staticmethod
    def format_file_size(size_bytes):
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f}{size_names[i]}"
    
    @staticmethod
    def get_severity_color(severity):
        """Get color class for severity level"""
        severity_colors = {
            'high': 'danger',
            'medium': 'warning', 
            'low': 'success'
        }
        return severity_colors.get(severity.lower(), 'secondary')
    
    @staticmethod
    def get_status_color(status):
        """Get color class for status"""
        status_colors = {
            'new': 'primary',
            'reviewed': 'success',
            'archived': 'secondary'
        }
        return status_colors.get(status.lower(), 'light')
