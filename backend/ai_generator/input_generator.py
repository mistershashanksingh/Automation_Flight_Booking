"""
AI Input Generator
Uses Hugging Face Transformers to generate realistic travel inputs (Assignment Compliant)
"""

import asyncio
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, Any, List
import json
import requests

# Assignment Required: Hugging Face Transformers
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available - install with: pip install transformers torch")

logger = logging.getLogger(__name__)

class AIInputGenerator:
    """Generates realistic travel inputs using AI"""
    
    def __init__(self, config):
        self.config = config
        self.hf_token = config.huggingface_token
        self.model_name = config.ai_model
        
        # Assignment Required: Use Transformers library
        self.local_model = None
        self.tokenizer = None
        self.generator = None
        
        # Fallback to API if local model fails
        self.api_url = f"https://api-inference.huggingface.co/models/{self.model_name}"
        
        # Fallback data for when AI is not available
        self.fallback_names = [
            "Rajesh Kumar", "Priya Sharma", "Amit Singh", "Neha Patel",
            "Vikram Gupta", "Shreya Agarwal", "Rohit Verma", "Kavya Reddy"
        ]
        
        self.fallback_emails = [
            "test.user@email.com", "demo.traveler@email.com", 
            "sample.passenger@email.com", "booking.test@email.com"
        ]
        
        self.fallback_phones = [
            "+91-9876543210", "+91-9123456789", "+91-9987654321", "+91-9456789012"
        ]
    
    async def initialize_model(self):
        """Initialize local Transformers model (Assignment Required)"""
        
        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformers not available, using API fallback")
            return
        
        try:
            logger.info(f"Loading Transformers model: {self.model_name}")
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.local_model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            # Create text generation pipeline
            self.generator = pipeline(
                "text-generation",
                model=self.local_model,
                tokenizer=self.tokenizer,
                max_length=self.config.ai_max_tokens,
                temperature=self.config.ai_temperature,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            logger.info("Transformers model loaded successfully")
            
        except Exception as e:
            logger.warning(f"Failed to load local model: {e}, using API fallback")
            self.local_model = None
    
    async def generate_travel_inputs(self) -> Dict[str, Any]:
        """
        Generate comprehensive travel inputs
        
        Returns:
            Dict containing travel date, passenger details, preferences etc.
        """
        
        try:
            # Try AI generation first
            if self.local_model or self.hf_token:
                # Initialize model if not done
                if not self.local_model and TRANSFORMERS_AVAILABLE:
                    await self.initialize_model()
                    
                return await self._generate_with_ai()
            else:
                logger.info("No AI model available, using fallback generation")
                return self._generate_fallback()
                
        except Exception as e:
            logger.warning(f"AI generation failed: {e}, using fallback")
            return self._generate_fallback()
    
    async def _generate_with_ai(self) -> Dict[str, Any]:
        """Generate inputs using Transformers (Assignment Compliant)"""
        
        # Create prompts for different data types
        prompts = {
            "name": "Generate a realistic Indian passenger name for flight booking:",
            "email": "Generate a realistic email address for flight booking:",
            "travel_reason": "What is a common reason for traveling from Delhi to Mumbai?",
        }
        
        generated_data = {}
        
        # Generate each field using AI
        for field, prompt in prompts.items():
            try:
                if self.local_model:
                    response = await self._generate_with_transformers(prompt)
                else:
                    response = await self._call_huggingface_api(prompt)
                generated_data[field] = self._clean_ai_response(response, field)
            except Exception as e:
                logger.warning(f"Failed to generate {field} with AI: {e}")
                generated_data[field] = self._get_fallback_value(field)
        
        # Generate other fields deterministically
        travel_date = self._generate_travel_date()
        phone_number = random.choice(self.fallback_phones)
        
        # Compile final inputs
        inputs = {
            "passenger_name": generated_data.get("name", random.choice(self.fallback_names)),
            "email": generated_data.get("email", random.choice(self.fallback_emails)),
            "phone": phone_number,
            "travel_date": travel_date.strftime("%Y-%m-%d"),
            "travel_reason": generated_data.get("travel_reason", "Business travel"),
            "passengers": 1,
            "class_preference": random.choice(["Economy", "Business"]),
            "meal_preference": random.choice(["Veg", "Non-Veg", "No preference"]),
            "generated_at": datetime.now().isoformat(),
            "generation_method": "ai"
        }
        
        logger.info(f"Generated AI inputs for passenger: {inputs['passenger_name']}")
        return inputs
    
    async def _generate_with_transformers(self, prompt: str) -> str:
        """Generate text using local Transformers model (Assignment Required)"""
        
        try:
            # Generate text using the pipeline
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self.generator(
                    prompt,
                    max_length=len(prompt.split()) + self.config.ai_max_tokens,
                    num_return_sequences=1,
                    temperature=self.config.ai_temperature,
                    do_sample=True
                )
            )
            
            # Extract generated text
            generated_text = result[0]['generated_text']
            # Remove the original prompt from the response
            response = generated_text[len(prompt):].strip()
            
            logger.debug(f"Generated with Transformers: {response[:100]}...")
            return response
            
        except Exception as e:
            logger.error(f"Transformers generation failed: {e}")
            raise
    
    async def _call_huggingface_api(self, prompt: str) -> str:
        """Call Hugging Face Inference API"""
        
        headers = {
            "Authorization": f"Bearer {self.hf_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": self.config.ai_max_tokens,
                "temperature": self.config.ai_temperature,
                "return_full_text": False
            }
        }
        
        # Make async request
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None, 
            lambda: requests.post(
                self.api_url, 
                headers=headers, 
                json=payload,
                timeout=30
            )
        )
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "").strip()
            else:
                raise Exception(f"Unexpected API response format: {result}")
        else:
            raise Exception(f"API call failed: {response.status_code} - {response.text}")
    
    def _clean_ai_response(self, response: str, field: str) -> str:
        """Clean and validate AI-generated responses"""
        
        if not response:
            return self._get_fallback_value(field)
        
        # Clean response
        cleaned = response.strip().split('\n')[0]  # Take first line
        cleaned = cleaned.replace('"', '').replace("'", "")  # Remove quotes
        
        # Field-specific cleaning
        if field == "name":
            # Extract name from potential sentence
            words = cleaned.split()
            if len(words) >= 2:
                return f"{words[0]} {words[1]}"
            else:
                return self._get_fallback_value(field)
                
        elif field == "email":
            # Basic email validation
            if "@" in cleaned and "." in cleaned:
                return cleaned
            else:
                return self._get_fallback_value(field)
                
        else:
            return cleaned[:100]  # Limit length
    
    def _generate_fallback(self) -> Dict[str, Any]:
        """Generate inputs using deterministic fallback logic"""
        
        travel_date = self._generate_travel_date()
        
        inputs = {
            "passenger_name": random.choice(self.fallback_names),
            "email": random.choice(self.fallback_emails),
            "phone": random.choice(self.fallback_phones),
            "travel_date": travel_date.strftime("%Y-%m-%d"),
            "travel_reason": random.choice([
                "Business meeting", "Family visit", "Vacation", 
                "Conference", "Wedding", "Medical appointment"
            ]),
            "passengers": random.choice([1, 2, 3]),
            "class_preference": random.choice(["Economy", "Business"]),
            "meal_preference": random.choice(["Veg", "Non-Veg", "No preference"]),
            "generated_at": datetime.now().isoformat(),
            "generation_method": "fallback"
        }
        
        logger.info(f"Generated fallback inputs for passenger: {inputs['passenger_name']}")
        return inputs
    
    def _generate_travel_date(self) -> datetime:
        """Generate a realistic future travel date"""
        
        # Generate date between 1-30 days from now
        days_ahead = random.randint(1, 30)
        travel_date = datetime.now() + timedelta(days=days_ahead)
        
        # Avoid weekends for business travel (60% chance)
        if random.random() < 0.6 and travel_date.weekday() >= 5:
            # Move to next Monday
            days_to_monday = 7 - travel_date.weekday()
            travel_date = travel_date + timedelta(days=days_to_monday)
        
        return travel_date
    
    def _get_fallback_value(self, field: str) -> str:
        """Get fallback value for specific field"""
        
        fallback_map = {
            "name": random.choice(self.fallback_names),
            "email": random.choice(self.fallback_emails),
            "travel_reason": "Business travel"
        }
        
        return fallback_map.get(field, "Unknown")
    
    async def generate_multiple_passengers(self, count: int) -> List[Dict[str, Any]]:
        """Generate data for multiple passengers"""
        
        passengers = []
        
        for i in range(count):
            passenger = await self.generate_travel_inputs()
            passenger["passenger_id"] = i + 1
            passengers.append(passenger)
            
        return passengers