#!/usr/bin/env python3
"""
Install Dependencies Script
Installs all required packages for the AI Flight Booking Automation
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    """Main installation function"""
    
    print("🚀 AI Flight Booking Automation - Dependency Installation")
    print("="*60)
    
    # Change to backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    # Install core dependencies
    commands = [
        ("pip install --upgrade pip", "Upgrading pip"),
        ("pip install -r requirements.txt", "Installing core dependencies"),
        ("pip install browser-use", "Installing browser-use"),
        ("pip install playwright", "Installing Playwright"),
        ("playwright install chromium", "Installing Chromium browser"),
    ]
    
    success_count = 0
    for command, description in commands:
        if run_command(command, description):
            success_count += 1
    
    print(f"\n📊 Installation Summary: {success_count}/{len(commands)} successful")
    
    # Try to install optional cloud browser packages
    print("\n🌐 Installing optional cloud browser packages...")
    optional_commands = [
        ("pip install scrapybara", "Installing Scrapybara (optional)"),
        ("pip install browserbase", "Installing Browserbase (optional)"),
    ]
    
    for command, description in optional_commands:
        run_command(command, description)  # Don't fail if these don't work
    
    # Create directories
    print("\n📁 Creating output directories...")
    directories = [
        "outputs",
        "outputs/screenshots",
        "outputs/reports", 
        "outputs/data",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created: {directory}")
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        print("\n⚙️  Creating .env file...")
        with open(".env.example", "r") as example:
            with open(".env", "w") as env:
                env.write(example.read())
        print("✅ Created .env file - please add your API keys")
    
    print("\n" + "="*60)
    print("🎉 Installation completed!")
    print("\nNext steps:")
    print("1. Edit .env file with your API keys")
    print("2. Run: python simple_flight_automation.py")
    print("3. Or start the server: python run_server.py")
    print("="*60)

if __name__ == "__main__":
    main()