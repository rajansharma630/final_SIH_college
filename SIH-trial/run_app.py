#!/usr/bin/env python3
"""
Launcher script for Advanced Student Risk Management System
"""

import subprocess
import sys
import os

def check_requirements():
    """Check if required packages are installed"""
    try:
        import streamlit
        import pandas
        import plotly
        import numpy
        return True
    except ImportError as e:
        print(f"Missing required package: {e}")
        return False

def install_requirements():
    """Install missing requirements"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """Main launcher function"""
    print("🎓 Advanced Student Risk Management System")
    print("=" * 50)
    
    # Check if requirements are installed
    if not check_requirements():
        print("Installing missing requirements...")
        if not install_requirements():
            print("❌ Failed to install requirements. Please install manually:")
            print("   pip install -r requirements.txt")
            return False
        print("✅ Requirements installed successfully!")
    
    # Check if database exists, if not run setup
    if not os.path.exists("student_management.db"):
        print("Database not found. Running setup...")
        try:
            subprocess.check_call([sys.executable, "setup.py"])
        except subprocess.CalledProcessError:
            print("❌ Setup failed. Please run 'python setup.py' manually.")
            return False
    
    # Launch the application
    print("🚀 Starting the application...")
    print("📱 Open your browser to: http://localhost:8501")
    print("🔐 Default login: admin / admin123")
    print("⏹️  Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "enhanced_dashboard.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

