#!/usr/bin/env python3
"""
Multi-Modal Multi-Agent E-Commerce Chatbot
Main application entry point for the refactored structure
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

load_dotenv()

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ["OPENAI_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set them in your .env file or environment")
        return False
    
    return True

def main():
    """Main application entry point"""
    print("🤖 Multi-Modal Multi-Agent E-Commerce Chatbot")
    print("=" * 50)
    
    if not check_environment():
        sys.exit(1)
    
    print("🚀 Starting Multi-Agent E-Commerce Chatbot...")
    print("📱 The application will open in your default web browser")
    print("🔗 URL: http://localhost:8501")
    print("\nPress Ctrl+C to stop the application\n")
    
    try:
        # Run streamlit app from the new location
        subprocess.run([
            "streamlit", "run", 
            "app/ui/streamlit_app.py",
            "--server.port=8501",
            "--server.address=localhost"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("❌ Streamlit not found. Please install it with: pip install streamlit")
        sys.exit(1)

if __name__ == "__main__":
    main()
