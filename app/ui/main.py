#!/usr/bin/env python3
"""
Multi-Modal Multi-Agent E-Commerce Chatbot
Main application entry point
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.agents.agents import MultiModalAgentSystem

load_dotenv()

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ["OPENAI_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these variables in your .env file or environment.")
        print("See .env.example for reference.")
        return False
    
    return True

def run_streamlit_app(port=8501):
    """Run the Streamlit application"""
    print("🚀 Starting Multi-Agent E-Commerce Chatbot...")
    print("📱 The application will open in your default web browser")
    print(f"🔗 URL: http://localhost:{port}")
    print("\nPress Ctrl+C to stop the application")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", str(port),
            "--server.address", "localhost"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start Streamlit app: {e}")
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")

def main():
    """Main application entry point"""
    print("🤖 Multi-Modal Multi-Agent E-Commerce Chatbot")
    print("=" * 50)
    
    # Check if .env file exists
    if not Path(".env").exists():
        print("⚠️  No .env file found. Please create one based on .env.example")
        return
    
    # Check environment
    if not check_environment():
        return
    
    # Parse command line arguments for port
    port = 8501
    if len(sys.argv) > 1:
        for i, arg in enumerate(sys.argv):
            if arg == "--port" and i + 1 < len(sys.argv):
                try:
                    port = int(sys.argv[i + 1])
                except ValueError:
                    print("⚠️  Invalid port number, using default 8501")
    
    # Run the application
    run_streamlit_app(port)

if __name__ == "__main__":
    main()
