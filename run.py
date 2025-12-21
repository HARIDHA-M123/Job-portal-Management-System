#!/usr/bin/env python3
"""
Run script for the Job Portal Management System
"""
import subprocess
import sys
import os

def main():
    print("Job Portal Management System")
    print("=" * 30)
    
    while True:
        print("\nOptions:")
        print("1. Initialize Database (First Time Setup)")
        print("2. Run Application")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            print("Initializing database...")
            try:
                subprocess.run([sys.executable, "init_db.py"], check=True)
                print("Database initialized successfully!")
            except subprocess.CalledProcessError:
                print("Error initializing database.")
            except FileNotFoundError:
                print("Error: init_db.py not found.")
                
        elif choice == "2":
            print("Starting application...")
            try:
                subprocess.run([sys.executable, "app.py"], check=True)
            except subprocess.CalledProcessError:
                print("Error running application.")
            except FileNotFoundError:
                print("Error: app.py not found.")
                
        elif choice == "3":
            print("Goodbye!")
            break
            
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()