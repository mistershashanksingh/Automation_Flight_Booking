"""
Setup script for AI Flight Booking Automation
"""

import asyncio
import subprocess
import sys
from pathlib import Path

async def install_playwright():
    """Install Playwright browsers"""
    print("Installing Playwright browsers...")
    try:
        # Install Playwright browsers with Windows compatibility
        result1 = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                                capture_output=True, text=True)
        if result1.returncode != 0:
            print(f"Warning: Playwright install failed: {result1.stderr}")
            return False
            
        # Try to install system dependencies (may fail on Windows, that's OK)
        try:
            subprocess.run([sys.executable, "-m", "playwright", "install-deps"], 
                          capture_output=True, text=True, timeout=60)
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            print("Note: System dependencies installation skipped (normal on Windows)")
            
        print("✅ Playwright browsers installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Playwright installation had issues: {e}")
        print("This is often normal on Windows. Browser automation will use fallback methods.")
        return False
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        "outputs",
        "outputs/screenshots", 
        "outputs/reports",
        "outputs/data",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def create_env_file():
    """Create example .env file"""
    env_content = """# AI Flight Booking Automation Environment Variables

# Hugging Face API Token (required for AI features)
HUGGINGFACE_API_TOKEN=your_hugging_face_token_here

# Browser Automation API Keys (optional - will use local browser if not provided)
BROWSERBASE_API_KEY=your_browserbase_key_here
SCRAPYBARA_API_KEY=your_scrapybara_key_here

# Browser Settings
BROWSER_HEADLESS=true
BROWSER_TIMEOUT=30000
PAGE_LOAD_TIMEOUT=60000

# AI Settings  
AI_MODEL=microsoft/DialoGPT-medium
AI_TEMPERATURE=0.7
AI_MAX_TOKENS=150

# Output Settings
OUTPUT_DIR=./outputs
MAX_RETRIES=3
RETRY_DELAY=2
"""
    
    env_file = Path(".env")
    if not env_file.exists():
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("✅ Created .env file with example configuration")
    else:
        print("ℹ️  .env file already exists")

async def main():
    """Main setup function"""
    print("🚀 Setting up AI Flight Booking Automation System")
    print("="*50)
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Create .env file
    print("\n⚙️  Creating configuration...")
    create_env_file()
    
    # Install Playwright
    print("\n🌐 Installing browser automation tools...")
    playwright_success = await install_playwright()
    
    print("\n" + "="*50)
    if playwright_success:
        print("✅ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file with your API keys")
        print("2. Run: python -m backend.api.server")
        print("3. Visit http://localhost:8000 to see the API")
    else:
        print("⚠️  Setup completed with warnings")
        print("Some features may not work without Playwright browsers")

if __name__ == "__main__":
    asyncio.run(main())