#!/usr/bin/env python3
"""
CloudBurst Weather Safety System - Application Runner
This script provides a simple way to run the application with proper error handling.
"""

import sys
import os
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {python_version.major}.{python_version.minor}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'flask', 'flask_socketio', 'requests', 
        'geopy', 'python-dotenv', 'twilio', 
        'scikit-learn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} is missing")
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install'
            ] + missing_packages)
            print("✅ All dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    return True

def check_environment():
    """Check environment configuration"""
    env_file = Path('.env')
    env_example = Path('.env.example')
    
    if not env_file.exists():
        if env_example.exists():
            print("⚠️  .env file not found. Creating from .env.example...")
            env_file.write_text(env_example.read_text())
            print("✅ .env file created. Please edit it with your API keys.")
        else:
            print("⚠️  No .env file found. Using default configuration.")
    
    # Check for required model file
    model_file = Path('cbmodel.pkl')
    if not model_file.exists():
        print("⚠️  CloudBurst model file (cbmodel.pkl) not found.")
        print("   The application will use rule-based prediction only.")
    else:
        print("✅ CloudBurst model file found")
    
    return True

def run_application():
    """Run the Flask application"""
    try:
        print("\n🚀 Starting CloudBurst Weather Safety System...")
        print("📱 Access the application at: http://localhost:5000")
        print("🔄 Press Ctrl+C to stop the server\n")
        
        # Import and run the Flask app
        from app import app, socketio
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
        
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        print("💡 Make sure all dependencies are installed and configuration is correct")

def main():
    """Main application runner"""
    print("🌦️  CloudBurst Weather Safety System")
    print("=" * 50)
    
    # Check system requirements
    if not check_python_version():
        sys.exit(1)
    
    if not check_dependencies():
        print("\n💡 Try running: pip install -r requirements.txt")
        sys.exit(1)
    
    if not check_environment():
        sys.exit(1)
    
    # Run the application
    run_application()

if __name__ == "__main__":
    main()
