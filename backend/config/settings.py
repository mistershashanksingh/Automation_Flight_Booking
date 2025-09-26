"""
Configuration management for AI Flight Booking Automation
Handles environment variables, API keys, and system settings
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import json
import logging

logger = logging.getLogger(__name__)

class Config:
    """Configuration manager for the automation system"""
    
    def __init__(self):
        # Load environment variables
        self.load_environment()
        
        # Set default values
        self.set_defaults()
        
        # Validate configuration
        self.validate()
    
    def load_environment(self):
        """Load configuration from environment variables"""
        
        # Load .env file if it exists
        from pathlib import Path
        import os
        from dotenv import load_dotenv
        
        env_path = Path(__file__).parent.parent / '.env'
        if env_path.exists():
            load_dotenv(env_path)
        
        # API Keys
        self.huggingface_token = os.getenv("HUGGINGFACE_API_TOKEN")
        self.browserbase_api_key = os.getenv("BROWSERBASE_API_KEY")
        self.scrapybara_api_key = os.getenv("SCRAPYBARA_API_KEY")
        
        # Browser settings
        self.browser_headless = os.getenv("BROWSER_HEADLESS", "true").lower() == "true"
        self.browser_timeout = int(os.getenv("BROWSER_TIMEOUT", "30000"))  # 30 seconds
        self.page_load_timeout = int(os.getenv("PAGE_LOAD_TIMEOUT", "60000"))  # 60 seconds
        
        # AI settings
        self.ai_model = os.getenv("AI_MODEL", "microsoft/DialoGPT-medium")
        self.ai_temperature = float(os.getenv("AI_TEMPERATURE", "0.7"))
        self.ai_max_tokens = int(os.getenv("AI_MAX_TOKENS", "150"))
        
        # File paths
        self.output_dir = Path(os.getenv("OUTPUT_DIR", "./outputs"))
        self.screenshots_dir = self.output_dir / "screenshots"
        self.reports_dir = self.output_dir / "reports" 
        self.data_dir = self.output_dir / "data"
        
        # Automation settings
        self.max_retries = int(os.getenv("MAX_RETRIES", "3"))
        self.retry_delay = int(os.getenv("RETRY_DELAY", "2"))  # seconds
        self.element_wait_timeout = int(os.getenv("ELEMENT_WAIT_TIMEOUT", "10"))  # seconds
        
        # Website configurations
        self.websites = {
            "makemytrip": {
                "url": "https://www.makemytrip.com/",
                "selectors": {
                    "origin_input": "input[data-cy='fromCity']",
                    "destination_input": "input[data-cy='toCity']", 
                    "departure_date": "input[data-cy='departure']",
                    "search_button": "button[data-cy='submit']",
                    "flight_results": ".listingCard",
                    "price": ".blackText",
                    "airline": ".bold",
                    "duration": ".duration",
                    "departure_time": ".dept-time"
                }
            },
            "goibibo": {
                "url": "https://www.goibibo.com/",
                "selectors": {
                    "origin_input": "#gosuggest_inputSrc",
                    "destination_input": "#gosuggest_inputDest",
                    "departure_date": "#departureCalendar",
                    "search_button": "#gi_search_btn",
                    "flight_results": ".flightRow",
                    "price": ".price",
                    "airline": ".airline-name", 
                    "duration": ".dur",
                    "departure_time": ".dept"
                }
            }
        }
    
    def set_defaults(self):
        """Set default configuration values"""
        
        # Create output directories
        self.output_dir.mkdir(exist_ok=True)
        self.screenshots_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
        
        # Default travel route
        self.default_route = {
            "origin": "DEL",
            "origin_city": "Delhi", 
            "destination": "BOM",
            "destination_city": "Mumbai"
        }
        
        # Default passenger details (test data)
        self.default_passenger = {
            "title": "Mr",
            "first_name": "Test",
            "last_name": "User", 
            "email": "testuser@example.com",
            "phone": "+91-9876543210",
            "age": 30
        }
        
        # Browser user agent
        self.user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    
    def validate(self):
        """Validate configuration and log warnings"""
        
        warnings = []
        
        # Check API keys
        if not self.huggingface_token:
            warnings.append("HUGGINGFACE_API_TOKEN not set - AI features may not work")
            
        if not self.browserbase_api_key and not self.scrapybara_api_key:
            warnings.append("No browser automation API keys set - using local browser")
        
        # Log warnings
        for warning in warnings:
            logger.warning(warning)
            
        logger.info(f"Configuration loaded - Output directory: {self.output_dir}")
    
    def get_website_config(self, website: str) -> Dict[str, Any]:
        """Get configuration for specific website"""
        if website not in self.websites:
            raise ValueError(f"Unknown website: {website}")
        return self.websites[website]
    
    def get_selectors(self, website: str) -> Dict[str, str]:
        """Get CSS selectors for specific website"""
        return self.get_website_config(website)["selectors"]
    
    def get_website_url(self, website: str) -> str:
        """Get URL for specific website"""
        return self.get_website_config(website)["url"]
    
    def load_from_file(self, config_path: str):
        """Load additional configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                file_config = json.load(f)
                
            # Update configuration with file values
            for key, value in file_config.items():
                if hasattr(self, key):
                    setattr(self, key, value)
                    
            logger.info(f"Configuration loaded from file: {config_path}")
            
        except Exception as e:
            logger.error(f"Failed to load config file {config_path}: {e}")
            raise
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        config_dict = {}
        
        for attr_name in dir(self):
            if not attr_name.startswith('_') and not callable(getattr(self, attr_name)):
                value = getattr(self, attr_name)
                # Convert Path objects to strings for JSON serialization
                if isinstance(value, Path):
                    value = str(value)
                config_dict[attr_name] = value
                
        return config_dict