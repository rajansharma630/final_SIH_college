#!/usr/bin/env python3
"""
Setup script for Advanced Student Risk Management System
"""

import os
import sys
import subprocess
from database import StudentDatabase

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def initialize_database():
    """Initialize the database"""
    print("Initializing database...")
    try:
        db = StudentDatabase()
        print("✅ Database initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False

def migrate_existing_data():
    """Migrate existing CSV data to database"""
    print("Migrating existing CSV data...")
    try:
        from enhanced_data_processor import EnhancedDataProcessor
        processor = EnhancedDataProcessor()
        
        # Check if CSV files exist
        csv_files = ['data/attendance.csv', 'data/grades.csv', 'data/behavior.csv']
        if all(os.path.exists(f) for f in csv_files):
            if processor.import_from_csv_files(*csv_files):
                print("✅ Data migration completed!")
                return True
            else:
                print("❌ Data migration failed!")
                return False
        else:
            print("⚠️ CSV files not found. Skipping migration.")
            return True
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("Creating directories...")
    directories = ['data', 'reports', 'exports']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"ℹ️ Directory already exists: {directory}")

def main():
    """Main setup function"""
    print("🎓 Advanced Student Risk Management System Setup")
    print("=" * 50)
    
    # Step 1: Create directories
    create_directories()
    
    # Step 2: Install requirements
    if not install_requirements():
        print("Setup failed at requirements installation.")
        return False
    
    # Step 3: Initialize database
    if not initialize_database():
        print("Setup failed at database initialization.")
        return False
    
    # Step 4: Migrate existing data
    if not migrate_existing_data():
        print("Setup failed at data migration.")
        return False
    
    print("\n🎉 Setup completed successfully!")
    print("\nTo run the application:")
    print("  streamlit run enhanced_dashboard.py")
    print("\nDefault login credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

